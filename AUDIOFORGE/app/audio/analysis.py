"""Technical QA analysis. Streams the file in blocks, so hour-long files are fine.

Loudness follows ITU-R BS.1770-4 (K-weighting, 400 ms blocks with 75 % overlap,
absolute gate -70 LUFS, relative gate -10 LU). K-weighting coefficients are
derived per sample rate with the RBJ formulas used by pyloudnorm (MIT); the
test suite checks the EBU Tech 3341 reference case (1 kHz stereo sine at
-23 dBFS reads -23 LUFS).

These checks are technical only. They cannot say whether a track is good music.
"""
from __future__ import annotations

from pathlib import Path

import numpy as np
import soundfile as sf
from scipy import signal

from app.core import dsp


def _biquad_highshelf(fs, f0=1500.0, gain_db=4.0, q=1 / np.sqrt(2)):
    a = 10 ** (gain_db / 40)
    w0 = 2 * np.pi * f0 / fs
    alpha = np.sin(w0) / (2 * q)
    c = np.cos(w0)
    b = [a * ((a + 1) + (a - 1) * c + 2 * np.sqrt(a) * alpha),
         -2 * a * ((a - 1) + (a + 1) * c),
         a * ((a + 1) + (a - 1) * c - 2 * np.sqrt(a) * alpha)]
    aa = [(a + 1) - (a - 1) * c + 2 * np.sqrt(a) * alpha,
          2 * ((a - 1) - (a + 1) * c),
          (a + 1) - (a - 1) * c - 2 * np.sqrt(a) * alpha]
    return np.array(b) / aa[0], np.array(aa) / aa[0]


def _biquad_highpass(fs, f0=38.0, q=0.5):
    w0 = 2 * np.pi * f0 / fs
    alpha = np.sin(w0) / (2 * q)
    c = np.cos(w0)
    b = [(1 + c) / 2, -(1 + c), (1 + c) / 2]
    a = [1 + alpha, -2 * c, 1 - alpha]
    return np.array(b) / a[0], np.array(a) / a[0]


def k_weighting_sos(fs):
    b1, a1 = _biquad_highshelf(fs)
    b2, a2 = _biquad_highpass(fs)
    return np.array([np.r_[b1, a1], np.r_[b2, a2]])


def gated_loudness(seg_ms: np.ndarray) -> float:
    """seg_ms: per-100 ms channel-summed mean squares. Returns integrated LUFS."""
    if len(seg_ms) < 4:
        blocks = np.array([seg_ms.mean()]) if len(seg_ms) else np.array([0.0])
    else:
        blocks = np.convolve(seg_ms, np.ones(4) / 4, mode="valid")  # 400 ms, 75 % overlap
    with np.errstate(divide="ignore"):
        lk = -0.691 + 10 * np.log10(blocks)
    g = blocks[lk > -70]
    if not len(g):
        return -np.inf
    rel = -0.691 + 10 * np.log10(g.mean()) - 10
    g2 = blocks[(lk > -70) & (lk > rel)]
    return float(-0.691 + 10 * np.log10(g2.mean())) if len(g2) else -np.inf


def moving_mean_same(x: np.ndarray, win: int) -> np.ndarray:
    """Equal to np.convolve(x, np.ones(win) / win, mode="same"), in O(n) via a cumulative sum.
    The convolution was O(n * win): about 1e9 operations per 10 s block, hours on an 8 h file."""
    n = len(x)
    s = np.concatenate([[0.0], np.cumsum(x, dtype=np.float64)])
    o = (win - 1) // 2
    # out[i] = s[min(i+o+1, n)] - s[max(i+o+1-win, 0)]: pad s so both ends are plain slices (no fancy indexing)
    a = np.concatenate([np.zeros(win), s, np.full(o, s[-1])])
    return (a[o + 1 + win:o + 1 + win + n] - a[o + 1:o + 1 + n]) / win


