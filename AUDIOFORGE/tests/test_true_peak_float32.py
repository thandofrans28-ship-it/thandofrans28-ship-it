"""analyse() oversamples in float32 for speed (2026-12-06). The true peak must match a float64 4x
oversampling to the reported 0.01 dB, including a signal whose peak falls between samples."""
import numpy as np
import soundfile as sf
from scipy import signal

from app.audio.analysis import analyse


def test_true_peak_float32_matches_float64(tmp_path):
    sr = 48000
    t = np.arange(sr * 3) / sr
    r = np.random.default_rng(1)
    inter = 0.7 * np.sin(2 * np.pi * sr / 4 * t + np.pi / 4)  # samples hit 0.495, true peak 0.7 (+3 dB)
    x = np.stack([inter, 0.3 * r.normal(size=len(t)).clip(-3, 3) / 3], axis=1)
    p = tmp_path / "tp.wav"
    sf.write(str(p), x, sr, subtype="FLOAT")
    ref = 20 * np.log10(np.abs(signal.resample_poly(x, 4, 1, axis=0)).max())
    assert abs(analyse(p)["true_peak_dbtp"] - ref) <= 0.01  # report is rounded to 0.01 dB
    assert ref - 20 * np.log10(np.abs(x).max()) > 2.5  # the test signal really has an inter-sample peak
