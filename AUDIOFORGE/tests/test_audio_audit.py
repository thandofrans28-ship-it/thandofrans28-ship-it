"""Pins the numbers app/audio/audio_audit.py reports, and the underwater-layer extras."""
from __future__ import annotations

import numpy as np
import soundfile as sf

from app.audio import audio_audit
from app.engines import ambient

SR = 44100


def _wav(tmp_path, x, name="t.wav"):
    p = tmp_path / name
    sf.write(str(p), x, SR, subtype="FLOAT")
    return p


def test_band_shares_put_a_1khz_tone_in_its_band():
    t = np.arange(SR * 4) / SR
    tone = 0.5 * np.sin(2 * np.pi * 1000 * t)
    s = audio_audit.spectral(np.c_[tone, tone], SR)
    assert s["band_energy_pct"]["500-2000Hz"] > 99
    assert abs(s["spectral_centroid_hz"] - 1000) < 20


def test_mono_folddown_is_lossless_for_identical_channels_and_silent_for_inverted():
    rng = np.random.default_rng(1)
    n = rng.standard_normal(SR) * 0.1
    assert abs(audio_audit.stereo(np.c_[n, n])["mono_folddown_loss_db"]) < 0.01
    assert audio_audit.stereo(np.c_[n, -n])["mono_folddown_loss_db"] > 100  # mid cancels


def test_repetition_tells_a_pasted_loop_from_fresh_noise():
    rng = np.random.default_rng(2)
    block = rng.standard_normal(SR * 2) * 0.1
    looped = np.tile(block, 15)
    fresh = rng.standard_normal(SR * 30) * 0.1
    assert audio_audit.repetition(np.c_[looped, looped], SR)["max_block_corr"] > 0.99
    assert abs(audio_audit.repetition(np.c_[fresh, fresh], SR)["max_block_corr"]) < 0.1


def test_audit_reads_a_wav_end_to_end(tmp_path):
    t = np.arange(SR * 12) / SR
    x = 0.25 * np.sin(2 * np.pi * 220 * t)
    r = audio_audit.audit(_wav(tmp_path, np.c_[x, x]))
    assert abs(r["peak_dbfs"] - (-12.04)) < 0.05
    assert r["band_energy_pct"]["60-250Hz"] > 99
    assert "Audio audit" in audio_audit.to_markdown(r)


def test_improvement_history_writes_utf8_on_any_locale(tmp_path, monkeypatch):
    # Windows' default text encoding is cp1252, which cannot encode the "→" in every history row.
    # This crashed the first local improve cycle (2026-12-04) after the promotion was already saved.
    from app.core import improve
    monkeypatch.setattr(improve, "HISTORY_MD", tmp_path / "h.md")
    monkeypatch.setattr(improve, "VAULT_LOG", tmp_path / "v.md")
    rec = {"utc": "2026-12-04T20:44:47", "stable_version": "s", "key": "k", "previous": 0, "value": 1,
           "decision": "rejected", "reason": "r",
           "benchmark": {"stable": {"mean_score": 1, "pass_rate": 1}, "experimental": {"mean_score": 1, "pass_rate": 1}}}
    improve._append_history(rec)
    assert "→" in (tmp_path / "h.md").read_bytes().decode("utf-8")


def test_music_air_shelf_is_off_by_default_and_brightens_when_set():
    from app.composers import synth, theory
    comp = theory.compose("cinematic", 101, 10.0)
    base = synth.render(comp, SR, 101, 0.3)["mix"]
    assert np.array_equal(base, synth.render(comp, SR, 101, 0.3, air_db=0.0)["mix"])
    hi = lambda x: sum(v for k, v in audio_audit.spectral(x, SR)["band_energy_pct"].items()
                       if k in ("2000-6000Hz", "6000-22050Hz"))
    assert hi(synth.render(comp, SR, 101, 0.3, air_db=6.0)["mix"]) > 1.5 * hi(base)


def _render_underwater(extra, seconds=12):
    spec = [{"type": "underwater", "gain_db": -6, "density": 0.4, **extra}]
    layers = ambient.build_layers(spec, SR, 102)
    return np.vstack([layers[0].render(SR) for _ in range(seconds)])


def test_underwater_defaults_are_unchanged_by_the_new_extras():
    a = _render_underwater({})
    b = _render_underwater({"low_cut_hz": 0, "detail": 0})
    assert np.array_equal(a, b)


def test_underwater_low_cut_removes_subsonic_energy():
    base = audio_audit.spectral(_render_underwater({}), SR)["band_energy_pct"]["0-20Hz"]
    cut = audio_audit.spectral(_render_underwater({"low_cut_hz": 25}), SR)["band_energy_pct"]["0-20Hz"]
    assert base > 5 and cut < base / 4


def test_thunder_peak_cap_bounds_every_strike_and_is_off_by_default():
    def strikes(extra):
        layer = ambient.build_layers([{"type": "thunder", "gain_db": -6, "intensity": 0.6, **extra}], SR, 7)[0]
        return [float(np.abs(layer.make_event()).max()) for _ in range(5)]
    free = strikes({})
    capped = strikes({"peak_cap": 1.0})
    assert max(free) > 2.0  # uncapped strikes dwarf a ~0.7-peak rain bed (measured 2026-12-04)
    assert max(capped) <= 1.0 + 1e-9
    assert strikes({}) == free  # deterministic per seed


def test_underwater_detail_adds_energy_above_2khz():
    dark = audio_audit.spectral(_render_underwater({"low_cut_hz": 25}), SR)["band_energy_pct"]
    detailed = audio_audit.spectral(_render_underwater({"low_cut_hz": 25, "detail": 0.6}), SR)["band_energy_pct"]
    hi = lambda b: b["2000-6000Hz"] + b["6000-22050Hz"]
    assert hi(detailed) > 10 * max(hi(dark), 1e-6)
