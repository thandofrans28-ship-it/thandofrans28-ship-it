"""Local dashboard: stdlib HTTP server on 127.0.0.1 with a single bounded job worker.

The CLI does everything without it; if this breaks, production still works.
"""
from __future__ import annotations

import json
import os
import queue
import signal
import threading
import time
import traceback
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import unquote, urlparse

from app.core import jobs
from app.core.io import ROOT

PIDFILE = ROOT / "logs" / "dashboard.pid"
PORTFILE = ROOT / "logs" / "dashboard.port"
HTML = Path(__file__).with_name("index.html")
SERVE_ROOTS = [ROOT / "releases", ROOT / "production"]
MAX_QUEUE = 5
CT = {".wav": "audio/wav", ".mp3": "audio/mpeg", ".mp4": "video/mp4", ".png": "image/png",
      ".json": "application/json", ".mid": "audio/midi", ".html": "text/html; charset=utf-8"}

JOBS: list[dict] = []
Q: "queue.Queue[dict]" = queue.Queue(maxsize=MAX_QUEUE)
STOP = threading.Event()


def _worker():
    from app.core.improve import run_cycles
    from app.core.pipeline import produce
    while not STOP.is_set():
        try:
            job = Q.get(timeout=0.5)
        except queue.Empty:
            continue
        job["state"] = "running"
        job["started"] = time.time()
        args = job.get("brief") or job.get("longform") or {"cycles": job.get("cycles")}
        try:
            # also registered in the shared job registry: visible to `app.cli jobs`, survives a restart,
            # and refused (Busy) while another render runs anywhere on the machine
            with jobs.run(job["kind"], args, title=f"dashboard #{job['id']} {job['kind']}") as reg:
                job["registry_id"] = reg["id"]

                def prog(s):
                    job["progress"].append(s)
                    jobs.progress(reg, s)
                if job["kind"] == "produce":
                    m = produce(job["brief"], progress=prog)
                    job["result"] = {"job": m["job"], "status": m["status"], "release_ready": m["release_ready"]}
                elif job["kind"] == "longform":
                    from app.core.longform import produce_longform
                    lf = job["longform"]
                    m = produce_longform(lf["mode"], lf["minutes"], lf["seed"], lf["timbre"], bed=lf.get("bed"),
                                         progress=prog, cancel=_AnyCancel(job["cancel"], jobs.CancelFlag(reg)))
                    job["result"] = {"job": m["job"], "status": m["status"], "release_ready": m["release_ready"],
                                     "duration_s": m["duration_s"]}
                else:
                    job["result"] = run_cycles(int(job["cycles"]))
                if isinstance(job["result"], dict) and job["result"].get("job"):
                    reg["outputs"] = [f"releases/{job['result']['job']}"]
            job["state"] = "done"
        except Exception as e:  # noqa: BLE001
            job["state"] = "failed"
            job["error"] = repr(e)
            job["progress"].append(traceback.format_exc(limit=2))
        job["finished"] = time.time()


class _AnyCancel:
    """Cancelled from the dashboard button (Event) or from `app.cli jobs --cancel` (registry flag)."""

    def __init__(self, *flags):
        self.flags = flags

    def is_set(self) -> bool:
        return any(f.is_set() for f in self.flags)


def _options():
    from app.composers.theory import PRESETS
    from app.engines import game, presets
    from app.core.longform import BEDS, MODES
    return {"engines": ["music", "ambient", "sleep", "noise", "game"], "styles": sorted(PRESETS),
            "presets": {"ambient": sorted(presets.AMBIENT_PRESETS), "sleep": sorted(presets.SLEEP_PRESETS),
                        "noise": sorted(presets.NOISE_PRESETS)}, "game_assets": game.ASSETS,
            "longform": {k: v["presets_min"] for k, v in MODES.items()}, "beds": sorted(BEDS)}


def longform_job(body: dict) -> dict:
    """Validate a long-form request from the dashboard (raises ValueError)."""
    from app.core.longform import BEDS, MODES
    mode = body.get("mode")
    if mode not in MODES:
        raise ValueError(f"mode must be one of {sorted(MODES)}")
    minutes = float(body.get("minutes", 0))
    if not 1 <= minutes <= 720:
        raise ValueError("minutes must be between 1 and 720")
    timbre = body.get("timbre", "v1")
    if timbre not in ("v1", "v2"):
        raise ValueError("timbre must be v1 or v2")
    bed = body.get("bed") or None
    if bed is not None and bed not in BEDS:
        raise ValueError(f"bed must be one of {sorted(BEDS)}")
    return {"mode": mode, "minutes": minutes, "seed": int(body.get("seed", 1)), "timbre": timbre, "bed": bed}


