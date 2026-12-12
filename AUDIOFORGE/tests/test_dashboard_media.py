"""P0 playback and job-control pins: HTTP Range streaming, MIME types, queue duplicates, cancel while queued,
and the Cancelled path through the pipeline (no release written)."""
import json
import threading
import time
import urllib.error
import urllib.request
from collections import deque

import pytest

from app.core import jobs
from app.dashboard import server


@pytest.fixture
def registry(tmp_path, monkeypatch):
    monkeypatch.setattr(jobs, "JOBS_DIR", tmp_path / "jobs")
    monkeypatch.setattr(server, "QUEUE", deque())
    return tmp_path


def test_submit_refuses_duplicates_and_cancel_while_queued(registry):
    args = {"engine": "noise", "preset": "brown", "duration": 5, "seed": 1}
    job = server.submit("produce", args)  # no worker running: it stays queued
    assert job["state"] == "queued" and list(server.QUEUE) == [job["id"]]
    with pytest.raises(FileExistsError):
        server.submit("produce", dict(args))
    other = server.submit("produce", {**args, "seed": 2})  # a different seed is a different job
    view = {j["id"]: j for j in server.job_view()}
    assert view[job["id"]]["queue_position"] == 1 and view[other["id"]]["queue_position"] == 2
    assert view[job["id"]]["cancellable"]
    assert server.cancel(job["id"])
    assert server._load(job["id"])["state"] == "cancelled"
    assert not server.cancel(job["id"])  # a finished job cannot be cancelled again
    server.submit("produce", args)  # once cancelled, the same job may be queued again


def test_registry_write_survives_a_reader_holding_the_file(registry):
    """Windows: os.replace onto a file another handle has open fails with WinError 5. Live 2026-12-06 that
    lost a job's final state. The write must wait for the reader instead of failing."""
    job = jobs.enqueue("produce", {"x": 1})
    p = jobs.JOBS_DIR / f"{job['id']}.json"
    f = p.open("rb")
    threading.Timer(0.3, f.close).start()
    jobs.finish(job, "cancelled", error="test")
    assert json.loads(p.read_text(encoding="utf-8"))["state"] == "cancelled"


def test_worker_survives_a_failing_job(registry, monkeypatch):
    def boom(job):
        raise RuntimeError("child could not start")
    monkeypatch.setattr(server, "_spawn_and_wait", boom)
    monkeypatch.setattr(jobs, "check_can_start", lambda exclude=None: None)
    a = server.submit("produce", {"engine": "noise", "seed": 1})
    b = server.submit("produce", {"engine": "noise", "seed": 2})
    server.STOP.clear()
    t = threading.Thread(target=server._worker, daemon=True)
    t.start()
    for _ in range(100):
        if not server.QUEUE:
            break
        time.sleep(0.05)
    server.STOP.set()
    t.join(timeout=5)
    assert [server._load(x["id"])["state"] for x in (a, b)] == ["failed", "failed"]  # both handled, thread alive


def test_queue_limit(registry):
    for s in range(server.MAX_QUEUE):
        server.submit("produce", {"engine": "noise", "preset": "brown", "duration": 5, "seed": s})
    with pytest.raises(OverflowError):
        server.submit("produce", {"engine": "noise", "preset": "brown", "duration": 5, "seed": 99})


def test_cancelled_produce_writes_no_release(tmp_path):
    from app.core.pipeline import produce

    class Flag:
        def is_set(self):
            return True
    with pytest.raises(jobs.Cancelled):
        produce({"engine": "noise", "preset": "brown", "duration": 3, "seed": 1, "id": "t-cancel"},
                out_root=tmp_path, cancel=Flag())
    assert not list(tmp_path.rglob("manifest.json"))


def test_cancel_reaches_inside_a_music_render(tmp_path):
    """The flag set on its 4th poll: two checks happen before the render, so the 4th is inside synth.render."""
    from app.core.pipeline import produce

    class Flag:
        n = 0

        def is_set(self):
            self.n += 1
            return self.n >= 4
    f = Flag()
    with pytest.raises(jobs.Cancelled):
        produce({"engine": "music", "style": "house", "duration": 20, "seed": 1, "variations": 1, "id": "t-mc"},
                out_root=tmp_path, cancel=f)
    assert f.n == 4 and not list(tmp_path.rglob("manifest.json"))


def test_range_streaming(registry, monkeypatch):
    root = registry / "root"
    rel = root / "releases" / "x"
    rel.mkdir(parents=True)
    data = bytes(range(256)) * 4  # 1024 bytes
    (rel / "a.mp3").write_bytes(data)
    (rel / "b.flac").write_bytes(b"fLaC" + bytes(60))
    monkeypatch.setattr(server, "ROOT", root)
    monkeypatch.setattr(server, "SERVE_ROOTS", [root / "releases"])
    monkeypatch.setattr(server, "PIDFILE", registry / "d.pid")
    monkeypatch.setattr(server, "PORTFILE", registry / "d.port")
    monkeypatch.setattr(server.library, "scan", lambda *a, **k: [])  # never scan the real 13 GB library here
    port = 8797
    threading.Thread(target=server.serve, args=(port,), daemon=True).start()
    base = f"http://127.0.0.1:{port}"
    for _ in range(50):
        try:
            urllib.request.urlopen(base + "/api/health", timeout=1)
            break
        except OSError:
            time.sleep(0.1)

    def get(path, rng=None, method="GET"):
        req = urllib.request.Request(base + path, method=method, headers={"Range": rng} if rng else {})
        try:
            r = urllib.request.urlopen(req, timeout=5)
            return r.status, r.headers, r.read()
        except urllib.error.HTTPError as e:
            return e.code, e.headers, e.read()
    try:
        code, h, body = get("/files/releases/x/a.mp3")
        assert (code, h["Accept-Ranges"], h["Content-Type"], body) == (200, "bytes", "audio/mpeg", data)
        code, h, body = get("/files/releases/x/a.mp3", "bytes=0-1")
        assert (code, h["Content-Range"], body) == (206, "bytes 0-1/1024", data[:2])
        code, h, body = get("/files/releases/x/a.mp3", "bytes=1000-")
        assert (code, h["Content-Range"], body) == (206, "bytes 1000-1023/1024", data[1000:])
        code, h, body = get("/files/releases/x/a.mp3", "bytes=-24")
        assert (code, body) == (206, data[-24:])
        code, h, body = get("/files/releases/x/a.mp3", "bytes=500-99999")  # end past EOF is clipped
        assert (code, h["Content-Range"]) == (206, "bytes 500-1023/1024")
        code, h, _ = get("/files/releases/x/a.mp3", "bytes=5000-")
        assert (code, h["Content-Range"]) == (416, "bytes */1024")
        code, h, body = get("/files/releases/x/a.mp3", method="HEAD")
        assert (code, h["Content-Length"], body) == (200, "1024", b"")
        assert get("/files/releases/x/b.flac")[1]["Content-Type"] == "audio/flac"
        assert get("/files/releases/x/missing.mp3")[0] == 404
        assert get("/files/releases/..%2F..%2Fsecret.txt")[0] == 404
        g = json.loads(get("/api/genres")[2])["genres"]
        assert any(x["key"] == "afro_house" for x in g)
        assert json.loads(get("/api/experiments")[2]) == {"packs": []}
    finally:
        server.stop()
