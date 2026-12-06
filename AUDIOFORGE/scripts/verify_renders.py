"""Independent check of rendered demo files: reads the actual masters and exports, not engine state.

For long-form files it also tests whether movement boundaries are detectable: the change in
short-term loudness and spectral centroid across each boundary is compared with the same
measure at every other point in the file (percentile rank 100 = the most abrupt spot in the file).

Usage: python scripts/verify_renders.py [release_dir ...]   (default: releases/demo-*)
Writes reports/demo-verification.json and prints a summary.
"""
import json
import subprocess
import sys
from pathlib import Path

import numpy as np
import soundfile as sf

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from app.audio.analysis import analyse  # noqa: E402

WIN_S = 3.0  # short-term window (EBU short-term is 3 s)


def silent_runs(path: Path, thresh_db: float = -60.0, min_s: float = 1.0) -> list[list[float]]:
    """Runs of 100 ms blocks below thresh_db lasting at least min_s, as [start_s, length_s]."""
    runs, start, i = [], None, 0
    with sf.SoundFile(str(path)) as f:
        seg = int(0.1 * f.samplerate)
        for blk in f.blocks(blocksize=seg * 100, dtype="float32", always_2d=True):
            n = len(blk) // seg
            r = np.sqrt((blk[: n * seg].reshape(n, seg, -1) ** 2).mean(axis=(1, 2)) + 1e-20)
            for v in 20 * np.log10(r):
                if v < thresh_db and start is None:
                    start = i
                elif v >= thresh_db and start is not None:
                    if (i - start) * 0.1 >= min_s:
                        runs.append([round(start * 0.1, 1), round((i - start) * 0.1, 1)])
                    start = None
                i += 1
    if start is not None and (i - start) * 0.1 >= min_s:
        runs.append([round(start * 0.1, 1), round((i - start) * 0.1, 1)])
    return runs


def envelope(path: Path) -> tuple[np.ndarray, np.ndarray]:
    """Per-second level (dB) and spectral centroid (Hz) of the mono sum."""
    lv, cen = [], []
    with sf.SoundFile(str(path)) as f:
        sr = f.samplerate
        freqs = np.fft.rfftfreq(sr, 1 / sr)
        for blk in f.blocks(blocksize=sr, dtype="float32", always_2d=True):
            if len(blk) < sr:
                break
            m = blk.mean(axis=1)
            lv.append(10 * np.log10((m ** 2).mean() + 1e-12))
            p = np.abs(np.fft.rfft(m * np.hanning(sr))) ** 2
            cen.append(float((freqs * p).sum() / (p.sum() + 1e-20)))
    return np.array(lv), np.array(cen)


def boundary_detectability(path: Path, boundaries: list[float]) -> dict:
    lv, cen = envelope(path)
    return detectability(lv, cen, boundaries)


HALF_S, NULL_GAP_S = 20, 60


def detectability(lv: np.ndarray, cen: np.ndarray, boundaries: list[float]) -> dict:
    """abruptness_percentile: the boundary's +-20 s window max ranked against the same window max at every
    point >= 60 s from a boundary (50 = no more abrupt than elsewhere). Until 2026-12-06 it was ranked
    against single points, which puts even a boundary-free file near the 98th percentile (max of 41)."""
    w = int(WIN_S)
    n = len(lv)
    idx = np.arange(w, n - w)
    # change between the 3 s before and the 3 s after each second
    p = lambda a, i: 10 * np.log10(np.mean(10 ** (a[i:i + w] / 10)))  # noqa: E731
    d_lv = np.array([abs(p(lv, i) - p(lv, i - w)) for i in idx])
    lc = np.log2(cen + 1)
    d_c = np.array([abs(lc[i:i + w].mean() - lc[i - w:i].mean()) for i in idx])
    score = d_lv / (np.median(d_lv) + 1e-9) + d_c / (np.median(d_c) + 1e-9)

    def wmax(c):  # (value, second) of the highest score within +-HALF_S of second c
        lo, hi = max(w, c - HALF_S), min(n - w, c + HALF_S + 1)
        k = int(np.argmax(score[lo - w:hi - w])) + lo
        return score[k - w], k

    bs = [int(b) for b in boundaries]
    null = np.array([wmax(c)[0] for c in range(w + HALF_S, n - w - HALF_S)
                     if all(abs(c - b) >= NULL_GAP_S for b in bs)])
    rows = []
    for b in boundaries:
        if not w + HALF_S <= int(b) < n - w - HALF_S:
            continue
        s, k = wmax(int(b))
        rows.append({"boundary_s": b, "peak_at_s": k, "level_step_db": round(float(d_lv[k - w]), 2),
                     "centroid_step_oct": round(float(d_c[k - w]), 3),
                     "abruptness_percentile": round(float((null < s).mean() * 100), 1) if len(null) else None})
    pct = [r["abruptness_percentile"] for r in rows if r["abruptness_percentile"] is not None]
    return {"boundaries": rows, "median_percentile": float(np.median(pct)) if pct else None,
            "null_windows": int(len(null)),
            "file_p95_level_step_db": round(float(np.percentile(d_lv, 95)), 2)}


