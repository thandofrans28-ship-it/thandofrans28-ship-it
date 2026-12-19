"""Shared DSP helpers: filters with state, envelopes, panning, reverb.

Everything here is original procedural code (NumPy/SciPy). No samples.
"""
from __future__ import annotations

import numpy as np
from scipy import signal

TWO_PI = 2.0 * np.pi


def db_to_amp(db: float) -> float:
    return float(10.0 ** (db / 20.0))


def amp_to_db(a: float, floor: float = -150.0) -> float:
    return float(20.0 * np.log10(a)) if a > 0 else floor


def midi_to_hz(n: float) -> float:
    return 440.0 * 2.0 ** ((n - 69) / 12.0)


class StatefulFilter:
    """IIR filter (SOS) that keeps its state between chunks, one per channel."""

    def __init__(self, sos: np.ndarray, channels: int = 1):
        self.sos = sos
        self.zi = np.zeros((channels, sos.shape[0], 2))

    def __call__(self, x: np.ndarray) -> np.ndarray:
        if x.ndim == 1:
            y, self.zi[0] = signal.sosfilt(self.sos, x, zi=self.zi[0])
            return y
        out = np.empty_like(x)
        for c in range(x.shape[1]):
            out[:, c], self.zi[c] = signal.sosfilt(self.sos, x[:, c], zi=self.zi[c])
        return out


def butter(kind: str, freq, sr: int, order: int = 2) -> np.ndarray:
    nyq = sr / 2.0
    if isinstance(freq, (tuple, list)):
        wn = [min(max(f / nyq, 1e-5), 0.999) for f in freq]
    else:
        wn = min(max(freq / nyq, 1e-5), 0.999)
    return signal.butter(order, wn, btype=kind, output="sos")


# Julius O. Smith's pink-noise filter (CCRMA, "Generating pink noise"), -3 dB/oct.
PINK_B = np.array([0.049922035, -0.095993537, 0.050612699, -0.004408786])
PINK_A = np.array([1.0, -2.494956002, 2.017265875, -0.522189400])


class PinkSource:
    def __init__(self, rng: np.random.Generator, channels: int = 2):
        self.rng = rng
        self.channels = channels
        self.zi = np.zeros((channels, 3))

    def __call__(self, n: int) -> np.ndarray:
        w = self.rng.standard_normal((n, self.channels))
        out = np.empty_like(w)
        for c in range(self.channels):
            out[:, c], self.zi[c] = signal.lfilter(PINK_B, PINK_A, w[:, c], zi=self.zi[c])
        return out * 4.0  # roughly unit RMS


class BrownSource:
    """Leaky integrator of white noise (-6 dB/oct) with DC-blocking."""

    def __init__(self, rng: np.random.Generator, channels: int = 2, leak: float = 0.997):
        self.rng = rng
        self.channels = channels
        self.leak = leak
        self.zi = np.zeros((channels, 1))
        self.hp = None

    def __call__(self, n: int, sr: int = 44100) -> np.ndarray:
        if self.hp is None:
            self.hp = StatefulFilter(butter("highpass", 20.0, sr, 1), self.channels)
        w = self.rng.standard_normal((n, self.channels))
        out = np.empty_like(w)
        for c in range(self.channels):
            out[:, c], self.zi[c] = signal.lfilter([1.0], [1.0, -self.leak], w[:, c], zi=self.zi[c])
        return self.hp(out) * 0.08


class SmoothRandom:
    """Slowly wandering control signal in [0, 1] (smoothed random walk). Stateful."""

    def __init__(self, rng: np.random.Generator, rate_hz: float, sr: int, start: float = 0.5):
        self.rng = rng
        self.sr = sr
        self.period = max(1, int(sr / max(rate_hz, 1e-4)))
        self.cur = start
        self.nxt = float(rng.uniform(0, 1))
        self.pos = 0

    def __call__(self, n: int) -> np.ndarray:
        out = np.empty(n)
        i = 0
        while i < n:
            take = min(n - i, self.period - self.pos)
            t = (self.pos + np.arange(take)) / self.period
            w = 0.5 - 0.5 * np.cos(np.pi * t)  # cosine interpolation, click-free
            out[i:i + take] = self.cur + (self.nxt - self.cur) * w
            i += take
            self.pos += take
            if self.pos >= self.period:
                self.pos = 0
                self.cur = self.nxt
                self.nxt = float(self.rng.uniform(0, 1))
        return out