def analyse(path: Path, expected_sr: int | None = None, expected_duration: float | None = None,
            loop: bool = False, ignore_head_s: float = 0.0, ignore_tail_s: float = 0.0) -> dict:
    path = Path(path)
    info = sf.info(str(path))
    sr, ch = info.samplerate, info.channels
    seg = int(0.1 * sr)
    kz = None
    sos = k_weighting_sos(sr)
    hp_sos = dsp.butter("highpass", 6000.0, sr, 2)
    hpz = None
    seg_ms, seg_rms_db = [], []
    peak, tp, ssum, sq, n_total = 0.0, 0.0, np.zeros(ch), np.zeros(ch), 0
    lr_cross, lr_l2, lr_r2 = 0.0, 0.0, 0.0
    nan = False
    clicks = 0
    carry = np.zeros((0, ch))
    first = last = None
    with sf.SoundFile(str(path)) as f:
        while True:
            x = f.read(sr * 10, dtype="float64", always_2d=True)
            if not len(x):
                break
            if not np.all(np.isfinite(x)):
                nan = True
                x = np.nan_to_num(x)
            if first is None:
                first = x[: int(0.05 * sr)].copy()
            last = x[-int(0.05 * sr):].copy() if len(x) >= int(0.05 * sr) else x.copy()
            n_total += len(x)
            peak = max(peak, float(np.abs(x).max()))
            # float32 cuts the cost of the 4x polyphase filter; reported TP (0.01 dB) unchanged on demo files, pinned in tests
            up = signal.resample_poly(x.astype(np.float32), 4, 1, axis=0)
            tp = max(tp, float(np.abs(up).max()))
            ssum += x.sum(axis=0)
            sq += (x ** 2).sum(axis=0)
            if ch >= 2:
                lr_cross += float((x[:, 0] * x[:, 1]).sum())
                lr_l2 += float((x[:, 0] ** 2).sum())
                lr_r2 += float((x[:, 1] ** 2).sum())
            if kz is None:
                kz = np.zeros((ch, sos.shape[0], 2))
                hpz = np.zeros((ch, hp_sos.shape[0], 2))
            kw = np.empty_like(x)
            hp = np.empty_like(x)
            for c in range(ch):
                kw[:, c], kz[c] = signal.sosfilt(sos, x[:, c], zi=kz[c])
                hp[:, c], hpz[c] = signal.sosfilt(hp_sos, x[:, c], zi=hpz[c])
            # click detection: isolated spikes in the >6 kHz band vs local 50 ms RMS
            win = max(1, int(0.05 * sr))
            for c in range(ch):
                h2 = hp[:, c] ** 2
                local = np.sqrt(np.maximum(moving_mean_same(h2, win), 0.0)) + 1e-9
                spikes = (np.abs(hp[:, c]) > 25 * local) & (np.abs(hp[:, c]) > 10 ** (-40 / 20))
                clicks += int(np.count_nonzero(np.diff(spikes.astype(np.int8)) == 1))
            allk = np.vstack([carry, kw])
            raw = np.vstack([np.zeros((0, ch)), x])
            nseg = len(allk) // seg
            for i in range(nseg):
                s = allk[i * seg:(i + 1) * seg]
                seg_ms.append(float((s ** 2).mean(axis=0).sum()))
            carry = allk[nseg * seg:]
            nr = len(raw) // seg
            if nr == 0 and n_total == len(x):  # whole file shorter than one segment
                seg_rms_db.append(dsp.amp_to_db(float(np.sqrt((raw ** 2).mean()))))
            for i in range(nr):
                s = raw[i * seg:(i + 1) * seg]
                r = float(np.sqrt((s ** 2).mean()))
                seg_rms_db.append(dsp.amp_to_db(r))
    seg_ms = np.array(seg_ms)
    seg_rms_db = np.array(seg_rms_db)
    duration = n_total / sr if sr else 0.0
    rms = np.sqrt(sq / max(n_total, 1))
    dc = ssum / max(n_total, 1)
    lufs = gated_loudness(seg_ms)
    h0 = int(round(ignore_head_s * 10))
    h1 = len(seg_rms_db) - int(round(ignore_tail_s * 10))
    body_db = seg_rms_db[h0:max(h0, h1)] if h1 - h0 > 2 else seg_rms_db
    silent_all = seg_rms_db < -60
    silent = body_db < -60
    lead = int(np.argmax(~silent_all)) if (~silent_all).any() else len(silent_all)
    trail = int(np.argmax(~silent_all[::-1])) if (~silent_all).any() else len(silent_all)
    jumps = np.diff(body_db) if len(body_db) > 1 else np.array([0.0])
    # short-term loudness range proxy: spread of 3 s windows
    st = np.convolve(seg_ms, np.ones(30) / 30, mode="valid") if len(seg_ms) >= 30 else seg_ms
    with np.errstate(divide="ignore"):
        st_db = -0.691 + 10 * np.log10(st[st > 0]) if len(st) else np.array([])
    st_db = st_db[st_db > -70] if len(st_db) else st_db
    lra = float(np.percentile(st_db, 95) - np.percentile(st_db, 10)) if len(st_db) > 2 else 0.0
    report = {
        "file": str(path), "readable": True, "sample_rate": sr, "channels": ch,
        "subtype": info.subtype, "duration_s": round(duration, 3),
        "peak_dbfs": round(dsp.amp_to_db(peak), 2), "true_peak_dbtp": round(dsp.amp_to_db(tp), 2),
        "clipping_samples_over_0dbfs": None,
        "integrated_lufs": round(lufs, 2) if np.isfinite(lufs) else None,
        "loudness_range_lu": round(lra, 2),
        "rms_dbfs": [round(dsp.amp_to_db(r), 2) for r in rms],
        "dc_offset": [round(float(d), 6) for d in dc],
        "silence_fraction": round(float(silent.mean()) if len(silent) else 1.0, 4),
        "leading_silence_s": round(lead * 0.1, 2), "trailing_silence_s": round(trail * 0.1, 2),
        "max_rise_db_per_100ms": round(float(jumps.max()), 2),
        "click_events": clicks, "non_finite_samples": nan,
        "excluded_fade_s": [ignore_head_s, ignore_tail_s],
    }
    if ch >= 2:
        report["lr_balance_db"] = round(dsp.amp_to_db(rms[0] + 1e-12) - dsp.amp_to_db(rms[1] + 1e-12), 2)
        report["lr_correlation"] = round(float(lr_cross) / (np.sqrt(lr_l2 * lr_r2) + 1e-12), 3)
    report["clipping_samples_over_0dbfs"] = _count_clipped(path)
    if expected_sr:
        report["sample_rate_ok"] = sr == expected_sr
    if expected_duration:
        report["duration_ok"] = abs(duration - expected_duration) <= max(0.05, 0.01 * expected_duration)
    if loop and first is not None and last is not None:
        report["loop"] = loop_continuity(last, first)
    return report


