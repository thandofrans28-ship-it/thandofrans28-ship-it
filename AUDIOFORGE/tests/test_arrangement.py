"""Builds-and-drops arrangement (app/composers/arrangement.py) and the techno / drum and bass presets."""
import hashlib

import numpy as np
import pytest

from app.composers import arrangement, synth, theory


def _hits(c, pitch, sec=None):
    spans = {n: (a, b) for n, a, b in _beats(c)}
    lo, hi = spans[sec] if sec else (0, 1e9)
    return {round(n.start % 4, 3) for n in c.notes
            if n.track == "drums" and n.pitch == pitch and lo <= n.start < hi}


def _beats(c):
    out, bar = [], 0
    for name, n in c.sections:
        out.append((name, bar * 4.0, (bar + n) * 4.0))
        bar += n
    return out


def _in(c, sec, track=None, pitch=None):
    lo, hi = next((a, b) for n, a, b in _beats(c) if n == sec)
    return [n for n in c.notes if lo <= n.start < hi and (track is None or n.track == track)
            and (pitch is None or n.pitch == pitch)]


# Note-level fingerprints of every preset that existed before the arrangement engine (compose(style, 1, 30)),
# taken from commit 2f1bbf7 and checked equal to the new code on 2026-12-12. A change here changes the stable
# baseline: do it on purpose or not at all.
# 2026-12-20: nine genres re-taken on purpose when they got their own chord and tune rhythms (theory.GENRE_CHORDS,
# GENRE_CELLS). The other seven still match 2f1bbf7.
BASELINE = {
    "afro_house": "b006cb36a734db61", "amapiano": "c4d437c3b6aadc94", "ambient": "8acbc7aeb670573b",
    "atmospheric": "bcd0f98a3c1b689f", "background": "ad748818cd1c4212", "chill": "6e010615f0fa9839",
    "cinematic": "8551e11ad1d542d6", "deep_house": "d50fbbea2a79fe6a", "electronic": "ac0e56f5c76acc82",
    "focus": "61f1d46f07476da4", "game": "1038f0b4849b83b4", "gqom": "131e56851f846c3f",
    "house": "32687a74c7f87ea9", "lofi": "0a78022a93f193ef", "tech_house": "680c4b7b2cdc6bfd",
    "ukg_2step": "57e2d8154069e36d",
}


@pytest.mark.parametrize("style", sorted(BASELINE))
def test_existing_presets_are_unchanged(style):
    c = theory.compose(style, 1, 30)
    s = repr((c.tempo, c.key_root, c.scale, c.sections,
              [(n.start, n.dur, n.pitch, round(n.vel, 12), n.track) for n in c.notes]))
    assert hashlib.sha256(s.encode()).hexdigest()[:16] == BASELINE[style]


@pytest.mark.parametrize("style", ["techno", "dnb"])
def test_form_is_intro_build_drop_breakdown_build_drop_outro(style):
    c = theory.compose(style, 1, 180)
    names = [n for n, _ in c.sections]
    assert names[:6] == ["intro", "build", "drop", "breakdown", "build2", "drop2"] and names[-1] == "outro"
    bars = dict(c.sections)
    assert bars["intro"] == bars["drop"] == bars["breakdown"] == 16 and bars["build"] == 8  # NI: 16-bar sections


def test_length_follows_the_request():
    for style, t in (("techno", 90), ("techno", 300), ("dnb", 180), ("dnb", 300)):
        c = theory.compose(style, 2, t)
        assert abs(c.seconds - t) / t < 0.3, (style, t, c.seconds)
    long = [n for n, _ in theory.compose("techno", 2, 300).sections]
    assert "breakdown2" in long and "drop3" in long and long[-1] == "outro"
    assert arrangement.kind("drop3") == "drop2" and arrangement.kind("breakdown2") == "breakdown"


def test_kick_held_back_in_intro_and_breakdown_present_in_drop():
    c = theory.compose("techno", 3, 180)
    assert not _in(c, "intro", "drums", 36) and not _in(c, "breakdown", "drums", 36)  # NI techno
    assert not _in(c, "breakdown", "drums", 46)
    assert _hits(c, 36, "drop") == {0, 1, 2, 3}
    assert _in(c, "breakdown", "pad") and not _in(c, "intro", "pad")


def test_build_has_accelerating_roll_riser_and_silent_last_beat():
    c = theory.compose("techno", 4, 180)
    lo, hi = next((a, b) for n, a, b in _beats(c) if n == "build")
    snares = sorted(n.start for n in _in(c, "build", "drums", 38))
    q = (hi - lo) / 4
    per_quarter = [sum(lo + i * q <= s < lo + (i + 1) * q for s in snares) for i in range(4)]
    assert per_quarter[0] < per_quarter[1] < per_quarter[2] <= per_quarter[3]
    riser = _in(c, "build", "fx")
    assert len(riser) == 1 and riser[0].start == lo and riser[0].start + riser[0].dur == hi - 1
    assert not [n for n in c.notes if hi - 1 <= n.start < hi]  # the gap before the drop
    assert not [n for n in _in(c, "build", "drums", 36) if n.start >= (lo + hi) / 2]  # kick leaves
    assert _hits(c, 49, "drop") == {0}  # crash on the drop downbeat


def test_dnb_groove_matches_source():
    c = theory.compose("dnb", 5, 180)
    assert _hits(c, 36, "drop") == {0, 2.5}           # kicks on the 1st and 6th 8th notes
    assert {1, 3} <= _hits(c, 38, "drop")              # snares on beats 2 and 4 (+3.5 phrase-end extra)
    assert _hits(c, 38, "drop") - {1, 3} == {3.5}
    assert not _in(c, "outro", "bass")                 # bassless outro
    assert 170 <= c.tempo <= 174


def test_techno_tempo_inside_sourced_range():
    for seed in range(6):
        assert 125 <= theory.compose("techno", seed, 60).tempo <= 140


def test_loop_and_bar_override_fall_back_to_ab_form():
    assert [n for n, _ in theory.compose("techno", 1, 30, loop=True).sections][0] == "A"
    assert [n for n, _ in theory.compose("dnb", 1, bars_override=4).sections] == ["A"]  # rounds up to a chord cycle
    with pytest.raises(ValueError):
        theory.compose("techno", 1, 60, variation={"mel_shift": 2})


def test_drops_are_louder_than_intro_and_breakdown():
    """Renders a 60 s request (4-bar sections). Pins the energy shape, not musical quality."""
    c = theory.compose("techno", 2, 60)
    sr = 22050
    m = synth.render(c, sr, 2, 0.2, keep_stems=False)["mix"]
    db = {n: 20 * np.log10(np.sqrt((m[int(a * sr):int(b * sr)] ** 2).mean()) + 1e-12)
          for n, a, b in arrangement.section_spans(c)}
    assert db["drop"] - db["breakdown"] >= 4 and db["drop"] - db["intro"] >= 4
    assert db["drop2"] >= db["drop"] - 0.5 and db["outro"] < db["drop2"]


def test_riser_rises_and_ends_clean():
    x = synth.riser(2.0, 0.8, 22050, np.random.default_rng(1))
    q = len(x) // 4
    rms = [np.sqrt((x[i * q:(i + 1) * q] ** 2).mean()) for i in range(4)]
    assert rms[0] < rms[1] < rms[2] < rms[3] and abs(x[-1]) < 1e-6
