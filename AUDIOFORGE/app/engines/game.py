"""Engine D: original procedural game-audio assets (UI, feedback, impacts, movement, stingers)."""
from __future__ import annotations

import zlib

import numpy as np
from scipy import signal

from app.core import dsp

ASSETS = ["ui_click", "ui_hover", "button_confirm", "success", "failure", "pickup", "impact",
          "whoosh", "transition_riser", "stinger"]


def _t(sec, sr):
    return np.arange(int(sec * sr)) / sr


def _tone(f, sec, sr, decay=8.0, harm=(1.0, 0.3, 0.1)):
    t = _t(sec, sr)
    x = sum(a * np.sin(dsp.TWO_PI * f * (k + 1) * t) for k, a in enumerate(harm))
    return x * np.exp(-t * decay) * dsp.adsr(len(t), sr, 0.002, 0.01, 1, min(0.03, sec / 3))


def make(asset: str, sr: int = 48000, seed: int = 1, variant: float = 0.5) -> np.ndarray:
    """Return a stereo float array. `variant` (0..1) shifts pitch/timbre for families of assets."""
    rng = np.random.default_rng([seed, zlib.crc32(asset.encode())])
    base = 440 * 2 ** ((variant - 0.5) * 1.0 + rng.uniform(-0.15, 0.15))
    if asset == "ui_click":
        t = _t(0.04, sr)
        x = np.sin(dsp.TWO_PI * base * 3 * t) * np.exp(-t * 180) + 0.3 * rng.standard_normal(len(t)) * np.exp(-t * 400)
    elif asset == "ui_hover":
        x = _tone(base * 2, 0.09, sr, decay=35, harm=(1.0, 0.15))
    elif asset == "button_confirm":
        x = np.concatenate([_tone(base * 1.5, 0.07, sr, 30), _tone(base * 2, 0.14, sr, 18)])
    elif asset == "success":
        steps = [0, 4, 7, 12] if rng.uniform() < 0.5 else [0, 7, 12, 16]
        x = np.concatenate([_tone(base * 2 ** (s / 12), 0.09 if i < 3 else 0.5, sr, 10 if i < 3 else 4)
                            for i, s in enumerate(steps)])
    elif asset == "failure":
        steps = [0, -3, -6]
        x = np.concatenate([_tone(base * 0.75 * 2 ** (s / 12), 0.16 if i < 2 else 0.45, sr, 6, (1, 0.5, 0.3))
                            for i, s in enumerate(steps)])
    elif asset == "pickup":
        t = _t(0.22, sr)
        f = base * 2 * (1 + 1.2 * t / 0.22)
        x = np.sin(dsp.TWO_PI * np.cumsum(f) / sr) * np.exp(-t * 12)
    elif asset == "impact":
        t = _t(0.9, sr)
        body = np.sin(dsp.TWO_PI * np.cumsum(45 + 120 * np.exp(-t * 25)) / sr) * np.exp(-t * 5)
        nz = signal.sosfilt(dsp.butter("lowpass", 2500, sr, 2), rng.standard_normal(len(t))) * np.exp(-t * 14)
        x = np.tanh(1.5 * (body + 0.6 * nz))
    elif asset == "whoosh":
        t = _t(0.7, sr)
        nz = rng.standard_normal(len(t))
        # sweep by crossfading 6 fixed band-passes along a bell-shaped path
        bands = np.geomspace(300, 6000, 6)
        pos = np.sin(np.pi * t / t[-1]) * (len(bands) - 1)
        x = np.zeros(len(t))
        for i, fc in enumerate(bands):
            w = np.clip(1 - np.abs(pos - i), 0, 1)
            x += signal.sosfilt(dsp.butter("bandpass", (fc / 1.5, fc * 1.5), sr, 2), nz) * w
        x *= np.sin(np.pi * t / t[-1]) ** 2
    elif asset == "transition_riser":
        t = _t(2.0, sr)
        f = base * 0.5 * 2 ** (2 * t / t[-1])
        tone = np.sin(dsp.TWO_PI * np.cumsum(f) / sr) * 0.4
        nz = signal.sosfilt(dsp.butter("highpass", 2000, sr, 2), rng.standard_normal(len(t))) * 0.3
        x = (tone + nz * (t / t[-1])) * (t / t[-1]) ** 2
    elif asset == "stinger":
        root = base * 0.5
        chord = [0, 4, 7, 11] if rng.uniform() < 0.5 else [0, 3, 7, 10]
        t = _t(1.6, sr)
        x = sum(np.sin(dsp.TWO_PI * root * 2 ** (c / 12) * t + 1.2 * np.exp(-t * 3) *
                       np.sin(dsp.TWO_PI * root * 2 ** (c / 12) * 2 * t)) for c in chord)
        x *= np.exp(-t * 2.2) * dsp.adsr(len(t), sr, 0.005, 0.05, 1, 0.2)
    else:
        raise ValueError(f"unknown asset {asset!r}; choose from {ASSETS}")
    x = dsp.fade(x, sr, 0.001, 0.005)
    st = dsp.pan_stereo(x, 0.0) * np.sqrt(2)
    if asset in ("whoosh", "transition_riser", "stinger"):
        st = dsp.reverb(st, sr, rng, seconds=0.8, wet=0.2, damping=5000)
    tail = np.zeros((int(0.05 * sr), 2))
    return np.vstack([st, tail])
