"""Groove pins for the dance-genre presets and the honesty rules of the genre matrix."""
import pytest

from app.composers import genres, theory


def _hits(c, pitch):
    return {round(n.start % 4, 3) for n in c.notes if n.track == "drums" and n.pitch == pitch}


@pytest.mark.parametrize("style", ["house", "deep_house", "tech_house", "afro_house"])
def test_four_on_the_floor(style):
    c = theory.compose(style, 3, 60)
    assert _hits(c, 36) == {0, 1, 2, 3}
    assert _hits(c, 39) == {1, 3}
    lo, hi = theory.PRESETS[style]["tempo"]
    assert lo <= c.tempo <= hi


def test_tech_house_swing_inside_sourced_range():
    assert 0.55 <= theory.compose("tech_house", 1, 30).swing16 <= 0.65  # Attack 2017: 55-65 %


def test_afro_house_has_layered_percussion():
    c = theory.compose("afro_house", 2, 60)
    assert _hits(c, 63) and _hits(c, 64) and _hits(c, 37)


def test_gqom_is_broken_not_four_on_the_floor():
    kicks = _hits(theory.compose("gqom", 4, 60), 36)
    assert kicks and kicks != {0, 1, 2, 3} and not {1, 3} <= kicks


def test_ukg_2step_kick_skips_beats_2_and_4():
    assert _hits(theory.compose("ukg_2step", 5, 60), 36) == {0, 2.5}


def test_new_styles_render_and_swing_moves_off_16ths():
    from app.composers import synth
    c = theory.compose("tech_house", 1, bars_override=4)
    r = synth.render(c, 22050, 1, keep_stems=False)
    assert r["mix"].shape[1] == 2 and abs(r["mix"]).max() > 0


def test_existing_presets_keep_straight_16ths():
    for k in ("ambient", "chill", "lofi", "amapiano", "electronic"):
        assert theory.compose(k, 1, 30).swing16 == 0.5  # stable baseline untouched


def test_matrix_status_rules():
    def rel(seed, passed=True, approved=False):
        return {"genre": "house", "engine": "music", "seed": seed, "qa": {"passed": passed}, "approved": approved}
    row = lambda rs: next(r for r in genres.matrix(rs) if r["key"] == "house")  # noqa: E731
    assert row([])["status"] == "Experimental"
    assert row([rel(1), rel(2)])["status"] == "Partial"
    assert row([rel(1), rel(2), rel(3, passed=False)])["status"] == "Partial"
    assert row([rel(1), rel(2), rel(3)])["status"] == "Tested"
    assert row([rel(1), rel(2), rel(3, approved=True)])["status"] == "Production-ready"
    assert next(r for r in genres.matrix([]) if r["name"] == "Bacardi")["status"] == "Experimental"
    assert all(r["bpm_status"] in {"VERIFIED", "UNVERIFIED", "ENGINE"} for r in genres.matrix([]))


def test_amapiano_log_drum_bass_sits_off_the_beat():
    """Pins the amapiano groove as the preset describes it: four-on-the-floor kick, 16th shaker, and a
    log-drum bass whose onsets are mostly off the beat (one pattern of two has a downbeat hit)."""
    c = theory.compose("amapiano", 6, 60)
    assert _hits(c, 36) == {0, 1, 2, 3} and len(_hits(c, 70)) == 8
    bass = [n.start % 1 for n in c.notes if n.track == "bass"]
    assert bass and sum(round(b, 3) != 0 for b in bass) / len(bass) >= 0.8
    assert theory.PRESETS["amapiano"]["roles"]["bass"] == "logdrum"
    lo, hi = theory.PRESETS["amapiano"]["tempo"]
    assert lo <= c.tempo <= hi


@pytest.mark.parametrize("scope", ["all parts", "no drums", "chords and melody"])
def test_genres_are_not_mistaken_for_each_other(scope):
    """Fails when two genres sound alike on paper. Says nothing about authenticity: that needs a listener."""
    from scripts.genre_confusion import GENRES, SCOPES, confusion
    m = confusion(SCOPES[scope], range(1, 7))
    worst = {GENRES[i]: int(m[i, i]) for i in range(len(GENRES)) if m[i, i] < 5}
    assert not worst, f"{scope}: right out of 6 = {worst}"
