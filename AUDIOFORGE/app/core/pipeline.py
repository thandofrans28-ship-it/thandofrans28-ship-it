"""Production pipeline: brief -> plan -> candidates -> QA -> select -> master -> rights -> media -> package.

Bounded everywhere: a fixed number of candidates and retries; nothing loops forever.
Releases are prepared for human approval only. Nothing is uploaded or published.
"""
from __future__ import annotations

import copy
import json
import re
import time
from datetime import datetime, timezone
from pathlib import Path

import numpy as np

from app import VERSION
from app.audio import audio_audit
from app.audio.analysis import analyse, spectral_fingerprint, variation
from app.composers import synth, theory
from app.core import rights
from app.core.jobs import Cancelled
from app.core.io import ROOT, dump_json, git_commit, sha256, software_versions, write_wav
from app.core import metadata
from app.engines import ambient, game, presets
from app.export import export
from app.mastering.master import master, quality_gate
from app.visualisation import visuals

SCORING_VERSION = 2  # v2: continuous transient-margin term (v1 was blind to changes that did not flip a gate)
MAX_RETRIES_HARD = 5
MAX_VARIATIONS_HARD = 8
ENGINE_DIR = {"music": "music", "ambient": "ambient", "sleep": "sleep", "noise": "noise", "game": "game-audio"}
DEFAULT_PROFILE = {"music": "music", "ambient": "ambient", "sleep": "sleep", "noise": "noise", "game": "game_sfx"}
INDEX = ROOT / "production" / "index.json"
LOG = ROOT / "logs" / "production.jsonl"
STABLE = ROOT / "config" / "stable.json"


def load_settings(path: Path | None = None) -> dict:
    return json.loads((path or STABLE).read_text(encoding="utf-8"))


def log(event: dict):
    LOG.parent.mkdir(parents=True, exist_ok=True)
    with open(LOG, "a", encoding="utf-8") as f:
        f.write(json.dumps({"ts": datetime.now(timezone.utc).isoformat(), **event}, default=str) + "\n")


def _load_index(path: Path = INDEX) -> dict:
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else {"fingerprints": {}}


def _save_index(idx: dict, path: Path = INDEX):
    dump_json(path, idx)


JOB_ID = re.compile(r"[A-Za-z0-9_-]{1,64}")
# brief fields that only describe the release; they never change the audio
META_KEYS = ("album", "album_id", "track_number", "track_count", "batch_id", "subgenre", "mood", "theme",
             "artist", "preset_name", "preset_version")


