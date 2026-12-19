"""AUDIOFORGE command line. Every core feature is reachable here without the dashboard.

    python -m app.cli produce --engine ambient --preset ocean_shore --duration 120 --seed 7
    python -m app.cli produce --brief benchmarks/briefs/ambient-rain.json
    python -m app.cli qa path/to/file.wav --profile ambient
    python -m app.cli demo                  # the five acceptance outputs
    python -m app.cli improve --cycles 2    # bounded improvement mode
    python -m app.cli status                # zero-cost and system-health report
    python -m app.cli dashboard / stop
    python -m app.cli approve JOB | reject JOB --reason "..."
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from app.core.io import ROOT


def _print(obj):
    print(json.dumps(obj, indent=2, default=str))


def cmd_produce(a):
    from app.core.pipeline import produce
    if a.brief:
        brief = json.loads(Path(a.brief).read_text(encoding="utf-8"))
    else:
        brief = {"engine": a.engine, "duration": a.duration, "seed": a.seed, "variations": a.variations,
                 "loop": a.loop, "video": not a.no_video}
        if a.preset:
            brief["preset"] = a.preset
        if a.style:
            brief["style"] = a.style
        if a.title:
            brief["title"] = a.title
    from app.core import jobs
    with jobs.run("produce", brief, title=brief.get("title") or f"{brief.get('engine')} {brief.get('style') or brief.get('preset') or ''}") as job:
        m = produce(brief, progress=lambda s: (print("  ..", s, file=sys.stderr), jobs.progress(job, s)),
                    cancel=jobs.CancelFlag(job), stage=lambda n, f=None: jobs.stage(job, n, f))
        job["outputs"] = [str(ROOT / "releases" / m["job"])]
    out = {k: m.get(k) for k in ("job", "title", "status", "release_ready", "files", "elapsed_s")}
    if "quality_gate" in m:
        out["quality_gate"] = m["quality_gate"]
        out["loudness_lufs"] = m["qa"]["integrated_lufs"]
        out["true_peak_dbtp"] = m["qa"]["true_peak_dbtp"]
    if "assets" in m:
        out["assets"] = [{k: x.get(k) for k in ("asset", "file", "passed")} for x in m["assets"]]
    out["release_dir"] = str(ROOT / "releases" / m["job"])
    _print(out)
    return 0 if m["release_ready"] else 2


def cmd_longform(a):
    from app.core import jobs
    from app.core.longform import produce_longform
    args = {"mode": a.mode, "minutes": a.minutes, "seed": a.seed, "timbre": a.timbre, "bed": a.bed}
    with jobs.run("longform", args, title=f"{a.mode} {a.minutes:g} min s{a.seed}") as job:
        def prog(s):
            print("  ..", s, file=sys.stderr, flush=True)
            jobs.progress(job, s)
        m = produce_longform(a.mode, a.minutes, a.seed, a.timbre, mp3=not a.no_mp3, bed=a.bed,
                             progress=prog, cancel=jobs.CancelFlag(job), stage=lambda n, f=None: jobs.stage(job, n, f))
        job["outputs"] = [str(ROOT / "releases" / m["job"])]
    _print({k: m[k] for k in ("job", "mode", "duration_s", "duration_exact", "status", "release_ready",
                              "max_boundary_step_db", "realtime_factor", "peak_rss_mb", "files")}
           | {"release_dir": str(ROOT / "releases" / m["job"])})
    return 0 if m["release_ready"] else 2


def cmd_qa(a):
    from app.audio.analysis import analyse
    from app.mastering.master import quality_gate
    r = analyse(Path(a.file), loop=a.loop, ignore_head_s=a.ignore_head, ignore_tail_s=a.ignore_tail)
    _print({"report": r, "gate": quality_gate(r, a.profile, a.transients)})


def cmd_demo(a):
    from app.core.pipeline import produce
    briefs = json.loads((ROOT / "benchmarks" / "acceptance.json").read_text(encoding="utf-8"))["briefs"]
    from app.core import jobs
    results = []
    with jobs.run("demo", {"briefs": [b["id"] for b in briefs]}, title="acceptance demos") as job:
        for b in briefs:
            print(f"== {b['id']}", file=sys.stderr)
            jobs.progress(job, f"brief {b['id']}")
            m = produce(b, progress=(lambda s: print("  ..", s, file=sys.stderr)), cancel=jobs.CancelFlag(job))
            results.append({"id": b["id"], "status": m["status"], "release_ready": m["release_ready"],
                            "dir": f"releases/{m['job']}"})
            job["outputs"].append(f"releases/{m['job']}")
    _print(results)
    return 0 if all(r["release_ready"] for r in results) else 2


def cmd_improve(a):
    from app.core.improve import run_cycles
    _print(run_cycles(a.cycles, a.budget_s))


def cmd_status(a):
    from app.integrations.status import report
    _print(report())


def cmd_jobs(a):
    from app.core import jobs
    if a.cancel:
        _print({"id": a.cancel, "cancel_requested": jobs.request_cancel(a.cancel)})
        return
    _print({"resources": jobs.resources(),
            "jobs": [{k: j.get(k) for k in ("id", "title", "state", "stage", "fraction", "pid", "process",
                                            "cancel_requested", "outputs")}
                     | {"last": (j.get("progress") or [""])[-1], "error": j.get("error")} for j in jobs.list_jobs(a.limit)]})


def cmd_list(a):
    rows = []
    for m in sorted((ROOT / "releases").glob("*/manifest.json")):
        d = json.loads(m.read_text(encoding="utf-8"))
        rows.append({"job": d["job"], "title": d.get("title"), "engine": d["engine"], "status": d["status"],
                     "approved": d.get("approved_by_human", False)})
    _print(rows)


def _set_approval(job: str, approved: bool, reason: str | None):
    from datetime import datetime, timezone
    p = ROOT / "releases" / job / "manifest.json"
    d = json.loads(p.read_text(encoding="utf-8"))
    if approved and not d["release_ready"]:
        raise SystemExit(f"{job} is not release-ready (QA or rights failed); it cannot be approved")
    d["approved_by_human"] = approved
    d["status"] = "APPROVED_BY_HUMAN" if approved else "REJECTED_BY_HUMAN"
    d.setdefault("review_log", []).append({"approved": approved, "reason": reason,
                                           "utc": datetime.now(timezone.utc).isoformat()})
    p.write_text(json.dumps(d, indent=2, default=str), encoding="utf-8")
    return {"job": job, "status": d["status"]}


def cmd_approve(a):
    _print(_set_approval(a.job, True, a.reason))


def cmd_reject(a):
    _print(_set_approval(a.job, False, a.reason))


def cmd_dashboard(a):
    from app.dashboard.server import serve
    serve(a.port)


def cmd_stop(a):
    from app.dashboard.server import stop
    _print(stop())


def main(argv=None):
    ap = argparse.ArgumentParser(prog="audioforge")
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("produce", help="run the full pipeline for one brief")
    p.add_argument("--brief")
    p.add_argument("--engine", choices=["music", "ambient", "sleep", "noise", "game"], default="ambient")
    p.add_argument("--preset")
    p.add_argument("--style")
    p.add_argument("--title")
    p.add_argument("--duration", type=float, default=60)
    p.add_argument("--seed", type=int, default=1)
    p.add_argument("--variations", type=int, default=3)
    p.add_argument("--loop", action="store_true")
    p.add_argument("--no-video", action="store_true")
    p.set_defaults(fn=cmd_produce)
    p = sub.add_parser("longform", help="hours of sleep/study/work/dining music, streamed to FLAC")
    p.add_argument("--mode", choices=["sleep", "study", "work", "dining"], required=True)
    p.add_argument("--minutes", type=float, required=True)
    p.add_argument("--seed", type=int, default=1)
    p.add_argument("--timbre", choices=["v1", "v2"], default="v1")
    p.add_argument("--no-mp3", action="store_true")
    p.add_argument("--bed", help="continuous ambient bed under the music: a sleep or noise preset, e.g. brown")
    p.set_defaults(fn=cmd_longform)
    p = sub.add_parser("qa", help="analyse any WAV against a mastering profile")
    p.add_argument("file")
    p.add_argument("--profile", default="ambient")
    p.add_argument("--loop", action="store_true")
    p.add_argument("--transients", action="store_true", help="clicks are intentional (fire, rain)")
    p.add_argument("--ignore-head", type=float, default=0.0)
    p.add_argument("--ignore-tail", type=float, default=0.0)
    p.set_defaults(fn=cmd_qa)
    sub.add_parser("demo", help="produce the five acceptance outputs").set_defaults(fn=cmd_demo)
    p = sub.add_parser("improve", help="bounded improvement cycle")
    p.add_argument("--cycles", type=int, default=1)
    p.add_argument("--budget-s", type=float, default=900)
    p.set_defaults(fn=cmd_improve)
    sub.add_parser("status", help="zero-cost and health report").set_defaults(fn=cmd_status)
    sub.add_parser("list", help="list release packages").set_defaults(fn=cmd_list)
    p = sub.add_parser("jobs", help="every registered job (CLI, scripts, dashboard) with real state, plus RAM/disk")
    p.add_argument("--limit", type=int, default=20)
    p.add_argument("--cancel", metavar="JOB_ID", help="cancel a queued or running job (renders stop at the next check)")
    p.set_defaults(fn=cmd_jobs)
    for name, fn in (("approve", cmd_approve), ("reject", cmd_reject)):
        p = sub.add_parser(name)
        p.add_argument("job")
        p.add_argument("--reason")
        p.set_defaults(fn=fn)
    p = sub.add_parser("dashboard", help="start the local dashboard (127.0.0.1)")
    p.add_argument("--port", type=int, default=8765)
    p.set_defaults(fn=cmd_dashboard)
    sub.add_parser("stop", help="stop the dashboard and any job it runs").set_defaults(fn=cmd_stop)
    a = ap.parse_args(argv)
    from app.core.jobs import Busy, Cancelled
    try:
        return a.fn(a) or 0
    except Busy as e:
        print(f"not started: {e}. See `python -m app.cli jobs`.", file=sys.stderr)
        return 3
    except Cancelled as e:
        print(f"cancelled: {e}. No release was marked ready.", file=sys.stderr)
        return 4


if __name__ == "__main__":
    sys.exit(main())
