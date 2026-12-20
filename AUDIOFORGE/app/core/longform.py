"""Long-form activity audio (sleep, study, work, dining): hours of music without looping a short file.

    python -m app.cli longform --mode sleep --minutes 480 --seed 1

How it works
- The piece is a chain of *movements*. Each movement is a fresh composition (its own seed, style from
  the mode's palette, tempo range, key and scale), so nothing is copied. Harmony develops between
  movements: the key moves by a fifth now and then, and the scale carries over where the style allows.
- Each movement is normalised to the mode's loudness target before it is joined, so there are no level
  jumps; a true-peak guard lowers a movement if needed. Movements overlap with an equal-power crossfade.
- Low-distraction modes thin the melody, soften it and drop arpeggios and drums (sleep).
- Rendering streams: only one movement (a few minutes) is in memory at a time; the master is written
  incrementally as 24-bit FLAC (WAV cannot exceed 4 GB; 8 h of 24-bit stereo is ~7.6 GB uncompressed).
  Loudness is applied per movement, so the master is finished in one pass. The duration is exact.
- Afterwards: full-file QA (streaming), deep audit of the first 10 min, a level report at every
  movement boundary, optional MP3, manifest with every seed and setting (reproducible).
"""
from __future__ import annotations

import ctypes
import gc
import time
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import soundfile as sf
from scipy import signal

from app import VERSION
from app.audio import audio_audit
from app.audio.analysis import analyse, gated_loudness, k_weighting_sos
from app.composers import synth, theory
from app.engines import ambient, presets
from app.core import dsp
from app.core.jobs import Cancelled
from app.core.io import ROOT, dump_json, git_commit, sha256, software_versions
from app.export import export
from app.mastering.master import quality_gate

SR = 44100
MODES = {
    # styles: palette drawn from per movement; melody_keep/melody_vel thin and soften the melody;
    # drop: tracks removed (low distraction); movement_s: target length range of one movement
    "sleep":  {"styles": ["ambient", "atmospheric"], "tempo": (52, 60), "melody_keep": 0.3, "melody_vel": 0.55,
               "drop": {"arp", "drums"}, "movement_s": (150, 200), "xfade_s": 30.0, "fade_in_s": 45.0,
               "fade_out_s": 180.0, "profile": "sleep", "reverb_scale": 1.25, "presets_min": [30, 60, 120, 240, 360, 480, 600]},
    "study":  {"styles": ["focus", "lofi", "ambient"], "tempo": None, "melody_keep": 0.6, "melody_vel": 0.8,
               "drop": {"arp"}, "movement_s": (150, 200), "xfade_s": 10.0, "fade_in_s": 8.0, "fade_out_s": 20.0,
               "profile": "background", "reverb_scale": 1.0, "presets_min": [30, 60, 120, 180, 240, 360]},
    "work":   {"styles": ["focus", "background", "chill"], "tempo": None, "melody_keep": 0.6, "melody_vel": 0.85,
               "drop": set(), "movement_s": (150, 200), "xfade_s": 8.0, "fade_in_s": 6.0, "fade_out_s": 15.0,
               "profile": "background", "reverb_scale": 1.0, "presets_min": [30, 60, 120, 180, 240, 360]},
    "dining": {"styles": ["chill", "background", "lofi"], "tempo": None, "melody_keep": 0.85, "melody_vel": 0.9,
               "drop": set(), "movement_s": (150, 200), "xfade_s": 8.0, "fade_in_s": 6.0, "fade_out_s": 15.0,
               "profile": "background", "reverb_scale": 1.0, "presets_min": [15, 30, 60, 90, 120]},
}
class LongformCancelled(Cancelled):
    """The render was cancelled between movements; the partial FLAC and a CANCELLED manifest remain."""


# optional continuous beds: only the restrained presets (no thunder, sparse transients)
BEDS = {**presets.SLEEP_PRESETS, **presets.NOISE_PRESETS}


def _render_bed(layers, n: int) -> np.ndarray:
    """n samples of the bed, in the ambient engine's chunk size (its layers are streaming and stateful)."""
    step = int(ambient.CHUNK_SECONDS * SR)
    return np.concatenate([sum(l.render(min(step, n - s)) * dsp.db_to_amp(l.p.gain_db) for l in layers)
                           for s in range(0, n, step)])


TARGET_LUFS = {"sleep": -30.0, "background": -20.0}
CEILING_DBTP = {"sleep": -3.0, "background": -1.0}


