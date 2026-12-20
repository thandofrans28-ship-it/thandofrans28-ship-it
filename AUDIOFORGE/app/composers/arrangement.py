"""Builds-and-drops arrangement for dance presets that set arrangement="edm" (techno, drum and bass).

Sourced (URLs and quotes in app/composers/genres.py and the vault genre note):
- Native Instruments, "How to make techno": a 16-bar intro that brings parts in gradually, the kick and open
  hat held back until the main section, a 16-bar breakdown without kick or open hat in which the pads enter.
- Native Instruments, "How to produce a drum and bass track": 16-bar sections; a breakdown, then "the beats
  and bass then drop"; a bassless outro.
Design choices (no source; a listener judges them):
- builds are half a section long; a snare roll doubles its rate every quarter of the build and its velocity
  rises; a noise riser spans the build; the kick and bass leave in the second half of the build;
- the last beat before each drop is silent; a crash marks each drop downbeat.

Presets without arrangement="edm" never reach this module, so their output is unchanged.
"""
from __future__ import annotations

import numpy as np

from app.composers import theory

FORM = [("intro", 1.0), ("build", 0.5), ("drop", 1.0), ("breakdown", 1.0), ("build2", 0.5), ("drop2", 1.0),
        ("outro", 1.0)]
UNITS = (16, 8, 4, 2)  # bars per full section; the largest that fits the requested length is used

LAYERS = {
    "intro": {"hat", "perc"},                 # second half adds "snare" and "bass" (see _layers)
    "build": {"hat", "perc", "kick", "snare", "bass", "pad", "roll", "riser"},
    "drop": {"kick", "snare", "hat", "open", "perc", "bass", "melody", "crash"},
    "breakdown": {"pad", "melody", "hat"},    # no kick, no open hat (NI techno)
    "build2": {"hat", "perc", "kick", "snare", "bass", "pad", "melody", "roll", "riser"},
    "drop2": {"kick", "snare", "hat", "open", "perc", "bass", "melody", "pad", "arp", "crash"},
    "outro": {"kick", "snare", "hat", "perc"},  # bassless (NI drum and bass)
}
ENERGY = {"intro": 0.45, "build": 0.7, "drop": 0.9, "breakdown": 0.5, "build2": 0.75, "drop2": 1.0, "outro": 0.45}
DRUM_ROLE = {36: "kick", 38: "snare", 39: "snare", 42: "hat", 70: "hat", 46: "open", 37: "perc", 63: "perc",
             64: "perc", 47: "perc"}
PHRASE_END = {"dnb": [(38, 3.5)]}  # NI d&b: an extra snare on the final 8th of each 4-bar phrase


def sections(tempo: float, target_seconds: float, open_start=False, open_end=False) -> list[tuple[str, int]]:
    """Section length (unit) closest to the requested duration; past the 16-bar form, more
    breakdown-build-drop cycles go in before the outro (breakdown2, build3, drop3, ...)."""
    form = [(n, f) for n, f in FORM if not (open_start and n == "intro" or open_end and n == "outro")]
    sec_per_bar = 4 * 60.0 / tempo
    length = lambda fm, u: sum(f for _, f in fm) * u * sec_per_bar  # noqa: E731
    unit = min(UNITS, key=lambda u: abs(length(form, u) - target_seconds))
    k = 2
    while unit == UNITS[0] and length(form, unit) + 2.5 * unit * sec_per_bar <= target_seconds * 1.1:
        at = len(form) - (0 if open_end else 1)
        form[at:at] = [(f"breakdown{k}", 1.0), (f"build{k + 1}", 0.5), (f"drop{k + 1}", 1.0)]
        k += 1
    return [(n, max(1, int(round(f * unit)))) for n, f in form]


def kind(sec: str) -> str:
    """Layer-table key: build3 and drop3 behave like build2 and drop2; breakdown2 like breakdown."""
    base = sec.rstrip("0123456789")
    return base + "2" if base != sec and base + "2" in LAYERS else base


def _layers(sec: str, b: int, nbars: int) -> set[str]:
    L = set(LAYERS[kind(sec)])
    sec = kind(sec)
    if sec == "intro" and 2 * b >= nbars:
        L |= {"snare", "bass"}
    if sec.startswith("build") and 2 * b >= nbars:
        L -= {"kick", "bass"}
    return L


