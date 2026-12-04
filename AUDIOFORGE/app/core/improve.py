"""Improvement mode: bounded, measured experiments on generation settings.

One change per cycle. Stable vs experimental are run on the same fixed benchmark
briefs (same seeds), then on held-out briefs. A change is promoted only if the
benchmark improves by at least `min_score_gain` with no drop in pass rate and no
held-out regression. Every outcome is logged; the previous stable config is kept
for rollback in config/history/.

These metrics are technical (QA pass rate, gate score, retries, time). They do
not measure whether the music is enjoyable; that needs human listening.
"""
from __future__ import annotations

import copy
import json
import shutil
import time
from datetime import datetime, timezone
from pathlib import Path

from app.core.io import ROOT, dump_json
from app.core.pipeline import SCORING_VERSION, STABLE, load_settings, produce

POLICY = ROOT / "config" / "improvement-policy.json"
RESULTS = ROOT / "benchmarks" / "benchmark-results.json"
HISTORY_MD = ROOT / "reports" / "improvement-history.md"
VAULT_LOG = ROOT / "vault" / "AI Music Production Generator" / "06 - Improvement" / "Improvement Log.md"
RUNS = ROOT / "benchmarks" / "runs"


def _get(d, dotted):
    for k in dotted.split("."):
        d = d[k]
    return d


def _set(d, dotted, v):
    ks = dotted.split(".")
    for k in ks[:-1]:
        d = d[k]
    d[ks[-1]] = v


def evaluate(settings: dict, folder: str, label: str) -> dict:
    briefs = [json.loads(p.read_text(encoding="utf-8")) for p in sorted((ROOT / "benchmarks" / folder).glob("*.json"))]
    out_root = RUNS / label
    if out_root.exists():
        shutil.rmtree(out_root)
    rows = []
    for b in briefs:
        t = time.time()
        try:
            m = produce(b, settings=settings, out_root=out_root)
            cands = m.get("candidates", [])
            best = max((c["score"] for c in cands if c["passed"]), default=min((c["score"] for c in cands), default=0))
            rows.append({"id": b["id"], "passed": m["release_ready"], "score": best,
                         "candidates_rendered": len(cands), "seconds": round(time.time() - t, 2),
                         "lufs": m.get("qa", {}).get("integrated_lufs"),
                         "loop_jump": (m.get("qa", {}).get("loop") or {}).get("join_jump_ratio")})
        except Exception as e:  # noqa: BLE001
            rows.append({"id": b["id"], "passed": False, "score": 0, "error": repr(e),
                         "seconds": round(time.time() - t, 2), "candidates_rendered": 0})
    n = max(1, len(rows))
    return {"label": label, "folder": folder, "rows": rows,
            "pass_rate": round(sum(r["passed"] for r in rows) / n, 3),
            "mean_score": round(sum(r["score"] for r in rows) / n, 3),
            "mean_candidates": round(sum(r["candidates_rendered"] for r in rows) / n, 3),
            "total_seconds": round(sum(r["seconds"] for r in rows), 2)}


def _results() -> dict:
    return json.loads(RESULTS.read_text(encoding="utf-8")) if RESULTS.exists() else {"baselines": {}, "experiments": []}


def _baseline(settings, res, folder):
    key = f"{settings['version']}:{folder}:scoring-v{SCORING_VERSION}"
    if key not in res["baselines"]:
        res["baselines"][key] = evaluate(settings, folder, f"{settings['version']}-{folder}")
    return res["baselines"][key]


def next_experiment(settings, policy, res):
    cur = [e for e in res["experiments"] if e.get("scoring_version") == SCORING_VERSION]
    tried = {(e["key"], json.dumps(e["value"]), e["stable_version"]) for e in cur}
    tried_any = {(e["key"], json.dumps(e["value"])) for e in cur}
    for key, values in policy["tunable"].items():
        for v in values:
            if v == _get(settings, key):
                continue
            if (key, json.dumps(v), settings["version"]) in tried or (key, json.dumps(v)) in tried_any:
                continue
            return key, v
    return None


