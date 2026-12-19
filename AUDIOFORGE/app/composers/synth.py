"""Original synthesiser voices and a small mixer. Band-limited additive/FM/Karplus-Strong.

No samples, presets or sound banks from anywhere else are used.
"""
from __future__ import annotations

import numpy as np
from scipy import signal

from app.composers.theory import Composition
from app.core import dsp


def _additive(f, n, sr, harmonics, tilt, phase_rng=None):
    # sum_k sin(k*w*t + ph_k) / k**tilt, as Im(sum_k c_k * z**k) with z = exp(i*w*t): one complex exp, then
    # one complex multiply per harmonic instead of one sin per harmonic (2026-12-07 profile: the old loop was
    # 102 s of a 136 s movement). Same RNG draws in the same order; max difference to the sin form < 1e-12.
    t = np.arange(n) / sr
    kmax = int(min(harmonics, (sr / 2 - 200) // f)) if f > 0 else 1
    z = np.exp(1j * (dsp.TWO_PI * f) * t)
    w = z.copy()
    acc = np.zeros(n, dtype=np.complex128)
    for k in range(1, max(kmax, 1) + 1):
        ph = phase_rng.uniform(0, dsp.TWO_PI) if phase_rng is not None else 0.0
        if k > 1:
            w *= z
        acc += (np.exp(1j * ph) / k ** tilt) * w
    return acc.imag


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


# ---------- timbre v2 (challenger; selected by settings music.timbre = "v2") ----------
# Why: the 2026-12-04/05 audits showed the v1 cinematic mix had 85 % of its power below 700 Hz and
# 3-4 % above 2 kHz. v1 pads are 14-harmonic additive tones with no filter movement; the v1 lead is
# odd-harmonic only and lowpassed at 4f+800 Hz. v2 keeps every voice band-limited (no aliasing) and
# cheap enough for an i5 laptop, but adds: saw-rich pads with a velocity-scaled lowpass and slow
# breathing, bowed vibrato on strings, a saw/square lead with a decaying filter envelope, a warmer
# filtered bass, plus (in render) a stereo chorus on the pad bus and a stereo echo on the melody.

WAVETABLE_N = 4096


def _saw_bank(ph: np.ndarray, f: float, sr: int, kmax: int, rng=None, odd_only=False) -> np.ndarray:
    """Band-limited saw (or odd-harmonic square) read from a one-cycle wavetable built per note.
    Harmonics are integers, so sin(k*(ph mod 2pi) + off) == sin(k*ph + off): the table is exact up to linear
    interpolation (~-80 dB at 4096 points). Summing k_lim sines per sample made pads ~6x slower."""
    k_lim = int(max(1, min(kmax, (sr / 2 - 200) // max(f, 1.0))))
    tp = np.arange(WAVETABLE_N + 1) * (dsp.TWO_PI / WAVETABLE_N)
    table = np.zeros(WAVETABLE_N + 1)
    for k in range(1, k_lim + 1, 2 if odd_only else 1):
        off = rng.uniform(0, dsp.TWO_PI) if rng is not None else 0.0
        table += np.sin(k * tp + off) / k
    pos = np.mod(ph, dsp.TWO_PI) * (WAVETABLE_N / dsp.TWO_PI)
    i = np.minimum(pos.astype(np.int64), WAVETABLE_N - 1)
    fr = pos - i
    return table[i] * (1.0 - fr) + table[i + 1] * fr


def voice_v2(name: str, f: float, dur_s: float, vel: float, sr: int, rng, lead_cut=(4.0, 800.0)) -> np.ndarray:
    if name in ("pad", "strings"):
        strings = name == "strings"
        rel = 0.9 if strings else 1.4
        n = int((dur_s + rel) * sr)
        t = np.arange(n) / sr
        x = np.zeros(n)
        for d in (-0.0035, 0.0, 0.004):
            # vib must be a length-n array: np.cumsum of a scalar is one sample long, which the
            # saw bank turned into a DC constant (the pad was silent after the 25 Hz high-pass).
            vib = 1.0 + (0.0035 * np.sin(dsp.TWO_PI * rng.uniform(4.8, 5.6) * t + rng.uniform(0, 6.28))
                         * np.clip((t - 0.4) / 0.6, 0, 1) if strings else np.zeros(n))
            ph = dsp.TWO_PI * np.cumsum(f * (1 + d) * vib) / sr
            x += _saw_bank(ph, f, sr, 24, rng)
        cutoff = min(f * ((6.0 + 8.0 * vel) if strings else (4.0 + 6.0 * vel)) + (1500 if strings else 1000), sr * 0.45)
        x = signal.sosfilt(dsp.butter("lowpass", cutoff, sr, 2), x)
        breath = 1.0 + 0.06 * np.sin(dsp.TWO_PI * rng.uniform(0.12, 0.25) * t + rng.uniform(0, 6.28))
        env = dsp.adsr(n, sr, 0.45 if strings else 0.9, 0.6, 0.85, rel)
        return x * env * breath * vel * (0.075 if strings else 0.07)
    if name == "lead":
        n = int((dur_s + 0.3) * sr)
        t = np.arange(n) / sr
        vib = 1 + 0.005 * np.sin(dsp.TWO_PI * 5.5 * t) * np.clip((t - 0.25) / 0.35, 0, 1)
        ph = dsp.TWO_PI * np.cumsum(f * vib) / sr
        x = 0.55 * _saw_bank(ph, f, sr, 30) + 0.45 * _saw_bank(ph, f, sr, 30, odd_only=True)
        bright = signal.sosfilt(dsp.butter("lowpass", min(12 * f + 4000, sr * 0.45), sr, 2), x)
        dark = signal.sosfilt(dsp.butter("lowpass", min(5 * f + 1500, sr * 0.45), sr, 2), x)
        fenv = 0.5 + 0.5 * np.exp(-t / 0.18)  # filter opens on the attack, settles half-way
        y = dark + (bright - dark) * fenv
        y = np.tanh(1.4 * y) / np.tanh(1.4)  # gentle saturation: rounder, not harsher
        return y * dsp.adsr(n, sr, 0.012, 0.25, 0.75, 0.25) * vel * 0.16
    if name == "bass":
        n = int((dur_s + 0.1) * sr)
        t = np.arange(n) / sr
        ph = dsp.TWO_PI * f * t
        x = _saw_bank(ph, f, sr, 8)
        x = signal.sosfilt(dsp.butter("lowpass", min(f * 4 + 250, sr * 0.45), sr, 2), x)
        x = 0.5 * x + 0.6 * np.sin(ph)  # keep the fundamental solid under the saw
        return x * dsp.adsr(n, sr, 0.006, 0.18, 0.7, 0.08) * vel * 0.27  # ~3 dB under v1: the saw adds low-mid weight
    return voice(name, f, dur_s, vel, sr, rng, lead_cut)


def _chorus(mono: np.ndarray, sr: int, rate=0.27, base_ms=15.0, depth_ms=3.0) -> np.ndarray:
    """Stereo chorus: two modulated delay taps in opposite phase, mixed with the dry signal."""
    n = len(mono)
    idx = np.arange(n, dtype=np.float64)
    t = idx / sr
    out = np.empty((n, 2))
    for c, phase in ((0, 0.0), (1, np.pi)):
        d = (base_ms + depth_ms * np.sin(dsp.TWO_PI * rate * t + phase)) * sr / 1000.0
        out[:, c] = 0.75 * mono + 0.45 * np.interp(idx - d, idx, mono, left=0.0)
    return out


def _echo(st: np.ndarray, sr: int, delay_s: float, feedback=0.35, taps=3, wet=0.22) -> np.ndarray:
    """Stereo echo: alternating left/right repeats, each quieter by the feedback factor."""
    out = st.copy()
    d = int(delay_s * sr)
    mono = st.mean(axis=1)
    for i in range(1, taps + 1):
        if d * i >= len(st):
            break
        ch = (i - 1) % 2
        out[d * i:, ch] += wet * feedback ** (i - 1) * mono[: len(st) - d * i]
    return out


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
    if note in (63, 64, 47):  # high conga, low conga, low tom: pitched skin with a short noise slap
        f0, dec, slap = {63: (330.0, 14, 0.25), 64: (220.0, 11, 0.2), 47: (110.0, 7, 0.12)}[note]
        n = int(0.4 * sr)
        t = np.arange(n) / sr
        ph = dsp.TWO_PI * np.cumsum(f0 * (1 + 0.5 * np.exp(-t * 40))) / sr
        nz = signal.sosfilt(dsp.butter("bandpass", (800, 5000), sr, 2), rng.standard_normal(n)) * np.exp(-t * 90)
        return (np.sin(ph) * np.exp(-t * dec) + nz * slap) * vel * 0.6
    if note == 49:  # crash: bright noise, slow decay (only the builds-and-drops arrangement uses it)
        n = int(1.6 * sr)
        t = np.arange(n) / sr
        nz = signal.sosfilt(dsp.butter("highpass", 4500, sr, 2), rng.standard_normal(n))
        return nz * np.exp(-t * 2.6) * dsp.adsr(n, sr, 0.001, 0.05, 1.0, 0.05) * vel * 0.22
    if note == 37:  # rim / wood
        n = int(0.06 * sr)
        t = np.arange(n) / sr
        return (np.sin(dsp.TWO_PI * 1700 * t) + 0.5 * np.sin(dsp.TWO_PI * 820 * t)) * np.exp(-t * 70) * vel * 0.35
    return np.zeros(1)


def riser(dur_s: float, vel: float, sr: int, rng) -> np.ndarray:
    """Build riser: dark noise crossfading into bright noise while the level climbs (pos**2), cut at the end.
    Two fixed filters and a crossfade instead of a swept filter: a per-sample sweep is a Python loop."""
    n = max(1, int(dur_s * sr))
    pos = np.linspace(0.0, 1.0, n)
    nz = rng.standard_normal(n)
    dark = signal.sosfilt(dsp.butter("lowpass", 900, sr, 2), nz)
    bright = signal.sosfilt(dsp.butter("bandpass", (2500, 9000), sr, 2), nz)
    x = dark * (1 - pos) * 2.0 + bright * pos
    tail = min(n, int(0.01 * sr))
    env = pos ** 2
    env[n - tail:] *= np.linspace(1.0, 0.0, tail)
    return x * env * vel * 0.35


MIX = {  # track: (gain_db, pan, reverb_send)
    "pad": (-4.0, 0.0, 1.0), "melody": (-2.0, 0.08, 0.7), "arp": (-9.0, -0.25, 0.6),
    "bass": (-2.0, 0.0, 0.0), "drums": (-3.0, 0.0, 0.15), "fx": (-8.0, 0.0, 0.6),
}


LOOP_TAIL_S = 4.0  # reverb and release that ring past the loop end are folded back onto its start


def _circular(fn, x: np.ndarray) -> np.ndarray:
    """Apply a stateful filter to a loop as if it had always been playing: filter two copies, keep the second."""
    return fn(np.concatenate([x, x]))[len(x):]


def _steady_cut(mix: np.ndarray, sr: int, search: int, win_s: float = 0.05) -> int:
    """Offset within the first `search` samples where the 50 ms before and after (circularly) differ least
    in level. A loop that wraps onto a kick downbeat jumps 8-10 dB at the join; mid-sustain it does not."""
    w = int(win_s * sr)
    search = max(1, min(search, len(mix) - w))
    e = (mix ** 2).sum(axis=1)
    ext = np.concatenate([e[-w:], e[: search + w]])
    cs = np.concatenate([[0.0], np.cumsum(ext)])
    o = np.arange(0, min(search, len(mix)), max(1, int(0.005 * sr)))  # 5 ms grid
    before = (cs[o + w] - cs[o]) / w
    after = (cs[o + 2 * w] - cs[o + w]) / w
    step = np.abs(10 * np.log10((before + 1e-20) / (after + 1e-20)))
    return int(o[int(np.argmin(step))])


def render(c: Composition, sr: int, seed: int, reverb_amount: float = 0.3, lofi: bool = False,
           air_db: float = 0.0, open_arrangement: bool = False, timbre: str = "v1", loop: bool = False,
           keep_stems: bool = True, should_stop=None) -> dict:
    """Render to per-track stereo stems and a stereo mix. Returns {'mix': arr, 'stems': {..}}.
    air_db: high-shelf gain at 4 kHz on the mix (0 = off; reproduces stable output exactly).
    open_arrangement: lead lowpass 8*f0+3000 Hz instead of 4*f0+800 Hz, reverb damping 8.5 kHz
    instead of 4.5 kHz (off = stable output).
    timbre: "v1" (stable) or "v2" (challenger voices + pad chorus + melody echo).
    loop: seamless loop exactly c.seconds long: tails past the end are added onto the start, filters
    run circularly, and there are no fades.
    should_stop: optional callable, polled before every note and before the reverb; when it returns True the
    render raises app.core.jobs.Cancelled. A 200 s study movement (229 notes) took 136 s to render on the
    laptop on 2026-12-06; a poll every 256 notes never fired inside it."""
    def poll():
        if should_stop is not None and should_stop():
            from app.core.jobs import Cancelled
            raise Cancelled("render stopped")
    if timbre not in ("v1", "v2"):
        raise ValueError(f"timbre must be 'v1' or 'v2', got {timbre!r}")
    vfn = voice_v2 if timbre == "v2" else voice
    lead_cut = (8.0, 3000.0) if open_arrangement else (4.0, 800.0)
    damping = 8500 if open_arrangement else 4500
    rng = np.random.default_rng([seed, 4099])
    spb = 60.0 / c.tempo
    loop_len = int(round(c.seconds * sr))
    tail = int(LOOP_TAIL_S * sr)
    total = loop_len + tail if loop else int((c.seconds + 3.0) * sr)
    buf_dtype = np.float64 if keep_stems else np.float32
    stems = {}
    pans = {}
    out = {}
    mix = None
    send = None
    direct_gains = {}
    for trk, (g, pan, rv) in MIX.items():
        ang = (pan + 1) * np.pi / 4
        amp = dsp.db_to_amp(g)
        direct_gains[trk] = (float(amp * np.cos(ang)), float(amp * np.sin(ang)), float(rv), pan)
    for n in c.notes:
        poll()  # every note: a long-form pad note costs ~0.3-0.5 s of additive synthesis on a laptop
        start_beat = n.start
        if c.swing and (n.start * 2) % 2 == 1:  # swing off-beat eighths
            start_beat += c.swing * 0.5
        sw16 = getattr(c, "swing16", 0.5)
        if sw16 != 0.5 and (n.start * 4) % 2 == 1:  # off-beat 16th lands sw16 of the way through its 8th
            start_beat += (sw16 - 0.5) * 0.5
        s0 = int(start_beat * spb * sr + rng.normal(0, 0.003) * sr * (n.track != "pad"))
        s0 = max(0, s0)
        if n.track == "drums":
            buf = drum(n.pitch, n.vel, sr, rng, lofi)
        elif n.track == "fx":
            buf = riser(n.dur * spb, n.vel, sr, rng)
        else:
            buf = vfn(c.roles.get(n.track, "pluck"), dsp.midi_to_hz(n.pitch), n.dur * spb, n.vel, sr, rng, lead_cut)
        e = min(total, s0 + len(buf))
        if e <= s0:
            continue
        seg = buf[: e - s0]
        if not keep_stems and not (timbre == "v2" and n.track in ("pad", "melody")):
            if mix is None:
                mix = np.zeros((total, 2), dtype=buf_dtype)
                if reverb_amount > 0:
                    send = np.zeros((total, 2), dtype=buf_dtype)
            g0, g1, rv, pan = direct_gains.get(n.track, (float(dsp.db_to_amp(-6.0) * np.cos(np.pi / 4)),
                                                         float(dsp.db_to_amp(-6.0) * np.sin(np.pi / 4)), 0.5, 0.0))
            pans[n.track] = pan
            seg_f = seg.astype(buf_dtype, copy=False)
            c0 = seg_f * np.float32(g0)
            c1 = seg_f * np.float32(g1)
            mix[s0:e, 0] += c0
            mix[s0:e, 1] += c1
            if send is not None and rv:
                send[s0:e, 0] += c0 * np.float32(rv)
                send[s0:e, 1] += c1 * np.float32(rv)
        else:
            track_buf = stems.get(n.track)
            if track_buf is None:
                track_buf = np.zeros(total, dtype=buf_dtype)
                stems[n.track] = track_buf
            track_buf[s0:e] += seg
    if mix is None:
        mix = np.zeros((total, 2), dtype=buf_dtype)
        if reverb_amount > 0:
            send = np.zeros((total, 2), dtype=buf_dtype)
    for name in list(stems.keys()):
        mono = stems.pop(name)
        g, pan, rv = MIX.get(name, (-6.0, 0.0, 0.5))
        pans[name] = pan
        scaled = mono * dsp.db_to_amp(g)
        del mono
        if timbre == "v2" and name == "pad":
            st = _chorus(scaled, sr).astype(buf_dtype, copy=False)  # width from modulation, not hard panning
        else:
            st = dsp.pan_stereo(scaled, pan)
        del scaled
        if timbre == "v2" and name == "melody":
            st = _echo(st, sr, 0.75 * spb).astype(buf_dtype, copy=False)  # dotted-eighth repeats, alternating sides
        if keep_stems:  # long-form rendering skips stems: 5 stereo float64 tracks of 6 min is ~1.3 GB
            out[name] = st
        mix += st
        if send is not None and rv:
            send += st * rv
        if not keep_stems:
            del st
    poll()
    if reverb_amount > 0 and send is not None:
        ir = dsp.synthetic_ir(sr, 2.2 + 2 * reverb_amount, rng, damping=damping).astype(buf_dtype, copy=False)
        conv_fn = signal.oaconvolve if total > 4 * len(ir) else signal.fftconvolve
        for ch in range(2):
            wet_ch = conv_fn(send[:, ch], ir[:, ch])[:total]
            mix[:, ch] += wet_ch * reverb_amount
            del wet_ch
        del send, ir
    if loop:  # wrap everything that rings past the loop end back onto its start
        mix[:tail] += mix[loop_len:loop_len + tail]
        mix = mix[:loop_len]
        for k in out:
            out[k][:tail] += out[k][loop_len:loop_len + tail]
            out[k] = out[k][:loop_len]
    def _sosfilt_inplace(sos_arr, arr: np.ndarray) -> np.ndarray:
        zi = np.zeros((sos_arr.shape[0], 2, arr.shape[1]), dtype=np.float64)
        for s in range(0, len(arr), 262144):
            e = min(len(arr), s + 262144)
            y, zi = signal.sosfilt(sos_arr, arr[s:e], axis=0, zi=zi)
            arr[s:e] = y
        return arr

    apply = (lambda fn, x: _circular(fn, x)) if loop else (lambda fn, x: fn(x))
    if lofi:  # gentle tape-ish colour: low-pass + soft saturation + faint noise bed
        if not loop and not keep_stems:
            _sosfilt_inplace(dsp.butter("lowpass", 9000, sr, 2), mix)
            for s in range(0, len(mix), 262144):
                e = min(len(mix), s + 262144)
                mix[s:e] = np.tanh(mix[s:e] * 1.3) / 1.3 + dsp.PinkSource(rng)(e - s) * 0.0015
        else:
            mix = apply(lambda x: signal.sosfilt(dsp.butter("lowpass", 9000, sr, 2), x, axis=0), mix)
            mix = np.tanh(mix * 1.3) / 1.3 + dsp.PinkSource(rng)(len(mix)) * 0.0015
    if air_db:
        from app.audio.analysis import _biquad_highshelf
        b, a = _biquad_highshelf(sr, 4000.0, air_db)
        mix = apply(lambda x: signal.lfilter(b, a, x, axis=0), mix)
    if not loop and not keep_stems:
        _sosfilt_inplace(dsp.butter("highpass", 25, sr, 2), mix)
    else:
        mix = apply(lambda x: signal.sosfilt(dsp.butter("highpass", 25, sr, 2), x, axis=0), mix)
    if loop:  # any rotation of a circular signal is still seamless: start where the level is steadiest
        off = _steady_cut(mix, sr, int(4 * spb * sr))
        return {"mix": np.roll(mix, -off, axis=0), "stems": {k: np.roll(v, -off, axis=0) for k, v in out.items()},
                "loop_offset_s": round(off / sr, 4)}
    trim = int((c.seconds + 2.5) * sr)
    if not keep_stems:
        ni, no = min(int(0.01 * sr), trim), min(int(2.0 * sr), trim)
        if ni:
            mix[:ni] *= (np.sin(np.linspace(0, np.pi / 2, ni, dtype=np.float32)) ** 2)[:, None]
        if no:
            mix[trim - no:trim] *= (np.cos(np.linspace(0, np.pi / 2, no, dtype=np.float32)) ** 2)[:, None]
        return {"mix": mix[:trim].copy(), "stems": {}}
    mix = dsp.fade(mix[:trim], sr, 0.01, 2.0)
    return {"mix": mix, "stems": {k: v[:trim] for k, v in out.items()}}
