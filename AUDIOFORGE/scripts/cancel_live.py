"""Mission 4.2: live cancel tests against a running dashboard (http://127.0.0.1:8765).

Cases, one at a time (renders are sequential):
  queued      a job cancelled while another render holds the queue
  running     a music render cancelled mid-render
  longform    a long-form render cancelled inside its first movement
  late        a short noise render cancelled as late as possible (mastering / encoding window)
  recovery    a fresh job after the cancels must finish normally
After each case: the job's final state, how long the stop took, and whether the release appeared in /api/library
(it must not, unless the job had already finished). Writes logs/cancel-live-<date>.json and prints it.

    .venv\\Scripts\\python.exe scripts\\cancel_live.py
"""
import json
import time
import urllib.request
from pathlib import Path

B = "http://127.0.0.1:8765"
ROOT = Path(__file__).resolve().parents[1]


def call(path, body=None):
    req = urllib.request.Request(B + path, data=None if body is None else json.dumps(body).encode(),
                                 headers={"Content-Type": "application/json"}, method="GET" if body is None else "POST")
    return json.loads(urllib.request.urlopen(req, timeout=60).read())


def job(jid):
    return next(x for x in call("/api/jobs") if x["id"] == jid)


def wait(jid, until, timeout=900):
    t = time.time()
    while time.time() - t < timeout:
        j = job(jid)
        if until(j):
            return j
        time.sleep(0.25)
    raise TimeoutError(jid)


def library_jobs():
    return {e["job"] for e in call("/api/library")["releases"]}


def finished(j):
    return j["state"] not in ("queued", "running")


def cancel_and_time(jid):
    t0 = time.time()
    call(f"/api/jobs/{jid}/cancel", {})
    j = wait(jid, finished)
    return j, round(time.time() - t0, 2)


def record(name, j, stop_s, before):
    rel = (j.get("result") or {}).get("job")
    new = library_jobs() - before
    return {"case": name, "id": j["id"], "state": j["state"], "stage_at_end": j.get("stage"), "stop_s": stop_s,
            "error": j.get("error"), "release": rel, "new_library_entries": sorted(new),
            "ok": (j["state"] == "cancelled" and not new) or (j["state"] == "done" and name in ("late", "recovery"))}


def main():
    out = []
    stamp = time.strftime("%H%M%S")
    # queued: a blocker render runs; a second job is cancelled while it waits, then the blocker is cancelled
    before = library_jobs()
    blocker = call("/api/jobs", {"engine": "music", "style": "ambient", "duration": 90, "seed": 9101, "title": f"cancel-blocker-{stamp}"})["id"]
    wait(blocker, lambda j: j["state"] == "running")
    q = call("/api/jobs", {"engine": "noise", "preset": "brown", "duration": 5, "seed": 9102, "title": f"cancel-queued-{stamp}"})["id"]
    assert job(q)["state"] == "queued"
    j, s = cancel_and_time(q)
    out.append(record("queued", j, s, before))
    # running: cancel the blocker mid-render
    time.sleep(5)
    j, s = cancel_and_time(blocker)
    out.append(record("running", j, s, before))
    # longform: inside the first movement
    before = library_jobs()
    lf = call("/api/longform", {"mode": "work", "minutes": 5, "seed": 9103})["id"]
    wait(lf, lambda j: j["state"] == "running")
    time.sleep(15)
    j, s = cancel_and_time(lf)
    out.append(record("longform", j, s, before))
    # late: cancel once the job reports mastering or later (a cancel after packaging is allowed to lose)
    before = library_jobs()
    late = call("/api/jobs", {"engine": "noise", "preset": "pink", "duration": 30, "seed": 9104, "title": f"cancel-late-{stamp}"})["id"]
    wait(late, lambda j: finished(j) or j.get("stage") in ("mastering", "qa", "encoding", "packaging"), timeout=300)
    j, s = cancel_and_time(late)
    out.append(record("late", j, s, before) | {"note": "cancel sent at stage " + str(j.get("stage"))})
    # recovery: the queue and worker still run a normal job
    before = library_jobs()
    rec = call("/api/jobs", {"engine": "noise", "preset": "brown", "duration": 5, "seed": 9105, "title": f"cancel-recovery-{stamp}"})["id"]
    j = wait(rec, finished)
    out.append(record("recovery", j, None, before))
    path = ROOT / "logs" / f"cancel-live-{time.strftime('%Y-%m-%d')}.json"
    path.write_text(json.dumps(out, indent=1), encoding="utf-8")
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
