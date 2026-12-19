"""Pin musical differences and prevent telemetry from claiming unreviewed genre matches."""
import pytest

from app.composers import genres, sketches, theory
from scripts.genre_matrix import MISSION


def test_registry_covers_requested_names_once():
    rows = genres.matrix([])
    names = [row["name"].casefold() for row in rows]
    assert len(set(names)) == len(names)
    for family in MISSION.values():
        for label in family:
            assert label.casefold() in names
    assert {r["preset"] for r in rows if r["preset"]} == set(theory.PRESETS)
    unavailable = next(r for r in rows if r["name"] == "Bacardi")
    assert not unavailable["preset"] and not unavailable["engine"]


@pytest.mark.parametrize("key", sorted(sketches.SKETCHES))
def test_sketch_plays_its_own_instrumental_pattern(key):
    spec = sketches.SKETCHES[key]
    for seed in (7, 19, 47):
        song = theory.compose(key, seed, 12, loop=True)
        assert spec.tempo[0] <= song.tempo <= spec.tempo[1]
        assert song.roles["pad"] == spec.harmony
        assert song.roles.get("bass") == spec.low
        assert all(0 < n.dur and n.start >= 0 and 0 < n.vel <= 1 for n in song.notes)
        first = [n for n in song.notes if n.start < 4]
        assert {round(n.start*4) for n in first if n.track == "drums" and n.pitch == 36} == set(spec.kick)
        assert {round(n.start*4) for n in first if n.track == "bass"} == set(spec.bass)
        if not spec.kick:
            assert not any(n.track == "drums" for n in song.notes)
        if key != "guitar_instrumental":
            assert {round(n.start*4) for n in first if n.track == "pad"} == {k for k, _ in spec.chords}
    releases = [{"genre": key, "engine": "music", "seed": s, "qa": {"passed": True}, "approved": True}
                for s in range(3)]
    row = next(r for r in genres.matrix(releases) if r["key"] == key)
    assert row["status"] == "Experimental"
    assert row["bpm_status"] == "ENGINE"


def test_kick_and_bass_accents_are_distinct():
    profiles = [(x.kick, x.bass, x.chords, x.harmony, x.lead) for x in sketches.SKETCHES.values()]
    assert len(set(profiles)) == len(profiles)
    assert sketches.SKETCHES["private_school_amapiano"].low == "logdrum"
    assert sketches.SKETCHES["afro_tech"].low == "sub"
    assert sketches.SKETCHES["trap"].back == (8,)
    assert sketches.SKETCHES["boom_bap"].back == (4, 12)
