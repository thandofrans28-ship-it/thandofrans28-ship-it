"""Engines B and C: procedural ambient, sleep and noise soundscapes.

Every layer is stateful and rendered chunk by chunk, so an hour-long render
uses the same memory as a ten-second one. All sound is synthesised: there are
no samples or recordings. The "whale" layer is a synthetic whale-like call and
is labelled as such in every output's metadata.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path

import numpy as np
from scipy import signal

from app.core import dsp
from app.core.io import open_writer

CHUNK_SECONDS = 5.0


@dataclass
class LayerParams:
    gain_db: float = -12.0
    intensity: float = 0.5   # 0..1 overall activity
    density: float = 0.5     # 0..1 event rate
    brightness: float = 0.5  # 0..1 maps to frequency range
    modulation: float = 0.5  # 0..1 depth of slow movement
    movement: float = 0.5    # 0..1 speed of slow movement
    width: float = 0.8       # 0..1 stereo width
    extra: dict = field(default_factory=dict)


class Layer:
    name = "layer"
    synthetic_note = ""

    def __init__(self, sr: int, rng: np.random.Generator, p: LayerParams):
        self.sr, self.rng, self.p = sr, rng, p
        self.mod = dsp.SmoothRandom(rng, 0.02 + 0.3 * p.movement, sr)

    def modulation(self, n: int) -> np.ndarray:
        m = self.mod(n)
        return 1.0 - self.p.modulation * 0.6 * m

    def render(self, n: int) -> np.ndarray:  # (n, 2)
        raise NotImplementedError

    def widen(self, x: np.ndarray) -> np.ndarray:
        mid = x.mean(axis=1, keepdims=True)
        return mid + (x - mid) * self.p.width


class EventLayer(Layer):
    """Layer made of discrete synthesised events scheduled by a Poisson process."""

    rate_range = (1.0, 10.0)  # events / second at density 0 and 1

    def __init__(self, sr, rng, p):
        super().__init__(sr, rng, p)
        self.carry = np.zeros((0, 2))

    def rate(self) -> float:
        lo, hi = self.rate_range
        return lo * (hi / lo) ** self.p.density

    def make_event(self) -> np.ndarray:
        raise NotImplementedError

    def bed(self, n: int) -> np.ndarray:
        return np.zeros((n, 2))

    def render(self, n: int) -> np.ndarray:
        out = self.bed(n)
        buf = np.zeros((n, 2))
        k = len(self.carry)
        if k:
            m = min(k, n)
            buf[:m] += self.carry[:m]
            self.carry = self.carry[m:]
        count = self.rng.poisson(self.rate() * n / self.sr)
        for t in np.sort(self.rng.integers(0, n, count)):
            ev = self.make_event()
            end = t + len(ev)
            if end <= n:
                buf[t:end] += ev
            else:
                buf[t:] += ev[: n - t]
                rest = ev[n - t:]
                if len(self.carry) < len(rest):
                    self.carry = np.vstack([self.carry, np.zeros((len(rest) - len(self.carry), 2))])
                self.carry[: len(rest)] += rest
        return out + buf


class NoiseLayer(Layer):
    name = "noise"

    def __init__(self, sr, rng, p):
        super().__init__(sr, rng, p)
        self.color = p.extra.get("color", "pink")
        self.src = {"pink": dsp.PinkSource(rng), "brown": dsp.BrownSource(rng)}.get(self.color)
        lo = p.extra.get("low_hz", 20.0)
        hi = p.extra.get("high_hz", 2000 + 18000 * p.brightness)
        self.filt = dsp.StatefulFilter(dsp.butter("bandpass", (lo, min(hi, sr * 0.45)), sr, 2), 2)

    def render(self, n):
        if self.color == "white":
            x = self.rng.standard_normal((n, 2)) * 0.5
        elif self.color == "brown":
            x = self.src(n, self.sr)
        else:
            x = self.src(n) * 0.5
        x = self.filt(x)
        return self.widen(x) * self.modulation(n)[:, None]


class RainLayer(EventLayer):
    name = "rain"
    rate_range = (30.0, 600.0)

    def __init__(self, sr, rng, p):
        super().__init__(sr, rng, p)
        self.pink = dsp.PinkSource(rng)
        top = 4000 + 8000 * p.brightness
        self.bedf = dsp.StatefulFilter(dsp.butter("bandpass", (400, top), sr, 2), 2)

    def bed(self, n):
        return self.widen(self.bedf(self.pink(n)) * (0.3 + 0.5 * self.p.intensity)) * self.modulation(n)[:, None]

    def make_event(self):
        dur = self.rng.uniform(0.004, 0.02)
        m = int(dur * self.sr)
        t = np.arange(m) / self.sr
        f = self.rng.uniform(1500, 3500 + 3000 * self.p.brightness)
        tone = np.sin(dsp.TWO_PI * f * t * (1 + 0.6 * t / dur))  # small upward chirp
        click = self.rng.standard_normal(m) * 0.5
        ev = (tone + click) * dsp.exp_decay(m, self.sr, dur) * self.rng.lognormal(-2.3, 0.6)
        return dsp.pan_stereo(ev, self.rng.uniform(-1, 1) * self.p.width)


class WindLayer(Layer):
    name = "wind"

    def __init__(self, sr, rng, p):
        super().__init__(sr, rng, p)
        base = 120 + 500 * p.brightness
        self.bands = [dsp.StatefulFilter(dsp.butter("bandpass", (base * k, base * k * 2.2), sr, 2), 2)
                      for k in (1, 2.2, 4.8)]
        self.ctl = [dsp.SmoothRandom(rng, 0.05 + 0.4 * p.movement, sr) for _ in self.bands]
        self.gust = dsp.SmoothRandom(rng, 0.03 + 0.15 * p.movement, sr)

    def render(self, n):
        w = self.rng.standard_normal((n, 2))
        corr = 0.5 * (1 - self.p.width)
        w = w * (1 - corr) + w[:, ::-1] * corr
        out = np.zeros((n, 2))
        for f, c, g in zip(self.bands, self.ctl, (1.0, 0.6, 0.3)):
            out += f(w) * (g * (0.3 + 0.7 * c(n)))[:, None]
        gust = 0.35 + 0.65 * self.gust(n) ** (1 + self.p.intensity)
        return out * gust[:, None] * 1.6


class OceanLayer(Layer):
    name = "ocean"

    def __init__(self, sr, rng, p):
        super().__init__(sr, rng, p)
        self.brown, self.pink = dsp.BrownSource(rng), dsp.PinkSource(rng)
        self.low = dsp.StatefulFilter(dsp.butter("lowpass", 500 + 700 * p.brightness, sr, 2), 2)
        self.foam = dsp.StatefulFilter(dsp.butter("bandpass", (1500, 6000 + 4000 * p.brightness), sr, 2), 2)
        self.env_l, self.env_r, self.pos = np.zeros(0), np.zeros(0), 0

    def _wave(self):
        period = self.rng.uniform(5.0, 12.0) * (1.3 - 0.5 * self.p.movement)
        m = int(period * self.sr)
        rise = int(m * self.rng.uniform(0.25, 0.4))
        env = np.empty(m)
        env[:rise] = np.sin(np.linspace(0, np.pi / 2, rise)) ** 2
        env[rise:] = np.exp(-np.linspace(0, 3.2, m - rise))
        env = 0.15 + 0.85 * env * self.rng.uniform(0.55, 1.0)
        pan = self.rng.uniform(-1, 1) * self.p.width * 0.7
        return env * np.cos((pan + 1) * np.pi / 4) * 1.41, env * np.sin((pan + 1) * np.pi / 4) * 1.41

    def _env(self, n):
        while len(self.env_l) - self.pos < n:
            l, r = self._wave()
            # overlap successive waves slightly so the surf never drops to silence
            self.env_l = np.concatenate([self.env_l[self.pos:], l])
            self.env_r = np.concatenate([self.env_r[self.pos:], r])
            self.pos = 0
        e = np.stack([self.env_l[self.pos:self.pos + n], self.env_r[self.pos:self.pos + n]], axis=1)
        self.pos += n
        return e

    def render(self, n):
        env = self._env(n)
        low = self.low(self.brown(n, self.sr) * 2.0 + self.pink(n) * 0.3)
        foam = self.foam(self.pink(n)) * (env ** 3) * (0.4 + 0.6 * self.p.intensity)
        return (low * env + foam * 0.6) * 0.15


class UnderwaterLayer(EventLayer):
    name = "underwater"
    rate_range = (0.2, 6.0)

    def __init__(self, sr, rng, p):
        super().__init__(sr, rng, p)
        self.brown = dsp.BrownSource(rng)
        self.lp = dsp.StatefulFilter(dsp.butter("lowpass", 180 + 300 * p.brightness, sr, 3), 2)
        # Opt-in extras (defaults reproduce the stable-2 output exactly):
        # low_cut_hz removes subsonic brown-noise energy; detail (0..1) adds brighter, denser
        # bubbles and a faint 2.5-7 kHz particle texture.
        lc = float(p.extra.get("low_cut_hz", 0.0))
        self.low_cut = dsp.StatefulFilter(dsp.butter("highpass", lc, sr, 2), 2) if lc > 0 else None
        self.detail = float(p.extra.get("detail", 0.0))
        if self.detail > 0:
            self.sparkle = dsp.StatefulFilter(dsp.butter("bandpass", (2500, 7000), sr, 2), 2)
            self.sparkle_mod = dsp.SmoothRandom(rng, 0.05, sr)

    def rate(self) -> float:
        return super().rate() * (1 + 2 * self.detail)

    def bed(self, n):
        x = self.lp(self.brown(n, self.sr)) * 0.2
        if self.low_cut is not None:
            x = self.low_cut(x)
        if self.detail > 0:
            x = x + self.sparkle(self.rng.standard_normal((n, 2))) * (0.004 * self.detail) * self.sparkle_mod(n)[:, None]
        return self.widen(x) * self.modulation(n)[:, None]

    def make_event(self):  # a bubble: a short upward-gliding sine
        dur = self.rng.uniform(0.02, 0.09)
        m = int(dur * self.sr)
        t = np.arange(m) / self.sr
        f0 = self.rng.uniform(250, 900 * (1 + self.detail))
        ph = dsp.TWO_PI * np.cumsum(f0 * (1 + 2.5 * t / dur)) / self.sr
        ev = np.sin(ph) * np.sin(np.pi * t / dur) ** 2 * self.rng.uniform(0.02, 0.08)
        return dsp.pan_stereo(ev, self.rng.uniform(-1, 1) * self.p.width)


class WhaleLikeLayer(EventLayer):
    """SYNTHETIC whale-like calls. Not a recording of any animal."""
    name = "whale_like_synthetic"
    synthetic_note = "Synthetic whale-like calls generated by additive synthesis; not an animal recording."
    rate_range = (1 / 30.0, 1 / 6.0)

    def make_event(self):
        dur = self.rng.uniform(1.5, 4.5)
        m = int(dur * self.sr)
        t = np.arange(m) / self.sr
        f_a, f_b = self.rng.uniform(70, 260), self.rng.uniform(90, 480)
        bend = np.sin(np.pi * t / dur) ** self.rng.uniform(0.6, 2.0)
        f = f_a + (f_b - f_a) * bend
        f *= 1 + 0.01 * np.sin(dsp.TWO_PI * self.rng.uniform(3, 6) * t)
        ph = dsp.TWO_PI * np.cumsum(f) / self.sr
        x = sum(np.sin(k * ph) / k ** 1.6 for k in range(1, 5))
        x *= np.sin(np.pi * t / dur) ** 1.5 * 0.2
        tail = np.zeros(int(3.5 * self.sr))
        x = np.concatenate([x, tail])
        st = dsp.reverb(dsp.pan_stereo(x, self.rng.uniform(-0.6, 0.6) * self.p.width)[:, 0] * 1.4,
                        self.sr, self.rng, seconds=3.0, wet=0.55, damping=1500)
        return st


class ForestLayer(EventLayer):
    name = "forest_synthetic"
    synthetic_note = "Bird-like chirps and insects are synthesised, not recorded."
    rate_range = (0.1, 2.0)

    def __init__(self, sr, rng, p):
        super().__init__(sr, rng, p)
        f = 3500 + 2500 * p.brightness
        self.insect = dsp.StatefulFilter(dsp.butter("bandpass", (f, f * 1.15), sr, 2), 2)
        self.am_phase = 0.0
        self.air = dsp.StatefulFilter(dsp.butter("bandpass", (200, 1200), sr, 2), 2)

    def bed(self, n):
        t = (self.am_phase + np.arange(n)) / self.sr
        self.am_phase += n
        am = 0.5 + 0.5 * np.sin(dsp.TWO_PI * 28 * t)
        ins = self.insect(self.rng.standard_normal((n, 2))) * (am * 0.15 * self.p.intensity)[:, None]
        air = self.air(self.rng.standard_normal((n, 2))) * 0.25
        return self.widen(ins + air) * self.modulation(n)[:, None]

    def make_event(self):
        notes = self.rng.integers(2, 7)
        base = self.rng.uniform(2200, 5200)
        pan = self.rng.uniform(-1, 1) * self.p.width
        parts = []
        for _ in range(notes):
            dur = self.rng.uniform(0.04, 0.15)
            m = int(dur * self.sr)
            t = np.arange(m) / self.sr
            f = base * (1 + self.rng.uniform(-0.25, 0.35) * t / dur)
            ph = dsp.TWO_PI * np.cumsum(f + 300 * np.sin(dsp.TWO_PI * 40 * t)) / self.sr
            parts.append(np.sin(ph) * np.sin(np.pi * t / dur) ** 2)
            parts.append(np.zeros(int(self.rng.uniform(0.03, 0.12) * self.sr)))
        x = np.concatenate(parts) * self.rng.uniform(0.02, 0.07)
        return dsp.pan_stereo(x, pan)


class FireLayer(EventLayer):
    name = "fire"
    rate_range = (3.0, 60.0)

    def __init__(self, sr, rng, p):
        super().__init__(sr, rng, p)
        self.brown = dsp.BrownSource(rng)
        self.rumble = dsp.StatefulFilter(dsp.butter("lowpass", 180, sr, 2), 2)
        self.hiss = dsp.StatefulFilter(dsp.butter("highpass", 3000, sr, 2), 2)
        self.hp = dsp.butter("highpass", 1500 + 3000 * p.brightness, sr, 2)

    def bed(self, n):
        r = self.rumble(self.brown(n, self.sr)) * 0.2
        h = self.hiss(self.rng.standard_normal((n, 2))) * 0.03
        return self.widen(r + h) * self.modulation(n)[:, None]

    def make_event(self):
        m = int(self.rng.uniform(0.001, 0.006) * self.sr) + 8
        x = signal.sosfilt(self.hp, self.rng.standard_normal(m)) * dsp.exp_decay(m, self.sr, m / self.sr)
        return dsp.pan_stereo(x * self.rng.lognormal(-2.6, 0.8), self.rng.uniform(-1, 1) * self.p.width)


class ThunderLayer(EventLayer):
    name = "thunder"
    rate_range = (1 / 90.0, 1 / 15.0)

    def make_event(self):
        dur = self.rng.uniform(4.0, 10.0)
        m = int(dur * self.sr)
        x = dsp.BrownSource(self.rng, 1)(m, self.sr)[:, 0]
        x = signal.sosfilt(dsp.butter("lowpass", self.rng.uniform(150, 450), self.sr, 3), x)
        lo = float(self.p.extra.get("min_attack_s", 0.08))
        att = int(self.rng.uniform(lo, max(lo + 0.1, 0.6)) * self.sr)
        env = dsp.exp_decay(m, self.sr, dur * 0.8)
        env[:att] *= np.linspace(0, 1, att) ** 2
        bumps = dsp.SmoothRandom(self.rng, 2.0, self.sr)(m)
        x = x * env * (0.4 + 0.6 * bumps) * 12.0 * (0.4 + 0.6 * self.p.intensity)
        y = dsp.reverb(x, self.sr, self.rng, seconds=2.0, wet=0.4, damping=800)
        cap = self.p.extra.get("peak_cap")
        if cap:  # opt-in: scale each strike (pure gain, no distortion) so it cannot dwarf the bed
            target = float(cap) * self.rng.uniform(0.5, 1.0)
            y = y * min(1.0, target / (float(np.abs(y).max()) + 1e-12))
        return y


class DroneLayer(Layer):
    """Harmonic drone / space pad: detuned partials with slow independent swells."""
    name = "drone"

    def __init__(self, sr, rng, p):
        super().__init__(sr, rng, p)
        root = p.extra.get("root_midi", int(rng.integers(36, 46)))
        intervals = p.extra.get("intervals", [0, 7, 12, 16, 19, 24])
        self.freqs = np.array([dsp.midi_to_hz(root + i) for i in intervals])
        self.detune = rng.uniform(-0.15, 0.15, (len(self.freqs), 2))
        self.phase = rng.uniform(0, dsp.TWO_PI, (len(self.freqs), 2))
        self.swell = [dsp.SmoothRandom(rng, 0.01 + 0.08 * p.movement, sr) for _ in self.freqs]
        self.amps = 1.0 / (1 + np.arange(len(self.freqs))) ** (1.2 - 0.6 * p.brightness)

    def render(self, n):
        t = np.arange(n) / self.sr
        out = np.zeros((n, 2))
        for i, f in enumerate(self.freqs):
            sw = 0.3 + 0.7 * self.swell[i](n)
            for c in range(2):
                fc = f + self.detune[i, c] * self.p.width
                out[:, c] += np.sin(self.phase[i, c] + dsp.TWO_PI * fc * t) * self.amps[i] * sw
                self.phase[i, c] = (self.phase[i, c] + dsp.TWO_PI * fc * n / self.sr) % dsp.TWO_PI
        return out * 0.15


LAYERS = {cls.name: cls for cls in (NoiseLayer, RainLayer, WindLayer, OceanLayer, UnderwaterLayer,
                                     WhaleLikeLayer, ForestLayer, FireLayer, ThunderLayer, DroneLayer)}
LAYERS["whale"] = WhaleLikeLayer
LAYERS["forest"] = ForestLayer
LAYERS["space"] = DroneLayer


def build_layers(spec: list[dict], sr: int, seed: int) -> list[Layer]:
    layers = []
    for i, s in enumerate(spec):
        kind = s["type"]
        if kind not in LAYERS:
            raise ValueError(f"unknown layer type {kind!r}; choose from {sorted(LAYERS)}")
        known = {k: v for k, v in s.items() if k in LayerParams.__dataclass_fields__}
        extra = {k: v for k, v in s.items() if k not in LayerParams.__dataclass_fields__ and k != "type"}
        p = LayerParams(**known, extra={**known.get("extra", {}), **extra})
        rng = np.random.default_rng([seed, i, 7919])
        layers.append(LAYERS[kind](sr, rng, p))
    return layers


def render_soundscape(spec: list[dict], duration: float, path: Path, sr: int = 44100, seed: int = 1,
                      loop: bool = False, crossfade: float = 4.0, fade_in: float = 3.0,
                      fade_out: float = 5.0) -> dict:
    """Render layers to a 32-bit float WAV (pre-master). Memory is bounded by CHUNK_SECONDS."""
    layers = build_layers(spec, sr, seed)
    gains = [dsp.db_to_amp(l.p.gain_db) for l in layers]
    total = int(duration * sr)
    xf = int(crossfade * sr) if loop else 0
    xf = min(xf, total // 2)
    chunk = int(CHUNK_SECONDS * sr)
    head = np.zeros((0, 2))
    tail = np.zeros((0, 2))
    produced = 0
    with open_writer(path, sr, 2, 32) as w:
        while produced < total + xf:
            n = min(chunk, total + xf - produced)
            x = sum(l.render(n) * g for l, g in zip(layers, gains))
            idx = produced + np.arange(n)
            if not loop:
                env = np.ones(n)
                fi, fo = int(fade_in * sr), int(fade_out * sr)
                if fi:
                    m = idx < fi
                    env[m] = np.sin(np.pi / 2 * idx[m] / fi) ** 2
                if fo:
                    m = idx >= total - fo
                    env[m] *= np.cos(np.pi / 2 * (idx[m] - (total - fo)) / fo) ** 2
                w.write(x * env[:, None])
            else:
                # loop layout: [y[xf:total], crossfade(y[total:total+xf] -> y[0:xf])]
                hm = idx < xf
                if hm.any():
                    head = np.vstack([head, x[hm]])
                tm = idx >= total
                if tm.any():
                    tail = np.vstack([tail, x[tm]])
                body = (~hm) & (~tm)
                if body.any():
                    w.write(x[body])
            produced += n
        if loop and xf:
            w.write(dsp.equal_power_crossfade(tail, head))
    return {"layers": [{"type": l.name, "params": vars(l.p), "synthetic_note": l.synthetic_note}
                       for l in layers], "duration_s": duration, "sample_rate": sr, "seed": seed,
            "loop": loop, "crossfade_s": crossfade if loop else 0, "fade_in_s": 0 if loop else fade_in,
            "fade_out_s": 0 if loop else fade_out}
