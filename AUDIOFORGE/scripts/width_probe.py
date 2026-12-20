"""Stereo width, L/R correlation, mono fold-down loss and width step at joins, per release."""
import json, sys
from pathlib import Path
import numpy as np
import soundfile as sf

for a in sys.argv[1:]:
    rel = Path(a)
    m = json.loads((rel / "manifest.json").read_text(encoding="utf-8"))
    x, sr = sf.read(str(sorted(rel.glob("*.flac"))[0]), dtype="float32")
    n = len(x) // sr
    L, R = x[: n * sr, 0].reshape(n, sr), x[: n * sr, 1].reshape(n, sr)
    mid, side = (L + R) / 2, (L - R) / 2
    e = lambda v: np.mean(v ** 2, axis=1) + 1e-12  # noqa: E731
    loud = 10 * np.log10(e(mid)) > -60
    corr = np.sum(L * R, axis=1) / np.sqrt(np.sum(L ** 2, axis=1) * np.sum(R ** 2, axis=1) + 1e-20)
    width = 10 * np.log10(e(side) / e(mid))
    mono_loss = 10 * np.log10(e(mid) / ((e(L) + e(R)) / 2))
    steps = []
    for b in m["boundaries_s"]:
        b = int(b)
        if 15 <= b < n - 15:
            steps.append(abs(np.median(width[b + 5:b + 15]) - np.median(width[b - 15:b - 5])))
    print(json.dumps({"release": rel.name,
                      "width_db_median": round(float(np.median(width[loud])), 2),
                      "width_db_std": round(float(np.std(width[loud])), 2),
                      "lr_corr_median": round(float(np.median(corr[loud])), 3),
                      "lr_corr_p5": round(float(np.percentile(corr[loud], 5)), 3),
                      "mono_loss_db_median": round(float(np.median(mono_loss[loud])), 2),
                      "join_width_step_db_median": round(float(np.median(steps)), 2) if steps else None,
                      "join_width_step_db_max": round(float(np.max(steps)), 2) if steps else None}), flush=True)