def plan(brief: dict) -> dict:
    """Creative plan: resolve the brief into concrete engine settings. Raises on bad input."""
    jid = brief.get("id")
    if jid is not None and not JOB_ID.fullmatch(str(jid)):
        raise ValueError("brief.id may only use letters, digits, '-' and '_' (max 64)")  # becomes a folder name
    engine = brief.get("engine")
    if engine not in ENGINE_DIR:
        raise ValueError(f"brief.engine must be one of {sorted(ENGINE_DIR)}")
    p = {"engine": engine, "profile": brief.get("mastering_profile", DEFAULT_PROFILE[engine]),
         "duration": float(brief.get("duration", 60)), "seed": int(brief.get("seed", 1)),
         "variations": max(1, min(int(brief.get("variations", 3)), MAX_VARIATIONS_HARD)),
         "sample_rate": int(brief.get("sample_rate", 48000 if engine == "game" else 44100)),
         "bit_depth": brief.get("bit_depth"), "loop": bool(brief.get("loop", False)),
         "assets": list(brief.get("assets", [])), "video": brief.get("video", engine != "game"),
         "mp3": brief.get("mp3", True), "title": brief.get("title")}
    if engine == "music":
        p["style"] = brief.get("style", "chill")
        if p["style"] not in theory.PRESETS:
            raise ValueError(f"unknown style {p['style']!r}; choose from {sorted(theory.PRESETS)}")
        # optional overrides (album planning, user presets); absent = the preset decides, as before
        if brief.get("tempo") is not None:
            p["tempo"] = float(brief["tempo"])
            if not 40 <= p["tempo"] <= 200:
                raise ValueError("tempo must be 40-200 BPM")
        if brief.get("key_root") is not None:
            p["key_root"] = int(brief["key_root"]) % 12
        if brief.get("scale") is not None:
            if brief["scale"] not in theory.SCALES:
                raise ValueError(f"unknown scale {brief['scale']!r}; choose from {sorted(theory.SCALES)}")
            p["scale"] = brief["scale"]
    elif engine == "game":
        p["game_assets"] = brief.get("game_assets", ["ui_click", "success", "failure", "whoosh", "stinger"])
        bad = [a for a in p["game_assets"] if a not in game.ASSETS]
        if bad:
            raise ValueError(f"unknown game assets {bad}; choose from {game.ASSETS}")
    else:
        table = {"ambient": presets.AMBIENT_PRESETS, "sleep": presets.SLEEP_PRESETS,
                 "noise": presets.NOISE_PRESETS}[engine]
        if "layers" in brief:
            p["layers"] = copy.deepcopy(brief["layers"])
            p["preset"] = "custom"
        else:
            name = brief.get("preset", next(iter(table)))
            if name not in table:
                raise ValueError(f"unknown {engine} preset {name!r}; choose from {sorted(table)}")
            p["preset"], p["layers"] = name, copy.deepcopy(table[name])
    # descriptive metadata carried into the manifest unchanged (album, track number, mood ...)
    p["meta"] = {k: brief[k] for k in META_KEYS if brief.get(k) not in (None, "")}
    return p


def _score(qa: dict, gate: dict, profile: dict, novelty: float, extra: float = 0.0) -> float:
    s = 100.0 - 25 * len(gate["failures"]) - 4 * len(gate["warnings"])
    if profile.get("mode") == "loudness" and qa.get("integrated_lufs") is not None:
        s -= 2 * abs(qa["integrated_lufs"] - profile["target_lufs"])
    s -= 0.5 * qa.get("click_events", 0)
    gate_rise = profile.get("gates", {}).get("max_rise_db")
    if gate_rise and gate_rise < 30 and profile.get("mode") == "loudness":
        # margin term: penalise loud sudden rises in proportion, even when they still pass the gate
        s -= 0.5 * max(0.0, qa.get("max_rise_db_per_100ms", 0.0) - 0.5 * gate_rise)
    return round(s + 10 * min(novelty, 1.5) + extra, 3)


def _refine(p: dict, gate: dict) -> list[str]:
    """Targeted, bounded fixes applied to the layer plan after a failed attempt."""
    actions = []
    fails = " ".join(gate["failures"])
    if "layers" in p:
        ev = [l for l in p["layers"] if l["type"] in ("thunder", "fire", "rain", "whale")]
        if "abrupt rise" in fails and ev:
            for l in ev:
                l["gain_db"] = l.get("gain_db", -12) - 3
                l["density"] = max(0.0, l.get("density", 0.5) - 0.15)
            actions.append(f"lowered {[l['type'] for l in ev]} gain by 3 dB and density by 0.15")
        if "imbalance" in fails or "mono compatibility" in fails:
            for l in p["layers"]:
                l["width"] = max(0.2, l.get("width", 0.8) - 0.3)
            actions.append("narrowed stereo width by 0.3")
        if "click" in fails:
            for l in p["layers"]:
                l["brightness"] = max(0.0, l.get("brightness", 0.5) - 0.2)
            actions.append("reduced brightness by 0.2")
    return actions


