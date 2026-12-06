"""The job registry must report real state: dead processes are 'died', not 'running', and a second
heavy job is refused while one is alive."""
import os
import subprocess
import sys

import pytest

from app.core import jobs


@pytest.fixture(autouse=True)
def tmp_registry(tmp_path, monkeypatch):
    monkeypatch.setattr(jobs, "JOBS_DIR", tmp_path / "jobs")
    monkeypatch.delenv("AUDIOFORGE_ALLOW_PARALLEL", raising=False)
    monkeypatch.setattr(jobs, "memory_gb", lambda: {"free_ram": 0.7, "headroom": 7.6})


def test_run_records_done_progress_and_failure():
    with jobs.run("produce", {"x": 1}) as j:
        jobs.progress(j, "half")
        j["outputs"].append("releases/a")
        jobs._write(j)
    with pytest.raises(ValueError):
        with jobs.run("produce", {}):
            raise ValueError("boom")
    states = sorted((x["state"], x.get("error", "")) for x in jobs.list_jobs())
    assert states == [("done", ""), ("failed", "ValueError('boom')")]
    done = next(x for x in jobs.list_jobs() if x["state"] == "done")
    assert done["progress"][0].endswith("half") and done["outputs"] == ["releases/a"]


def test_second_heavy_job_refused_light_allowed_and_override():
    with jobs.run("longform", {}):
        with pytest.raises(jobs.Busy):
            jobs.start("longform", {})
        jobs.finish(jobs.start("probe", {}, heavy=False), "done")
        os.environ["AUDIOFORGE_ALLOW_PARALLEL"] = "1"
        try:
            jobs.finish(jobs.start("longform", {}), "done")
        finally:
            del os.environ["AUDIOFORGE_ALLOW_PARALLEL"]


def test_low_headroom_refuses_heavy_low_physical_ram_alone_does_not(monkeypatch):
    monkeypatch.setattr(jobs, "memory_gb", lambda: {"free_ram": 0.7, "headroom": 2.0})
    with pytest.raises(jobs.Busy, match="headroom"):
        jobs.start("longform", {})


def test_dead_process_reported_as_died_and_does_not_block():
    p = subprocess.Popen([sys.executable, "-c", "pass"])
    p.wait()
    j = jobs.start("longform", {})
    j["pid"] = p.pid
    jobs._write(j)
    assert jobs.list_jobs()[0]["state"] == "died"
    jobs.finish(jobs.start("longform", {}), "done")  # a dead job holds no lock


def test_cancel_flag_and_path_safety():
    j = jobs.start("longform", {})
    flag = jobs.CancelFlag(j)
    assert not flag.is_set()
    assert jobs.request_cancel(j["id"]) and flag.is_set()
    assert jobs.list_jobs()[0]["cancel_requested"]
    assert not jobs.request_cancel("../x") and not jobs.request_cancel("nope")


def test_pid_alive_and_ram_probe_work_here():
    assert jobs.pid_alive(os.getpid())
    r = jobs.resources()
    assert r["disk_free_gb"] > 0
