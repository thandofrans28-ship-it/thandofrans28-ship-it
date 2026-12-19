"""Local dashboard: stdlib HTTP server on 127.0.0.1 with one render worker.

The CLI does everything without it; if this breaks, production still works.

Jobs live in the shared registry (app/core/jobs.py, logs/jobs/): a queued job is written to disk when it is
submitted, so the CLI sees it, history survives a restart, and Cancel works for queued and running jobs.
Audio is streamed from disk with HTTP Range support (206 Partial Content), so the browser can start, seek
and resume an 8 h file without anything loading it whole.
"""
from __future__ import annotations

import json
import os
import re
import signal
import subprocess
import sys
import threading
import time
import traceback
import urllib.request
from collections import deque
from email.utils import formatdate
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, unquote, urlparse

from app.core import jobs, library
from app.core.io import ROOT

PIDFILE = ROOT / "logs" / "dashboard.pid"
PORTFILE = ROOT / "logs" / "dashboard.port"
HTML = Path(__file__).with_name("index.html")
SERVE_ROOTS = [ROOT / "releases", ROOT / "production", ROOT / "benchmarks" / "runs", ROOT / "voice-data"]
MAX_QUEUE = 5
CHUNK = 256 * 1024
CT = {".wav": "audio/wav", ".mp3": "audio/mpeg", ".flac": "audio/flac", ".ogg": "audio/ogg",
      ".opus": "audio/ogg", ".m4a": "audio/mp4", ".mp4": "video/mp4", ".png": "image/png",
      ".json": "application/json", ".mid": "audio/midi", ".html": "text/html; charset=utf-8",
      ".md": "text/markdown; charset=utf-8"}
RANGE = re.compile(r"bytes=(\d*)-(\d*)")
QUIET = (BrokenPipeError, ConnectionResetError, ConnectionAbortedError)  # browsers drop media requests on seek
MEDIA_LOG = ROOT / "logs" / "media-requests.log" if os.environ.get("AUDIOFORGE_MEDIA_LOG") == "1" else None

QUEUE: "deque[str]" = deque()  # registry ids of jobs this dashboard owns, oldest first
LOCK = threading.Lock()
STOP = threading.Event()


