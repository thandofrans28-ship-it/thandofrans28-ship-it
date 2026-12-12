"""Mission P1: batch feeder (queue, duplicates, cancel, resume after a restart, export), album planner and
versioned user presets. No audio is rendered: the queue and registry are faked."""
import json

import pytest

from app.core import batch, user_presets


@pytest.fixture
def bdir(tmp_path, monkeypatch):
    monkeypatch.setattr(batch, "BATCH_DIR", tmp_path / "batches")
    return tmp_path


class FakeQueue:
    """submit/list_jobs stand-ins: room for `cap` queued jobs; jobs change state when the test says so."""

    def __init__(self, cap=2):
        self.cap, self.jobs, self.n = cap, {}, 0

    def submit(self, kind, args):
        if sum(j["state"] in ("queued", "running") for j in self.jobs.values()) >= self.cap:
            raise OverflowError("full")
        self.n += 1
        jid = f"job{self.n}"
        self.jobs[jid] = {"id": jid, "state": "queued", "args": args}
        return self.jobs[jid]

    def list_jobs(self, limit=50):
        return list(self.jobs.values())

    def finish(self, jid, state="done"):
        self.jobs[jid].update(state=state, result={"job": f"rel-{jid}"} if state == "done" else None)


def brief(seed):
    return {"engine": "noise", "preset": "brown", "duration": 5, "seed": seed}


def test_feeder_respects_queue_room_and_finishes(bdir):
    q = FakeQueue(cap=2)
    b = batch.create("t", [brief(s) for s in (1, 2, 3)])
    batch.tick(q.submit, q.list_jobs)
    assert [i["state"] for i in batch.load(b["id"])["items"]] == ["queued", "queued", "pending"]
    q.finish("job1")
    batch.tick(q.submit, q.list_jobs)
    items = batch.load(b["id"])["items"]
    assert [i["state"] for i in items] == ["done", "queued", "queued"] and items[0]["release"] == "rel-job1"
    q.finish("job2"), q.finish("job3", "failed")
    batch.tick(q.submit, q.list_jobs)
    assert batch.load(b["id"])["state"] == "done"


def test_duplicate_items_refused_and_bad_brief_refuses_whole_batch(bdir):
    with pytest.raises(ValueError, match="same render"):
        batch.create("t", [brief(1), brief(1) | {"title": "other name, same audio"}])
    with pytest.raises(ValueError):
        batch.create("t", [brief(1), {"engine": "noise", "preset": "no-such-preset"}])
    assert not list((bdir / "batches").glob("*.json")) if (bdir / "batches").exists() else True


def test_resume_after_restart_resubmits_died_jobs(bdir):
    q = FakeQueue(cap=5)
    b = batch.create("t", [brief(1), brief(2)])
    batch.tick(q.submit, q.list_jobs)
    q.finish("job1")
    q.jobs["job2"]["state"] = "died"  # the dashboard that owned it stopped
    batch.tick(q.submit, q.list_jobs)
    items = batch.load(b["id"])["items"]
    assert items[0]["state"] == "done" and items[1]["state"] == "queued" and items[1]["job"] == "job3"


def test_cancel_one_and_cancel_all(bdir):
    q = FakeQueue(cap=5)
    stopped = []
    b = batch.create("t", [brief(s) for s in (1, 2, 3)])
    batch.tick(q.submit, q.list_jobs)
    batch.cancel(b["id"], 2, stopped.append)
    assert stopped == ["job2"] and batch.load(b["id"])["items"][1]["state"] == "cancelled"
    batch.cancel(b["id"], None, stopped.append)
    got = batch.load(b["id"])
    assert stopped == ["job2", "job1", "job3"] and got["state"] == "cancelled"
    batch.tick(q.submit, q.list_jobs)  # a cancelled batch is never fed again
    assert q.n == 3


