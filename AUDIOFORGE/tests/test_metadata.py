"""Release metadata and the music plan overrides (tempo, key, scale) used by album planning."""
import pytest

from app.core import metadata, pipeline


def test_overrides_are_validated_and_carried():
    p = pipeline.plan({"engine": "music", "style": "chill", "tempo": 120, "key_root": 14, "scale": "dorian"})
    assert (p["tempo"], p["key_root"], p["scale"]) == (120.0, 2, "dorian")
    for bad in ({"tempo": 300}, {"tempo": 20}, {"scale": "blues"}):
        with pytest.raises(ValueError):
            pipeline.plan({"engine": "music", **bad})


def test_no_override_leaves_the_preset_in_charge():
    p = pipeline.plan({"engine": "music", "style": "chill"})
    assert not {"tempo", "key_root", "scale"} & set(p)


def test_meta_only_describes_and_every_engine_has_it():
    p = pipeline.plan({"engine": "music", "album": "A", "track_number": 2, "mood": "", "unknown": 1})
    assert p["meta"] == {"album": "A", "track_number": 2}
    assert pipeline.plan({"engine": "game"})["meta"] == {}


def test_metadata_fabricates_nothing():
    m = metadata.build({})
    assert m["artist"] == metadata.PROJECT_ID
    assert m["album"] is None and m["bpm"] is None and m["key"] is None
    assert m["approved_by_human"] is False
    assert not {"isrc", "upc", "copyright_owner"} & set(m)


def test_metadata_reads_album_fields_from_the_plan():
    p = pipeline.plan({"engine": "music", "style": "chill", "tempo": 100, "album": "Night", "track_number": 3})
    m = metadata.build({"plan": p, "engine": "music", "generation_settings": {"style": "chill", "tempo": 100, "key": "D dorian"}})
    assert (m["album"], m["track_number"], m["bpm"], m["key"], m["genre"]) == ("Night", 3, 100, "D dorian", "chill")
    assert m["render_config"]["tempo"] == 100.0
