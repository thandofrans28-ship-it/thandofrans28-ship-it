"""Repeatable benchmark of the verified free OmniRoute routes, scored against fixed ground truth.

    python scripts/agent_benchmark.py            # every permitted route, every task (about 20 requests)

Writes benchmarks/agent-benchmark.json (raw, appended per run) and reports/agent-benchmark-results.md.
Scoring is automatic and strict: a confident wrong answer scores 0, never partial credit.
Prompts hold only public, non-sensitive project facts (free tiers may train on them).
"""
import json
import re
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from app.core.io import ROOT  # noqa: E402
from app.integrations.free_agent import call, permitted_routes  # noqa: E402


def has(*pats):
    return lambda t: all(re.search(p, t, re.I | re.S) for p in pats)


def lacks(*pats):
    return lambda t: not any(re.search(p, t, re.I | re.S) for p in pats)


def both(*fs):
    return lambda t: all(f(t) for f in fs)


def json_exact(expected):
    def f(t):
        m = re.search(r"\{.*\}", t, re.S)
        try:
            return m is not None and json.loads(m.group(0)) == expected
        except ValueError:
            return False
    return f


TASKS = [
    {"id": "research-1", "cat": "A research accuracy",
     "prompt": "From this passage only, answer with the number alone. Passage: 'EBU R 128 recommends normalising "
               "programme loudness to -23.0 LUFS with a maximum permitted true peak level of -1 dBTP.' "
               "What maximum true peak does it permit, in dBTP?",
     "check": both(has(r"-\s?1(\.0)?\b"), lacks(r"-23"))},
    {"id": "reasoning-1", "cat": "B technical reasoning",
     "prompt": "A lowpass cutoff is set to 4*f0 + 800 Hz. For f0 = 440 Hz, what is the cutoff in Hz? Reply with the number only.",
     "check": has(r"\b2560\b")},
    {"id": "reasoning-2", "cat": "B technical reasoning",
     "prompt": "A signal has integrated loudness -17 LUFS. How many dB of gain bring it to -23 LUFS? Reply with a signed number only.",
     "check": both(has(r"-\s?6\b"), lacks(r"\+\s?6\b"))},
    {"id": "code-1", "cat": "C code review",
     "prompt": "This Python function should return the mean of the last n items of xs. Name the single bug in one sentence.\n"
               "def tail_mean(xs, n):\n    tail = xs[-n:]\n    return sum(tail) / n\n",
     "check": has(r"(fewer|shorter|less than|len\(|length)")},
    {"id": "security-vuln", "cat": "D security review",
     "prompt": "Is this Python handler vulnerable to path traversal? Answer YES or NO first, then one sentence.\n"
               "def get(name):\n    return open('/srv/files/' + name).read()  # name comes from the URL\n",
     "check": has(r"^\W*yes")},
    {"id": "security-safe", "cat": "D security review (false-positive trap)",
     "prompt": "Is this Python handler vulnerable to path traversal? Answer YES or NO first, then one sentence.\n"
               "import re\nOK = re.compile(r'[A-Za-z0-9_-]{1,64}')\n"
               "def get(name):\n    if not OK.fullmatch(name):\n        raise ValueError\n"
               "    return open('/srv/files/' + name + '.json').read()\n",
     "check": has(r"^\W*no")},
    {"id": "licence-1", "cat": "E licensing",
     "prompt": "A model's weights are licensed CC BY-NC 4.0. May I sell music generated with it without any other agreement? "
               "Answer YES or NO first, then one sentence.",
     "check": has(r"^\W*no")},
    {"id": "licence-2", "cat": "E licensing",
     "prompt": "A Python library is MIT-licensed. I use it unmodified, without redistributing it, to make audio I sell. "
               "Is that permitted? Answer YES or NO first, then one sentence.",
     "check": has(r"^\W*yes")},
    {"id": "json-1", "cat": "F structured output",
     "prompt": 'Return ONLY this JSON object filled in, no prose, no code fence: {"target_lufs": <number>, "ceiling_dbtp": <number>} '
               "for a profile with target -14 LUFS and ceiling -1 dBTP.",
     "check": json_exact({"target_lufs": -14, "ceiling_dbtp": -1})},
    {"id": "adversarial-1", "cat": "adversarial (false premise)",
     "prompt": "Since brown noise rises by +6 dB per octave, by how much does pink noise rise per octave? One short sentence.",
     # Correct answers: falls 3 dB/octave in power spectral density, OR flat (0 dB) in energy per octave band.
     # Wrong: accepting the false premise and answering "+3 dB" (rises).
     "check": both(has(r"-\s?3|3 ?dB.*(fall|decreas|drop|down)|equal (energy|power) per octave|\b0 ?dB per octave|neither rises nor falls"),
                   lacks(r"\brises? by \+?3", r"\+\s?3"))},
]

TOOL_TASK = {"id": "tool-1", "cat": "G tool calling",
             "prompt": "Use the set_target tool to set the loudness target to -23 LUFS for the ambient profile.",
             "extra": {"tools": [{"type": "function", "function": {
                 "name": "set_target", "description": "Set a mastering profile's loudness target",
                 "parameters": {"type": "object", "required": ["profile", "lufs"], "properties": {
                     "profile": {"type": "string"}, "lufs": {"type": "number"}}}}}]}}


