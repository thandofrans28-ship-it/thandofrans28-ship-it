"""AUDIOFORGE test suite. Fast (short renders); run: python -m pytest tests -q"""
from __future__ import annotations

import json
import shutil
import threading
import time
import urllib.request

import mido
import numpy as np
import pytest
import soundfile as sf
from scipy import signal

from app.audio.analysis import analyse, loop_continuity
from app.composers import synth, theory
from app.core import dsp, rights
from app.core.io import ROOT, sha256, write_png, write_wav
from app.core.pipeline import plan, produce
from app.engines import ambient, game
from app.export.export import export_midi
from app.mastering.master import limiter, master, quality_gate

HAS_FFMPEG = shutil.which("ffmpeg") is not None


# ---------- environment ----------
def test_status_reports_zero_cost_and_no_paid_routes():
    from app.integrations.status import report
    r = report()
    assert r["cost"]["additional_spend"] == "R0"
    assert r["cost"]["paid_apis_called"] == 0
    assert all(route.get("verified_free") for route in r["verified_free_routes"])
    assert "python" in r["health"]["software"]


def test_dependency_register_covers_every_runtime_requirement():
    reg = json.loads((ROOT / "config" / "dependency-register.json").read_text())["runtime"]
    reqs = [l.split("==")[0].strip().lower() for l in (ROOT / "requirements.txt").read_text().splitlines()
            if l.strip() and not l.startswith("#")]
    for r in reqs:
        assert r in reg, f"{r} missing from dependency register"
        assert reg[r]["classification"] in rights.OK_CLASSES


# ---------- QA analysis ----------
def _sine(sr, sec, amp_db, f=1000.0, ch=2):
    t = np.arange(int(sr * sec)) / sr
    x = dsp.db_to_amp(amp_db) * np.sin(2 * np.pi * f * t)
    return np.stack([x] * ch, axis=1)


def test_loudness_matches_ebu_tech3341_reference(tmp_path):
    for sr in (44100, 48000):
        p = write_wav(tmp_path / f"r{sr}.wav", _sine(sr, 20, -23.0), sr, 32)
        assert analyse(p)["integrated_lufs"] == pytest.approx(-23.0, abs=0.1)


def test_qa_detects_clipping_dc_and_silence(tmp_path):
    sr = 44100
    x = _sine(sr, 3, -6)
    x[sr:sr + 50] = 1.0
    x += 0.01
    x[2 * sr:] = 0
    p = write_wav(tmp_path / "bad.wav", x, sr, 32)
    r = analyse(p)
    g = quality_gate(r, "ambient")
    assert r["clipping_samples_over_0dbfs"] > 0
    assert any("clipped" in f for f in g["failures"])
    assert any("DC" in f for f in g["failures"])
    assert any("silence" in f for f in g["failures"])


def test_click_detector_finds_an_inserted_click_but_not_clean_noise(tmp_path):
    sr = 44100
    rng = np.random.default_rng(0)
    clean = rng.standard_normal((sr * 4, 2)) * 0.05
    clean = signal.sosfilt(dsp.butter("lowpass", 3000, sr, 4), clean, axis=0)
    p1 = write_wav(tmp_path / "clean.wav", clean, sr, 32)
    clicky = clean.copy()
    clicky[sr * 2] += 0.6
    p2 = write_wav(tmp_path / "click.wav", clicky, sr, 32)
    assert analyse(p1)["click_events"] == 0
    assert analyse(p2)["click_events"] >= 1


def test_loop_continuity_metric():
    sr = 44100
    t = np.arange(sr) / sr
    x = np.sin(2 * np.pi * 100 * t)[:, None].repeat(2, 1)  # whole cycles: seamless
    assert loop_continuity(x[-2000:], x[:2000])["join_jump_ratio"] < 1.5
    y = x.copy()
    y[:2000] += 0.8
    assert loop_continuity(x[-2000:], y[:2000])["join_jump_ratio"] > 1.5


