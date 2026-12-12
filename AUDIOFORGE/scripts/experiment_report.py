"""Regenerate the harmony / variety / width tables from the saved experiment data (no audio needed).

    python scripts/experiment_report.py > reports/experiments/harmony-variety-tables.md

Join scores: transition-ab-MODE.json (median over seeds of the fair percentile, 15 s scale).
Variety: variety-*.jsonl. Width: width-*.jsonl. Every number in the consolidated report comes from here.
"""
import json
from collections import defaultdict
from pathlib import Path

import numpy as np

EXP = Path(__file__).resolve().parents[1] / "reports" / "experiments"
VARIETY = [("chord_sets_unique", "symbolic", "distinct chords"),
           ("chord_transition_diversity", "symbolic", "chord-transition diversity"),
           ("new_melody_4grams_per_min_last_third", "symbolic", "new melody 4-grams/min, last third"),
           ("instrumentation_changes_per_10min", "symbolic", "instrumentation changes / 10 min"),
           ("bar_repetition_share", "symbolic", "bar repetition share"),
           ("dynamics_std_db_30s", "acoustic", "dynamics std dB (30 s)"),
           ("texture_centroid_std_oct_30s", "acoustic", "texture centroid std (oct)"),
           ("chroma_repeat_share_cos_0p98", "acoustic", "harmony repeat share (vs >= 2 min earlier)")]


def med(xs):
    return round(float(np.median(xs)), 3) if xs else None


def joins():
    out = []
    for p in sorted(EXP.glob("transition-ab-*.json")):
        mode = p.stem.removeprefix("transition-ab-")
        rows = json.loads(p.read_text(encoding="utf-8-sig"))
        g = defaultdict(list)
        for r in rows:
            g[r["variant"]].append(r)
        out.append(f"\n### {mode}\n\n| variant | seeds | gates pass | LRA LU | join combined (15 s) | join chroma (15 s) | join width (15 s) | join combined (3 s) |\n|---|---|---|---|---|---|---|---|")
        for v, rs in g.items():
            out.append(f"| {v} | {len(rs)} | {sum(r['gate'] for r in rs)}/{len(rs)} | {min(r['lra'] for r in rs)} to {max(r['lra'] for r in rs)} | "
                       f"{med([r['w15']['combined'] for r in rs])} | {med([r['w15']['chroma'] for r in rs])} | "
                       f"{med([r['w15']['width'] for r in rs])} | {med([r['w3']['combined'] for r in rs])} |")
    return out


def variety():
    g = defaultdict(list)
    for p in sorted(EXP.glob("variety-*.jsonl")):
        for line in p.read_text(encoding="utf-8-sig").splitlines():
            if line.startswith("{"):
                r = json.loads(line)
                _, mode, _, _, var = r["release"].split("-", 4)
                g[(mode, var)].append(r)
    out = []
    for mode in sorted({m for m, _ in g}):
        vs = [v for m, v in g if m == mode]
        out.append(f"\n### {mode}\n\n| metric | " + " | ".join(f"{v} (n={len(g[(mode, v)])})" for v in vs) + " |\n|---|" + "---|" * len(vs))
        for key, src, label in VARIETY:
            out.append(f"| {label} | " + " | ".join(str(med([r[src][key] for r in g[(mode, v)]])) for v in vs) + " |")
    return out


def width():
    g = defaultdict(list)
    for p in sorted(EXP.glob("width-*.jsonl")):
        for line in p.read_text(encoding="utf-8-sig").splitlines():
            if line.startswith("{"):
                r = json.loads(line)
                _, mode, _, _, var = r["release"].split("-", 4)
                g[(mode, var)].append(r)
    out = ["\n| mode | variant | join width step median dB (range) | join width step max dB (range) | median width dB (range) | L/R corr | mono loss dB |\n|---|---|---|---|---|---|---|"]
    rng = lambda rs, k: f"{min(r[k] for r in rs)} to {max(r[k] for r in rs)}"  # noqa: E731
    for (m, v), rs in g.items():
        out.append(f"| {m} | {v} | {rng(rs, 'join_width_step_db_median')} | {rng(rs, 'join_width_step_db_max')} | "
                   f"{rng(rs, 'width_db_median')} | {rng(rs, 'lr_corr_median')} | {rng(rs, 'mono_loss_db_median')} |")
    return out


if __name__ == "__main__":
    print("## Join continuity (fair percentile; 50 = no more abrupt than elsewhere)")
    print("\n".join(joins()))
    print("\n## Musical variety (medians over seeds)")
    print("\n".join(variety()))
    print("\n## Stereo width")
    print("\n".join(width()))