def peak_rss_mb() -> float | None:
    """Peak working set of this process (Windows; None elsewhere). Stdlib only."""
    try:
        class PMC(ctypes.Structure):
            _fields_ = [("cb", ctypes.c_ulong), ("PageFaultCount", ctypes.c_ulong),
                        ("PeakWorkingSetSize", ctypes.c_size_t), ("WorkingSetSize", ctypes.c_size_t),
                        ("QuotaPeakPagedPoolUsage", ctypes.c_size_t), ("QuotaPagedPoolUsage", ctypes.c_size_t),
                        ("QuotaPeakNonPagedPoolUsage", ctypes.c_size_t), ("QuotaNonPagedPoolUsage", ctypes.c_size_t),
                        ("PagefileUsage", ctypes.c_size_t), ("PeakPagefileUsage", ctypes.c_size_t)]
        c = PMC()
        c.cb = ctypes.sizeof(PMC)
        k32 = ctypes.windll.kernel32
        k32.GetCurrentProcess.restype = ctypes.c_void_p  # pseudo-handle (-1): an int restype truncates it
        k32.K32GetProcessMemoryInfo.argtypes = [ctypes.c_void_p, ctypes.POINTER(PMC), ctypes.c_ulong]
        if not k32.K32GetProcessMemoryInfo(k32.GetCurrentProcess(), ctypes.byref(c), c.cb):
            return None
        return round(c.PeakWorkingSetSize / 2 ** 20, 1)
    except (AttributeError, OSError):
        return None


def loudness_lufs(x: np.ndarray, sr: int = SR) -> float:
    """Integrated loudness (BS.1770, gated) of an in-memory stereo array (chunked to avoid full-copy peak)."""
    sos = k_weighting_sos(sr)
    zi = np.zeros((sos.shape[0], 2, x.shape[1] if x.ndim == 2 else 1), dtype=np.float64)
    seg = int(0.1 * sr)
    n_seg = len(x) // seg
    if n_seg == 0:
        return -70.0
    ms = np.empty(n_seg, dtype=np.float64)
    block_segs = 100  # 10 s per chunk (~3.5 MB)
    for b0 in range(0, n_seg, block_segs):
        b1 = min(n_seg, b0 + block_segs)
        kw, zi = signal.sosfilt(sos, x[b0 * seg:b1 * seg], axis=0, zi=zi)
        ms[b0:b1] = (kw.reshape(b1 - b0, seg, -1) ** 2).mean(axis=1).sum(axis=1)
    return float(gated_loudness(ms))


def true_peak(x: np.ndarray) -> float:
    """4x polyphase true-peak measurement in overlapping 10 s chunks (saves ~700 MB on 4 min movements)."""
    step = 10 * SR
    pad = 256
    n = len(x)
    if n <= step + 2 * pad:
        return float(np.abs(signal.resample_poly(x.astype(np.float32, copy=False), 4, 1, axis=0)).max())
    peak = 0.0
    for s in range(0, n, step):
        lo = max(0, s - pad)
        hi = min(n, s + step + pad)
        up = signal.resample_poly(x[lo:hi].astype(np.float32, copy=False), 4, 1, axis=0)
        trim_lo = (s - lo) * 4
        trim_hi = len(up) - (hi - min(n, s + step)) * 4
        seg_max = float(np.abs(up[trim_lo:trim_hi]).max())
        if seg_max > peak:
            peak = seg_max
    return peak


STYLE_KEEP_P = 0.7    # continuity: chance a movement keeps the previous movement's style
TEMPO_DRIFT_BPM = 3   # continuity: max tempo change between neighbouring movements
# harmony: "fresh" = every movement writes its own chord progression (the original engine);
# "carry"/"carry70" = a movement reuses the previous progression (scale degrees) with probability HARMONY[...]
# "carryhold" also keeps the key at every join. hold_* are carryhold plus one variation each (experiments,
# session 6): voicing = pad voicing window moved per movement (other inversions); develop = melody register
# moved and sometimes one layer (arp/drums/bass) left out per movement; modulate = B sections in the
# subdominant key in half the movements; bsection = B sections get their own progression. The section that
# meets a join is never changed, so joins keep carryhold's continuity.
HARMONY = {"fresh": 0.0, "carry": 1.0, "carry70": 0.7, "carryhold": 1.0, "hold_voicing": 1.0,
           "hold_develop": 1.0, "hold_develop_inner": 1.0, "hold_modulate": 1.0, "hold_bsection": 1.0}