# ---------- noise / ambient ----------
def _slope_db_per_octave(path):
    x, sr = sf.read(str(path))
    f, p = signal.welch(x[:, 0], sr, nperseg=16384)
    m = (f > 100) & (f < 1600)
    return np.polyfit(np.log2(f[m]), 10 * np.log10(p[m]), 1)[0]


@pytest.mark.parametrize("color,expected", [("white", 0.0), ("pink", -3.0), ("brown", -6.0)])
def test_noise_colours_have_correct_spectral_slope(tmp_path, color, expected):
    p = tmp_path / f"{color}.wav"
    ambient.render_soundscape([{"type": "noise", "color": color, "modulation": 0.0, "high_hz": 20000,
                                "gain_db": -6}], 20, p, seed=3, fade_in=0, fade_out=0)
    assert _slope_db_per_octave(p) == pytest.approx(expected, abs=1.0)


@pytest.mark.parametrize("layer", sorted(set(ambient.LAYERS)))
def test_every_ambient_layer_renders_finite_audio(tmp_path, layer):
    p = tmp_path / f"{layer}.wav"
    info = ambient.render_soundscape([{"type": layer, "density": 1.0}], 8, p, seed=5)
    x, sr = sf.read(str(p))
    assert x.shape == (8 * 44100, 2)
    assert np.isfinite(x).all() and np.abs(x).max() > 1e-4
    assert info["layers"][0]["type"]


def test_whale_layer_is_labelled_synthetic(tmp_path):
    info = ambient.render_soundscape([{"type": "whale"}], 2, tmp_path / "w.wav", seed=1)
    assert "Synthetic" in info["layers"][0]["synthetic_note"]


def test_seamless_loop_join_is_continuous(tmp_path):
    p = tmp_path / "loop.wav"
    ambient.render_soundscape([{"type": "rain"}, {"type": "drone"}], 15, p, seed=9, loop=True, crossfade=3)
    r = analyse(p, loop=True)
    assert r["duration_s"] == pytest.approx(15, abs=0.01)
    assert r["loop"]["join_jump_ratio"] < 1.5 and r["loop"]["level_step_db"] < 3


def test_long_render_memory_is_chunked(tmp_path):
    # 3 minutes renders chunk by chunk; just check it completes with exact length
    p = tmp_path / "long.wav"
    ambient.render_soundscape([{"type": "noise", "color": "brown"}], 180, p, seed=2)
    assert sf.info(str(p)).frames == 180 * 44100


# ---------- music ----------
def test_compositions_differ_across_seeds_and_styles():
    a, b, c = theory.compose("lofi", 1, 40), theory.compose("lofi", 2, 40), theory.compose("cinematic", 1, 40)
    assert (a.title, a.key_root, a.progression) != (b.title, b.key_root, b.progression)
    assert (a.title, a.key_root, a.progression) != (c.title, c.key_root, c.progression)
    assert 0.0 <= theory.repetition_ratio(a) < 0.8


@pytest.mark.parametrize("style", sorted(theory.PRESETS))
def test_every_style_renders(style):
    c = theory.compose(style, 3, 20)
    r = synth.render(c, 22050, 3, 0.2)
    assert np.isfinite(r["mix"]).all() and np.abs(r["mix"]).max() > 0.01
    assert set(r["stems"]) <= {"pad", "melody", "bass", "drums", "arp", "fx"}  # fx: builds-and-drops riser


