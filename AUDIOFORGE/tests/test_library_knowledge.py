"""Library scan (real file facts) and the vault link graph, on synthetic files only."""
import json

import numpy as np
import soundfile as sf

from app.core import knowledge, library


def test_file_info_reports_missing_empty_and_real(tmp_path):
    assert library.file_info(tmp_path / "nope.wav")["error"] == "missing"
    (tmp_path / "e.wav").write_bytes(b"")
    assert library.file_info(tmp_path / "e.wav")["error"] == "empty file"
    (tmp_path / "bad.wav").write_bytes(b"not audio at all")
    assert library.file_info(tmp_path / "bad.wav")["error"].startswith("unreadable")
    sf.write(tmp_path / "ok.flac", np.zeros((48000, 2)), 48000, subtype="PCM_24")
    i = library.file_info(tmp_path / "ok.flac")
    assert (i["ok"], i["bit_depth"], i["sample_rate"], i["channels"], i["duration_s"]) == (True, 24, 48000, 2, 1.0)


def test_scan_entry_matches_preview_to_master(tmp_path):
    rel = tmp_path / "releases" / "job1"
    rel.mkdir(parents=True)
    sf.write(rel / "m.flac", np.zeros((48000 * 2, 2)), 48000, subtype="PCM_24")
    sf.write(rel / "p.wav", np.zeros((48000 * 2, 2)), 48000)  # stands in for the MP3 preview
    (rel / "manifest.json").write_text(json.dumps({"job": "job1", "engine": "music", "status": "AWAITING_HUMAN_APPROVAL",
                                                   "files": {"master_flac": "m.flac", "mp3": "p.wav"},
                                                   "generation_settings": {"style": "house"}, "selected_seed": 7}))
    [e] = library.scan(tmp_path)
    assert (e["genre"], e["seed"], e["preview_matches_master"], e["playable"]) == ("house", 7, True, True)
    assert library.scan(tmp_path)[0] is e  # cached: nothing re-read while the manifest is unchanged


def test_cancelled_render_stays_out_of_the_library(tmp_path):
    """Mission 4.2: cancelled output never enters the completed library. 12 Dec 2026: five CANCELLED
    long-form manifests were listed as playable tracks. Their files stay on disk; only the listing changes."""
    for job, status in (("done1", "AWAITING_HUMAN_APPROVAL"), ("cut1", "CANCELLED")):
        rel = tmp_path / "releases" / job
        rel.mkdir(parents=True)
        sf.write(rel / "m.flac", np.zeros((4800, 2)), 48000)
        (rel / "manifest.json").write_text(json.dumps({"job": job, "status": status, "files": {"master_flac": "m.flac"}}))
    assert [e["job"] for e in library.scan(tmp_path)] == ["done1"]
    assert sorted(e["job"] for e in library.scan(tmp_path, include_cancelled=True)) == ["cut1", "done1"]
    assert (tmp_path / "releases" / "cut1" / "m.flac").exists()


def test_vault_graph_counts(tmp_path):
    proj = tmp_path / "P"
    proj.mkdir()
    (proj / "Home.md").write_text("# Home\n[[A]] [[B|bee]] [[Missing]] `[[InCode]]`\n" + "x" * 300)
    (proj / "A.md").write_text("back to [[Home]]\n" + "x" * 300)
    (proj / "B.md").write_text("tiny")
    (proj / "Lonely.md").write_text("no links\n" + "x" * 300)
    (tmp_path / "Elsewhere.md").write_text("outside the project")
    g = knowledge.graph(tmp_path, "P")
    assert g["notes"] == 4 and g["links"] == 4 and g["resolved_links"] == 3
    assert [b["link"] for b in g["broken_links"]] == ["Missing"]
    assert g["orphans"] == ["P\\Lonely.md"] or g["orphans"] == ["P/Lonely.md"]
    assert len(g["placeholders"]) == 1 and g["placeholders"][0].endswith("B.md")
    assert g["hubs"][0]["inbound"] == 1


def test_truncated_master_invalidates_cached_entry_and_version(tmp_path):
    folder = tmp_path / "releases" / "audio"
    folder.mkdir(parents=True)
    wav = folder / "export.wav"
    sf.write(wav, np.zeros((4800, 2)), 48000)
    (folder / "manifest.json").write_text(json.dumps({
        "job": "audio", "engine": "music", "files": {"master_wav": "export.wav"}
    }))
    before = library.scan(tmp_path)
    assert before[0]["master"]["ok"]
    wav.write_bytes(b"")
    after = library.scan(tmp_path)
    assert not after[0]["playable"]
    assert after[0]["master"]["error"] == "empty file"
    assert library.version(before) != library.version(after)
