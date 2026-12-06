"""Persistent job registry shared by the CLI, scripts and the dashboard.

Each job is one JSON file in logs/jobs/ (git-ignored), rewritten atomically on every change, so any
process can list every job, see real progress and request cancellation. A job whose state says
"running" but whose process no longer exists is reported as "died", never as running.

Heavy jobs (renders) take a single-machine lock: a second heavy job is refused while one is alive, and
none starts with less than MIN_HEADROOM_GB of memory headroom. Set AUDIOFORGE_ALLOW_PARALLEL=1 to override both.

Headroom is what a new allocation can actually get. On Windows that is the remaining commit charge
(RAM + page file): a process fails when commit runs out, while low *physical* RAM only means paging.
On the laptop (2026-12-06) idle physical RAM was 0.7-0.9 GB, yet renders completed; commit headroom
was 7.6 GB. On Linux it is MemAvailable. Physical free RAM is still reported, as information.
"""
from __future__ import annotations

import contextlib
import ctypes
import json
import os
import re
import shutil
import sys
import time
from pathlib import Path

from app.core.io import ROOT

JOBS_DIR = ROOT / "logs" / "jobs"
MIN_HEADROOM_GB = 3.0  # 2x the largest measured render peak (1.57 GB RSS, 20-min A/B renders, 2026-12-06)
KEEP_PROGRESS = 50
JOB_ID = re.compile(r"\d{8}-\d{6}-\d+-[a-z-]+(?:-\d+)?")


class Busy(RuntimeError):
    """Refused to start a heavy job (another is running, or RAM is low)."""


class CancelFlag:
    """threading.Event-like view of a job's cancel request (what produce_longform polls)."""

    def __init__(self, job: dict):
        self.path = JOBS_DIR / f"{job['id']}.cancel"

    def is_set(self) -> bool:
        return self.path.exists()


def memory_gb() -> dict:
    """{"free_ram": physical available, "headroom": what a new render can allocate} in GB (None if unknown)."""
    if sys.platform == "win32":
        class MS(ctypes.Structure):
            _fields_ = [("dwLength", ctypes.c_ulong), ("dwMemoryLoad", ctypes.c_ulong),
                        ("ullTotalPhys", ctypes.c_ulonglong), ("ullAvailPhys", ctypes.c_ulonglong),
                        ("ullTotalPageFile", ctypes.c_ulonglong), ("ullAvailPageFile", ctypes.c_ulonglong),
                        ("ullTotalVirtual", ctypes.c_ulonglong), ("ullAvailVirtual", ctypes.c_ulonglong),
                        ("ullAvailExtendedVirtual", ctypes.c_ulonglong)]
        m = MS()
        m.dwLength = ctypes.sizeof(MS)
        if ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(m)):
            return {"free_ram": m.ullAvailPhys / 2**30, "headroom": m.ullAvailPageFile / 2**30}
        return {"free_ram": None, "headroom": None}
    try:
        for line in Path("/proc/meminfo").read_text().splitlines():
            if line.startswith("MemAvailable:"):
                gb = int(line.split()[1]) / 2**20
                return {"free_ram": gb, "headroom": gb}
    except OSError:
        pass
    return {"free_ram": None, "headroom": None}


def pid_alive(pid: int) -> bool:
    if sys.platform == "win32":
        h = ctypes.windll.kernel32.OpenProcess(0x1000, False, pid)  # PROCESS_QUERY_LIMITED_INFORMATION
        if not h:
            return False
        code = ctypes.c_ulong()
        ok = ctypes.windll.kernel32.GetExitCodeProcess(h, ctypes.byref(code))
        ctypes.windll.kernel32.CloseHandle(h)
        return bool(ok) and code.value == 259  # STILL_ACTIVE
    try:
        os.kill(pid, 0)
    except ProcessLookupError:
        return False
    except PermissionError:
        return True
    return True


