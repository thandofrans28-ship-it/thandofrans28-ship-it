"""Which features change at long-form movement boundaries, measured against a fair null.

verify_renders.boundary_detectability takes the MAX score within +-20 s of a boundary and ranks it
against single points. The max of 41 points ranks high even in a file with no boundaries at all
(median of the max of 41 uniform ranks is the 98.3rd percentile), so that number is biased upward.
Here each boundary window is ranked against the same +-20 s window max taken at every position
at least 60 s from any boundary (the null). 50 = boundaries look like any other moment.

Per-second features of the actual master (cached to benchmarks/runs/transition-probe/*.npz):
level dB, spectral centroid (oct), low/mid/high band dB (<200, 200-2k, >2k Hz),
stereo width (side/mid dB) and a 12-bin chroma vector (harmonic change = 1 - cosine similarity).

    python scripts/transition_probe.py releases/demo-long-study-30min [...]
"""
import json
import sys
from pathlib import Path

import numpy as np
import soundfile as sf

ROOT = Path(__file__).resolve().parents[1]
CACHE = ROOT / "benchmarks" / "runs" / "transition-probe"
W = 3          # seconds before/after compared (EBU short-term window)
HALF = 20      # search half-window around a boundary, as in verify_renders
NULL_GAP = 60  # null windows keep this far from any boundary


def features(path: Path) -> dict:
    CACHE.mkdir(parents=True, exist_ok=True)
    c = CACHE / f"{path.parent.name}.npz"
    if c.exists() and c.stat().st_mtime > path.stat().st_mtime:
        return dict(np.load(c))
    rows = []
    with sf.SoundFile(str(path)) as f:
        sr = f.samplerate
        fr = np.fft.rfftfreq(sr, 1 / sr)
        win = np.hanning(sr)
        bands = [(fr >= 20) & (fr < 200), (fr >= 200) & (fr < 2000), fr >= 2000]
        ok = (fr >= 55) & (fr <= 4000)
        pc = np.zeros_like(fr, dtype=int)
        pc[ok] = np.round(12 * np.log2(fr[ok] / 440.0)).astype(int) % 12
        for blk in f.blocks(blocksize=sr, dtype="float32", always_2d=True):
            if len(blk) < sr:
                break
            m = blk.mean(axis=1)
            s = (blk[:, 0] - blk[:, -1]) / 2
            p = np.abs(np.fft.rfft(m * win)) ** 2
            tot = p.sum() + 1e-20
            chroma = np.bincount(pc[ok], weights=p[ok], minlength=12)
            rows.append([10 * np.log10((m ** 2).mean() + 1e-12),
                         np.log2((fr * p).sum() / tot + 1),
                         *[10 * np.log10(p[b].sum() + 1e-12) for b in bands],
                         10 * np.log10(((s ** 2).mean() + 1e-12) / ((m ** 2).mean() + 1e-12)),
                         *(chroma / (np.linalg.norm(chroma) + 1e-20))])
    a = np.array(rows)
    out = {"level": a[:, 0], "centroid": a[:, 1], "low": a[:, 2], "mid": a[:, 3], "high": a[:, 4],
           "width": a[:, 5], "chroma": a[:, 6:]}
    np.savez(c, **out)
    return out


def steps(x: np.ndarray) -> np.ndarray:
    """|after - before| for 3 s windows around each second; index i = change at second i."""
    n = len(x)
    out = np.zeros(n)
    if x.ndim == 1:
        cs = np.concatenate([[0], np.cumsum(x)])
        for i in range(W, n - W):
            out[i] = abs((cs[i + W] - cs[i]) - (cs[i] - cs[i - W])) / W
    else:  # chroma: 1 - cosine similarity of mean vectors
        cs = np.vstack([np.zeros(x.shape[1]), np.cumsum(x, axis=0)])
        for i in range(W, n - W):
            a, b = cs[i] - cs[i - W], cs[i + W] - cs[i]
            out[i] = 1 - a @ b / (np.linalg.norm(a) * np.linalg.norm(b) + 1e-20)
    return out


def window_max(d: np.ndarray, centre: int) -> float:
    return float(d[max(W, centre - HALF):centre + HALF + 1].max())


def probe(rel: Path) -> dict:
    m = json.loads((rel / "manifest.json").read_text(encoding="utf-8"))
    master = sorted(list(rel.glob("*.flac")) + list(rel.glob("*.wav")))[0]
    f = features(master)
    n = len(f["level"])
    bs = [int(b) for b in m["boundaries_s"] if HALF + W <= b < n - HALF - W]
    far = [c for c in range(HALF + W, n - HALF - W) if min(abs(c - b) for b in bs) >= NULL_GAP]
    res = {"release": rel.name, "boundaries": len(bs), "null_windows": len(far), "features": {}}
    ds = {k: steps(v) for k, v in f.items()}
    # the combined score used by verify_renders (level + centroid, median-normalised)
    ds["combined"] = (ds["level"] / (np.median(ds["level"][W:-W]) + 1e-9)
                      + ds["centroid"] / (np.median(ds["centroid"][W:-W]) + 1e-9))
    for k, d in ds.items():
        null = np.array([window_max(d, c) for c in far])
        at_b = np.array([window_max(d, b) for b in bs])
        point = d[W:n - W]
        res["features"][k] = {
            "biased_pct_vs_points": round(float(np.median([(point < v).mean() * 100 for v in at_b])), 1),
            "fair_pct_vs_null_windows": round(float(np.median([(null < v).mean() * 100 for v in at_b])), 1),
            "boundary_median": round(float(np.median(at_b)), 4),
            "null_median": round(float(np.median(null)), 4),
            "ratio": round(float(np.median(at_b) / (np.median(null) + 1e-12)), 2)}
    return res


def main(argv: list[str]) -> int:
    global W
    if "--w" in argv:  # slower scale, e.g. --w 15 compares 15 s before with 15 s after
        i = argv.index("--w")
        W = int(argv[i + 1])
        argv = argv[:i] + argv[i + 2:]
    out = []
    for a in argv:
        r = probe(Path(a))
        out.append(r)
        print(r["release"], f"{r['boundaries']} boundaries, {r['null_windows']} null windows")
        for k, v in r["features"].items():
            print(f"  {k:9} fair {v['fair_pct_vs_null_windows']:5}  biased {v['biased_pct_vs_points']:5}"
                  f"  boundary/null {v['ratio']}")
    dest = ROOT / "reports" / "experiments" / f"transition-probe-w{W}.json"
    dest.write_text(json.dumps(out, indent=2), encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
