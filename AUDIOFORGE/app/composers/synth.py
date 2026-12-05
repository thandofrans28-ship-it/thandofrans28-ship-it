"""Original synthesiser voices and a small mixer. Band-limited additive/FM/Karplus-Strong.

No samples, presets or sound banks from anywhere else are used.
"""
from __future__ import annotations

import numpy as np
from scipy import signal

from app.composers.theory import Composition
from app.core import dsp


def _additive(f, n, sr, harmonics, tilt, phase_rng=None):
    t = np.arange(n) / sr
    kmax = int(min(harmonics, (sr / 2 - 200) // f)) if f > 0 else 1
    out = np.zeros(n)
    for k in range(1, max(kmax, 1) + 1):
        ph = phase_rng.uniform(0, dsp.TWO_PI) if phase_rng is not None else 0.0
        out += np.sin(dsp.TWO_PI * f * k * t + ph) / k ** tilt
    return out


def voice(name: str, f: float, dur_s: float, vel: float, sr: int, rng, lead_cut=(4.0, 800.0)) -> np.ndarray:
    if name in ("pad", "strings"):
        rel = 1.2 if name == "pad" else 0.6
        n = int((dur_s + rel) * sr)
        x = sum(_additive(f * (1 + d), n, sr, 14, 1.25 if name == "pad" else 1.0, rng) for d in (-0.004, 0, 0.0045))
        env = dsp.adsr(n, sr, 0.8 if name == "pad" else 0.35, 0.5, 0.8, rel)
        return x * env * vel * 0.12
    if name in ("keys", "keys_hi"):  # FM electric-piano-like
        n = int((dur_s + 0.6) * sr)
        t = np.arange(n) / sr
        idx = 2.2 * np.exp(-t * 6) + 0.25
        x = np.sin(dsp.TWO_PI * f * t + idx * np.sin(dsp.TWO_PI * f * t))
        x += 0.3 * np.sin(dsp.TWO_PI * 2 * f * t) * np.exp(-t * 3)
        env = dsp.adsr(n, sr, 0.004, 0.8, 0.55, 0.5) * np.exp(-t * 0.8)
        return x * env * vel * (0.35 if name == "keys" else 0.3)
    if name == "pluck":  # Karplus-Strong via a single IIR (fast)
        n = int((dur_s + 0.8) * sr)
        period = max(2, int(round(sr / f)))
        exc = np.zeros(n)
        burst = rng.uniform(-1, 1, period)
        exc[:period] = signal.lfilter([0.5, 0.5], [1], burst)
        g = 0.996
        a = np.zeros(period + 2)
        a[0], a[period], a[period + 1] = 1, -g / 2, -g / 2
        x = signal.lfilter([1], a, exc)
        x *= dsp.adsr(n, sr, 0.001, 0.1, 1.0, 0.3)
        return x * vel * 0.45
    if name == "bell":
        n = int((dur_s + 2.0) * sr)
        t = np.arange(n) / sr
        x = np.sin(dsp.TWO_PI * f * t + 1.6 * np.exp(-t * 2.5) * np.sin(dsp.TWO_PI * f * 3.5 * t))
        return x * np.exp(-t * 1.4) * dsp.adsr(n, sr, 0.003, 0.1, 1.0, 0.5) * vel * 0.25
    if name == "lead":
        n = int((dur_s + 0.25) * sr)
        t = np.arange(n) / sr
        vib = 1 + 0.004 * np.sin(dsp.TWO_PI * 5.2 * t) * np.clip(t / 0.4, 0, 1)
        ph = dsp.TWO_PI * np.cumsum(f * vib) / sr
        kmax = int(min(9, (sr / 2 - 200) // f))
        x = sum(np.sin(k * ph) / k for k in range(1, kmax + 1, 2))
        x = signal.sosfilt(dsp.butter("lowpass", min(lead_cut[0] * f + lead_cut[1], sr * 0.45), sr, 2), x)
        return x * dsp.adsr(n, sr, 0.02, 0.2, 0.7, 0.2) * vel * 0.18
    if name in ("bass", "sub"):
        n = int((dur_s + 0.08) * sr)
        t = np.arange(n) / sr
        x = np.sin(dsp.TWO_PI * f * t)
        if name == "bass":
            x += 0.35 * np.sin(dsp.TWO_PI * 2 * f * t) + 0.12 * np.sin(dsp.TWO_PI * 3 * f * t)
        return x * dsp.adsr(n, sr, 0.008, 0.15, 0.75, 0.07) * vel * 0.4
    if name == "logdrum":  # pitch-dropping percussive bass
        n = int((max(dur_s, 0.35) + 0.15) * sr)
        t = np.arange(n) / sr
        fe = f * (1 + 1.5 * np.exp(-t * 40))
        x = np.tanh(2.2 * np.sin(dsp.TWO_PI * np.cumsum(fe) / sr)) / np.tanh(2.2)
        return x * np.exp(-t * 5.5) * dsp.adsr(n, sr, 0.002, 0.05, 1.0, 0.05) * vel * 0.45
    raise ValueError(name)


def drum(note: int, vel: float, sr: int, rng, lofi: bool = False) -> np.ndarray:
    if note == 36:  # kick
        n = int(0.45 * sr)
        t = np.arange(n) / sr
        ph = dsp.TWO_PI * np.cumsum(48 + 110 * np.exp(-t * 30)) / sr
        return np.sin(ph) * np.exp(-t * 9) * vel * 0.9
    if note in (38, 39):  # snare / clap
        n = int(0.3 * sr)
        t = np.arange(n) / sr
        nz = signal.sosfilt(dsp.butter("bandpass", (1200, 7000), sr, 2), rng.standard_normal(n))
        if note == 38:
            body = np.sin(dsp.TWO_PI * 190 * t) * np.exp(-t * 25)
            return (nz * np.exp(-t * 18) * 0.6 + body * 0.5) * vel * 0.7
        env = np.zeros(n)
        for d in (0, 0.011, 0.023):
            k = int(d * sr)
            env[k:] += np.exp(-np.arange(n - k) / sr * (60 if d < 0.02 else 14))
        return nz * env * vel * 0.4
    if note in (42, 46, 70):  # hats / shaker
        dur = 0.05 if note == 42 else 0.25 if note == 46 else 0.08
        n = int(dur * sr)
        lo = 7000 if note != 70 else 4500
        nz = signal.sosfilt(dsp.butter("highpass", lo if not lofi else lo * 0.7, sr, 2), rng.standard_normal(n))
        env = dsp.exp_decay(n, sr, dur)
        if note == 70:
            env *= np.sin(np.linspace(0, np.pi, n)) ** 0.5
        return nz * env * vel * 0.25
    if note == 37:  # rim / wood
        n = int(0.06 * sr)
        t = np.arange(n) / sr
        return (np.sin(dsp.TWO_PI * 1700 * t) + 0.5 * np.sin(dsp.TWO_PI * 820 * t)) * np.exp(-t * 70) * vel * 0.35
    return np.zeros(1)


MIX = {  # track: (gain_db, pan, reverb_send)
    "pad": (-4.0, 0.0, 1.0), "melody": (-2.0, 0.08, 0.7), "arp": (-9.0, -0.25, 0.6),
    "bass": (-2.0, 0.0, 0.0), "drums": (-3.0, 0.0, 0.15),
}


def render(c: Composition, sr: int, seed: int, reverb_amount: float = 0.3, lofi: bool = False,
           air_db: float = 0.0, open_arrangement: bool = False) -> dict:
    """Render to per-track stereo stems and a stereo mix. Returns {'mix': arr, 'stems': {..}}.
    air_db: high-shelf gain at 4 kHz on the mix (0 = off; reproduces stable output exactly).
    open_arrangement: lead lowpass 8*f0+3000 Hz instead of 4*f0+800 Hz, reverb damping 8.5 kHz
    instead of 4.5 kHz (off = stable output)."""
    lead_cut = (8.0, 3000.0) if open_arrangement else (4.0, 800.0)
    damping = 8500 if open_arrangement else 4500
    rng = np.random.default_rng([seed, 4099])
    spb = 60.0 / c.tempo
    total = int((c.seconds + 3.0) * sr)
    stems = {}
    pans = {}
    for n in c.notes:
        stems.setdefault(n.track, np.zeros(total))
    for n in c.notes:
        start_beat = n.start
        if c.swing and (n.start * 2) % 2 == 1:  # swing off-beat eighths
            start_beat += c.swing * 0.5
        s0 = int(start_beat * spb * sr + rng.normal(0, 0.003) * sr * (n.track != "pad"))
        s0 = max(0, s0)
        if n.track == "drums":
            buf = drum(n.pitch, n.vel, sr, rng, lofi)
        else:
            buf = voice(c.roles.get(n.track, "pluck"), dsp.midi_to_hz(n.pitch), n.dur * spb, n.vel, sr, rng, lead_cut)
        e = min(total, s0 + len(buf))
        stems[n.track][s0:e] += buf[: e - s0]
    out = {}
    mix = np.zeros((total, 2))
    send = np.zeros((total, 2))
    for name, mono in stems.items():
        g, pan, rv = MIX.get(name, (-6.0, 0.0, 0.5))
        pans[name] = pan
        st = dsp.pan_stereo(mono * dsp.db_to_amp(g), pan)
        out[name] = st
        mix += st
        send += st * rv
    if reverb_amount > 0:
        wet = dsp.reverb(send, sr, rng, seconds=2.2 + 2 * reverb_amount, wet=1.0, damping=damping)
        mix += wet * reverb_amount
    if lofi:  # gentle tape-ish colour: low-pass + soft saturation + faint noise bed
        mix = signal.sosfilt(dsp.butter("lowpass", 9000, sr, 2), mix, axis=0)
        mix = np.tanh(mix * 1.3) / 1.3 + dsp.PinkSource(rng)(len(mix)) * 0.0015
    if air_db:
        from app.audio.analysis import _biquad_highshelf
        b, a = _biquad_highshelf(sr, 4000.0, air_db)
        mix = signal.lfilter(b, a, mix, axis=0)
    mix = signal.sosfilt(dsp.butter("highpass", 25, sr, 2), mix, axis=0)
    trim =int((c.seconds + 2.5) * sr)
    mix = dsp.fade(mix[:trim], sr, 0.01, 2.0)
    return {"mix": mix, "stems": {k: v[:trim] for k, v in out.items()}}
