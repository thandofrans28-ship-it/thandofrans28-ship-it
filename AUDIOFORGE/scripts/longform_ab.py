"""A/B of the long-form continuity rules: same mode, minutes and seeds, continuity off vs on.

Usage: python scripts/longform_ab.py MODE MINUTES SEED [SEED ...]
Renders into benchmarks/runs/longform-ab (git-ignored), checks the actual files with
verify_renders.verify, and writes reports/experiments/longform-continuity-ab.json.
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))
from app.core import longform  # noqa: E402
from verify_renders import verify  # noqa: E402


def main(argv):
    mode, minutes, seeds = argv[0], float(argv[1]), [int(s) for s in argv[2:]]
    out = ROOT / "benchmarks" / "runs" / "longform-ab"
    rows = []
    for seed in seeds:
        for cont in (False, True):
            job = f"ab-{mode}-{int(minutes)}-s{seed}-{'cont' if cont else 'base'}"
            m = longform.produce_longform(mode, minutes, seed=seed, out_root=out, mp3=False, job=job,
                                          continuity=cont, progress=lambda s: None)
            v = verify(out / "releases" / job)
            t = v.get("transitions", {})
            rows.append({"seed": seed, "continuity": cont, "gate": m["quality_gate"]["passed"],
                         "lufs": v["integrated_lufs"], "lra": v["loudness_range_lu"],
                         "silent_s": round(sum(r[1] for r in v["silent_runs"]), 1),
                         "boundary_median_percentile": t.get("median_percentile"),
                         "boundary_level_steps_db": [b["level_step_db"] for b in t.get("boundaries", [])],
                         "tempos": [mv["tempo"] for mv in m["movements"]],
                         "styles": [mv["style"] for mv in m["movements"]],
                         "realtime_factor": m["realtime_factor"], "peak_rss_mb": m["peak_rss_mb"]})
            print(json.dumps(rows[-1]), flush=True)
    dest = ROOT / "reports" / "experiments" / f"longform-continuity-ab-{mode}.json"
    dest.write_text(json.dumps(rows, indent=2), encoding="utf-8")
    print("wrote", dest)


if __name__ == "__main__":
    main(sys.argv[1:])
