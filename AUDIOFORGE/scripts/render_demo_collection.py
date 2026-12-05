"""Render the full demonstration collection, one job at a time (RAM-safe), logging to logs/demo-collection.log.

    python scripts/render_demo_collection.py            # 5 short demos, then 30/60/60/480-minute long-form
    python scripts/render_demo_collection.py --long-only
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
LONG = [("study", 30, 601), ("work", 60, 602), ("dining", 60, 603), ("sleep", 480, 604)]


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
    for mode, minutes, seed in LONG:
        log(f"{mode} {minutes} min: start")
        try:
            m = produce_longform(mode, minutes, seed=seed, timbre="v2", progress=log,
                                 job=f"demo-long-{mode}-{minutes}min")
            log(f"{mode} {minutes} min: " + json.dumps({k: m[k] for k in (
                "duration_s", "duration_exact", "status", "max_boundary_step_db", "realtime_factor", "peak_rss_mb")}))
        except Exception as e:  # noqa: BLE001 - keep going with the next job, record the failure
            log(f"{mode} {minutes} min: FAILED {e!r}")
    log("collection: done")


if __name__ == "__main__":
    main()
