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


STAGES = ("initialising", "rendering", "mastering", "qa", "encoding", "packaging")


class Busy(RuntimeError):
    """Refused to start a heavy job (another is running, or RAM is low)."""


class Cancelled(RuntimeError):
    """A job stopped because its cancel flag was set. Partial work is never marked as a release."""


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


def proc_stats(pid: int) -> dict | None:
    """Real resident memory (MB) and CPU time (s) of a live process; None if it cannot be read."""
    if sys.platform == "win32":
        class PMC(ctypes.Structure):
            _fields_ = [("cb", ctypes.c_ulong), ("PageFaultCount", ctypes.c_ulong)] + \
                       [(n, ctypes.c_size_t) for n in ("PeakWorkingSetSize", "WorkingSetSize", "QuotaPeakPagedPoolUsage",
                                                         "QuotaPagedPoolUsage", "QuotaPeakNonPagedPoolUsage",
                                                         "QuotaNonPagedPoolUsage", "PagefileUsage", "PeakPagefileUsage")]
        k32 = ctypes.windll.kernel32
        h = k32.OpenProcess(0x1000 | 0x0010, False, pid)  # QUERY_LIMITED_INFORMATION | VM_READ
        if not h:
            return None
        try:
            pmc = PMC()
            pmc.cb = ctypes.sizeof(PMC)
            ft = [ctypes.c_ulonglong() for _ in range(4)]
            ok_t = k32.GetProcessTimes(h, *[ctypes.byref(f) for f in ft])
            ok_m = ctypes.windll.psapi.GetProcessMemoryInfo(h, ctypes.byref(pmc), pmc.cb)
            if not (ok_t and ok_m):
                return None
            return {"rss_mb": round(pmc.WorkingSetSize / 2**20, 1), "peak_rss_mb": round(pmc.PeakWorkingSetSize / 2**20, 1),
                    "cpu_s": round((ft[2].value + ft[3].value) / 1e7, 1)}  # kernel + user, 100 ns units
        finally:
            k32.CloseHandle(h)
    try:
        st = Path(f"/proc/{pid}/stat").read_text().split()
        rss = int(Path(f"/proc/{pid}/statm").read_text().split()[1]) * os.sysconf("SC_PAGE_SIZE")
        return {"rss_mb": round(rss / 2**20, 1), "peak_rss_mb": None,
                "cpu_s": round((int(st[13]) + int(st[14])) / os.sysconf("SC_CLK_TCK"), 1)}
    except (OSError, ValueError, IndexError):
        return None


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
    # Windows refuses to replace a file another process or thread has open (a dashboard poll reading it):
    # PermissionError [WinError 5]. On 2026-12-06 that lost a job's final 'cancelled' state. Retry ~3 s.
    for i in range(150):
        try:
            os.replace(tmp, p)
            return
        except PermissionError:
            if i == 149:
                raise
            time.sleep(0.02)


def _effective(job: dict) -> dict:
    if job.get("state") in ("running", "queued") and not pid_alive(int(job.get("pid", -1))):
        why = "process ended without finishing the job" if job["state"] == "running" else \
              "the dashboard stopped before this queued job started; submit it again"
        return job | {"state": "died", "error": job.get("error") or why}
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
        if j["state"] == "running":
            j["process"] = proc_stats(int(j.get("pid", -1)))
        out.append(j)
    return out


def running_heavy() -> list[dict]:
    return [j for j in list_jobs(200) if j["state"] == "running" and j.get("heavy")]


def check_can_start(exclude: str | None = None) -> None:
    """Raise Busy if a heavy job may not start now (another render alive, or memory headroom too low)."""
    if os.environ.get("AUDIOFORGE_ALLOW_PARALLEL") == "1":
        return
    # ponytail: check-then-write, so two processes starting in the same instant can both pass;
    # an atomic lock file would close that window if it ever matters
    busy = [j for j in running_heavy() if j["id"] != exclude]
    if busy:
        raise Busy(f"heavy job {busy[0]['id']} ({busy[0]['kind']}) is still running; one render at a time")
    head = memory_gb()["headroom"]
    if head is not None and head < MIN_HEADROOM_GB:
        raise Busy(f"only {head:.2f} GB memory headroom (< {MIN_HEADROOM_GB} GB); not starting a render")


def _new(kind: str, args: dict, heavy: bool, title: str | None, state: str) -> dict:
    now = time.time()
    base = time.strftime("%Y%m%d-%H%M%S", time.localtime(now)) + f"-{os.getpid()}-{kind}"
    jid, n = base, 1
    while (JOBS_DIR / f"{jid}.json").exists():  # same process, same second, same kind
        n += 1
        jid = f"{base}-{n}"
    job = {"id": jid, "kind": kind, "title": title or kind, "args": args, "heavy": heavy, "pid": os.getpid(),
           "state": state, "stage": None, "fraction": None, "created": now,
           "started": now if state == "running" else None, "updated": now, "progress": [], "outputs": []}
    _write(job)
    return job


def start(kind: str, args: dict, heavy: bool = True, title: str | None = None) -> dict:
    """Register a running job for this process. Raises Busy if it would overload the machine."""
    if heavy:
        check_can_start()
    return _new(kind, args, heavy, title, "running")


def enqueue(kind: str, args: dict, title: str | None = None) -> dict:
    """Register a queued heavy job (owned by this process; it shows as 'died' if this process exits first)."""
    return _new(kind, args, True, title, "queued")


def begin(job: dict) -> None:
    """Move a queued job to running. Raises Busy (job stays queued) or Cancelled (job marked cancelled)."""
    if CancelFlag(job).is_set():
        finish(job, "cancelled", error="cancelled while queued")
        raise Cancelled(job["id"])
    check_can_start(exclude=job["id"])
    job.update(state="running", started=time.time(), stage="initialising")
    _write(job)


def stage(job: dict, name: str, fraction: float | None = None) -> None:
    """Record the real pipeline stage and, when the work is countable, the fraction actually done."""
    job.update(stage=name, updated=time.time())
    if fraction is not None:
        job["fraction"] = round(max(0.0, min(1.0, fraction)), 4)
    _write(job)


def progress(job: dict, msg: str) -> None:
    job["progress"] = (job["progress"] + [f"{time.strftime('%H:%M:%S')} {msg}"])[-KEEP_PROGRESS:]
    job["updated"] = time.time()
    _write(job)


def finish(job: dict, state: str, **fields) -> None:
    job.update(fields, state=state, finished=time.time(), updated=time.time())
    _write(job)


def request_cancel(job_id: str) -> bool:
    """Flag a queued or running job for cancellation. Finished jobs cannot be cancelled."""
    p = JOBS_DIR / f"{job_id}.json"
    if not JOB_ID.fullmatch(job_id) or not p.exists():
        return False
    try:
        state = json.loads(p.read_text(encoding="utf-8"))["state"]
    except (OSError, ValueError, KeyError):
        return False
    if state not in ("queued", "running"):
        return False
    (JOBS_DIR / f"{job_id}.cancel").touch()
    return True


@contextlib.contextmanager
def run(kind: str, args: dict, heavy: bool = True, title: str | None = None, job: dict | None = None):
    """with run("longform", {...}) as job: ... ; records done / cancelled / failed even on exceptions.
    Pass job= to run an already-registered job (begun with begin())."""
    job = job or start(kind, args, heavy, title)
    try:
        yield job
    except BaseException as e:
        cancelled = isinstance(e, (Cancelled, KeyboardInterrupt))
        finish(job, "cancelled" if cancelled else "failed", error=repr(e))
        raise
    else:
        if job["state"] == "running":
            finish(job, "done")