HOLD_KEY = {"carryhold", "hold_voicing", "hold_develop", "hold_develop_inner", "hold_modulate", "hold_bsection"}


def plan_movement(mode: str, seed: int, i: int, prev: dict | None, target_s: float, continuity: bool = True,
                  last: bool = False, harmony: str = "fresh") -> dict:
    """Deterministic musical plan for movement i (seeded by the job seed and the index).
    continuity=True (default): style mostly carries over, tempo drifts by at most TEMPO_DRIFT_BPM, and only
    the first movement has an intro and only the last an outro, so joins do not dip in energy every few
    minutes. continuity=False reproduces the first engine (independent style and tempo, intro+outro each)."""
    m = MODES[mode]
    rng = np.random.default_rng([seed, i, 6151])
    crng = np.random.default_rng([seed, i, 6152])  # continuity draws: separate, so continuity=False is unchanged
    style = m["styles"][int(rng.integers(len(m["styles"])))]
    if continuity and prev is not None and crng.uniform() < STYLE_KEEP_P:
        style = prev["style"]
    pr = theory.PRESETS[style]
    if prev is None:
        key = int(rng.integers(0, 12))
        scale = str(rng.choice(pr["scales"]))
    else:
        key = (prev["key_root"] + (7 if rng.uniform() < 0.5 else 5)) % 12 if rng.uniform() < 0.3 else prev["key_root"]
        scale = prev["scale"] if prev["scale"] in pr["scales"] else str(rng.choice(pr["scales"]))
        if harmony in HOLD_KEY:  # after the draws, so the RNG stream matches the other variants
            key = prev["key_root"]
    tempo = float(rng.integers(*m["tempo"])) if m["tempo"] else None
    mv = {"index": i, "style": style, "seed": int(rng.integers(1, 2 ** 31 - 1)), "key_root": key, "scale": scale,
          "tempo": tempo, "target_s": round(float(target_s), 1)}
    if continuity:
        lo, hi = m["tempo"] or pr["tempo"]
        if prev is None or prev.get("tempo") is None:
            mv["tempo"] = tempo or float(crng.integers(lo, hi + 1))
        else:
            mv["tempo"] = float(np.clip(prev["tempo"] + crng.integers(-TEMPO_DRIFT_BPM, TEMPO_DRIFT_BPM + 1), lo, hi))
    if continuity:
        mv.update(open_start=prev is not None, open_end=not last)
    hrng = np.random.default_rng([seed, i, 6153])  # own stream: "fresh" plans are unchanged
    if prev is not None and prev.get("prog_degrees") and hrng.uniform() < HARMONY[harmony]:
        mv["progression_in"] = list(prev["prog_degrees"])
    var = {}
    if harmony == "hold_voicing":
        var["voicing_shift"] = int(hrng.choice([-5, -2, 0, 3, 5]))
    elif harmony in ("hold_develop", "hold_develop_inner"):
        var["mel_shift"] = int(hrng.choice([-5, 0, 5]))
        if hrng.uniform() < 0.35:
            mv["thin"] = [str(hrng.choice(["arp", "drums", "bass"]))]
            if harmony == "hold_develop_inner":
                mv["thin_inner"] = True
    elif harmony == "hold_modulate" and hrng.uniform() < 0.5:
        var["b_key_shift"] = 5
    elif harmony == "hold_bsection":
        var["b_fresh_seed"] = int(hrng.integers(1, 2 ** 31 - 1))
    if var:
        mv["variation"] = var
    return mv


def render_movement(mode: str, mv: dict, timbre: str, should_stop=None) -> np.ndarray:
    c = compose_movement(mode, mv)
    pr = theory.PRESETS[mv["style"]]
    return synth.render(c, SR, mv["seed"], pr["reverb"] * MODES[mode]["reverb_scale"], pr.get("lofi", False),
                        timbre=timbre, keep_stems=False, should_stop=should_stop)["mix"]


