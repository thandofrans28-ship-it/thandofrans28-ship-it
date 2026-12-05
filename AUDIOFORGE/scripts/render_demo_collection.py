"""Render the full demonstration collection, one job at a time (RAM-safe), logging to logs/demo-collection.log.

    python scripts/render_demo_collection.py            # 5 short demos, then 30/60/60/480-minute long-form
    python scripts/render_demo_collection.py --long-only
    python scripts/render_demo_collection.py --long-only --only sleep
"""
import json
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from app.core.longform import produce_longform  # noqa: E402

LOG = ROOT / "logs" / "demo-collection.log"
sys.path.insert(0, str(ROOT / "scripts"))
from verify_renders import verify  # noqa: E402

# (mode, minutes, seed, continuous ambient bed or None)
LONG = [("study", 30, 601, None), ("work", 60, 602, None), ("dining", 60, 603, None),
        ("sleep", 480, 604, "sleep_brown_rain")]


def log(msg):
    line = f"{time.strftime('%H:%M:%S')} {msg}"
    print(line, flush=True)
    with open(LOG, "a", encoding="utf-8") as f:
        f.write(line + "\n")


def main():
    LOG.parent.mkdir(exist_ok=True)
    if "--long-only" not in sys.argv:
        log("short demos: start")
        r = subprocess.run([sys.executable, str(ROOT / "scripts" / "run_experiment.py"),
                            str(ROOT / "benchmarks" / "experiments" / "demos-2026-12-05.json")],
                           cwd=ROOT, capture_output=True, text=True, encoding="utf-8", errors="replace")
        log(f"short demos: exit {r.returncode}; {r.stdout.strip().splitlines()[-1] if r.stdout.strip() else r.stderr[-300:]}")
    only = sys.argv[sys.argv.index("--only") + 1] if "--only" in sys.argv else None  # e.g. --only sleep
    for mode, minutes, seed, bed in LONG:
        if only and mode != only:
            continue
        log(f"{mode} {minutes} min: start")
        try:
            job = f"demo-long-{mode}-{minutes}min"
            m = produce_longform(mode, minutes, seed=seed, timbre="v2", progress=log, job=job, bed=bed)
            log(f"{mode} {minutes} min: " + json.dumps({k: m[k] for k in (
                "duration_s", "duration_exact", "status", "max_boundary_step_db", "realtime_factor", "peak_rss_mb")}))
            v = verify(ROOT / "releases" / job)
            log(f"{mode} {minutes} min verified: " + json.dumps({k: v.get(k) for k in (
                "duration_s", "subtype", "integrated_lufs", "true_peak_dbtp", "silent_runs", "mp3_matches_master")}
                | {"boundary_median_percentile": v.get("transitions", {}).get("median_percentile")}))
        except Exception as e:  # noqa: BLE001 - keep going with the next job, record the failure
            log(f"{mode} {minutes} min: FAILED {e!r}")
    log("collection: done")


if __name__ == "__main__":
    main()
