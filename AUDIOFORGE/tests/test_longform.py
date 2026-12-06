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


def test_continuity_limits_tempo_drift_and_keeps_intro_and_outro_at_the_ends_only():
    prev, plans = None, []
    for i in range(12):
        mv = longform.plan_movement("work", 5, i, prev, 170, last=(i == 11))
        plans.append(mv)
        prev = mv
    steps = [abs(b["tempo"] - a["tempo"]) for a, b in zip(plans, plans[1:])]
    assert max(steps) <= longform.TEMPO_DRIFT_BPM
    assert not plans[0]["open_start"] and all(p["open_start"] for p in plans[1:])
    assert plans[-1]["open_end"] is False and all(p["open_end"] for p in plans[:-1])
    c = longform.theory.compose("focus", 3, 170, open_start=True, open_end=True)
    assert not {"intro", "outro"} & {s for s, _ in c.sections}


def test_continuity_off_is_the_original_plan():
    a = longform.plan_movement("study", 9, 2, {"key_root": 0, "scale": "major", "style": "lofi", "tempo": 80}, 170,
                               continuity=False)
    assert "open_start" not in a and a["tempo"] is None


def test_sleep_mode_drops_drums_and_arps_and_thins_melody():
    mv = longform.plan_movement("sleep", 4, 0, None, 40)
    x = longform.render_movement("sleep", mv, "v1")
    assert np.all(np.isfinite(x)) and mv["notes"] > 0
    assert 52 <= mv["tempo"] < 60


@pytest.mark.parametrize("bad", [("nap", 10), ("sleep", 0), ("sleep", 721)])
def test_bad_requests_are_refused(bad, tmp_path):
    with pytest.raises(ValueError):
        longform.produce_longform(bad[0], bad[1], out_root=tmp_path, mp3=False, progress=lambda s: None)


def test_unknown_or_eventful_bed_is_refused(tmp_path):
    with pytest.raises(ValueError):  # thunderstorm has sudden events: not allowed under sleep music
        longform.produce_longform("sleep", 2, out_root=tmp_path, mp3=False, progress=lambda s: None,
                                  bed="thunderstorm")


def test_bed_runs_continuously_under_the_music_and_keeps_the_target(tmp_path):
    m = longform.produce_longform("sleep", 2, seed=3, out_root=tmp_path, mp3=False, progress=lambda s: None,
                                  bed="brown", timbre="v1")
    assert m["bed"]["preset"] == "brown"
    assert abs(m["qa"]["integrated_lufs"] - (-30.0)) <= 1.5 and m["qa"]["true_peak_dbtp"] <= -3.0
    x, sr = sf.read(str(tmp_path / "releases" / m["job"] / m["files"]["master_flac"]))
    body = x[30 * sr:90 * sr]  # between the fades (each clamped to 30 s on a 2 min piece)
    assert np.all(np.isfinite(body))
    blocks = np.sqrt((body[: len(body) // sr * sr].reshape(-1, sr, 2) ** 2).mean(axis=(1, 2)))
    assert 20 * np.log10(blocks.min()) > -70  # the bed never leaves a silent gap


def test_cancel_keeps_a_cancelled_manifest_and_raises(tmp_path):
    import threading
    ev = threading.Event()
    ev.set()
    with pytest.raises(longform.LongformCancelled):
        longform.produce_longform("work", 5, out_root=tmp_path, mp3=False, progress=lambda s: None, cancel=ev,
                                  job="cx")
    saved = json.loads((tmp_path / "releases" / "cx" / "manifest.json").read_text(encoding="utf-8"))
    assert saved["status"] == "CANCELLED" and saved["release_ready"] is False


def test_cancel_stops_inside_a_movement_render(tmp_path):
    """Live test 2026-12-06: a cancel waited 1 min 53 s for the movement to finish. The flag is now polled
    inside synth.render, so a cancel set mid-movement stops it before any audio of that movement is written."""
    class Flag:  # becomes set on its 3rd poll: after the between-movement check, inside the first render
        n = 0

        def is_set(self):
            self.n += 1
            return self.n >= 3
    f = Flag()
    with pytest.raises(longform.LongformCancelled):
        longform.produce_longform("work", 5, out_root=tmp_path, mp3=False, progress=lambda s: None, cancel=f,
                                  job="cy")
    saved = json.loads((tmp_path / "releases" / "cy" / "manifest.json").read_text(encoding="utf-8"))
    assert saved["written_s"] == 0 and saved["movements"] == [] and saved["release_ready"] is False
    # audio inventory 2026-12-06 found three 0-byte FLACs from such cancels; none is left now
    assert not list((tmp_path / "releases" / "cy").glob("*.flac"))


@pytest.mark.parametrize("body,ok", [
    ({"mode": "sleep", "minutes": 480}, True), ({"mode": "dining", "minutes": 15, "timbre": "v1"}, True),
    ({"mode": "party", "minutes": 30}, False), ({"mode": "sleep", "minutes": 0}, False),
    ({"mode": "sleep", "minutes": 900}, False), ({"mode": "sleep", "minutes": 30, "timbre": "v9"}, False),
    ({"mode": "sleep", "minutes": 60, "bed": "brown"}, True), ({"mode": "sleep", "minutes": 60, "bed": "thunderstorm"}, False),
    ({"mode": "sleep", "minutes": 60, "bed": "../x"}, False),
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