def adsr(n: int, sr: int, a: float, d: float, s: float, r: float) -> np.ndarray:
    """ADSR envelope of n samples; release is inside n."""
    env = np.full(n, s, dtype=np.float64)
    na, nd, nr = int(a * sr), int(d * sr), int(r * sr)
    na = min(na, n)
    if na:
        env[:na] = np.linspace(0, 1, na, endpoint=False)
    nd = min(nd, n - na)
    if nd > 0:
        env[na:na + nd] = np.linspace(1, s, nd, endpoint=False)
    nr = min(nr, n)
    if nr:
        env[n - nr:] *= np.linspace(1, 0, nr)
    return env


def exp_decay(n: int, sr: int, t60: float) -> np.ndarray:
    t = np.arange(n) / sr
    return np.exp(-6.91 * t / max(t60, 1e-4))


def pan_stereo(mono: np.ndarray, pan: float) -> np.ndarray:
    """Equal-power pan, pan in [-1, 1]. Pre-allocates output to avoid intermediate copies."""
    ang = (pan + 1) * np.pi / 4
    out = np.empty((len(mono), 2), dtype=mono.dtype)
    np.multiply(mono, np.cos(ang), out=out[:, 0])
    np.multiply(mono, np.sin(ang), out=out[:, 1])
    return out


def synthetic_ir(sr: int, seconds: float, rng: np.random.Generator, damping: float = 3000.0) -> np.ndarray:
    """Original reverb impulse response: decorrelated decaying noise, low-passed."""
    n = int(sr * seconds)
    ir = rng.standard_normal((n, 2)) * exp_decay(n, sr, seconds)[:, None]
    ir = signal.sosfilt(butter("lowpass", damping, sr, 2), ir, axis=0)
    ir[: int(0.01 * sr)] *= np.linspace(0, 1, int(0.01 * sr))[:, None]
    return ir / (np.sqrt(np.sum(ir ** 2) / 2) + 1e-12)


def reverb(x: np.ndarray, sr: int, rng: np.random.Generator, seconds: float = 2.5,
           wet: float = 0.25, damping: float = 3000.0) -> np.ndarray:
    ir = synthetic_ir(sr, seconds, rng, damping)
    if x.ndim == 1:
        x = np.stack([x, x], axis=1)
    n = len(x)
    out = np.empty((n, 2), dtype=x.dtype)
    ir_cast = ir.astype(x.dtype, copy=False)
    conv_fn = signal.oaconvolve if n > 4 * len(ir_cast) else signal.fftconvolve
    for c in range(2):
        conv = conv_fn(x[:, c], ir_cast[:, c])[:n]
        if wet == 1.0:
            out[:, c] = conv
        else:
            out[:, c] = x[:, c] * (1 - wet) + conv * wet
        del conv
    return out


def equal_power_crossfade(a_tail: np.ndarray, b_head: np.ndarray) -> np.ndarray:
    n = len(a_tail)
    t = np.linspace(0, 1, n)[:, None] if a_tail.ndim == 2 else np.linspace(0, 1, n)
    return a_tail * np.cos(t * np.pi / 2) + b_head * np.sin(t * np.pi / 2)


def fade(x: np.ndarray, sr: int, fade_in: float, fade_out: float) -> np.ndarray:
    x = x.copy()
    ni, no = min(int(fade_in * sr), len(x)), min(int(fade_out * sr), len(x))
    if ni:
        x[:ni] *= (np.sin(np.linspace(0, np.pi / 2, ni)) ** 2)[:, None] if x.ndim == 2 else np.sin(np.linspace(0, np.pi / 2, ni)) ** 2
    if no:
        e = np.cos(np.linspace(0, np.pi / 2, no)) ** 2
        x[len(x) - no:] *= e[:, None] if x.ndim == 2 else e
    return x