def compose_movement(mode: str, mv: dict) -> "theory.Composition":
    """The notes render_movement plays (no audio); also fills mv's title/key/progression fields."""
    m = MODES[mode]
    c = theory.compose(mv["style"], mv["seed"], mv["target_s"], key_root=mv["key_root"], scale=mv["scale"],
                       tempo=mv["tempo"], open_start=mv.get("open_start", False), open_end=mv.get("open_end", False),
                       progression=mv.get("progression_in"), variation=mv.get("variation"))
    rng = np.random.default_rng([mv["seed"], 77])
    # thin_inner (2026-12-06): thin only the inner sections, so the sections that meet a join keep the
    # full texture. Whole-movement thinning (old hold_develop manifests) made the texture jump at joins.
    thin, lo, hi = set(mv.get("thin", ())), 0.0, float("inf")
    if mv.get("thin_inner"):
        if len(c.sections) > 2:
            lo, hi = c.sections[0][1] * 4, sum(nb for _, nb in c.sections[:-1]) * 4
        else:
            thin = set()  # no inner section to thin
    kept = []
    for n in c.notes:
        if n.track in m["drop"]:
            continue
        if n.track in thin and lo <= n.start < hi:
            continue
        if n.track == "melody":
            if rng.uniform() > m["melody_keep"]:
                continue
            n.vel *= m["melody_vel"]
        kept.append(n)
    c.notes = kept
    mv.update(title=c.title, tempo=c.tempo, key=c.key_name(), progression=c.progression_roman,
              prog_degrees=list(c.progression),
              sections=c.sections, notes=len(kept))
    return c


WIDTH_GLIDE_S = 60.0     # after the crossfade
WIDTH_GLIDE_MAX_DB = 6.0  # never move side by more than this


def _width_db(x: np.ndarray) -> float:
    """Side/mid power ratio in dB, ignoring the first and last 10 s (crossfade regions)."""
    y = x[10 * SR:-10 * SR] if len(x) > 40 * SR else x
    mid, side = (y[:, 0] + y[:, 1]) / 2, (y[:, 0] - y[:, 1]) / 2
    return float(10 * np.log10((side ** 2).mean() + 1e-20) - 10 * np.log10((mid ** 2).mean() + 1e-20))


def _glide_width(x: np.ndarray, delta_db: float, xf: int) -> np.ndarray:
    """Scale the side signal by delta_db at the start, easing back to 1 over xf + WIDTH_GLIDE_S."""
    delta_db = float(np.clip(delta_db, -WIDTH_GLIDE_MAX_DB, WIDTH_GLIDE_MAX_DB))
    n = min(len(x), xf + int(WIDTH_GLIDE_S * SR))
    g = np.ones(len(x))
    ramp = 0.5 * (1 + np.cos(np.linspace(0, np.pi, n)))  # 1 -> 0, smooth
    g[:n] = 10 ** (delta_db * ramp / 20)
    mid, side = (x[:, 0] + x[:, 1]) / 2, (x[:, 0] - x[:, 1]) / 2 * g
    return np.stack([mid + side, mid - side], axis=1).astype(x.dtype)