def resources() -> dict:
    d = shutil.disk_usage(ROOT)
    m = memory_gb()
    r2 = lambda v: round(v, 2) if v is not None else None  # noqa: E731
    return {"free_ram_gb": r2(m["free_ram"]), "memory_headroom_gb": r2(m["headroom"]),
            "min_headroom_gb_for_render": MIN_HEADROOM_GB, "disk_free_gb": round(d.free / 2**30, 1)}


def _write(job: dict) -> None:
    JOBS_DIR.mkdir(parents=True, exist_ok=True)
    p = JOBS_DIR / f"{job['id']}.json"
    tmp = p.with_suffix(".tmp")
    tmp.write_text(json.dumps(job, indent=1, default=str), encoding="utf-8")
    os.replace(tmp, p)


def _effective(job: dict) -> dict:
    if job.get("state") == "running" and not pid_alive(int(job.get("pid", -1))):
        return job | {"state": "died", "error": job.get("error") or "process ended without finishing the job"}
    return job


def list_jobs(limit: int = 50) -> list[dict]:
    if not JOBS_DIR.exists():
        return []
    out = []
    for p in sorted(JOBS_DIR.glob("*.json"), key=lambda q: q.stat().st_mtime, reverse=True)[:limit]:
        try:
            j = _effective(json.loads(p.read_text(encoding="utf-8")))
        except (OSError, ValueError):
            continue
        j["cancel_requested"] = (JOBS_DIR / f"{j['id']}.cancel").exists()
        out.append(j)
    return out


def running_heavy() -> list[dict]:
    return [j for j in list_jobs(200) if j["state"] == "running" and j.get("heavy")]


def start(kind: str, args: dict, heavy: bool = True, title: str | None = None) -> dict:
    """Register a job for this process. Raises Busy if it would overload the machine."""
    if heavy and os.environ.get("AUDIOFORGE_ALLOW_PARALLEL") != "1":
        # ponytail: check-then-write, so two processes starting in the same instant can both pass;
        # an atomic lock file would close that window if it ever matters
        busy = running_heavy()
        if busy:
            raise Busy(f"heavy job {busy[0]['id']} ({busy[0]['kind']}) is still running; one render at a time")
        head = memory_gb()["headroom"]
        if head is not None and head < MIN_HEADROOM_GB:
            raise Busy(f"only {head:.2f} GB memory headroom (< {MIN_HEADROOM_GB} GB); not starting a render")
    now = time.time()
    base = time.strftime("%Y%m%d-%H%M%S", time.localtime(now)) + f"-{os.getpid()}-{kind}"
    jid, n = base, 1
    while (JOBS_DIR / f"{jid}.json").exists():  # same process, same second, same kind
        n += 1
        jid = f"{base}-{n}"
    job = {"id": jid,
           "kind": kind, "title": title or kind, "args": args, "heavy": heavy, "pid": os.getpid(),
           "state": "running", "started": now, "updated": now, "progress": [], "outputs": []}
    _write(job)
    return job


def progress(job: dict, msg: str) -> None:
    job["progress"] = (job["progress"] + [f"{time.strftime('%H:%M:%S')} {msg}"])[-KEEP_PROGRESS:]
    job["updated"] = time.time()
    _write(job)


def finish(job: dict, state: str, **fields) -> None:
    job.update(fields, state=state, finished=time.time(), updated=time.time())
    _write(job)


def request_cancel(job_id: str) -> bool:
    if not JOB_ID.fullmatch(job_id) or not (JOBS_DIR / f"{job_id}.json").exists():
        return False
    (JOBS_DIR / f"{job_id}.cancel").touch()
    return True


@contextlib.contextmanager
def run(kind: str, args: dict, heavy: bool = True, title: str | None = None):
    """with run("longform", {...}) as job: ... ; records done / cancelled / failed even on exceptions."""
    job = start(kind, args, heavy, title)
    try:
        yield job
    except BaseException as e:
        cancelled = type(e).__name__ in ("LongformCancelled", "KeyboardInterrupt")
        finish(job, "cancelled" if cancelled else "failed", error=repr(e))
        raise
    else:
        if job["state"] == "running":
            finish(job, "done")
