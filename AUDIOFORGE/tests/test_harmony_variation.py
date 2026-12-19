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


def test_thin_inner_keeps_join_sections_full():
    prev = longform.plan_movement("work", 3, 0, None, 400)
    prev["prog_degrees"] = [0, 3, 4, 0]
    mv = next(m for m in (longform.plan_movement("work", s, 1, prev, 400, harmony="hold_develop_inner")
                          for s in range(1, 60)) if "thin" in m)
    assert mv["thin_inner"]
    full = longform.compose_movement("work", {**mv, "thin": [], "thin_inner": False})
    inner = longform.compose_movement("work", dict(mv))
    whole = longform.compose_movement("work", {**mv, "thin_inner": False})
    t = mv["thin"][0]
    first_end = full.sections[0][1] * 4
    last_start = sum(nb for _, nb in full.sections[:-1]) * 4
    edge = lambda c: [(n.start, n.pitch) for n in c.notes if n.track == t and not first_end <= n.start < last_start]  # noqa: E731
    mid = lambda c: [n for n in c.notes if n.track == t and first_end <= n.start < last_start]  # noqa: E731
    assert edge(inner) == edge(full) and edge(full)  # join sections untouched (and the layer was there)
    assert mid(inner) == [] and [n for n in whole.notes if n.track == t] == []
    # an old hold_develop manifest (no thin_inner) still rebuilds to whole-movement thinning
    old = {k: v for k, v in mv.items() if k != "thin_inner"}
    assert [n for n in longform.compose_movement("work", old).notes if n.track == t] == []