def produce(brief: dict, settings: dict | None = None, out_root: Path | None = None,
            progress=None, cancel=None, stage=None) -> dict:
    """Run the full pipeline for one brief. Returns the release manifest.
    cancel: optional Event-like (.is_set()), checked before every candidate and before packaging; on cancel
    jobs.Cancelled is raised and no release folder or manifest is written.
    stage(name, fraction=None): optional callback with the real stage (rendering, mastering, qa, encoding, packaging)."""
    settings = settings or load_settings()
    t0 = time.time()
    p = plan(brief)
    profiles = json.loads((ROOT / "config" / "mastering-profiles.json").read_text(encoding="utf-8"))["profiles"]
    prof = profiles[p["profile"]]
    stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    job = brief.get("id") or f"{p['engine']}-{stamp}-s{p['seed']}"
    out_root = out_root or ROOT
    work = out_root / "production" / ENGINE_DIR[p["engine"]] / job
    rel = out_root / "releases" / job
    work.mkdir(parents=True, exist_ok=True)
    def say(msg):  # a plain function, so it can carry check/stage even when progress is print or a method
        if progress:
            progress(msg)
    st = stage or (lambda name, fraction=None: None)

    def check():
        if cancel is not None and cancel.is_set():
            log({"event": "cancelled", "job": job})
            raise Cancelled(job)
    say.check, say.stage = check, st  # carried to the engine helpers with the progress callback
    say.stop = cancel.is_set if cancel is not None else None  # polled inside a music render
    log({"event": "start", "job": job, "plan": p})
    check()
    if p["engine"] == "game":
        st("rendering")
        manifest = _produce_game(p, job, work, rel, settings, prof, say)
    else:
        manifest = _produce_track(p, job, work, rel, settings, prof, profiles, say)
    manifest["elapsed_s"] = round(time.time() - t0, 2)
    manifest["brief"] = brief
    manifest["metadata"] = metadata.write(rel, manifest)
    dump_json(rel / "manifest.json", manifest)
    log({"event": "done", "job": job, "release_ready": manifest["release_ready"], "elapsed_s": manifest["elapsed_s"]})
    return manifest


def _render_candidate(p, seed, path, settings, should_stop=None):
    sr = p["sample_rate"]
    if p["engine"] == "music":
        comp = theory.compose(p["style"], seed, p["duration"], loop=p["loop"], key_root=p.get("key_root"),
                              scale=p.get("scale"), tempo=p.get("tempo"))
        pr = theory.PRESETS[p["style"]]
        r = synth.render(comp, sr, seed, pr["reverb"] * settings["music"]["reverb_scale"], pr.get("lofi", False),
                         air_db=settings["music"].get("air_db", 0.0),
                         open_arrangement=settings["music"].get("open_arrangement", False),
                         timbre=settings["music"].get("timbre", "v1"), loop=p["loop"], should_stop=should_stop)
        write_wav(path, r["mix"], sr, 32)
        return {"composition": comp, "stems": r["stems"], "settings": {
            "title": comp.title, "style": comp.style, "tempo": comp.tempo, "key": comp.key_name(),
            "progression": comp.progression_roman, "sections": comp.sections, "motif": comp.motif,
            "repetition_ratio": round(theory.repetition_ratio(comp), 3), "note_count": len(comp.notes),
            # loops start this far into the composition (MIDI is not rotated): see synth._steady_cut
            "loop_offset_s": r.get("loop_offset_s")}}
    thunder = {"min_attack_s": settings["ambient"].get("thunder_min_attack_s", 0.08)}
    if settings["ambient"].get("thunder_peak_cap"):
        thunder["peak_cap"] = settings["ambient"]["thunder_peak_cap"]
    layers = [dict(l, **thunder) if l["type"] == "thunder" else l for l in p["layers"]]
    info = ambient.render_soundscape(layers, p["duration"], path, sr, seed, loop=p["loop"],
                                     crossfade=settings["ambient"]["loop_crossfade_s"],
                                     **{k: v for k, v in _fades(p, settings, raw=True).items()})
    return {"settings": info}