def _count_clipped(path: Path) -> int:
    n = 0
    with sf.SoundFile(str(path)) as f:
        while True:
            x = f.read(f.samplerate * 10, dtype="float64", always_2d=True)
            if not len(x):
                break
            n += int(np.count_nonzero(np.abs(x) >= 0.99999))
    return n


def loop_continuity(end: np.ndarray, start: np.ndarray) -> dict:
    """Compare the wrap-around join with normal sample-to-sample movement."""
    joined = np.vstack([end, start])
    d = np.abs(np.diff(joined, axis=0))
    jump = float(d[len(end) - 1].max())
    typical = float(np.percentile(d, 99)) + 1e-12
    rms_end = dsp.amp_to_db(float(np.sqrt((end ** 2).mean())) + 1e-12)
    rms_start = dsp.amp_to_db(float(np.sqrt((start ** 2).mean())) + 1e-12)
    return {"join_jump_ratio": round(jump / typical, 3), "level_step_db": round(abs(rms_end - rms_start), 2)}


def spectral_fingerprint(path: Path, bands: int = 24, max_seconds: float = 60.0) -> np.ndarray:
    """Coarse log-band spectrum + envelope statistics, used to measure variation between outputs."""
    x, sr = sf.read(str(path), frames=int(sf.info(str(path)).samplerate * max_seconds), always_2d=True)
    m = x.mean(axis=1)
    f, _, z = signal.stft(m, sr, nperseg=2048)
    mag = np.abs(z)
    edges = np.geomspace(40, sr / 2, bands + 1)
    spec = np.array([mag[(f >= lo) & (f < hi)].mean() if ((f >= lo) & (f < hi)).any() else 0
                     for lo, hi in zip(edges[:-1], edges[1:])])
    env = np.sqrt(np.convolve(m ** 2, np.ones(int(0.05 * sr)) / int(0.05 * sr), mode="valid")[:: int(0.05 * sr)])
    envstats = np.array([env.std() / (env.mean() + 1e-9), np.percentile(env, 90) / (np.percentile(env, 10) + 1e-9)])
    v = np.r_[np.log10(spec + 1e-9), np.log10(envstats + 1e-9)]
    return v


def variation(fp_a: np.ndarray, fp_b: np.ndarray) -> float:
    """0 = identical fingerprints, larger = more different (Euclidean in log units)."""
    return float(np.linalg.norm(fp_a - fp_b) / np.sqrt(len(fp_a)))