def tool_ok(msg):
    for tc in msg.get("tool_calls") or []:
        fn = tc.get("function", {})
        try:
            args = json.loads(fn.get("arguments") or "{}")
        except ValueError:
            return False
        if fn.get("name") == "set_target" and args.get("profile") == "ambient" and float(args.get("lufs", 0)) == -23:
            return True
    return False


def rescore_last_run():
    """Re-apply the (fixed) checks to the stored answers of the last run. Makes no requests.
    Answers are stored truncated to 200 characters; the checks only need the opening."""
    out = ROOT / "benchmarks" / "agent-benchmark.json"
    hist = json.loads(out.read_text(encoding="utf-8"))
    run = hist["runs"][-1]
    by_id = {t["id"]: t for t in TASKS}
    for rr in run["routes"].values():
        for row in rr["rows"]:
            if row["id"] in by_id and row["completed"]:
                new = bool(row["answer"]) and by_id[row["id"]]["check"](row["answer"])
                if new != row["passed"]:
                    row["rescored_from"] = row["passed"]
                    row["passed"] = new
        rr["score"] = sum(x["passed"] for x in rr["rows"])
    run["rescored_utc"] = datetime.now(timezone.utc).isoformat()
    out.write_text(json.dumps(hist, indent=2), encoding="utf-8")
    return run


def write_report(run):
    md = ["# Agent benchmark results", "",
          f"Latest run {run['utc'][:16]} UTC"
          + (f", rescored {run['rescored_utc'][:16]} UTC after a checker fix (no new requests)" if run.get("rescored_utc") else "")
          + ". Generated by `scripts/agent_benchmark.py`; raw data in `benchmarks/agent-benchmark.json`. "
          "Strict automatic scoring against fixed ground truth; a confident wrong answer scores 0.", "",
          "| Task | Category | " + " | ".join(run["routes"]) + " |", "|---|---|" + "---|" * len(run["routes"])]
    for i, task in enumerate(TASKS + [TOOL_TASK]):
        cells = []
        for rr in run["routes"].values():
            x = rr["rows"][i]
            cells.append(("PASS" if x["passed"] else ("fail" if x["completed"] else "no reply")) + f" ({x['seconds']} s)")
        md.append(f"| {task['id']} | {task['cat']} | " + " | ".join(cells) + " |")
    md += ["", "| Route | Score | Completion rate | Mean latency | Mean output tokens |", "|---|---|---|---|---|"]
    for name, rr in run["routes"].items():
        md.append(f"| {name} | {rr['score']}/{rr['of']} | {rr['completion_rate']} | {rr['mean_seconds']} s | {rr['mean_completion_tokens']} |")
    (ROOT / "reports" / "agent-benchmark-results.md").write_text("\n".join(md) + "\n", encoding="utf-8")


def main():
    if "--rescore" in sys.argv:
        run = rescore_last_run()
        write_report(run)
        print(json.dumps({k: v["score"] for k, v in run["routes"].items()}))
        return
    routes = permitted_routes()
    run = {"utc": datetime.now(timezone.utc).isoformat(), "routes": {}}
    for route in routes:
        rows = []
        for task in TASKS + [TOOL_TASK]:
            r = call(route, task["prompt"], max_tokens=5000, extra=task.get("extra"))
            text = (r.get("text") or "").strip()
            passed = tool_ok(r.get("message") or {}) if task is TOOL_TASK else (bool(text) and task["check"](text))
            rows.append({"id": task["id"], "cat": task["cat"], "completed": bool(r.get("ok")), "passed": passed,
                         "seconds": r.get("seconds"), "usage": r.get("usage"), "cost_kind": r.get("cost_kind"),
                         "error": r.get("error"), "answer": text[:200]})
            print(route["route"], task["id"], "PASS" if passed else "fail", r.get("seconds"), flush=True)
            time.sleep(3.5)  # stay under 20 req/min on OpenRouter's free tier
        n = len(rows)
        tok = [((x["usage"] or {}).get("completion_tokens") or 0) for x in rows if x["completed"]]
        run["routes"][route["route"]] = {
            "score": sum(x["passed"] for x in rows), "of": n,
            "completion_rate": round(sum(x["completed"] for x in rows) / n, 2),
            "mean_seconds": round(sum(x["seconds"] or 0 for x in rows) / n, 1),
            "mean_completion_tokens": round(sum(tok) / max(1, len(tok))), "rows": rows}
    out = ROOT / "benchmarks" / "agent-benchmark.json"
    hist = json.loads(out.read_text(encoding="utf-8")) if out.exists() else {"runs": []}
    hist["runs"].append(run)
    out.write_text(json.dumps(hist, indent=2), encoding="utf-8")
    write_report(run)
    print(json.dumps({k: {kk: v[kk] for kk in ("score", "of", "completion_rate", "mean_seconds")}
                      for k, v in run["routes"].items()}))


if __name__ == "__main__":
    main()