def _produce_track(p, job, work, rel, settings, prof, profiles, say):
    idx_path = rel.parents[1] / "production" / "index.json"
    idx = _load_index(idx_path)
    history = [np.array(f) for f in idx["fingerprints"].get(p["engine"], [])][-20:]
    transient = any(l["type"] in presets.INTENTIONAL_TRANSIENT_LAYERS or l["type"] == "forest"
                    for l in p.get("layers", []))
    attempts, candidates, refinements = 0, [], []
    max_retries = min(settings["pipeline"]["max_retries"], MAX_RETRIES_HARD)
    best = None
    while attempts <= max_retries and best is None:
        batch = []
        for i in range(p["variations"]):
            seed = p["seed"] * 1000 + attempts * 100 + i
            say.check()
            done = (attempts * p["variations"] + i) / (p["variations"] * (max_retries + 1))
            say.stage("rendering", done)
            say(f"attempt {attempts + 1}: rendering candidate {i + 1}/{p['variations']} (seed {seed})")
            raw = work / f"cand-{seed}-raw.wav"
            mst = work / f"cand-{seed}.wav"
            try:
                r = _render_candidate(p, seed, raw, settings, should_stop=say.stop)
                say.stage("mastering")
                m = master(raw, mst, p["profile"], p["bit_depth"])
                say.stage("qa")
                qa = analyse(mst, p["sample_rate"], None, loop=p["loop"], **_fades(p, settings))
                gate = quality_gate(qa, p["profile"], intentional_transients=transient)
                fp = spectral_fingerprint(mst)
                nov = min([variation(fp, h) for h in history] or [1.0])  # novelty vs earlier releases
                extra = 0.0
                if p["engine"] == "music":
                    rr = r["settings"]["repetition_ratio"]
                    extra = -10 * max(0, rr - 0.5) - 5 * max(0, 0.1 - rr)
                sc = _score(qa, gate, prof, nov, extra)
                batch.append({"seed": seed, "raw": raw, "master": mst, "qa": qa, "gate": gate, "fp": fp,
                              "novelty": round(nov, 3), "score": sc, "mastering": m, **r})
            except Cancelled:
                raise
            except Exception as e:  # noqa: BLE001 - a failed candidate must not kill the job
                log({"event": "candidate_error", "job": job, "seed": seed, "error": repr(e)})
                batch.append({"seed": seed, "error": repr(e), "score": -1e9, "gate": {"passed": False,
                              "failures": [repr(e)], "warnings": []}})
        candidates += batch
        ok = [c for c in batch if c["gate"]["passed"]]
        if ok:
            best = max(ok, key=lambda c: c["score"])
        else:
            worst = max(batch, key=lambda c: c["score"])
            acts = _refine(p, worst["gate"])
            refinements.append({"attempt": attempts + 1, "failures": worst["gate"]["failures"], "actions": acts})
            say(f"no candidate passed QA; refinement: {acts or 'reseed only'}")
        attempts += 1
    summary = [{"seed": c["seed"], "score": c["score"], "passed": c["gate"]["passed"],
                "failures": c["gate"]["failures"], "novelty": c.get("novelty")} for c in candidates]
    if best is None:
        return {"job": job, "release_ready": False, "status": "FAILED_QA", "candidates": summary,
                "refinements": refinements, "engine": p["engine"]}
    say.check()
    say.stage("encoding")
    say(f"selected seed {best['seed']} (score {best['score']}); packaging")
    rel.mkdir(parents=True, exist_ok=True)
    title = p["title"] or best.get("settings", {}).get("title") or _ambient_title(p, best["seed"])
    slug = "".join(ch if ch.isalnum() else "-" for ch in title.lower()).strip("-")
    final = rel / f"{slug}.wav"
    final.write_bytes(best["master"].read_bytes())
    files = {"master_wav": final.name}
    tags = {"title": title, "artist": "AUDIOFORGE (procedural)", "genre": p.get("style") or p["engine"],
            "comment": f"seed {best['seed']}; procedural synthesis; no samples", "software": f"AUDIOFORGE {VERSION}"}
    export.tag_wav(final, tags)
    if p["mp3"]:
        mp3 = export.export_mp3(final, rel / f"{slug}.mp3", tags=tags)
        if mp3:
            files["mp3"] = mp3.name
    if p["engine"] == "music":
        export.export_midi(best["composition"], rel / f"{slug}.mid")
        files["midi"] = f"{slug}.mid"
        sdir = rel / "stems"
        for name, st in best["stems"].items():
            write_wav(sdir / f"{name}.wav", st, p["sample_rate"], 24)
        files["stems"] = sorted(f"stems/{n}.wav" for n in best["stems"])
    spec = best["fp"][:-2]
    art = visuals.artwork(rel / "artwork.png", best["seed"], spec)
    files["artwork"] = "artwork.png"
    if visuals.thumbnail(rel / "artwork.png", rel / "thumbnail.png"):
        files["thumbnail"] = "thumbnail.png"
    visuals.spectrogram_png(final, rel / "spectrogram.png", best["seed"])
    files["spectrogram"] = "spectrogram.png"
    video = {"ok": False, "reason": "disabled in brief"}
    if p["video"]:
        cap = None if p["duration"] <= settings["video"]["full_render_max_s"] else settings["video"]["preview_s"]
        video = visuals.render_video(final, rel / "artwork.png", rel / f"{slug}.mp4", best["seed"], cap)
        if video.get("ok"):
            files["video"] = f"{slug}.mp4"
    say.stage("qa")
    layer_notes = [l.get("synthetic_note") for l in best.get("settings", {}).get("layers", []) if l.get("synthetic_note")]
    audit = rights.audit(p["assets"], p["engine"], layer_notes)
    final_qa = analyse(final, p["sample_rate"], None, loop=p["loop"], **_fades(p, settings))
    final_gate = quality_gate(final_qa, p["profile"], intentional_transients=transient)
    deep = audio_audit.audit(final, base_report=final_qa)  # report-only: never changes release_ready
    deep_audit = {k: deep.get(k) for k in ("band_energy_pct", "spectral_centroid_hz", "spectral_bandwidth_hz",
                                           "rolloff85_hz", "mid_side_ratio_db", "mono_folddown_loss_db",
                                           "repetition", "fades", "spectral_window_s")}
    deep_audit["advisories"] = audio_audit.advisories(deep, p["engine"])
    dump_json(rel / "audit.json", deep_audit)
    files["deep_audit"] = "audit.json"
    hashes ={name: sha256(rel / name) for name in sorted(_all_files(rel))}
    ready = final_gate["passed"] and audit["passed"]
    manifest = {
        "job": job, "title": title, "engine": p["engine"], "status": "AWAITING_HUMAN_APPROVAL" if ready else "BLOCKED",
        "release_ready": ready, "approved_by_human": False, "files": files,
        "selected_seed": best["seed"], "plan": {k: v for k, v in p.items() if k != "layers"},
        "layers": p.get("layers"), "generation_settings": _jsonable(best.get("settings", {})),
        "settings_used": _jsonable(settings),  # the exact pipeline settings: scripts/reproduce.py re-renders from them
        "mastering": best["mastering"], "qa": final_qa, "quality_gate": final_gate, "rights_audit": audit,
        "deep_audit": deep_audit,
        "artwork": art, "video": video, "candidates": summary, "refinements": refinements,
        "software": software_versions(), "audioforge_version": VERSION, "git_commit": git_commit(),
        "models_used": [], "samples_used": p["assets"], "output_sha256": hashes,
        "created_utc": datetime.now(timezone.utc).isoformat(),
        "disclosure": "Procedurally generated audio (algorithmic synthesis from a seed). No AI audio model, "
                      "no samples. Generator code written with AI assistance. "
                      + (" ".join(layer_notes) if layer_notes else ""),
    }
    dump_json(rel / "qa.json", {"qa": final_qa, "gate": final_gate})
    dump_json(rel / "rights.json", audit)
    dump_json(rel / "provenance.json", {k: manifest[k] for k in (
        "job", "selected_seed", "plan", "layers", "generation_settings", "settings_used", "mastering", "software",
        "audioforge_version", "git_commit", "models_used", "samples_used", "output_sha256", "created_utc")})
    idx["fingerprints"].setdefault(p["engine"], []).append(best["fp"].round(4).tolist())
    _save_index(idx, idx_path)
    _cleanup(work, keep=best)
    return manifest