def write_parts(c: theory.Composition, rng, pr: dict, motif_a, motif_b) -> None:
    kit = theory.DRUM_KITS[pr["drums"]]
    bpc = pr["bars_per_chord"]
    root = 48 + c.key_root
    mel_pool = theory.scale_pitches(c.key_root, c.scale, 62, 86)
    prev_voicing, bar, last_pitch = None, 0, None
    for sec, nbars in c.sections:
        e = ENERGY[kind(sec)]
        first_note = len(c.notes)
        end_beat = (bar + nbars) * c.beats_per_bar
        breakdown = kind(sec) == "breakdown"
        motif = motif_b if breakdown else motif_a
        plan = ["repeat", "transpose", "repeat", "cadence"] if not breakdown else \
               ["repeat", "invert", "rhythm", "cadence"]
        if sec.startswith("build"):
            c.notes.append(theory.Note(bar * 4.0, nbars * 4.0 - 1.0, 60, 0.8, "fx"))  # riser, ends at the gap
        for b in range(nbars):
            ab = bar + b
            beat0 = ab * c.beats_per_bar
            L = _layers(sec, b, nbars)
            deg = c.progression[(ab // bpc) % len(c.progression)]
            tones = theory.chord_tones(root, c.scale, deg, pr["sevenths"])
            if ab % bpc == 0 or b == 0 or prev_voicing is None:
                prev_voicing = theory.voice_lead(prev_voicing, tones)
                if "pad" in L and c.style not in theory.GENRE_CHORDS:
                    dur = min(4.0 * (bpc - ab % bpc), end_beat - beat0)
                    for p in prev_voicing:
                        c.notes.append(theory.Note(beat0, dur, p, 0.45 + 0.2 * e, "pad"))
            if "pad" in L:
                c.notes.extend(theory.chord_hits(c.style, beat0, prev_voicing, e))
            if "bass" in L:
                c.notes.extend(theory._bass_bar(c, rng, beat0, tones[0] - 12 if tones[0] - 12 >= 28 else tones[0], e))
            if "arp" in L:
                arp = sorted(prev_voicing) + [prev_voicing[0] + 12]
                for i in range(16):
                    c.notes.append(theory.Note(beat0 + i * 0.25, 0.22, arp[i % len(arp)] + 12, 0.35 * e, "arp"))
            if "melody" in L:
                ph = theory.develop(motif, rng, plan[b % 4])
                anchor = min(mel_pool, key=lambda p: abs(p - (tones[0] + 24 if last_pitch is None else last_pitch)))
                ai = mel_pool.index(anchor)
                chord_pcs = {t % 12 for t in tones}
                for o, d, s in ph:
                    p = mel_pool[int(np.clip(ai + s, 0, len(mel_pool) - 1))]
                    if o % 2 == 0:
                        p = min((q for q in mel_pool if q % 12 in chord_pcs), key=lambda q: abs(q - p))
                    c.notes.append(theory.Note(beat0 + o, d * 0.95, p, (0.55 + 0.35 * e) * rng.uniform(0.85, 1.0),
                                               "melody"))
                    last_pitch = p
            for note, onsets in kit.items():
                if DRUM_ROLE.get(note) not in L:
                    continue
                for o in onsets:
                    if note in (42, 70) and rng.uniform() > 0.55 + 0.45 * e:
                        continue
                    vel = (0.9 if note == 36 else 0.7 if note in (38, 39) else 0.4) * rng.uniform(0.85, 1.0)
                    c.notes.append(theory.Note(beat0 + o, 0.25, note, vel * (0.7 + 0.3 * e), "drums"))
            if "snare" in L and ab % 4 == 3:
                for note, o in PHRASE_END.get(pr["drums"], []):
                    c.notes.append(theory.Note(beat0 + o, 0.25, note, 0.7, "drums"))
            if "roll" in L:  # 1/4, 1/8, 1/16, 1/32 notes across the four quarters of the build
                q = min(3, 4 * b // nbars)
                step = 1.0 / 2 ** q
                for i in range(int(4 / step)):
                    pos = (b + i * step / 4) / nbars
                    c.notes.append(theory.Note(beat0 + i * step, min(step, 0.25), 38, 0.25 + 0.5 * pos, "drums"))
            if "crash" in L and b == 0:
                c.notes.append(theory.Note(beat0, 2.0, 49, 0.8, "drums"))
        if sec.startswith("build"):  # the silent beat before the drop (the riser and pads stop there too)
            c.notes[first_note:] = [n for n in c.notes[first_note:] if n.start < end_beat - 1.0 or n.track == "fx"]
            for n in c.notes[first_note:]:
                if n.track == "pad":
                    n.dur = min(n.dur, end_beat - 1.0 - n.start)
        bar += nbars


def section_spans(c: theory.Composition) -> list[tuple[str, float, float]]:
    """(name, start_s, end_s) for each section: lets QA measure the energy of builds, drops and breakdowns."""
    out, bar = [], 0
    for name, n in c.sections:
        s = bar * c.beats_per_bar * 60.0 / c.tempo
        bar += n
        out.append((name, s, bar * c.beats_per_bar * 60.0 / c.tempo))
    return out
