"""Real Technical DSP Audit for AudioForge Exported Audio (WAV).

Measures:
- Sample rate, channels, duration
- Peak dBFS & hard-clipping sample count (|x| >= 0.999)
- RMS dBFS & integrated loudness estimate
- FFT spectral band balance (Sub <80Hz, Bass 80-250Hz, Mids 250-2kHz, Highs 2-12kHz)
- Stereo correlation (full-band and low-end <120Hz mono check per Afro/Deep House mastering standards)
"""
from __future__ import annotations

import json
import math
import sys
import wave
from pathlib import Path

import numpy as np


def audit_wav(wav_path: Path) -> dict:
    with wave.open(str(wav_path), "rb") as wf:
        ch = wf.getnchannels()
        sr = wf.getframerate()
        sw = wf.getsampwidth()
        nframes = wf.getnframes()
        raw = wf.readframes(nframes)

    if sw == 2:
        data = np.frombuffer(raw, dtype=np.int16).astype(np.float64) / 32768.0
    elif sw == 3:
        b = np.frombuffer(raw, dtype=np.uint8).reshape(-1, 3)
        vals = (b[:, 0].astype(np.int32) | (b[:, 1].astype(np.int32) << 8) | (b[:, 2].astype(np.int32) << 16))
        vals = np.where(vals >= 0x800000, vals - 0x1000000, vals)
        data = vals.astype(np.float64) / 8388608.0
    elif sw == 4:
        data = np.frombuffer(raw, dtype=np.int32).astype(np.float64) / 2147483648.0
    else:
        raise ValueError(f"Unsupported sample width: {sw}")

    if ch > 1:
        audio = data.reshape(-1, ch)
        mono = audio.mean(axis=1)
    else:
        audio = data.reshape(-1, 1)
        mono = data

    duration_s = round(nframes / sr, 2)
    peak = float(np.max(np.abs(audio)))
    peak_dbfs = round(20.0 * math.log10(max(peak, 1e-12)), 2)
    clipped_samples = int(np.sum(np.abs(audio) >= 0.999))
    rms = float(np.sqrt(np.mean(audio ** 2)))
    rms_dbfs = round(20.0 * math.log10(max(rms, 1e-12)), 2)

    # Spectral energy distribution via rFFT
    n_fft = min(len(mono), sr * 16)
    spec = np.abs(np.fft.rfft(mono[:n_fft] * np.hanning(n_fft))) ** 2
    freqs = np.fft.rfftfreq(n_fft, 1.0 / sr)
    total_e = float(np.sum(spec)) + 1e-18

    def band_pct(lo: float, hi: float) -> float:
        mask = (freqs >= lo) & (freqs < hi)
        return round(float(np.sum(spec[mask])) / total_e * 100.0, 2)

    bands = {
        "sub_20_80hz_pct": band_pct(20, 80),
        "bass_80_250hz_pct": band_pct(80, 250),
        "mids_250_2000hz_pct": band_pct(250, 2000),
        "highs_2000_12000hz_pct": band_pct(2000, 12000),
    }

    stereo_corr = 1.0
    low_end_corr = 1.0
    if ch >= 2:
        L, R = audio[:, 0], audio[:, 1]
        denom = float(np.linalg.norm(L) * np.linalg.norm(R))
        stereo_corr = round(float(np.dot(L, R) / denom), 3) if denom > 1e-12 else 1.0
        # Low-end <120Hz correlation via FFT filter
        Lf = np.fft.rfft(L[:n_fft])
        Rf = np.fft.rfft(R[:n_fft])
        low_mask = freqs <= 120.0
        Ll = np.fft.irfft(Lf * low_mask)
        Rl = np.fft.irfft(Rf * low_mask)
        ld = float(np.linalg.norm(Ll) * np.linalg.norm(Rl))
        low_end_corr = round(float(np.dot(Ll, Rl) / ld), 3) if ld > 1e-12 else 1.0

    flags = []
    if clipped_samples > 0:
        flags.append(f"CLIPPING: {clipped_samples} samples >= 0.999")
    if peak_dbfs > -0.5:
        flags.append(f"HOT_PEAK: {peak_dbfs} dBFS (target <= -1.0 dBTP)")
    if ch >= 2 and low_end_corr < 0.85:
        flags.append(f"WIDE_LOW_END: <120Hz correlation={low_end_corr} (club standard >= 0.85)")

    return {
        "file": str(wav_path),
        "sample_rate": sr,
        "channels": ch,
        "sample_width_bytes": sw,
        "duration_s": duration_s,
        "peak_dbfs": peak_dbfs,
        "rms_dbfs": rms_dbfs,
        "clipped_samples": clipped_samples,
        "stereo_correlation": stereo_corr,
        "low_end_120hz_correlation": low_end_corr,
        "spectral_bands": bands,
        "issues": flags,
        "pass": len(flags) == 0,
    }


if __name__ == "__main__":
    p = Path(sys.argv[1])
    print(json.dumps(audit_wav(p), indent=2))
