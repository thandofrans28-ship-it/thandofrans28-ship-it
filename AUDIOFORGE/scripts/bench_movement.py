"""Mission 4.3: whole long-form movement, before and after the 7 Dec `_additive` change.

Renders the same planned movement twice in this process: once with the current `synth._additive`
(complex rotation) and once with the original per-harmonic sine loop restored by monkeypatch. Reports wall
time, peak-normalised max difference and whether the outputs are the same to 1e-9. Heavy: run alone.

    .venv\\Scripts\\python.exe scripts\\bench_movement.py [mode] [seed] [seconds]
"""
import json
import sys
import time
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from app.composers import synth  # noqa: E402
from app.core import dsp, longform  # noqa: E402


def additive_sin(f, n, sr, harmonics, tilt, phase_rng=None):
    """The pre-7 Dec implementation (commit 187672a^), kept here only as the benchmark baseline."""
    t = np.arange(n) / sr
    kmax = int(min(harmonics, (sr / 2 - 200) // f)) if f > 0 else 1
    out = np.zeros(n)
    for k in range(1, max(kmax, 1) + 1):
        ph = phase_rng.uniform(0, dsp.TWO_PI) if phase_rng is not None else 0.0
        out += np.sin(dsp.TWO_PI * f * k * t + ph) / k ** tilt
    return out


def main(mode="study", seed=33, seconds=200.0):
    mv = longform.plan_movement(mode, seed, 0, None, seconds, continuity=True, last=False, harmony="fresh")
    runs = {}
    for name, fn in (("rotation (current)", synth._additive), ("sin loop (before)", additive_sin)):
        orig = synth._additive
        synth._additive = fn
        try:
            t = time.perf_counter()
            runs[name] = (longform.render_movement(mode, mv, "v1"), time.perf_counter() - t)
        finally:
            synth._additive = orig
    (a, ta), (b, tb) = runs.values()
    diff = float(np.max(np.abs(a - b)) / max(np.max(np.abs(b)), 1e-12))
    out = {"mode": mode, "seed": seed, "planned_s": seconds, "rendered_s": round(len(a) / longform.SR, 1),
           "after_s": round(ta, 1), "before_s": round(tb, 1), "speedup": round(tb / ta, 2),
           "max_rel_diff": diff, "identical_to_1e-9": diff < 1e-9}
    print(json.dumps(out, indent=1))
    return out


if __name__ == "__main__":
    a = sys.argv[1:]
    main(a[0] if a else "study", int(a[1]) if len(a) > 1 else 33, float(a[2]) if len(a) > 2 else 200.0)