def run_cycles(cycles: int = 1, budget_s: float | None = None) -> dict:
    policy = json.loads(POLICY.read_text(encoding="utf-8"))
    cycles = max(0, min(cycles, policy["max_cycles_hard_cap"]))
    budget_s = budget_s or policy["default_budget_s"]
    t0 = time.time()
    res = _results()
    log = []
    from app.integrations.status import free_agents_available
    agents = free_agents_available()
    for i in range(cycles):
        if time.time() - t0 > budget_s:
            log.append({"cycle": i + 1, "stopped": "time budget exhausted"})
            break
        stable = load_settings()
        exp = next_experiment(stable, policy, res)
        if exp is None:
            log.append({"cycle": i + 1, "stopped": "no untested experiments left in policy"})
            break
        key, value = exp
        base_b = _baseline(stable, res, "briefs")
        trial = copy.deepcopy(stable)
        _set(trial, key, value)
        trial["version"] = f"{stable['version']}+{key}={value}"
        exp_b = evaluate(trial, "briefs", "experimental-briefs")
        decision, reason, exp_h, base_h = "rejected", "", None, None
        gain = exp_b["mean_score"] - base_b["mean_score"]
        if exp_b["pass_rate"] < base_b["pass_rate"]:
            reason = f"benchmark pass rate fell {base_b['pass_rate']} -> {exp_b['pass_rate']}"
        elif gain < policy["min_score_gain"]:
            reason = f"score gain {gain:+.3f} below threshold {policy['min_score_gain']}"
        else:
            base_h = _baseline(stable, res, "heldout")
            exp_h = evaluate(trial, "heldout", "experimental-heldout")
            hdrop = base_h["mean_score"] - exp_h["mean_score"]
            if exp_h["pass_rate"] < base_h["pass_rate"]:
                reason = f"held-out pass rate fell {base_h['pass_rate']} -> {exp_h['pass_rate']}"
            elif hdrop > policy["max_heldout_score_drop"]:
                reason = f"held-out score dropped {hdrop:.3f}"
            else:
                decision = "promoted"
                reason = f"benchmark score {gain:+.3f}, held-out {-hdrop:+.3f}, pass rates held"
        rec = {"utc": datetime.now(timezone.utc).isoformat(), "stable_version": stable["version"],
               "scoring_version": SCORING_VERSION, "key": key,
               "value": value, "previous": _get(stable, key), "decision": decision, "reason": reason,
               "benchmark": {"stable": _summary(base_b), "experimental": _summary(exp_b)},
               "heldout": {"stable": _summary(base_h), "experimental": _summary(exp_h)} if exp_h else None,
               "free_agent_suggestions": "none: no verified free agent route available" if not agents else agents}
        if decision == "promoted":
            n = len(list((ROOT / "config" / "history").glob("stable-*.json"))) + 1
            shutil.copy(STABLE, ROOT / "config" / "history" / f"stable-{n}.json")
            new = copy.deepcopy(stable)
            _set(new, key, value)
            new["version"] = f"stable-{n + 1}"
            dump_json(STABLE, new)
            rec["new_stable_version"] = new["version"]
            rec["rollback"] = f"copy config/history/stable-{n}.json to config/stable.json"
        res["experiments"].append(rec)
        dump_json(RESULTS, res)
        _append_history(rec)
        log.append({k: rec[k] for k in ("key", "value", "previous", "decision", "reason")})
    return {"cycles_run": len(log), "log": log, "elapsed_s": round(time.time() - t0, 1),
            "stable_version": load_settings()["version"]}


def _summary(e):
    if not e:
        return None
    return {k: e[k] for k in ("pass_rate", "mean_score", "mean_candidates", "total_seconds")}


def _append_history(rec):
    line = (f"| {rec['utc'][:16]} | {rec['stable_version']} | `{rec['key']}` {rec['previous']} → {rec['value']} | "
            f"{rec['benchmark']['stable']['mean_score']} → {rec['benchmark']['experimental']['mean_score']} | "
            f"{rec['benchmark']['stable']['pass_rate']} → {rec['benchmark']['experimental']['pass_rate']} | "
            f"**{rec['decision']}** | {rec['reason']} |\n")
    head = ("# Improvement history\n\nGenerated by `python -m app.cli improve`. Technical metrics only; "
            "musical quality needs human listening.\n\n| UTC | Base | Change | Bench score | Bench pass | Decision | Reason |\n"
            "|---|---|---|---|---|---|---|\n")
    for path in (HISTORY_MD, VAULT_LOG):
        path.parent.mkdir(parents=True, exist_ok=True)
        if not path.exists():
            path.write_text(head if path == HISTORY_MD else head.replace("# Improvement history",
                            "# Improvement Log\n\nSee also [[Benchmark Results]], [[Regression History]], [[Quality Metrics]]."),
                            encoding="utf-8")
        with open(path, "a", encoding="utf-8") as f:
            f.write(line)