def probe_seconds(path: Path) -> float | None:
    try:
        out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of",
                              "default=nw=1:nk=1", str(path)], capture_output=True, text=True, timeout=60)
        return round(float(out.stdout.strip()), 2)
    except (OSError, ValueError, subprocess.TimeoutExpired):
        return None


def verify(rel: Path) -> dict:
    m = json.loads((rel / "manifest.json").read_text(encoding="utf-8"))
    masters = sorted(list(rel.glob("*.flac")) + list(rel.glob("*.wav")))
    if not masters:
        return {"release": rel.name, "error": "no master file"}
    master = masters[0]
    rep = analyse(master)
    out = {"release": rel.name, "master": master.name, "status": m.get("status"),
           "bytes": master.stat().st_size, "sample_rate": rep["sample_rate"], "channels": rep["channels"],
           "subtype": rep["subtype"], "duration_s": rep["duration_s"],
           "manifest_duration_s": m.get("duration_s"),
           "integrated_lufs": rep["integrated_lufs"], "loudness_range_lu": rep["loudness_range_lu"],
           "peak_dbfs": rep["peak_dbfs"], "true_peak_dbtp": rep["true_peak_dbtp"],
           "clipped_samples": rep["clipping_samples_over_0dbfs"], "dc_offset": rep["dc_offset"],
           "lr_correlation": rep.get("lr_correlation"), "click_events": rep["click_events"],
           "non_finite": rep["non_finite_samples"], "silent_runs": silent_runs(master),
           "peak_rss_mb": m.get("peak_rss_mb"), "realtime_factor": m.get("realtime_factor")}
    mp3 = next(iter(rel.glob("*.mp3")), None)
    if mp3:
        out["mp3_duration_s"] = probe_seconds(mp3)
        out["mp3_matches_master"] = (out["mp3_duration_s"] is not None
                                     and abs(out["mp3_duration_s"] - rep["duration_s"]) < 0.2)
    if m.get("boundaries_s"):
        out["transitions"] = boundary_detectability(master, m["boundaries_s"])
    return out


def main(argv: list[str]) -> int:
    rels = [Path(a) for a in argv] or sorted((ROOT / "releases").glob("demo-*"))
    results = []
    for r in rels:
        print("checking", r.name, flush=True)
        results.append(verify(r))
    dest = ROOT / "reports" / "demo-verification.json"
    dest.write_text(json.dumps(results, indent=2), encoding="utf-8")
    for r in results:
        t = r.get("transitions", {})
        print(f"{r['release']:30} {r.get('duration_s')}s {r.get('subtype')} {r.get('integrated_lufs')} LUFS "
              f"TP {r.get('true_peak_dbtp')} clicks {r.get('click_events')} silent {r.get('silent_runs')} "
              f"mp3ok {r.get('mp3_matches_master')} boundary-pct {t.get('median_percentile')}")
    print("wrote", dest)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