def _produce_game(p, job, work, rel, settings, prof, say):
    rel.mkdir(parents=True, exist_ok=True)
    sr = p["sample_rate"]
    assets, ready = [], True
    for name in p["game_assets"]:
        best = None
        for i in range(p["variations"]):
            seed = p["seed"] * 1000 + i
            say.check()
            say(f"{name}: variant {i + 1}/{p['variations']}")
            raw, mst = work / f"{name}-{seed}-raw.wav", work / f"{name}-{seed}.wav"
            write_wav(raw, game.make(name, sr, seed, variant=(i + 0.5) / p["variations"]), sr, 32)
            m = master(raw, mst, "game_sfx", p["bit_depth"])
            qa = analyse(mst, sr)
            gate = quality_gate(qa, "game_sfx")
            sc = _score(qa, gate, prof, 1.0)
            if gate["passed"] and (best is None or sc > best["score"]):
                best = {"seed": seed, "file": mst, "qa": qa, "gate": gate, "score": sc, "mastering": m}
        if best is None:
            ready = False
            assets.append({"asset": name, "passed": False})
            continue
        out = rel / f"sfx_{name}.wav"
        out.write_bytes(best["file"].read_bytes())
        export.tag_wav(out, {"title": name, "artist": "AUDIOFORGE (procedural)", "comment": f"seed {best['seed']}"})
        assets.append({"asset": name, "file": out.name, "seed": best["seed"], "passed": True,
                       "duration_s": best["qa"]["duration_s"], "sample_rate": sr,
                       "bit_depth": best["mastering"]["bit_depth"], "true_peak_dbtp": best["qa"]["true_peak_dbtp"],
                       "sha256": sha256(out)})
    audit = rights.audit(p["assets"], "game")
    ready = ready and audit["passed"]
    manifest = {"job": job, "title": p["title"] or f"Game audio pack s{p['seed']}", "engine": "game",
                "status": "AWAITING_HUMAN_APPROVAL" if ready else "BLOCKED", "release_ready": ready,
                "approved_by_human": False, "assets": assets, "rights_audit": audit, "software": software_versions(),
                "audioforge_version": VERSION, "git_commit": git_commit(), "models_used": [],
                "created_utc": datetime.now(timezone.utc).isoformat(),
                "disclosure": "Procedurally synthesised game audio. No samples or AI audio models."}
    dump_json(rel / "assets.json", assets)
    dump_json(rel / "rights.json", audit)
    _cleanup(work, keep=None)
    return manifest


