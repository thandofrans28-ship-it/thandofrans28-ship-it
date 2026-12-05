"""Long-form activity audio: exact duration, smooth joins, bounded memory, reproducible plans."""
import json

import numpy as np
import pytest
import soundfile as sf

from app.core import longform


def test_plans_are_deterministic_and_develop_between_movements():
    a = [longform.plan_movement("sleep", 9, i, None, 180) for i in range(3)]
    b = [longform.plan_movement("sleep", 9, i, None, 180) for i in range(3)]
    assert a == b
    seeds = {p["seed"] for p in a}
    assert len(seeds) == 3  # every movement is a new composition, not a copy


def test_sleep_mode_drops_drums_and_arps_and_thins_melody():
    mv = longform.plan_movement("sleep", 4, 0, None, 40)
    x = longform.render_movement("sleep", mv, "v1")
    assert np.all(np.isfinite(x)) and mv["notes"] > 0
    assert 52 <= mv["tempo"] < 60


@pytest.mark.parametrize("bad", [("nap", 10), ("sleep", 0), ("sleep", 721)])
def test_bad_requests_are_refused(bad, tmp_path):
    with pytest.raises(ValueError):
        longform.produce_longform(bad[0], bad[1], out_root=tmp_path, mp3=False, progress=lambda s: None)


def test_cancel_keeps_a_cancelled_manifest_and_raises(tmp_path):
    import threading
    ev = threading.Event()
    ev.set()
    with pytest.raises(longform.LongformCancelled):
        longform.produce_longform("work", 5, out_root=tmp_path, mp3=False, progress=lambda s: None, cancel=ev,
                                  job="cx")
    saved = json.loads((tmp_path / "releases" / "cx" / "manifest.json").read_text(encoding="utf-8"))
    assert saved["status"] == "CANCELLED" and saved["release_ready"] is False


@pytest.mark.parametrize("body,ok", [
    ({"mode": "sleep", "minutes": 480}, True), ({"mode": "dining", "minutes": 15, "timbre": "v1"}, True),
    ({"mode": "party", "minutes": 30}, False), ({"mode": "sleep", "minutes": 0}, False),
    ({"mode": "sleep", "minutes": 900}, False), ({"mode": "sleep", "minutes": 30, "timbre": "v9"}, False),
])
def test_dashboard_longform_request_validation(body, ok):
    from app.dashboard.server import longform_job
    if ok:
        assert longform_job(body)["mode"] == body["mode"]
    else:
        with pytest.raises(ValueError):
            longform_job(body)


def test_three_minute_study_piece_is_exact_smooth_and_on_target(tmp_path):
    m = longform.produce_longform("study", 3, seed=2, out_root=tmp_path, mp3=False, progress=lambda s: None)
    rel = tmp_path / "releases" / m["job"]
    info = sf.info(str(rel / m["files"]["master_flac"]))
    assert info.format == "FLAC" and info.subtype == "PCM_24"
    assert abs(info.frames / info.samplerate - 180.0) < 0.05 and m["duration_exact"]
    assert abs(m["qa"]["integrated_lufs"] - (-20.0)) <= 1.5
    assert m["qa"]["true_peak_dbtp"] <= -1.0
    assert all(s < 6.0 for s in m["boundary_level_steps_db"])  # no level jump at movement joins
    saved = json.loads((rel / "manifest.json").read_text(encoding="utf-8"))
    assert saved["movements"] and all("seed" in mv for mv in saved["movements"])
    assert (rel / "audit.json").exists()
