"""Transition A/B: same mode, minutes and seeds, one long-form option changed at a time.

Usage: python scripts/transition_ab.py MODE MINUTES VARIANT[,VARIANT...] SEED [SEED ...]
Variants: base (current defaults), carry, carry70 (harmony carry-over), more in VARIANTS.
Renders v1 timbre into benchmarks/runs/transition-ab (git-ignored), then measures the actual files
with transition_probe (fair null: boundary windows vs windows away from boundaries, 3 s and 15 s scales)
and verify_renders. Writes reports/experiments/transition-ab-MODE.json.
"""
import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))
from app.core import jobs, longform  # noqa: E402
import transition_probe as tp  # noqa: E402
from verify_renders import verify  # noqa: E402

VARIANTS = {"base": {}, "carry": {"harmony": "carry"}, "carry70": {"harmony": "carry70"},
            "carryhold": {"harmony": "carryhold"},
            **{v: {"harmony": v} for v in ("hold_voicing", "hold_develop", "hold_develop_inner", "hold_modulate",
                                           "hold_bsection")},
            "hold_bsection_width": {"harmony": "hold_bsection", "width_glide": True},
            "width": {"width_glide": True}, "carryhold_width": {"harmony": "carryhold", "width_glide": True}}
FEATS = ("combined", "level", "centroid", "low", "width", "chroma")


def main(argv):
    mode, minutes, variants, seeds = argv[0], float(argv[1]), argv[2].split(","), [int(s) for s in argv[3:]]
    out = ROOT / "benchmarks" / "runs" / "transition-ab"
    dest = ROOT / "reports" / "experiments" / f"transition-ab-{mode}.json"
    rows = json.loads(dest.read_text(encoding="utf-8")) if dest.exists() else []
    for seed in seeds:
        for var in variants:
            job = f"tab-{mode}-{int(minutes)}-s{seed}-{var}"
            rel = out / "releases" / job
            if not (rel / "manifest.json").exists():
                with jobs.run("transition-ab", {"mode": mode, "minutes": minutes, "seed": seed, "variant": var},
                              title=job) as j:
                    longform.produce_longform(mode, minutes, seed=seed, out_root=out, mp3=False, job=job,
                                              progress=lambda s: jobs.progress(j, s), cancel=jobs.CancelFlag(j),
                                              **VARIANTS[var])
                    j["outputs"] = [str(rel)]
            m = json.loads((rel / "manifest.json").read_text(encoding="utf-8"))
            v = verify(rel)
            row = {"seed": seed, "variant": var, "gate": m["quality_gate"]["passed"],
                   "lufs": v["integrated_lufs"], "lra": v["loudness_range_lu"],
                   "silent_s": round(sum(r[1] for r in v["silent_runs"]), 1),
                   "realtime_factor": m["realtime_factor"], "boundaries": len(m["boundaries_s"])}
            for w in (3, 15):
                tp.W = w
                p = tp.probe(rel)["features"]
                row[f"w{w}"] = {k: p[k]["fair_pct_vs_null_windows"] for k in FEATS}
            rows = [r for r in rows if not (r["seed"] == seed and r["variant"] == var and r.get("minutes") == minutes)]
            rows.append(row | {"minutes": minutes})
            print(json.dumps(row), flush=True)
            dest.write_text(json.dumps(rows, indent=2), encoding="utf-8")
    for var in variants:  # median over seeds, per feature
        sel = [r for r in rows if r["variant"] == var and r["minutes"] == minutes and r["seed"] in seeds]
        for w in (3, 15):
            print(var, f"w{w}", {k: round(float(np.median([r[f'w{w}'][k] for r in sel])), 1) for k in FEATS})


if __name__ == "__main__":
    main(sys.argv[1:])