def _fades(p, settings, raw=False):
    """Fade lengths (clamped to a quarter of the duration each). raw=True gives render kwargs."""
    if p["engine"] == "music":  # synth.render fades the last 2 s, except in loop mode (no fades)
        return {} if p["loop"] else {"ignore_head_s": 0.0, "ignore_tail_s": 2.5}
    a = settings["ambient"]
    cap = p["duration"] / 4
    fi, fo = min(a["fade_in_s"], cap), min(a["fade_out_s"], cap)
    if raw:
        return {"fade_in": fi, "fade_out": fo}
    return {} if p["loop"] else {"ignore_head_s": fi, "ignore_tail_s": fo}


def _ambient_title(p, seed):
    rng = np.random.default_rng([seed, 77])
    words = {"ambient": ["Soundscape", "Atmosphere", "Field"], "sleep": ["Night", "Rest", "Slumber"],
             "noise": ["Noise", "Static", "Air"]}[p["engine"]]
    pre = p.get("preset", "custom").replace("_", " ").title()
    return f"{pre} {words[int(rng.integers(len(words)))]} {seed}"


def _all_files(d: Path):
    return [str(f.relative_to(d)) for f in d.rglob("*") if f.is_file() and f.name != "manifest.json"]


def _cleanup(work: Path, keep):
    """Delete raw (pre-master) renders; keep mastered candidates for comparison."""
    for f in work.glob("*-raw.wav"):
        f.unlink(missing_ok=True)


def _jsonable(o):
    return json.loads(json.dumps(o, default=lambda x: x.tolist() if hasattr(x, "tolist") else str(x)))