def _releases():
    out = []
    for m in sorted((ROOT / "releases").glob("*/manifest.json"), key=lambda p: p.stat().st_mtime, reverse=True):
        d = json.loads(m.read_text(encoding="utf-8"))
        out.append({"job": d["job"], "title": d.get("title"), "engine": d["engine"], "status": d["status"],
                    "release_ready": d["release_ready"], "files": d.get("files"), "assets": d.get("assets"),
                    "created": d.get("created_utc"), "candidates": d.get("candidates"),
                    "qa": {k: d.get("qa", {}).get(k) for k in ("integrated_lufs", "true_peak_dbtp", "duration_s",
                                                               "click_events", "loudness_range_lu")} if d.get("qa") else None,
                    "gate": d.get("quality_gate"), "rights": (d.get("rights_audit") or {}).get("passed")})
    return out


class H(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def _send(self, code, body, ctype="application/json"):
        data = body if isinstance(body, bytes) else json.dumps(body, default=str).encode()
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(data)

    def _trusted(self, post: bool) -> bool:
        """Block other web pages from driving the dashboard. Host must be our own loopback name
        (stops DNS rebinding); a POST must come from our own page and be JSON (a cross-site
        form cannot send JSON without a CORS preflight, which this server never answers)."""
        port = self.server.server_address[1]
        if not host_allowed(self.headers.get("Host"), port):
            return False
        if post:
            if not origin_allowed(self.headers.get("Origin"), port):
                return False
            if not json_content_type(self.headers.get("Content-Type")):
                return False
        return True

    def _job_segment(self, path: str):
        seg = unquote(path.split("/")[3]) if len(path.split("/")) > 3 else ""
        from app.core.pipeline import JOB_ID
        return seg if JOB_ID.fullmatch(seg) else None

    def _body(self):
        n = int(self.headers.get("Content-Length") or 0)
        return json.loads(self.rfile.read(n) or b"{}") if n else {}

    def do_GET(self):  # noqa: N802
        path = urlparse(self.path).path
        if not self._trusted(post=False):
            return self._send(403, {"error": "forbidden"})
        if path == "/":
            return self._send(200, HTML.read_bytes(), CT[".html"])
        if path == "/api/options":
            return self._send(200, _options())
        if path == "/api/jobs":
            # the cancel Event is internal state; expose only whether it was requested
            return self._send(200, [{**{k: v for k, v in j.items() if k != "cancel"},
                                     "cancel_requested": j["cancel"].is_set() if "cancel" in j else None}
                                    for j in JOBS[-30:]][::-1])
        if path == "/api/releases":
            return self._send(200, _releases())
        if path.startswith("/api/releases/"):
            seg = self._job_segment(path)
            if seg is None:
                return self._send(404, {"error": "not found"})
            p = ROOT / "releases" / seg / "manifest.json"
            return self._send(200, json.loads(p.read_text(encoding="utf-8"))) if p.exists() else self._send(404, {"error": "not found"})
        if path == "/api/status":
            from app.integrations.status import report
            return self._send(200, report())
        if path == "/api/system":
            # every registered job on the machine (CLI, scripts, dashboard), dead processes shown as "died"
            return self._send(200, {"resources": jobs.resources(), "jobs": jobs.list_jobs(30)})
        if path == "/api/health":
            return self._send(200, {"ok": True, "pid": os.getpid(), "queued": Q.qsize()})
        if path.startswith("/files/"):
            target = (ROOT / unquote(path[len("/files/"):])).resolve()
            if not any(str(target).startswith(str(r.resolve()) + os.sep) for r in SERVE_ROOTS) or not target.is_file():
                return self._send(404, {"error": "not found"})
            return self._send(200, target.read_bytes(), CT.get(target.suffix, "application/octet-stream"))
        return self._send(404, {"error": "not found"})

    def do_POST(self):  # noqa: N802
        path = urlparse(self.path).path
        if not self._trusted(post=True):
            return self._send(403, {"error": "forbidden"})
        try:
            body = self._body()
        except json.JSONDecodeError:
            return self._send(400, {"error": "bad JSON"})
        if path.startswith("/api/system/jobs/") and path.endswith("/cancel"):
            jid = unquote(path.split("/")[4]) if len(path.split("/")) == 6 else ""
            ok = bool(jobs.JOB_ID.fullmatch(jid)) and jobs.request_cancel(jid)
            return self._send(200 if ok else 404, {"id": jid, "cancel_requested": ok})
        if path.startswith("/api/jobs/") and path.endswith("/cancel"):
            try:
                jid = int(path.split("/")[3])
            except (ValueError, IndexError):
                return self._send(404, {"error": "not found"})
            job = next((j for j in JOBS if j["id"] == jid), None)
            if job is None or "cancel" not in job:
                return self._send(404, {"error": "not found or not cancellable"})
            job["cancel"].set()
            return self._send(200, {"id": jid, "cancel_requested": True})
        if path in ("/api/jobs", "/api/improve", "/api/longform"):
            job = {"id": len(JOBS) + 1, "state": "queued", "progress": [], "created": time.time()}
            if path == "/api/longform":
                try:
                    job.update(kind="longform", longform=longform_job(body), cancel=threading.Event())
                except (ValueError, TypeError) as e:
                    return self._send(400, {"error": str(e)})
            elif path == "/api/jobs":
                from app.core.pipeline import plan
                try:
                    plan(body)
                except (ValueError, TypeError) as e:
                    return self._send(400, {"error": str(e)})
                job.update(kind="produce", brief=body)
            else:
                job.update(kind="improve", cycles=max(1, min(int(body.get("cycles", 1)), 3)))
            try:
                Q.put_nowait(job)
            except queue.Full:
                return self._send(429, {"error": f"queue full ({MAX_QUEUE}); wait for jobs to finish"})
            JOBS.append(job)
            return self._send(202, {"id": job["id"]})
        if path.startswith("/api/releases/") and path.endswith(("/approve", "/reject")):
            from app.cli import _set_approval
            parts = path.split("/")
            seg = self._job_segment(path)
            if seg is None or len(parts) != 5:
                return self._send(404, {"error": "not found"})
            try:
                return self._send(200, _set_approval(seg, parts[4] == "approve", body.get("reason")))
            except SystemExit as e:
                return self._send(409, {"error": str(e)})
            except FileNotFoundError:
                return self._send(404, {"error": "not found"})
        if path == "/api/stop":
            self._send(200, {"stopping": True})
            threading.Thread(target=_shutdown, daemon=True).start()
            return None
        return self._send(404, {"error": "not found"})


BIND = "127.0.0.1"  # IPv4 loopback only: ::1 and every non-loopback interface cannot connect at all


def host_allowed(host: str | None, port: int) -> bool:
    """Host header must name this server by its loopback address or 'localhost' (blocks DNS rebinding)."""
    return host in (f"{BIND}:{port}", f"localhost:{port}")


def origin_allowed(origin: str | None, port: int) -> bool:
    """Exact origin match, scheme included. A missing Origin is allowed on purpose: the CLI `stop` and
    scripts send none, and the JSON-only rule already blocks form-based CSRF from browsers, which
    always send Origin on cross-site POSTs. 'null' (sandboxed or file:// pages) is refused."""
    if origin is None:
        return True
    return origin in (f"http://{BIND}:{port}", f"http://localhost:{port}")


def json_content_type(value: str | None) -> bool:
    return (value or "").split(";", 1)[0].strip().lower() == "application/json"


SERVER: ThreadingHTTPServer | None = None


def _shutdown():
    STOP.set()
    time.sleep(0.2)
    if SERVER:
        SERVER.shutdown()


def serve(port: int = 8765):
    global SERVER
    SERVER = ThreadingHTTPServer((BIND, port), H)
    PIDFILE.parent.mkdir(parents=True, exist_ok=True)
    PIDFILE.write_text(str(os.getpid()))
    PORTFILE.write_text(str(port))
    threading.Thread(target=_worker, daemon=True).start()
    print(f"AUDIOFORGE dashboard on http://127.0.0.1:{port}  (stop: python -m app.cli stop)", flush=True)
    try:
        SERVER.serve_forever()
    finally:
        STOP.set()
        PIDFILE.unlink(missing_ok=True)
        PORTFILE.unlink(missing_ok=True)


def stop() -> dict:
    """Stop the dashboard: polite HTTP shutdown first, then terminate the PID."""
    if not PIDFILE.exists():
        return {"stopped": False, "reason": "no dashboard PID file; nothing running"}
    pid = int(PIDFILE.read_text(encoding="utf-8"))
    port = int(PORTFILE.read_text(encoding="utf-8")) if PORTFILE.exists() else 8765
    try:
        urllib.request.urlopen(urllib.request.Request(f"http://127.0.0.1:{port}/api/stop", data=b"{}",
                                                      headers={"Content-Type": "application/json"},
                                                      method="POST"), timeout=3)
        for _ in range(30):
            if not PIDFILE.exists():
                return {"stopped": True, "method": "http", "pid": pid}
            time.sleep(0.1)
    except OSError:
        pass
    try:
        os.kill(pid, signal.SIGTERM)
        method = "terminate"
    except OSError as e:
        method = f"process already gone ({e.__class__.__name__})"
    PIDFILE.unlink(missing_ok=True)
    PORTFILE.unlink(missing_ok=True)
    return {"stopped": True, "method": method, "pid": pid}
