"""Mastering profiles, mastering and quality gates.

Targets are per content type, never one blanket number. Sources and status of
each target live in config/mastering-profiles.json ("source" field); figures we
could not read on a primary page this session are marked UNVERIFIED there.
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import soundfile as sf
from scipy import signal
from scipy.ndimage import minimum_filter1d

from app.audio.analysis import analyse
from app.core import dsp
from app.core.io import ROOT, SUBTYPES

PROFILES_PATH = ROOT / "config" / "mastering-profiles.json"


def load_profiles() -> dict:
    return json.loads(PROFILES_PATH.read_text(encoding="utf-8"))["profiles"]


def limiter(x: np.ndarray, sr: int, ceiling_db: float, lookahead_ms: float = 5.0,
            release_ms: float = 120.0) -> np.ndarray:
    """Look-ahead true-peak limiter (in memory; used for short music and game audio).

    Gain = min-filter over the look-ahead window, ramped by a boxcar (safe: the
    ramp never rises above the window minimum at a peak), then a one-pole
    release so recovery is smooth.
    """
    ceil = dsp.db_to_amp(ceiling_db)
    up = np.abs(signal.resample_poly(x, 4, 1, axis=0)).max(axis=1)
    peak = up[: 4 * len(x)].reshape(-1, 4).max(axis=1)
    need = np.minimum(1.0, ceil / np.maximum(peak, 1e-12))
    la = max(1, int(lookahead_ms * sr / 1000))
    held = minimum_filter1d(need, size=2 * la + 1, mode="nearest")
    k = la + 1
    padded = np.pad(held, (k // 2, k - 1 - k // 2), mode="edge")  # edge-pad: no false dips at the ends
    ramp = np.convolve(padded, np.ones(k) / k, mode="valid")
    coef = np.exp(-1.0 / (release_ms * sr / 1000))
    rel = signal.lfilter([1 - coef], [1, -coef], ramp, zi=[ramp[0] * coef])[0]
    g = np.minimum(ramp, rel)  # ramp[p] <= need[p] for every p, so this is safe
    return x * g[:, None]


def master(in_path: Path, out_path: Path, profile_name: str, bit_depth: int | None = None) -> dict:
    """Two-pass master: measure, then gain (+ limiter where the profile allows)."""
    prof = load_profiles()[profile_name]
    pre = analyse(in_path)
    sr = pre["sample_rate"]
    bd = bit_depth or prof.get("bit_depth", 24)
    if prof["mode"] == "peak":
        gain_db = prof["peak_target_dbtp"] - pre["true_peak_dbtp"]
    else:
        lufs = pre["integrated_lufs"] if pre["integrated_lufs"] is not None else -70.0
        gain_db = prof["target_lufs"] - lufs
    used_limiter = False
    info = sf.info(str(in_path))
    if prof.get("allow_limiter") and info.duration <= 900:
        x, _ = sf.read(str(in_path), always_2d=True)
        x = x - x.mean(axis=0)  # remove DC
        y = limiter(x * dsp.db_to_amp(gain_db), sr, prof["ceiling_dbtp"] - 0.3)
        used_limiter = True
        sf.write(str(out_path), y.astype(np.float32), sr, subtype=SUBTYPES[bd])
    else:
        # restrained: never limit; reduce gain so true peak stays under ceiling
        headroom = prof["ceiling_dbtp"] - 0.3 - (pre["true_peak_dbtp"] + gain_db)
        if headroom < 0:
            gain_db += headroom
        g = dsp.db_to_amp(gain_db)
        dc = np.array(pre["dc_offset"])
        with sf.SoundFile(str(in_path)) as f, sf.SoundFile(str(out_path), "w", samplerate=sr,
                                                           channels=f.channels, subtype=SUBTYPES[bd],
                                                           format="WAV") as w:
            while True:
                x = f.read(sr * 10, dtype="float64", always_2d=True)
                if not len(x):
                    break
                w.write(((x - dc) * g).astype(np.float32))
    return {"profile": profile_name, "gain_db": round(gain_db, 2), "limiter": used_limiter,
            "bit_depth": bd, "pre": {k: pre[k] for k in ("integrated_lufs", "true_peak_dbtp", "peak_dbfs")}}


def quality_gate(report: dict, profile_name: str, intentional_transients: bool = False) -> dict:
    """Return {'passed': bool, 'failures': [...], 'warnings': [...]} for a QA report."""
    prof = load_profiles()[profile_name]
    g = prof["gates"]
    fail, warn = [], []

    def chk(cond, msg, hard=True):
        if not cond:
            (fail if hard else warn).append(msg)

    chk(report.get("readable", False), "file not readable")
    chk(not report.get("non_finite_samples"), "non-finite samples (corruption)")
    chk(report["clipping_samples_over_0dbfs"] == 0, f"{report['clipping_samples_over_0dbfs']} clipped samples")
    chk(report["true_peak_dbtp"] <= prof["ceiling_dbtp"] + 0.05,
        f"true peak {report['true_peak_dbtp']} dBTP over ceiling {prof['ceiling_dbtp']}")
    if prof["mode"] == "loudness":
        lu = report["integrated_lufs"]
        chk(lu is not None and abs(lu - prof["target_lufs"]) <= g["lufs_tolerance"],
            f"loudness {lu} LUFS outside {prof['target_lufs']}±{g['lufs_tolerance']}",
            hard=g.get("lufs_hard", True))
    chk(max(abs(d) for d in report["dc_offset"]) <= g.get("max_dc", 0.001), "DC offset too high")
    chk(report["silence_fraction"] <= g.get("max_silence_fraction", 0.05),
        f"silence fraction {report['silence_fraction']}")
    chk(report["max_rise_db_per_100ms"] <= g.get("max_rise_db", 99),
        f"abrupt rise {report['max_rise_db_per_100ms']} dB/100 ms", hard=g.get("rise_hard", True))
    chk(report["click_events"] <= g.get("max_clicks", 0), f"{report['click_events']} click events",
        hard=g.get("clicks_hard", True) and not intentional_transients)
    if "lr_balance_db" in report:
        chk(abs(report["lr_balance_db"]) <= g.get("max_lr_balance_db", 3.0),
            f"L/R imbalance {report['lr_balance_db']} dB")
        chk(report["lr_correlation"] >= g.get("min_lr_correlation", -0.2),
            f"poor mono compatibility (corr {report['lr_correlation']})")
    if report.get("sample_rate_ok") is False:
        fail.append("sample rate mismatch")
    if report.get("duration_ok") is False:
        fail.append("duration mismatch")
    if "loop" in report:
        chk(report["loop"]["join_jump_ratio"] <= g.get("max_loop_jump_ratio", 1.5),
            f"loop join discontinuity ratio {report['loop']['join_jump_ratio']}")
        chk(report["loop"]["level_step_db"] <= g.get("max_loop_level_step_db", 3.0),
            f"loop level step {report['loop']['level_step_db']} dB")
    return {"profile": profile_name, "passed": not fail, "failures": fail, "warnings": warn}
