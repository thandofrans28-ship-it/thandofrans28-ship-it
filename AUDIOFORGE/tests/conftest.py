import pytest


@pytest.fixture(autouse=True)
def _isolated_job_registry(tmp_path, monkeypatch):
    """Tests never write to the real logs/jobs, and a real render running on the machine (or low RAM)
    never makes a test refuse to start. test_jobs.py re-enables the checks it tests."""
    from app.core import jobs
    monkeypatch.setattr(jobs, "JOBS_DIR", tmp_path / "jobs-registry")
    monkeypatch.setenv("AUDIOFORGE_ALLOW_PARALLEL", "1")
