"""Is a loop's join ratio unusual, or what any cut through the same audio would score?

The QA gate (analysis.loop_continuity) compares the wrap-around step with the 99th percentile of steps in
two 50 ms windows. This script computes the same ratio at the real join and at N random interior cut points
of the same file (the null distribution), and reports the join's percentile in that null.

    .venv\\Scripts\\python.exe scripts\\loop_join_null.py FILE.wav [N]
"""
import json
import sys
from pathlib import Path

import numpy as np
import soundfile as sf

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from app.audio.analysis import loop_continuity  # noqa: E402


def main(path, n=500, seed=0):
    x, sr = sf.read(path, always_2d=True)
    w = int(0.05 * sr)  # same window as analysis.analyze
    join = loop_continuity(x[-w:], x[:w])
    rng = np.random.default_rng(seed)
    cuts = rng.integers(w, len(x) - w, n)
    null = np.array([loop_continuity(x[c - w:c], x[c:c + w])["join_jump_ratio"] for c in cuts])
    out = {"file": str(path), "join_ratio": join["join_jump_ratio"], "join_level_step_db": join["level_step_db"],
           "null_median": round(float(np.median(null)), 3), "null_p95": round(float(np.percentile(null, 95)), 3),
           "null_max": round(float(null.max()), 3), "null_share_at_or_above_join": round(float((null >= join["join_jump_ratio"]).mean()), 3),
           "null_share_over_gate_1.5": round(float((null > 1.5).mean()), 4)}
    print(json.dumps(out, indent=1))
    return out


if __name__ == "__main__":
    main(sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 500)
