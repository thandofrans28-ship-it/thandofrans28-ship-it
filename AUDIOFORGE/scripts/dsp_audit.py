"""Real Technical DSP Audit for AudioForge Exported Audio (WAV).

Measures:
- Sample rate, channels, duration
- Peak dBFS & hard-clipping sample count (|x| >= 0.999)
- RMS dBFS and sample peak (not integrated LUFS or true peak)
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
        if sw not in (2, 3, 4) or not nframes:
            raise ValueError("Expected nonempty 16, 24 or 32-bit PCM WAV")
        # Keep only the spectral window. Accumulate whole-file metrics in blocks.
        window = np.empty((min(nframes, sr * 16), min(ch, 2)), dtype=np.float64)
        peak = energy = cross = left_energy = right_energy = 0.0
        clipped_samples = seen = 0
        while seen < nframes:
            count = min(65536, nframes - seen)
            raw = wf.readframes(count)
            if len(raw) != count * sw * ch:
                raise ValueError("Truncated WAV data")
            if sw == 3:
                b = np.frombuffer(raw, dtype=np.uint8).reshape(-1, 3).astype(np.int32)
                values = b[:, 0] | (b[:, 1] << 8) | (b[:, 2] << 16)
                values = (values ^ 0x800000) - 0x800000
            else:
                values = np.frombuffer(raw, dtype="<i2" if sw == 2 else "<i4")
            block = values.reshape(-1, ch).astype(np.float64) / (1 << (sw * 8 - 1))
            take = min(count, len(window) - seen)
            if take > 0:
                window[seen:seen + take] = block[:take, :2]
            seen += count
            absolute = np.abs(block)
            peak = max(peak, float(absolute.max()))
            clipped_samples += int(np.count_nonzero(absolute >= 0.999))
            energy += float(np.sum(block * block))
            if ch >= 2:
                l, r = block[:, 0], block[:, 1]
                left_energy += float(np.sum(l * l))
                right_energy += float(np.sum(r * r))
                cross += float(np.sum(l * r))

    mono = window.mean(axis=1)
    duration_s = round(nframes / sr, 2)
    peak_dbfs = round(20 * math.log10(max(peak, 1e-12)), 2)
    rms_dbfs = round(10 * math.log10(max(energy / (nframes * ch), 1e-24)), 2)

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
        L, R = window[:, 0], window[:, 1]
        denom = math.sqrt(left_energy * right_energy)
        stereo_corr = round(cross / denom, 3) if denom > 1e-12 else 0.0
        # Low-end <120Hz correlation via FFT filter
        Lf = np.fft.rfft(L[:n_fft])
        Rf = np.fft.rfft(R[:n_fft])
        low_mask = freqs <= 120.0
        Ll = np.fft.irfft(Lf * low_mask, n=n_fft)
        Rl = np.fft.irfft(Rf * low_mask, n=n_fft)
        ld = float(np.linalg.norm(Ll) * np.linalg.norm(Rl))
        low_end_corr = round(float(np.dot(Ll, Rl) / ld), 3) if ld > 1e-12 else 1.0

    flags = []
    if peak == 0:
        flags.append("SILENT: no nonzero samples")
    if ch >= 2 and min(left_energy, right_energy) == 0:
        flags.append("EMPTY_CHANNEL: silent left or right channel")
    if clipped_samples > 0:
        flags.append(f"CLIPPING: {clipped_samples} samples >= 0.999")
    if peak_dbfs > -0.5:
        flags.append(f"HOT_PEAK: {peak_dbfs} dBFS (sample peak above -0.5 dBFS)")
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
        "spectral_window_s": round(n_fft / sr, 3),
        "spectral_bands": bands,
        "issues": flags,
        "pass": len(flags) == 0,
    }


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("wav", type=Path)
    result = audit_wav(parser.parse_args().wav)
    print(json.dumps(result, indent=2))
    sys.exit(0 if result["pass"] else 1)