def _load(job_id: str) -> dict | None:
    p = jobs.JOBS_DIR / f"{job_id}.json"
    try:
        return json.loads(p.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None


def _run_job(job: dict) -> None:
    """Execute one begun job; the registry records done / failed / cancelled."""
    kind, args = job["kind"], job["args"]
    flag = jobs.CancelFlag(job)
    with jobs.run(kind, args, job=job):
        prog = lambda s: jobs.progress(job, s)  # noqa: E731
        stage = lambda n, f=None: jobs.stage(job, n, f)  # noqa: E731
        if kind == "produce":
            from app.core.pipeline import produce
            m = produce(args, progress=prog, cancel=flag, stage=stage)
        elif kind == "longform":
            from app.core.longform import produce_longform
            m = produce_longform(args["mode"], args["minutes"], args["seed"], args["timbre"], bed=args.get("bed"),
                                 progress=prog, cancel=flag, stage=stage)
        else:
            from app.core.improve import run_cycles
            stage("rendering")
            job["result"] = run_cycles(int(args["cycles"]))
            return
        job["outputs"] = [f"releases/{m['job']}"]
        job["result"] = {"job": m["job"], "status": m["status"], "release_ready": m["release_ready"]}


CHILD: dict = {}  # the render child process this dashboard is waiting on: {"id": ..., "proc": Popen}


def _spawn_and_wait(job: dict) -> None:
    """Run one begun job in a child process (`python -m app.dashboard.server --run-job ID`).
    In a thread of this process a render held the GIL long enough to make API and media requests take
    2.7-15 s (2026-12-06). A child keeps the server responsive, and a crash cannot take the worker down.
    The child records done / failed / cancelled itself; its output goes to logs/jobs/<id>.log."""
    log = jobs.JOBS_DIR / f"{job['id']}.log"
    with log.open("ab") as out:
        # below-normal priority: the render yields the CPU to the server and the browser (playback, polls)
        low = {"creationflags": subprocess.BELOW_NORMAL_PRIORITY_CLASS} if os.name == "nt" else \
              {"preexec_fn": lambda: os.nice(5)}
        p = subprocess.Popen([sys.executable, "-m", "app.dashboard.server", "--run-job", job["id"]],
                             cwd=str(ROOT), stdout=out, stderr=subprocess.STDOUT, **low)
        CHILD.update(id=job["id"], proc=p)
        try:
            p.wait()
        finally:
            CHILD.clear()


def _worker():
    """One render at a time. A queued job waits (stays 'queued', with the reason) while another render runs
    anywhere on the machine or memory headroom is low; it never fails just because the machine is busy."""
    while not STOP.is_set():
        with LOCK:
            jid = QUEUE[0] if QUEUE else None
        if jid is None:
            STOP.wait(0.5)
            continue
        try:
            job = _load(jid)
            if job is None or job["state"] != "queued":  # cancelled while queued, or removed
                with LOCK:
                    QUEUE.popleft()
                continue
            try:
                jobs.begin(job)
            except jobs.Cancelled:
                with LOCK:
                    QUEUE.popleft()
                continue
            except jobs.Busy as e:
                if job.get("waiting") != str(e):
                    job["waiting"] = str(e)
                    jobs._write(job)
                STOP.wait(5)
                continue
            with LOCK:
                QUEUE.popleft()
            job.pop("waiting", None)
            _spawn_and_wait(job)
        except Exception:  # noqa: BLE001 - the worker must survive anything; the job is marked failed
            with LOCK:
                if QUEUE and QUEUE[0] == jid:
                    QUEUE.popleft()
            j = _load(jid)
            if j and j["state"] in ("queued", "running"):
                try:
                    jobs.finish(j, "failed", error=traceback.format_exc(limit=3))
                except OSError:
                    pass


def _feeder():
    """Feed batch and album items into the queue as room appears; also resumes batches after a restart."""
    from app.core import batch
    while not STOP.is_set():
        try:
            batch.tick(submit, jobs.list_jobs)
        except Exception:  # noqa: BLE001 - a bad batch file must not stop the feeder
            traceback.print_exc(limit=3)
        STOP.wait(3)


def batch_request(body: dict) -> dict:
    """POST /api/batches: {"name", "items": [brief, ...]} or {"album": {title, style, tracks, duration, seed,
    key_root?, names?, mood?}} or {"preset": name, "seeds": [..], "name"}. Raises ValueError on bad input."""
    from app.core import batch, user_presets
    if body.get("album"):
        a = body["album"]
        briefs = batch.plan_album(str(a.get("title") or "Untitled album")[:80], a.get("style", ""),
                                  int(a.get("tracks", 0)), float(a.get("duration", 120)), int(a.get("seed", 1)),
                                  a.get("key_root"), a.get("names"), a.get("mood"))
        keep = {k: a[k] for k in ("title", "style", "tracks", "duration", "seed", "mood") if k in a}
        return batch.create(keep.get("title", "album"), briefs, kind="album", album=keep)
    if body.get("preset"):
        base = user_presets.brief_for(str(body["preset"]))
        seeds = [int(s) for s in body.get("seeds") or []][:batch.MAX_ITEMS]
        return batch.create(body.get("name") or body["preset"], [base | {"seed": s} for s in seeds])
    items = body.get("items")
    if not isinstance(items, list):
        raise ValueError("items must be a list of briefs")
    return batch.create(body.get("name", "batch"), items)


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


_KNOW: list = [0.0, None]


def _knowledge() -> dict:
    """Vault summary, cached 60 s: a full link scan of the vault takes ~2.5 s."""
    if _KNOW[1] is None or time.time() - _KNOW[0] > 60:
        from app.core.knowledge import summary
        _KNOW[:] = [time.time(), summary()]
    return _KNOW[1]


def _packs() -> list[dict]:
    """Blind listening packs: clips only. The answer key's path is shown, never its contents."""
    out = []
    for d in sorted((ROOT / "benchmarks" / "runs").glob("listening-pack-*")):
        clips = sorted(p for p in d.iterdir() if p.suffix.lower() in (".flac", ".wav", ".mp3"))
        out.append({"name": d.name, "sheet": str(d / "sheet.md"), "key": str(d / "key.json"),
                    "clips": [{"rel": f"benchmarks/runs/{d.name}/{p.name}", "name": p.stem} for p in clips]})
    return out


def _title(kind: str, args: dict) -> str:
    if kind == "longform":
        return f"{args['mode']} {args['minutes']:g} min · seed {args['seed']}"
    if kind == "produce":
        what = args.get("style") or args.get("preset") or ""
        return args.get("title") or f"{args.get('engine')} {what} · {args.get('duration', 60):g} s · seed {args.get('seed', 1)}"
    return f"improvement × {args.get('cycles')}"


def submit(kind: str, args: dict) -> dict:
    """Queue a job. Refuses an identical job that is already queued or running (duplicate prevention)."""
    same = [j for j in jobs.list_jobs(200) if j["state"] in ("queued", "running")
            and j["kind"] == kind and j.get("args") == args]
    if same:
        raise FileExistsError(f"the same {kind} job is already {same[0]['state']} ({same[0]['id']})")
    with LOCK:
        if len(QUEUE) >= MAX_QUEUE:
            raise OverflowError(f"queue full ({MAX_QUEUE}); wait for jobs to finish")
        job = jobs.enqueue(kind, args, title=_title(kind, args))
        QUEUE.append(job["id"])
    return job


def cancel(job_id: str) -> bool:
    """Cancel a queued or running job. A queued job this dashboard owns is marked cancelled at once."""
    if not jobs.request_cancel(job_id):
        return False
    j = _load(job_id)
    if j and j["state"] == "queued" and int(j.get("pid", -1)) == os.getpid():
        jobs.finish(j, "cancelled", error="cancelled while queued")
    return True


def job_view(limit: int = 40) -> list[dict]:
    """Registry jobs plus queue position, elapsed time and whether Cancel is possible."""
    with LOCK:
        order = list(QUEUE)
    out = []
    now = time.time()
    for j in jobs.list_jobs(limit):
        j["queue_position"] = order.index(j["id"]) + 1 if j["id"] in order else None
        j["elapsed_s"] = round((j.get("finished") or now) - j["started"], 1) if j.get("started") else None
        j["cancellable"] = j["state"] == "queued" or (j["state"] == "running" and j["kind"] != "improve")
        out.append(j)
    return out


class H(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"  # keep-alive: media players issue many small Range requests

    def log_message(self, *a):
        pass

    def _send(self, code, body, ctype="application/json", cache="no-store"):
        data = body if isinstance(body, bytes) else json.dumps(body, default=str).encode()
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", cache)
        self.end_headers()
        if self.command != "HEAD":
            self.wfile.write(data)

    def _send_file(self, target: Path):
        """Stream a file with single-range support (RFC 9110): 200 full, 206 partial, 416 unsatisfiable.
        Never reads the whole file into memory."""
        st = target.stat()
        size = st.st_size
        start, end, code = 0, size - 1, 200
        rng = self.headers.get("Range")
        if rng and "," not in rng:  # multi-range requests get the full file, which the RFC allows
            m = RANGE.fullmatch(rng.strip())
            if m and (m[1] or m[2]):
                if m[1] == "":
                    start, end = max(0, size - int(m[2])), size - 1
                else:
                    start, end = int(m[1]), min(int(m[2]), size - 1) if m[2] else size - 1
                if start >= size or start > end:
                    self.send_response(416)
                    self.send_header("Content-Range", f"bytes */{size}")
                    self.send_header("Content-Length", "0")
                    self.end_headers()
                    return
                code = 206
        self.send_response(code)
        self.send_header("Content-Type", CT.get(target.suffix.lower(), "application/octet-stream"))
        self.send_header("Accept-Ranges", "bytes")
        self.send_header("Content-Length", str(end - start + 1))
        if code == 206:
            self.send_header("Content-Range", f"bytes {start}-{end}/{size}")
        self.send_header("Last-Modified", formatdate(st.st_mtime, usegmt=True))
        self.send_header("ETag", f'"{size:x}-{st.st_mtime_ns:x}"')
        self.send_header("Cache-Control", "no-cache")  # revalidate: a re-render may replace the file
        self.end_headers()
        if self.command == "HEAD":
            return
        t0, sent, how = time.time(), 0, "complete"
        try:
            with target.open("rb") as f:
                f.seek(start)
                left = end - start + 1
                while left > 0:
                    chunk = f.read(min(CHUNK, left))
                    if not chunk:
                        break
                    self.wfile.write(chunk)
                    sent += len(chunk)
                    left -= len(chunk)
        except QUIET:
            how = "client closed"
            raise
        finally:
            if MEDIA_LOG:  # opt-in diagnostics (AUDIOFORGE_MEDIA_LOG=1): one line per media response
                with LOCK:
                    with MEDIA_LOG.open("a", encoding="utf-8") as lg:
                        lg.write(f"{time.strftime('%H:%M:%S', time.localtime(t0))}.{int(t0 * 1000) % 1000:03d} "
                                 f"port={self.client_address[1]} "
                                 f"{target.name} range={rng} code={code} sent={sent} secs={time.time() - t0:.2f} {how}\n")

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

    def handle_one_request(self):
        try:
            super().handle_one_request()
        except QUIET:  # the browser cancelled a media request (seek, track change): normal, not an error
            self.close_connection = True

    def do_HEAD(self):  # noqa: N802
        self.do_GET()

    def do_GET(self):  # noqa: N802
        path = urlparse(self.path).path
        if not self._trusted(post=False):
            return self._send(403, {"error": "forbidden"})
        if path == "/":
            return self._send(200, HTML.read_bytes(), CT[".html"])
        if path == "/api/options":
            return self._send(200, _options())
        if path == "/api/jobs":
            return self._send(200, job_view())
        if path == "/api/library":
            every = library.scan(include_cancelled=True)
            entries = [e for e in every if e.get("status") != "CANCELLED"]
            hidden = len(every) - len(entries)
            return self._send(200, {"version": library.version(entries), "releases": entries,
                                    "cancelled_hidden": hidden})
        if path == "/api/releases":  # compact list kept for scripts written against the old API
            return self._send(200, [{k: e.get(k) for k in ("job", "title", "engine", "status", "release_ready")}
                                    for e in library.scan()])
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
            return self._send(200, {"resources": jobs.resources(), "jobs": job_view(30),
                                    "dashboard": {"pid": os.getpid(), "process": jobs.proc_stats(os.getpid())}})
        if path == "/api/knowledge":
            return self._send(200, _knowledge())
        if path == "/api/genres":
            from app.composers.genres import matrix
            return self._send(200, {"genres": matrix()})
        if path == "/api/experiments":
            return self._send(200, {"packs": _packs()})
        if path == "/api/batches":
            from app.core import batch
            return self._send(200, batch.list_batches()[:30])
        if path == "/api/presets":
            from app.core import user_presets
            return self._send(200, user_presets.list_all())
        if path.startswith("/api/presets/") and path.endswith("/compare"):
            from app.core import user_presets
            q = parse_qs(urlparse(self.path).query)
            try:
                return self._send(200, user_presets.compare(unquote(path.split("/")[3]), int(q["a"][0]), int(q["b"][0])))
            except (KeyError, ValueError, IndexError) as e:
                return self._send(404, {"error": str(e)})
        if path == "/api/health":
            with LOCK:
                q = len(QUEUE)
            return self._send(200, {"ok": True, "pid": os.getpid(), "queued": q})
        if path == "/api/voice/files":
            vroot = ROOT / "voice-data"
            clips = []
            if vroot.exists():
                for f in sorted(vroot.rglob("*"), key=lambda x: x.stat().st_mtime, reverse=True):
                    if f.is_file() and f.suffix.lower() in (".wav", ".mp3", ".flac", ".ogg", ".m4a"):
                        rel = f.relative_to(ROOT).as_posix()
                        clips.append({"name": f.name, "rel": rel, "bytes": f.stat().st_size})
            return self._send(200, {"clips": clips, "voice_dir": str(vroot)})
        if path.startswith("/files/"):
            target = (ROOT / unquote(path[len("/files/"):])).resolve()
            if not any(str(target).startswith(str(r.resolve()) + os.sep) for r in SERVE_ROOTS) or not target.is_file():
                return self._send(404, {"error": "not found"})
            return self._send_file(target)
        return self._send(404, {"error": "not found"})

    def do_POST(self):  # noqa: N802
        path = urlparse(self.path).path
        if not self._trusted(post=True):
            return self._send(403, {"error": "forbidden"})
        if int(self.headers.get("Content-Length") or 0) > MAX_BODY:  # briefs are a few KB; never buffer a huge body
            self.close_connection = True
            return self._send(413, {"error": "request body too large"})
        try:
            body = self._body()
        except (json.JSONDecodeError, ValueError):
            return self._send(400, {"error": "bad JSON"})
        parts = path.split("/")
        if len(parts) == 5 and parts[1] == "api" and parts[2] in ("jobs", "system") and parts[4] == "cancel" \
                or len(parts) == 6 and parts[1:3] == ["api", "system"] and parts[5] == "cancel":
            jid = unquote(parts[3] if len(parts) == 5 else parts[4])
            ok = bool(jobs.JOB_ID.fullmatch(jid)) and cancel(jid)
            return self._send(200 if ok else 404, {"id": jid, "cancel_requested": ok})
        if path in ("/api/jobs", "/api/improve", "/api/longform"):
            try:
                if path == "/api/longform":
                    kind, args = "longform", longform_job(body)
                elif path == "/api/jobs":
                    from app.core.pipeline import plan
                    plan(body)
                    kind, args = "produce", body
                else:
                    kind, args = "improve", {"cycles": max(1, min(int(body.get("cycles", 1)), 3))}
            except (ValueError, TypeError) as e:
                return self._send(400, {"error": str(e)})
            try:
                job = submit(kind, args)
            except FileExistsError as e:
                return self._send(409, {"error": str(e)})
            except OverflowError as e:
                return self._send(429, {"error": str(e)})
            return self._send(202, {"id": job["id"]})
        if path == "/api/batches" or path.startswith("/api/batches/"):
            from app.core import batch
            try:
                if path == "/api/batches":
                    return self._send(202, batch_request(body))
                bid, action = parts[3], parts[4] if len(parts) == 5 else ""
                if action == "cancel":
                    n = body.get("n")
                    return self._send(200, batch.cancel(bid, int(n) if n is not None else None, cancel))
                if action == "export":
                    return self._send(200, batch.export(bid))
                return self._send(404, {"error": "not found"})
            except KeyError:
                return self._send(404, {"error": "no such batch"})
            except (ValueError, TypeError) as e:
                return self._send(400, {"error": str(e)})
        if path == "/api/presets" or path.startswith("/api/presets/"):
            from app.core import user_presets
            try:
                if path == "/api/presets":
                    return self._send(201, user_presets.save(str(body.get("name", "")), dict(body.get("brief") or {}),
                                                             str(body.get("note", ""))))
                name, action = unquote(parts[3]), parts[4] if len(parts) == 5 else ""
                if action == "restore":
                    return self._send(201, user_presets.restore(name, int(body.get("version"))))
                if action == "duplicate":
                    return self._send(201, user_presets.duplicate(name, str(body.get("to", ""))))
                return self._send(404, {"error": "not found"})
            except KeyError as e:
                return self._send(404, {"error": f"no such preset {e}"})
            except (ValueError, TypeError, FileExistsError) as e:
                return self._send(400, {"error": str(e)})
        if path == "/api/voice/synthesize":
            text = str(body.get("text", "")).strip()
            name = re.sub(r"[^a-zA-Z0-9_-]+", "_", str(body.get("name", "voice_clip")).strip())[:48] or "voice_clip"
            rate = max(-4, min(4, int(body.get("rate", 0))))
            if not text or len(text) > 2000:
                return self._send(400, {"error": "text must be 1..2000 characters"})
            out_dir = ROOT / "voice-data" / "tts-tests"
            out_dir.mkdir(parents=True, exist_ok=True)
            out_wav = out_dir / f"{name}_{int(time.time())}.wav"
            ps = (
                "Add-Type -AssemblyName System.Speech; "
                "$s = New-Object System.Speech.Synthesis.SpeechSynthesizer; "
                "$s.Rate = [int]$env:AF_TTS_RATE; "
                "$s.SetOutputToWaveFile($env:AF_TTS_OUT); "
                "$s.Speak($env:AF_TTS_TEXT); "
                "$s.Dispose()"
            )
            env = {**os.environ, "AF_TTS_TEXT": text, "AF_TTS_OUT": str(out_wav), "AF_TTS_RATE": str(rate)}
            try:
                subprocess.run(["powershell", "-NoProfile", "-STA", "-Command", ps], check=True, capture_output=True, text=True, timeout=30, env=env)
            except subprocess.CalledProcessError as e:
                detail = (e.stderr or e.stdout or str(e)).strip()[:300]
                return self._send(500, {"error": f"voice synthesis failed: {detail}"})
            except Exception as e:
                return self._send(500, {"error": f"voice synthesis failed: {e}"})
            rel = out_wav.relative_to(ROOT).as_posix()
            return self._send(201, {"name": out_wav.name, "rel": rel, "bytes": out_wav.stat().st_size, "consent_note": "Local non-deceptive voice studio render"})
        if path.startswith("/api/releases/") and path.endswith(("/approve", "/reject")):
            from app.cli import _set_approval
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


MAX_BODY = 256 * 1024  # bytes; the largest real body (a 50-item batch) is well under 64 KB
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
    STOP.clear()
    SERVER = ThreadingHTTPServer((BIND, port), H)
    SERVER.daemon_threads = True
    PIDFILE.parent.mkdir(parents=True, exist_ok=True)
    PIDFILE.write_text(str(os.getpid()))
    PORTFILE.write_text(str(port))
    threading.Thread(target=_worker, daemon=True).start()
    threading.Thread(target=_feeder, daemon=True).start()
    def warm():  # first-use costs, paid at startup instead of inside a request
        library.scan()  # ffprobe per MP3
        import app.core.longform  # noqa: F401 - cold scipy.signal import: 12.9 s on the laptop (2026-12-06)
    threading.Thread(target=warm, daemon=True).start()
    print(f"AUDIOFORGE dashboard on http://127.0.0.1:{port}  (stop: python -m app.cli stop)", flush=True)
    try:
        SERVER.serve_forever()
    finally:
        STOP.set()
        child = dict(CHILD)
        if child:  # stopping the dashboard stops its render: the child sees the flag within about a second
            jobs.request_cancel(child["id"])
            try:
                child["proc"].wait(timeout=30)
            except subprocess.TimeoutExpired:
                child["proc"].kill()  # its record then shows 'died' (pid gone), never a release
        SERVER.server_close()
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


if __name__ == "__main__":  # render child: python -m app.dashboard.server --run-job JOB_ID
    if len(sys.argv) != 3 or sys.argv[1] != "--run-job" or not jobs.JOB_ID.fullmatch(sys.argv[2]):
        sys.exit("usage: python -m app.dashboard.server --run-job JOB_ID")
    _job = _load(sys.argv[2])
    if _job is None or _job["state"] != "running":
        sys.exit(f"job {sys.argv[2]} is not a begun job")
    _job["pid"] = os.getpid()  # the record now follows this process: a crash shows as 'died'
    jobs._write(_job)
    try:
        _run_job(_job)
    except jobs.Cancelled:
        sys.exit(4)
