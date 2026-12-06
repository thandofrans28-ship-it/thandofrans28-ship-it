"""Long-form harmony experiments must leave the default output alone and never touch the section that
meets a join (that is where carryhold's continuity comes from)."""
from app.composers import theory
from app.core import longform


def _notes(c, track=None):
    return [(n.start, n.dur, n.pitch, round(n.vel, 6), n.track) for n in c.notes if track in (None, n.track)]


def _section_beats(c, name):
    b = 0
    for sec, nbars in c.sections:
        if sec == name:
            return b * 4, (b + nbars) * 4
        b += nbars
    raise KeyError(name)


def test_empty_variation_changes_nothing():
    a = theory.compose("chill", 5, 400, open_start=True, open_end=True)
    b = theory.compose("chill", 5, 400, open_start=True, open_end=True, variation={})
    assert _notes(a) == _notes(b)


def test_b_key_shift_moves_inner_b_only():
    kw = dict(style="chill", seed=5, target_seconds=400, open_start=True, open_end=True, key_root=0)
    a, b = theory.compose(**kw), theory.compose(**kw, variation={"b_key_shift": 5})
    names = [s for s, _ in a.sections]
    assert "B" in names and names[-1] != "B"
    lo, hi = _section_beats(a, "B")
    in_b = lambda n: lo <= n[0] < hi  # noqa: E731
    pa, pb = _notes(a, "pad"), _notes(b, "pad")
    assert [n for n in pa if not in_b(n)] == [n for n in pb if not in_b(n)]  # everything outside B identical
    assert [n for n in pa if in_b(n)] != [n for n in pb if in_b(n)]
    last_lo, _ = _section_beats(a, names[-1])
    assert [n for n in _notes(a) if n[0] >= last_lo] == [n for n in _notes(b) if n[0] >= last_lo]


def test_fresh_and_carryhold_plans_have_no_variation():
    prev = longform.plan_movement("work", 3, 0, None, 170)
    prev["prog_degrees"] = [0, 3, 4, 0]
    for h in ("fresh", "carry", "carryhold"):
        mv = longform.plan_movement("work", 3, 1, prev, 170, harmony=h)
        assert "variation" not in mv and "thin" not in mv
    held = longform.plan_movement("work", 3, 1, prev, 170, harmony="hold_bsection")
    assert held["key_root"] == prev["key_root"] and held["progression_in"] == [0, 3, 4, 0]
    assert "b_fresh_seed" in held["variation"]