def produce_longform(mode: str, minutes: float, seed: int = 1, timbre: str = "v1", out_root: Path | None = None,
                     mp3: bool = True, progress=print, job: str | None = None, cancel=None,
                     continuity: bool = True, bed: str | None = None, bed_lu_below: float = 8.0,
                     harmony: str = "fresh", width_glide: bool = False, stage=None) -> dict:
    """cancel: optional threading.Event; checked between movements and inside each movement's render. On cancel the partial FLAC is kept,
    marked CANCELLED in its manifest, and LongformCancelled is raised.
    width_glide (experiment): each movement starts at the previous movement's stereo width (side/mid) and
    glides to its own over WIDTH_GLIDE_S, so a join has no width step and no movement is narrowed for good."""
    if mode not in MODES:
        raise ValueError(f"mode must be one of {sorted(MODES)}")
    if not 1 <= minutes <= 720:
        raise ValueError("minutes must be between 1 and 720")
    if bed is not None and bed not in BEDS:
        raise ValueError(f"bed must be one of {sorted(BEDS)}")
    if harmony not in HARMONY:
        raise ValueError(f"harmony must be one of {sorted(HARMONY)}")
    m = MODES[mode]
    prof = m["profile"]
    st = stage or (lambda name, fraction=None: None)  # real stage + fraction of samples actually written
    t0 = time.time()
    job = job or f"longform-{mode}-{int(minutes)}min-s{seed}"
    rel = (out_root or ROOT) / "releases" / job
    rel.mkdir(parents=True, exist_ok=True)
    final = rel / f"{job}.flac"
    total = int(round(minutes * 60 * SR))
    xf = int(m["xfade_s"] * SR)
    # a short piece must not be all fade: each fade is at most a quarter of the duration
    fade_in_s, fade_out_s = min(m["fade_in_s"], minutes * 15), min(m["fade_out_s"], minutes * 15)
    target_db, ceil_db = TARGET_LUFS[prof], CEILING_DBTP[prof]
    movements, boundaries, written, carry, prev, i = [], [], 0, None, None, 0
    bed_layers, bed_gain = None, 0.0
    if bed:  # one continuous texture under every movement: it does not restart at joins, so it masks them
        probe = _render_bed(ambient.build_layers(BEDS[bed], SR, seed), 30 * SR)
        bed_gain = dsp.db_to_amp(target_db - bed_lu_below - loudness_lufs(probe))
        bed_layers = ambient.build_layers(BEDS[bed], SR, seed)
    with sf.SoundFile(str(final), "w", samplerate=SR, channels=2, format="FLAC", subtype="PCM_24") as w:
        while written < total:
            if cancel is not None and cancel.is_set():
                break
            st("rendering", written / total)
            remaining = total - written - (len(carry) if carry is not None else 0)
            lo, hi = m["movement_s"]
            want = float(np.random.default_rng([seed, i, 13]).uniform(lo, hi))
            last = remaining / SR <= hi + m["xfade_s"]
            # compose() rounds to whole chord cycles (can fall ~half a cycle short), so the final movement
            # overshoots by 40 s and is trimmed to the exact duration under the closing fade.
            mv = plan_movement(mode, seed, i, prev, remaining / SR + m["xfade_s"] + 40.0 if last else want,
                               continuity=continuity, last=last, harmony=harmony)
            try:  # the flag is also polled inside the render: a movement takes minutes on a laptop
                x = render_movement(mode, mv, timbre, should_stop=cancel.is_set if cancel is not None else None)
            except Cancelled:
                break
            mv["width_db"] = round(_width_db(x), 2)
            if width_glide and prev is not None:
                x = _glide_width(x, prev["width_db"] - mv["width_db"], xf)
            lufs = loudness_lufs(x)
            g_db = target_db - lufs if np.isfinite(lufs) else 0.0
            tp = true_peak(x) * dsp.db_to_amp(g_db)
            if dsp.amp_to_db(tp) > ceil_db - 0.3:
                g_db -= dsp.amp_to_db(tp) - (ceil_db - 0.3)
            x *= dsp.db_to_amp(g_db)
            mv.update(rendered_s=round(len(x) / SR, 1), pre_lufs=round(lufs, 2), gain_db=round(g_db, 2))
            if carry is not None:  # equal-power crossfade from the previous movement's tail
                k = min(len(carry), len(x))
                t = np.linspace(0, np.pi / 2, k, dtype=x.dtype)[:, None]
                x[:k] = carry[:k] * np.cos(t) + x[:k] * np.sin(t)
                boundaries.append(round(written / SR, 2))
                del carry
            new_carry = None if last else x[-xf:].copy()
            body = x if last else x[:-xf]
            take = min(len(body), total - written)
            fi, fo = int(fade_in_s * SR), int(fade_out_s * SR)
            bed_step = int(ambient.CHUNK_SECONDS * SR) if bed_layers else 262144
            for s in range(0, take, bed_step):
                e = min(take, s + bed_step)
                blk = body[s:e].astype(np.float32, copy=True)
                if bed_layers:
                    for lyr in bed_layers:
                        blk += np.float32(bed_gain * dsp.db_to_amp(lyr.p.gain_db)) * lyr.render(e - s).astype(np.float32, copy=False)
                g0, g1 = written + s, written + e
                if g0 < fi or g1 > total - fo:
                    gi = np.arange(g0, g1, dtype=np.float64)
                    env = np.ones(e - s, dtype=np.float64)
                    if g0 < fi:
                        env = np.where(gi < fi, np.sin(np.pi / 2 * gi / max(fi, 1)) ** 2, env)
                    if g1 > total - fo:
                        env = np.where(gi >= total - fo, np.cos(np.pi / 2 * np.clip((gi - (total - fo)) / max(fo, 1), 0, 1)) ** 2, env)
                    blk *= env[:, None].astype(np.float32)
                np.clip(blk, -1.0, 1.0, out=blk)
                w.write(blk)
            del body, x
            carry = new_carry
            gc.collect()
            written += take
            movements.append(mv)
            prev = mv
            i += 1
            progress(f"movement {i} ({mv['style']}, {mv['key']}) done: {written / SR / 60:.1f} of {minutes:.0f} min, "
                     f"{time.time() - t0:.0f} s elapsed")
            if written >= total or i > 400:  # hard bound: 400 movements is > 12 h at the shortest length
                break
    render_s = time.time() - t0
    if cancel is not None and cancel.is_set() and written < total:
        if written == 0:
            final.unlink(missing_ok=True)  # nothing rendered: an empty FLAC is only clutter in the library
        dump_json(rel / "manifest.json", {"job": job, "engine": "longform", "mode": mode, "status": "CANCELLED",
                                          "release_ready": False, "written_s": round(written / SR, 1),
                                          "minutes_requested": minutes, "seed": seed, "movements": movements})
        progress(f"cancelled after {written / SR / 60:.1f} min; "
                 + (f"partial file kept as {final.name}" if written else "no audio written, no file kept"))
        raise LongformCancelled(job)
    st("qa", 1.0)
    progress("QA: analysing the full file (streaming)")
    qa = analyse(final, SR, minutes * 60, ignore_head_s=fade_in_s, ignore_tail_s=fade_out_s)
    gate = quality_gate(qa, "sleep" if prof == "sleep" else "background")
    deep = audio_audit.audit(final, base_report=qa)
    deep_audit = {k: deep.get(k) for k in ("band_energy_pct", "spectral_centroid_hz", "rolloff85_hz",
                                           "mono_folddown_loss_db", "repetition", "spectral_window_s")}
    deep_audit["advisories"] = audio_audit.advisories(deep, "music")
    steps = boundary_levels(final, boundaries)
    files = {"master_flac": final.name, "deep_audit": "audit.json"}
    if mp3:
        st("encoding")
        tags = {"title": f"{mode.title()} {minutes:.0f} min", "artist": "AUDIOFORGE (procedural)",
                "comment": f"seed {seed}; long-form {mode}; {len(movements)} movements", "software": f"AUDIOFORGE {VERSION}"}
        mp = export.export_mp3(final, rel / f"{job}.mp3", bitrate="192k", tags=tags)  # 8 h at 192k is ~690 MB
        if mp:
            files["mp3"] = mp.name
    dump_json(rel / "audit.json", deep_audit)
    manifest = {
        "job": job, "title": f"{mode.title()} · {minutes:g} min", "engine": "longform", "mode": mode,
        "minutes_requested": minutes,
        "duration_s": qa["duration_s"], "duration_exact": abs(qa["duration_s"] - minutes * 60) < 0.05,
        "seed": seed, "timbre": timbre, "continuity": continuity, "harmony": harmony, "width_glide": width_glide,
        "bed": {"preset": bed, "lu_below_music": bed_lu_below, "layers": BEDS[bed]} if bed else None, "profile": "sleep" if prof == "sleep" else "background",
        "target_lufs": target_db, "movements": movements, "boundaries_s": boundaries,
        "boundary_level_steps_db": steps, "max_boundary_step_db": max(steps) if steps else 0.0,
        "qa": qa, "quality_gate": gate, "deep_audit": deep_audit, "files": files,
        "release_ready": gate["passed"], "status": "AWAITING_HUMAN_APPROVAL" if gate["passed"] else "BLOCKED",
        "approved_by_human": False, "render_seconds": round(render_s, 1),
        "total_seconds": round(time.time() - t0, 1), "realtime_factor": round(minutes * 60 / max(render_s, 1e-9), 2),
        "peak_rss_mb": peak_rss_mb(), "software": software_versions(), "audioforge_version": VERSION,
        "git_commit": git_commit(), "created_utc": datetime.now(timezone.utc).isoformat(),
        "disclosure": "Procedurally generated audio (algorithmic synthesis from a seed). No AI audio model, no samples.",
    }
    manifest["output_sha256"] = {name: sha256(rel / name) for name in sorted(files.values())}
    dump_json(rel / "manifest.json", manifest)
    progress(f"done: {job}  ({manifest['total_seconds']} s, x{manifest['realtime_factor']} realtime, "
             f"peak RAM {manifest['peak_rss_mb']} MB, gate {'PASS' if gate['passed'] else 'FAIL'})")
    return manifest


def boundary_levels(path: Path, boundaries: list[float], win_s: float = 1.0) -> list[float]:
    """Level change (dB) between the 1 s before and the 1 s after the middle of each crossfade."""
    out = []
    with sf.SoundFile(str(path)) as f:
        for b in boundaries:
            mid = int((b + 0.0) * SR)
            start = max(0, mid - int(win_s * SR))
            f.seek(start)
            x = f.read(int(2 * win_s * SR), dtype="float64", always_2d=True)
            h = len(x) // 2
            if h == 0:
                continue
            db = lambda v: 20 * np.log10(np.sqrt((v ** 2).mean()) + 1e-12)
            out.append(round(abs(db(x[:h]) - db(x[h:])), 2))
    return out