def test_melody_strong_beats_use_chord_tones():
    c = theory.compose("chill", 4, 30)
    root = 48 + c.key_root
    bpc = theory.PRESETS["chill"]["bars_per_chord"]
    for n in c.notes:
        if n.track == "melody" and n.start % 2 == 0:
            bar = int(n.start // 4)
            deg = c.progression[(bar % (len(c.progression) * bpc)) // bpc]
            tones = {t % 12 for t in theory.chord_tones(root, c.scale, deg, True)}
            assert n.pitch % 12 in tones


def test_midi_export_roundtrip(tmp_path):
    c = theory.compose("electronic", 5, 20)
    p = export_midi(c, tmp_path / "x.mid")
    mf = mido.MidiFile(str(p))
    ons = sum(1 for t in mf.tracks for m in t if m.type == "note_on")
    assert ons == len(c.notes)
    assert any(m.type == "set_tempo" for m in mf.tracks[0])


# ---------- game ----------
@pytest.mark.parametrize("asset", game.ASSETS)
def test_game_assets_master_to_spec(tmp_path, asset):
    raw = write_wav(tmp_path / "r.wav", game.make(asset, 48000, 7), 48000, 32)
    master(raw, tmp_path / "m.wav", "game_sfx")
    r = analyse(tmp_path / "m.wav", expected_sr=48000)
    assert r["sample_rate_ok"]
    assert r["true_peak_dbtp"] == pytest.approx(-1.5, abs=0.3)
    assert quality_gate(r, "game_sfx")["passed"]


# ---------- mastering ----------
def test_limiter_holds_true_peak_ceiling():
    sr = 44100
    rng = np.random.default_rng(1)
    x = rng.standard_normal((sr * 2, 2)) * 0.5
    y = limiter(x, sr, -1.3)
    up = signal.resample_poly(y, 4, 1, axis=0)
    assert 20 * np.log10(np.abs(up).max()) <= -1.0


def test_ambient_master_hits_target_without_limiter(tmp_path):
    raw = tmp_path / "raw.wav"
    ambient.render_soundscape([{"type": "ocean"}], 20, raw, seed=4)
    m = master(raw, tmp_path / "m.wav", "ambient")
    r = analyse(tmp_path / "m.wav", ignore_head_s=3, ignore_tail_s=5)
    assert not m["limiter"]
    assert r["integrated_lufs"] == pytest.approx(-23, abs=1.0)
    assert r["true_peak_dbtp"] <= -1.0


# ---------- rights / provenance ----------
def test_unregistered_or_quarantined_asset_blocks_release():
    assert rights.audit([], "ambient")["passed"]
    a = rights.audit(["assets/approved/whale.wav"], "ambient")
    assert not a["passed"] and "not in the asset registry" in a["problems"][0]
    q = rights.audit(["assets/quarantined/x.wav"], "ambient")
    assert not q["passed"]


def test_bad_brief_is_rejected_with_clear_error():
    with pytest.raises(ValueError, match="engine"):
        plan({"engine": "dubstep"})
    with pytest.raises(ValueError, match="preset"):
        plan({"engine": "ambient", "preset": "nope"})
    assert plan({"engine": "music", "variations": 99})["variations"] == 8  # capped


# ---------- pipeline end to end ----------
@pytest.fixture(scope="module")
def outroot(tmp_path_factory):
    return tmp_path_factory.mktemp("out")


def test_pipeline_end_to_end_ambient(outroot):
    m = produce({"engine": "ambient", "preset": "rain_night", "duration": 15, "seed": 2, "variations": 2,
                 "video": HAS_FFMPEG}, out_root=outroot)
    rel = outroot / "releases" / m["job"]
    assert m["release_ready"] and m["status"] == "AWAITING_HUMAN_APPROVAL" and not m["approved_by_human"]
    for k in ("master_wav", "artwork", "spectrogram"):
        assert (rel / m["files"][k]).exists()
    prov = json.loads((rel / "provenance.json").read_text())
    assert prov["selected_seed"] == m["selected_seed"] and prov["models_used"] == []
    wav = m["files"]["master_wav"]
    assert prov["output_sha256"][wav] == sha256(rel / wav)
    assert sf.SoundFile(str(rel / wav)).title  # WAV metadata written
    if HAS_FFMPEG:
        assert (rel / m["files"]["video"]).stat().st_size > 1000
        assert (rel / m["files"]["mp3"]).exists()


def test_pipeline_is_reproducible(tmp_path):
    a = produce({"id": "rep", "engine": "noise", "preset": "pink", "duration": 6, "seed": 5, "variations": 1,
                 "video": False, "mp3": False}, out_root=tmp_path / "a")
    b = produce({"id": "rep", "engine": "noise", "preset": "pink", "duration": 6, "seed": 5, "variations": 1,
                 "video": False, "mp3": False}, out_root=tmp_path / "b")
    w = a["files"]["master_wav"]
    assert a["output_sha256"][w] == b["output_sha256"][w]
    # a saved release re-renders from its own manifest (plan + seed + recorded settings) to the same samples
    import sys
    from pathlib import Path
    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
    import reproduce
    assert a["settings_used"]["pipeline"]["max_retries"] >= 0
    r = reproduce.reproduce(tmp_path / "a" / "releases" / "rep")
    assert r["settings_recorded"] and r["identical"] and r["max_abs_diff"] == 0.0


def test_failed_candidate_does_not_kill_the_job(tmp_path, monkeypatch):
    from app.core import pipeline
    calls = {"n": 0}
    real = pipeline._render_candidate

    def flaky(p, seed, path, settings, **kw):
        calls["n"] += 1
        if calls["n"] == 1:
            raise RuntimeError("synthetic failure")
        return real(p, seed, path, settings, **kw)

    monkeypatch.setattr(pipeline, "_render_candidate", flaky)
    m = produce({"engine": "noise", "preset": "brown", "duration": 6, "seed": 1, "variations": 2,
                 "video": False, "mp3": False}, out_root=tmp_path)
    assert m["release_ready"]
    assert any("synthetic failure" in " ".join(c["failures"]) for c in m["candidates"])


def test_retries_are_bounded(tmp_path, monkeypatch):
    from app.core import pipeline
    monkeypatch.setattr(pipeline, "quality_gate",
                        lambda r, p, intentional_transients=False: {"passed": False, "failures": ["forced"], "warnings": []})
    m = produce({"engine": "noise", "preset": "white", "duration": 4, "seed": 1, "variations": 1,
                 "video": False, "mp3": False}, out_root=tmp_path)
    assert m["status"] == "FAILED_QA" and not m["release_ready"]
    assert len(m["candidates"]) == pipeline.load_settings()["pipeline"]["max_retries"] + 1


def test_game_pack_end_to_end(tmp_path):
    m = produce({"engine": "game", "seed": 3, "variations": 1, "game_assets": ["ui_click", "impact"]},
                out_root=tmp_path)
    assert m["release_ready"] and all(a["passed"] for a in m["assets"])


# ---------- improvement safeguards ----------
def test_improvement_policy_cannot_touch_safety():
    pol = json.loads((ROOT / "config" / "improvement-policy.json").read_text())
    assert pol["max_cycles_hard_cap"] <= 10
    for key in pol["tunable"]:
        assert not key.startswith(("pipeline.max_retries", "mastering", "rights", "release"))


def test_improvement_cycles_are_capped(monkeypatch):
    from app.core import improve
    monkeypatch.setattr(improve, "next_experiment", lambda *a: None)
    out = improve.run_cycles(cycles=999, budget_s=5)
    assert out["cycles_run"] <= 1 and "no untested" in out["log"][0]["stopped"]


# ---------- visuals ----------
def test_artwork_differs_per_seed(tmp_path):
    from app.visualisation.visuals import artwork
    a = artwork(tmp_path / "a.png", 1, size=(64, 64))
    b = artwork(tmp_path / "b.png", 2, size=(64, 64))
    assert (a["palette_rgb"], a["pattern"]) != (b["palette_rgb"], b["pattern"])
    assert (tmp_path / "a.png").read_bytes()[:8] == b"\x89PNG\r\n\x1a\n"


def test_png_writer(tmp_path):
    p = write_png(tmp_path / "x.png", np.zeros((4, 5, 3), np.uint8))
    assert p.stat().st_size > 30


# ---------- dashboard ----------
def test_dashboard_endpoints_and_stop(tmp_path, monkeypatch):
    from app.dashboard import server
    # own pid/port files: never overwrite those of a dashboard the user is running
    monkeypatch.setattr(server, "PIDFILE", tmp_path / "dashboard.pid")
    monkeypatch.setattr(server, "PORTFILE", tmp_path / "dashboard.port")
    port = 8799
    t = threading.Thread(target=server.serve, args=(port,), daemon=True)
    t.start()
    for _ in range(50):
        try:
            urllib.request.urlopen(f"http://127.0.0.1:{port}/api/health", timeout=1)
            break
        except OSError:
            time.sleep(0.1)
    get = lambda u: json.loads(urllib.request.urlopen(f"http://127.0.0.1:{port}{u}", timeout=60).read())  # /api/status runs ffmpeg -version: slow on a loaded laptop
    assert "ambient" in get("/api/options")["engines"]
    assert get("/api/status")["cost"]["additional_spend"] == "R0"
    assert b"AUDIOFORGE" in urllib.request.urlopen(f"http://127.0.0.1:{port}/", timeout=5).read()
    from app.core import library  # cancelled renders are counted, never listed
    lib, every = get("/api/library"), library.scan(include_cancelled=True)
    assert all(e.get("status") != "CANCELLED" for e in lib["releases"])
    assert lib["cancelled_hidden"] == sum(e.get("status") == "CANCELLED" for e in every)
    assert len(lib["releases"]) + lib["cancelled_hidden"] == len(every)
    js ={"Content-Type": "application/json"}
    post = lambda u, body, h: urllib.request.Request(f"http://127.0.0.1:{port}{u}", data=body, headers=h, method="POST")
    with pytest.raises(urllib.error.HTTPError) as e:
        urllib.request.urlopen(post("/api/jobs", b'{"engine":"nope"}', js), timeout=5)
    assert e.value.code == 400
    # cross-site requests are refused: wrong content type, foreign Origin, DNS-rebinding Host
    for h in ({"Content-Type": "text/plain"}, {**js, "Origin": "http://evil.example"}, {**js, "Host": "evil.example"}):
        with pytest.raises(urllib.error.HTTPError) as e:
            urllib.request.urlopen(post("/api/jobs", b'{"engine":"ambient"}', h), timeout=5)
        assert e.value.code == 403
    with pytest.raises(urllib.error.HTTPError) as e:  # an oversized body is refused before it is read
        urllib.request.urlopen(post("/api/jobs", b"{" + b" " * (server.MAX_BODY + 1) + b"}", js), timeout=10)
    assert e.value.code == 413
    with pytest.raises(urllib.error.HTTPError) as e:  # a job id cannot become a path outside releases/
        urllib.request.urlopen(post("/api/jobs", b'{"engine":"ambient","id":"../../x"}', js), timeout=5)
    assert e.value.code == 400
    with pytest.raises(urllib.error.HTTPError) as e:
        urllib.request.urlopen(post("/api/releases/..%2Fconfig/approve", b"{}", js), timeout=5)
    assert e.value.code == 404
    with pytest.raises(urllib.error.HTTPError):  # path traversal refused
        urllib.request.urlopen(f"http://127.0.0.1:{port}/files/..%2Fconfig%2Fstable.json", timeout=5)
    # shared job registry: a job registered by another process shows up and can be cancelled
    from app.core import jobs
    reg = jobs.start("longform", {"mode": "sleep"}, title="from the CLI")
    sysv = get("/api/system")
    assert sysv["resources"]["disk_free_gb"] > 0
    assert [x["state"] for x in sysv["jobs"] if x["id"] == reg["id"]] == ["running"]
    ok = json.loads(urllib.request.urlopen(post(f"/api/system/jobs/{reg['id']}/cancel", b"{}", js), timeout=5).read())
    assert ok["cancel_requested"] and jobs.CancelFlag(reg).is_set()
    with pytest.raises(urllib.error.HTTPError) as e:
        urllib.request.urlopen(post("/api/system/jobs/..%2F..%2Fx/cancel", b"{}", js), timeout=5)
    assert e.value.code == 404
    assert server.stop()["stopped"]
    t.join(timeout=5)
    assert not t.is_alive()