def test_export_points_at_releases_without_copying(bdir):
    q = FakeQueue(cap=5)
    b = batch.create("t", [brief(1)])
    batch.tick(q.submit, q.list_jobs)
    q.finish("job1")
    batch.tick(q.submit, q.list_jobs)
    rel = bdir / "releases" / "rel-job1"
    rel.mkdir(parents=True)
    (rel / "manifest.json").write_text(json.dumps({"title": "One", "status": "AWAITING_HUMAN_APPROVAL",
                                                   "files": {"master_flac": "a.flac"}, "qa": {"duration_s": 5.0},
                                                   "metadata": {"seed": 1, "bpm": None}}))
    out = batch.export(b["id"], root=bdir)
    d = bdir / "batches" / b["id"]
    assert out["tracks"] == 1 and "../../releases/rel-job1/a.flac" in (d / "playlist.m3u8").read_text()
    assert not list(d.glob("*.flac"))  # nothing copied
    assert "One" in (d / "tracks.csv").read_text()


def test_album_plan_arc_keys_tempos_and_metadata():
    from app.composers import theory
    briefs = batch.plan_album("Night Atlas", "ambient", 7, seed=3, key_root=0)
    lo, hi = theory.PRESETS["ambient"]["tempo"]
    tempos = [b["tempo"] for b in briefs]
    assert all(lo <= t <= hi for t in tempos) and tempos.index(max(tempos)) == 4  # climax at ~70 %
    assert tempos[0] == tempos[-1] == min(tempos)
    assert briefs[0]["key_root"] == briefs[-1]["key_root"] == 0  # home key at both ends
    assert {b["key_root"] for b in briefs} <= {0, 7, 2}  # at most two steps round the circle of fifths
    assert len({b["scale"] for b in briefs}) == 1 and len({b["seed"] for b in briefs}) == 7
    assert [b["track_number"] for b in briefs] == list(range(1, 8)) and briefs[0]["album"] == "Night Atlas"
    from app.core.pipeline import plan
    assert plan(briefs[3])["meta"]["track_count"] == 7  # every brief is a valid produce brief


def test_user_presets_versions_restore_compare_and_builtins(tmp_path):
    r = tmp_path / "presets"
    a = user_presets.save("calm-brown", brief(1) | {"title": "dropped"}, root=r)
    assert a["version"] == 1 and "title" not in a["brief"]
    user_presets.save("calm-brown", brief(2), root=r)
    assert user_presets.versions("calm-brown", r) == [1, 2]
    assert user_presets.compare("calm-brown", 1, 2, r) == {"seed": [1, 2]}
    back = user_presets.restore("calm-brown", 1, r)
    assert back["version"] == 3 and back["brief"]["seed"] == 1 and user_presets.versions("calm-brown", r) == [1, 2, 3]
    user_presets.duplicate("calm-brown", "calm-copy", r)
    assert [p["name"] for p in user_presets.list_all(r)] == ["calm-brown", "calm-copy"]
    tagged = user_presets.brief_for("calm-brown", root=r)
    assert (tagged["preset_name"], tagged["preset_version"]) == ("calm-brown", 3)
    with pytest.raises(ValueError, match="built-in"):
        user_presets.save("brown", brief(1), root=r)
    with pytest.raises(ValueError):
        user_presets.save("../evil", brief(1), root=r)
    with pytest.raises(ValueError):
        user_presets.save("bad-brief", {"engine": "nope"}, root=r)


def test_dashboard_batch_request_album_and_bad_input(bdir):
    from app.dashboard import server
    b = server.batch_request({"album": {"title": "Night Atlas", "style": "ambient", "tracks": 4, "duration": 60, "seed": 2}})
    assert b["kind"] == "album" and len(b["items"]) == 4 and b["items"][0]["brief"]["album"] == "Night Atlas"
    assert all(i["brief"]["batch_id"] == b["id"] for i in b["items"])
    with pytest.raises(ValueError):
        server.batch_request({"album": {"title": "x", "style": "not-a-style", "tracks": 4}})
    with pytest.raises(ValueError):
        server.batch_request({"items": "nope"})
