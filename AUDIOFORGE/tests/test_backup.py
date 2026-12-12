"""Backup run / incremental / verify / restore on a synthetic tree (mission 13.2)."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import backup  # noqa: E402


def _tree(root: Path):
    rel = root / "releases" / "r1"
    rel.mkdir(parents=True)
    (rel / "manifest.json").write_text(json.dumps({"status": "AWAITING_HUMAN_APPROVAL"}))
    (rel / "song.wav").write_bytes(b"RIFF" + bytes(range(256)) * 40)
    (rel / "song.mp3").write_bytes(b"ID3derived")  # class C: not in the default backup
    (root / "voice-data").mkdir()
    (root / "voice-data" / "take.wav").write_bytes(b"private")
    (root / "config" / "user-presets" / "p").mkdir(parents=True)
    (root / "config" / "user-presets" / "p" / "v1.json").write_text("{}")


def test_backup_is_incremental_verified_and_restorable(tmp_path):
    src, dest = tmp_path / "src", tmp_path / "drive"
    _tree(src)
    first = backup.run(dest, root=src)
    assert first["copied"] == first["files"] == 4  # manifest + wav (B), voice (F), preset (A); mp3 skipped
    again = backup.run(dest, root=src)
    assert again["copied"] == 0 and again["skipped"] == 4
    assert backup.verify(dest)["ok"]

    (src / "releases" / "r1" / "song.wav").write_bytes(b"RIFF changed")  # a changed master
    third = backup.run(dest, root=src)
    assert third["copied"] == 1
    box = dest / "AUDIOFORGE-backup" / "files" / "releases" / "r1"
    assert len(list(box.glob("song*.wav"))) == 2  # the old copy is kept, never overwritten

    out = tmp_path / "restored"
    r = backup.restore(dest, out)
    assert r["restored"] == 4 and not r["conflicts"]
    assert (out / "releases" / "r1" / "song.wav").read_bytes() == b"RIFF changed"
    assert not (out / "releases" / "r1" / "song.mp3").exists()

    (out / "voice-data" / "take.wav").write_bytes(b"edited locally")
    assert backup.restore(dest, out)["conflicts"] == ["voice-data/take.wav"]  # never overwrites a different file

    stored = dest / "AUDIOFORGE-backup" / "files" / "voice-data" / "take.wav"
    stored.write_bytes(b"bit rot")
    v = backup.verify(dest)
    assert not v["ok"] and v["mismatched"] == ["voice-data/take.wav"]
    assert backup.status(dest)["versions"] == 3


def test_backup_refuses_a_destination_inside_the_project(tmp_path):
    import pytest
    with pytest.raises(SystemExit):
        backup.main(["run", str(backup.ROOT / "logs" / "x")])
