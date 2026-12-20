"""Music theory and procedural composition: progressions, motifs, melody, bass, drums, form.

Output is a symbolic Composition (notes in beats) that is rendered to audio by
app/composers/synth.py and exported to MIDI by app/export/export.py.
"""
from __future__ import annotations

import zlib
from dataclasses import dataclass, field

import numpy as np

from app.composers import sketches

SCALES = {
    "major": [0, 2, 4, 5, 7, 9, 11], "minor": [0, 2, 3, 5, 7, 8, 10],
    "dorian": [0, 2, 3, 5, 7, 9, 10], "mixolydian": [0, 2, 4, 5, 7, 9, 10],
    "lydian": [0, 2, 4, 6, 7, 9, 11], "harmonic_minor": [0, 2, 3, 5, 7, 8, 11],
}
NOTE_NAMES = ["C", "C#", "D", "Eb", "E", "F", "F#", "G", "Ab", "A", "Bb", "B"]
ROMAN = ["I", "II", "III", "IV", "V", "VI", "VII"]

# functional harmony: degree -> weighted next degrees (0-based scale degrees)
TRANSITIONS = {
    0: {3: 3, 4: 2, 5: 3, 1: 2, 2: 1},
    1: {4: 4, 6: 1, 3: 1, 0: 1},
    2: {5: 3, 3: 2, 0: 1},
    3: {4: 3, 0: 2, 1: 2, 5: 1, 6: 1},
    4: {0: 5, 5: 2, 3: 1},
    5: {3: 3, 1: 3, 4: 2, 2: 1},
    6: {0: 4, 2: 1, 5: 1},
}

# genre / mood presets. instruments: role -> synth voice
PRESETS = {
    "ambient":   dict(tempo=(60, 76), scales=["lydian", "major", "dorian"], sevenths=True, swing=0.0,
                      bars_per_chord=2, drums=None, roles={"pad": "pad", "melody": "bell", "bass": "sub"},
                      density=0.35, reverb=0.45),
    "cinematic": dict(tempo=(70, 92), scales=["minor", "harmonic_minor", "dorian"], sevenths=False, swing=0.0,
                      bars_per_chord=1, drums="cinematic", roles={"pad": "strings", "melody": "lead", "bass": "bass",
                      "arp": "pluck"}, density=0.5, reverb=0.4),
    "electronic": dict(tempo=(118, 128), scales=["minor", "dorian"], sevenths=False, swing=0.0, bars_per_chord=1,
                       drums="four_floor", roles={"pad": "pad", "melody": "lead", "bass": "bass", "arp": "pluck"},
                       density=0.65, reverb=0.25),
    "chill":     dict(tempo=(84, 98), scales=["major", "dorian", "mixolydian"], sevenths=True, swing=0.12,
                      bars_per_chord=1, drums="chill", roles={"pad": "keys", "melody": "pluck", "bass": "bass"},
                      density=0.5, reverb=0.3),
    "lofi":      dict(tempo=(70, 88), scales=["dorian", "minor", "major"], sevenths=True, swing=0.2,
                      bars_per_chord=1, drums="lofi", roles={"pad": "keys", "melody": "keys_hi", "bass": "bass"},
                      density=0.45, reverb=0.25, lofi=True),
    "atmospheric": dict(tempo=(64, 80), scales=["minor", "lydian", "dorian"], sevenths=True, swing=0.0,
                        bars_per_chord=2, drums=None, roles={"pad": "pad", "melody": "bell", "bass": "sub",
                        "arp": "pluck"}, density=0.3, reverb=0.5),
    "focus":     dict(tempo=(72, 90), scales=["major", "dorian"], sevenths=True, swing=0.05, bars_per_chord=2,
                      drums="soft", roles={"pad": "pad", "melody": "pluck", "bass": "sub"},
                      density=0.4, reverb=0.35),
    "background": dict(tempo=(88, 104), scales=["major", "mixolydian"], sevenths=False, swing=0.08,
                       bars_per_chord=1, drums="chill", roles={"pad": "keys", "melody": "pluck", "bass": "bass"},
                       density=0.45, reverb=0.25),
    "game":      dict(tempo=(100, 140), scales=["minor", "dorian", "mixolydian"], sevenths=False, swing=0.0,
                      bars_per_chord=1, drums="game", roles={"pad": "pad", "melody": "lead", "bass": "bass",
                      "arp": "pluck"}, density=0.6, reverb=0.2),
    "amapiano":  dict(tempo=(110, 114), scales=["minor", "dorian"], sevenths=True, swing=0.06, bars_per_chord=1,
                      drums="amapiano", roles={"pad": "keys", "melody": "pluck", "bass": "logdrum"},
                      density=0.5, reverb=0.25),
    # dance-music genres (2026-12-06). Tempo ranges and grooves: app/composers/genres.py, each with its source
    # and verification status. swing16: where the off-beat 16th lands within its 8th (0.5 = straight).
    "house":     dict(tempo=(120, 126), scales=["minor", "dorian"], sevenths=True, swing=0.0, swing16=0.52,
                      bars_per_chord=1, drums="house", roles={"pad": "keys", "melody": "pluck", "bass": "bass"},
                      density=0.5, reverb=0.22),
    "deep_house": dict(tempo=(118, 124), scales=["minor", "dorian"], sevenths=True, swing=0.0, swing16=0.55,
                       bars_per_chord=2, drums="deep_house", roles={"pad": "keys", "melody": "keys_hi", "bass": "sub"},
                       density=0.4, reverb=0.3),
    "tech_house": dict(tempo=(123, 126), scales=["minor"], sevenths=False, swing=0.0, swing16=0.58,
                       bars_per_chord=2, drums="tech_house", roles={"pad": "keys", "melody": "pluck", "bass": "bass"},
                       density=0.35, reverb=0.15),
    "afro_house": dict(tempo=(118, 122), scales=["minor", "dorian"], sevenths=True, swing=0.0, swing16=0.54,
                       bars_per_chord=2, drums="afro_house", roles={"pad": "pad", "melody": "bell", "bass": "bass",
                       "arp": "pluck"}, density=0.45, reverb=0.3),
    "gqom":      dict(tempo=(120, 126), scales=["minor", "harmonic_minor"], sevenths=False, swing=0.0, swing16=0.5,
                      bars_per_chord=2, drums="gqom", roles={"pad": "strings", "melody": "lead", "bass": "sub"},
                      density=0.3, reverb=0.25),
    "ukg_2step": dict(tempo=(128, 132), scales=["minor", "dorian"], sevenths=True, swing=0.0, swing16=0.58,
                      bars_per_chord=1, drums="ukg_2step", roles={"pad": "keys", "melody": "pluck", "bass": "bass"},
                      density=0.5, reverb=0.2),
    # builds-and-drops presets (2026-12-12): form in app/composers/arrangement.py. Tempo sources in genres.py.
    "techno":    dict(tempo=(125, 140), scales=["minor", "dorian"], sevenths=False, swing=0.0, swing16=0.5,
                      bars_per_chord=2, drums="techno", roles={"pad": "keys", "melody": "pluck", "bass": "bass",
                      "arp": "pluck"}, density=0.35, reverb=0.2, arrangement="edm"),
    "dnb":       dict(tempo=(170, 174), scales=["minor", "dorian"], sevenths=True, swing=0.0, swing16=0.5,
                      bars_per_chord=2, drums="dnb", roles={"pad": "strings", "melody": "lead", "bass": "bass",
                      "arp": "pluck"}, density=0.4, reverb=0.25, arrangement="edm"),
}


PRESETS.update({k: sketches.preset(k, v) for k, v in sketches.SKETCHES.items()})


@dataclass
class Note:
    start: float      # beats
    dur: float        # beats
    pitch: int        # MIDI
    vel: float        # 0..1
    track: str


@dataclass
class Composition:
    title: str
    style: str
    tempo: float
    key_root: int
    scale: str
    progression: list[int]
    progression_roman: list[str]
    sections: list[tuple[str, int]]
    motif: list[tuple[float, float, int]]
    notes: list[Note] = field(default_factory=list)
    beats_per_bar: int = 4
    roles: dict = field(default_factory=dict)
    swing: float = 0.0
    swing16: float = 0.5  # 0.5 = straight 16ths; 0.58 = the off-16th lands 58 % through its 8th

    @property
    def total_beats(self) -> float:
        return sum(b for _, b in self.sections) * self.beats_per_bar

    @property
    def seconds(self) -> float:
        return self.total_beats * 60.0 / self.tempo

    def key_name(self) -> str:
        return f"{NOTE_NAMES[self.key_root % 12]} {self.scale}"


ADJ = ["Amber", "Quiet", "Distant", "Velvet", "Hollow", "Silver", "Low", "Bright", "Drifting", "Golden",
       "Midnight", "Paper", "Cobalt", "Slow", "Glass", "Northern", "Open", "Warm", "Hidden", "Last"]
NOUN = ["Harbour", "Lanterns", "Orbit", "Meadow", "Signal", "Tides", "Atlas", "Ember", "Canopy", "Horizon",
        "Circuit", "Valley", "Window", "Current", "Summit", "Garden", "Archive", "Compass", "Mirage", "Field"]


def scale_pitches(root: int, scale: str, lo: int, hi: int) -> list[int]:
    steps = SCALES[scale]
    return [p for p in range(lo, hi + 1) if (p - root) % 12 in steps]


def chord_tones(root: int, scale: str, degree: int, sevenths: bool) -> list[int]:
    steps = SCALES[scale]
    idx = [degree, degree + 2, degree + 4] + ([degree + 6] if sevenths else [])
    return [root + steps[i % 7] + 12 * (i // 7) for i in idx]


def make_progression(rng, length: int) -> list[int]:
    prog = [0]
    while len(prog) < length:
        opts = TRANSITIONS[prog[-1]]
        if len(prog) == length - 1:  # approach tonic for a clean loop
            opts = {k: v * (3 if k in (4, 3, 6) else 1) for k, v in opts.items()}
        degs, w = zip(*opts.items())
        nxt = int(rng.choice(degs, p=np.array(w) / sum(w)))
        if nxt == prog[-1]:
            continue
        prog.append(nxt)
    return prog


def voice_lead(prev: list[int] | None, tones: list[int], lo=52, hi=74) -> list[int]:
    pcs = [t % 12 for t in tones]
    cands = []
    for inv in range(len(pcs)):
        order = pcs[inv:] + pcs[:inv]
        base = lo + ((order[0] - lo) % 12)
        v, last = [], base - 1
        for pc in order:
            p = last + 1 + ((pc - (last + 1)) % 12)
            v.append(p)
            last = p
        if v[-1] <= hi + 5:
            cands.append(v)
    if not cands:
        return sorted(tones)
    if prev is None:
        return min(cands, key=lambda v: abs(np.mean(v) - (lo + hi) / 2))
    return min(cands, key=lambda v: sum(min(abs(a - b) for b in prev) for a in v))


RHYTHM_CELLS = [  # (onset, dur) in beats within one bar of 4
    [(0, 1), (1, 0.5), (1.5, 0.5), (2, 1.5), (3.5, 0.5)],
    [(0, 0.5), (0.5, 0.5), (1, 1), (2.5, 0.5), (3, 1)],
    [(0, 1.5), (1.5, 0.5), (2, 2)],
    [(0.5, 0.5), (1, 0.5), (1.5, 1), (3, 0.5), (3.5, 0.5)],
    [(0, 0.75), (0.75, 0.75), (1.5, 0.5), (2, 1), (3, 1)],
    [(0, 2), (2, 1), (3, 1)],
    [(0, 0.5), (1, 0.5), (1.5, 0.5), (2.5, 1.5)],
]


# Design choices (no source), 2026-12-20. Until then every genre below held one chord per change and drew its tune
# from RHYTHM_CELLS, so chords and melody alone identified the genre 37 % of the time (scripts/genre_confusion.py).
GENRE_CHORDS = {  # chord attacks per bar: (onset beat, duration beats). Not listed = one held chord.
    "house": [(0.5, 0.4), (1.5, 0.4), (2.75, 0.5)],
    "deep_house": [(0, 1.3), (1.75, 0.6), (3.0, 0.9)],
    "tech_house": [(1.75, 0.25)],
    "amapiano": [(0, 1.1), (1.75, 0.6), (3.25, 0.7)],
    "ukg_2step": [(0, 0.3), (0.75, 0.3), (1.75, 0.3), (2.5, 0.5)],
    "techno": [(0.75, 0.2), (1.5, 0.2), (2.25, 0.2)],
    "lofi": [(0, 2.2), (2.5, 1.4)],
    "chill": [(0, 0.9), (1, 0.9), (2, 0.9), (3, 0.9)],
}
GENRE_CELLS = {  # tune rhythms, same format as RHYTHM_CELLS
    "house": [[(0, 0.5), (0.75, 0.5), (1.5, 0.5), (3, 0.75)], [(0, 0.5), (0.75, 0.25), (1.5, 0.75), (3, 0.5)]],
    "deep_house": [[(1, 0.75), (2, 1.5)], [(1, 0.5), (2, 0.75), (2.75, 1.0)]],
    "tech_house": [[(0, 0.2), (0.75, 0.2), (2.5, 0.2)], [(0, 0.2), (0.75, 0.2), (2.5, 0.2), (3.25, 0.2)]],
    "afro_house": [[(0, 0.6), (0.75, 0.6), (1.5, 0.5), (2, 0.6), (2.75, 0.6), (3.5, 0.5)],
                   [(0, 0.6), (0.75, 0.6), (1.5, 1.2), (2.75, 0.6), (3.5, 0.5)]],
    "amapiano": [[(0.5, 0.5), (1.25, 0.5), (2.25, 1.0)], [(0.5, 0.5), (1.25, 0.75), (2.25, 0.5), (3, 0.5)]],
    "gqom": [[(0, 0.3), (0.5, 0.3), (2, 0.3)], [(0, 0.3), (0.5, 0.3), (2, 0.3), (2.5, 0.3)]],
    "ukg_2step": [[(0.25, 0.25), (1, 0.5), (1.75, 0.25), (3.25, 0.5)], [(0.25, 0.5), (1.75, 0.5), (2.25, 0.25), (3.25, 0.5)]],
    "techno": [[(i * 0.5, 0.2) for i in range(8)], [(i * 0.5, 0.2) for i in (0, 1, 3, 4, 5, 7)]],
    "dnb": [[(0, 3.0), (3, 1.0)], [(0, 2.0), (2, 2.0)]],
    "lofi": [[(1.5, 0.5), (2, 0.5), (3.5, 0.5)], [(1.5, 0.5), (2.5, 0.5), (3.5, 0.5)]],
    "chill": [[(0, 1), (1, 1), (2, 1), (3, 1)], [(0, 1), (1, 1), (2, 2)]],
}


def make_motif(rng, density: float, cells: list | None = None) -> list[tuple[float, float, int]]:
    """A one-bar motif: rhythm cell + scale-step contour (relative steps)."""
    own = cells is not None
    cells = cells or RHYTHM_CELLS
    cell = cells[int(rng.integers(len(cells)))]
    if not own and density < 0.4 and len(cell) > 3:
        cell = [cell[i] for i in sorted(rng.choice(len(cell), 3, replace=False))]
    steps, cur = [], 0
    for _ in cell:
        steps.append(cur)
        cur += int(rng.choice([-2, -1, 1, 2, 3, -3], p=[0.15, 0.3, 0.3, 0.15, 0.05, 0.05]))
    return [(o, d, s) for (o, d), s in zip(cell, steps)]


def develop(motif, rng, how: str):
    if how == "repeat":
        return list(motif)
    if how == "invert":
        return [(o, d, -s) for o, d, s in motif]
    if how == "transpose":
        k = int(rng.choice([-2, 2, 3, 4]))
        return [(o, d, s + k) for o, d, s in motif]
    if how == "rhythm":
        return [(o, d * (0.5 if d >= 1 else 1), s) for o, d, s in motif]
    if how == "cadence":
        head = motif[: max(1, len(motif) // 2)]
        return head + [(2.0, 2.0, 0)] if all(o < 2 for o, _, _ in head) else [(0, 4.0, 0)]
    return list(motif)


def compose(style: str, seed: int, target_seconds: float = 90.0, bars_override: int | None = None,
            key_root: int | None = None, scale: str | None = None, tempo: float | None = None,
            loop: bool = False, open_start: bool = False, open_end: bool = False,
            progression: list[int] | None = None, variation: dict | None = None) -> Composition:
    """loop=True: no intro/outro (a loop's end must flow back into its start at the same energy).
    open_start / open_end: drop only the intro / only the outro (inner movements of a long-form piece).
    progression: scale degrees to use instead of a fresh progression (long-form harmonic carry-over);
    the random draws still happen, so everything else is what the same seed gives without it.
    variation (long-form experiments; None = unchanged output, no extra random draws):
      voicing_shift: semitones added to the pad voicing window (other inversions), mel_shift: semitones
      added to the melody register, b_key_shift: B sections (not the last section) move to key+shift,
      b_progression: scale degrees for B sections (not the last section), same length as the progression;
      b_fresh_seed: draw such a B progression from this seed."""
    if style not in PRESETS:
        raise ValueError(f"unknown style {style!r}; choose from {sorted(PRESETS)}")
    pr = PRESETS[style]
    rng = np.random.default_rng([seed, 1031, zlib.crc32(style.encode())])
    tempo = tempo or float(rng.integers(pr["tempo"][0], pr["tempo"][1] + 1))
    scale = scale or str(rng.choice(pr["scales"]))
    key_root = key_root if key_root is not None else int(rng.integers(0, 12))
    prog_len = 4 if rng.uniform() < 0.6 else 8
    prog = make_progression(rng, prog_len)
    if progression:
        prog = [int(d) for d in progression]
        prog_len = len(prog)
    bpc = pr["bars_per_chord"]
    cycle = prog_len * bpc
    total_bars = bars_override or max(cycle, int(round(target_seconds * tempo / 60 / 4 / cycle)) * cycle)
    # form: intro, A, B, (break), A', outro in multiples of the chord cycle
    cycles = max(1, total_bars // cycle)
    # builds-and-drops presets use their own form; a loop or a fixed bar count falls back to the A/B form
    edm = pr.get("arrangement") == "edm" and not loop and bars_override is None
    if edm:
        from app.composers import arrangement
        if variation:
            raise ValueError("variation is not supported by the builds-and-drops arrangement")
        sections = arrangement.sections(tempo, target_seconds, open_start, open_end)
    else:
        if loop:
            plan = ["A"] if cycles == 1 else ["A", "B"] if cycles <= 3 else ["A", "B", "A2", "B2"]
        else:
            plan = (["A"] if cycles == 1 else ["intro", "A", "outro"] if cycles <= 3 else
                    ["intro", "A", "B", "A2", "outro"] if cycles <= 6 else
                    ["intro", "A", "B", "break", "A2", "B2", "outro"])
            plan = [s for s in plan if not (open_start and s == "intro" or open_end and s == "outro")] or ["A"]
        per = [cycles // len(plan)] * len(plan)
        for i in range(cycles - sum(per)):
            per[1 + i % max(1, len(plan) - 2)] += 1
        sections = [(name, n * cycle) for name, n in zip(plan, per) if n > 0]
    title = f"{ADJ[int(rng.integers(len(ADJ)))]} {NOUN[int(rng.integers(len(NOUN)))]}"
    cells = GENRE_CELLS.get(style)
    motif_a, motif_b = make_motif(rng, pr["density"], cells), make_motif(rng, pr["density"], cells)
    comp = Composition(title=title, style=style, tempo=tempo, key_root=key_root, scale=scale, progression=prog,
                       progression_roman=[ROMAN[d] for d in prog], sections=sections, motif=motif_a,
                       roles=dict(pr["roles"]), swing=pr["swing"], swing16=pr.get("swing16", 0.5))
    var = dict(variation or {})
    if "b_fresh_seed" in var:  # a different progression of the same length for B sections
        brng = np.random.default_rng(var.pop("b_fresh_seed"))
        for _ in range(20):
            var["b_progression"] = make_progression(brng, prog_len)
            if var["b_progression"] != prog:
                break
    if edm:
        arrangement.write_parts(comp, rng, pr, motif_a, motif_b)
    else:
        _write_parts(comp, rng, pr, motif_a, motif_b, var)
    return comp


def _write_parts(c: Composition, rng, pr, motif_a, motif_b, var: dict):
    vs, ms = int(var.get("voicing_shift", 0)), int(var.get("mel_shift", 0))
    bar = 0
    prev_voicing = None
    bpc = pr["bars_per_chord"]
    has = set(c.roles)
    for si, (sec, nbars) in enumerate(c.sections):
        moved = sec.startswith("B") and si < len(c.sections) - 1  # never the section that meets the join
        kr = (c.key_root + int(var.get("b_key_shift", 0))) % 12 if moved else c.key_root
        root = 48 + kr
        mel_pool = scale_pitches(kr, c.scale, 62 + ms, 86 + ms)
        prog = var["b_progression"] if moved and var.get("b_progression") else c.progression
        energy = {"intro": 0.4, "A": 0.7, "B": 0.85, "break": 0.45, "A2": 0.8, "B2": 0.95, "outro": 0.4}.get(sec, 0.7)
        motif = motif_b if sec.startswith("B") else motif_a
        plan = ["repeat", "transpose", "repeat", "cadence"] if not sec.startswith("B") else \
               ["repeat", "invert", "rhythm", "cadence"]
        mel_on = sec not in ("intro", "outro") or rng.uniform() < 0.3
        last_pitch = None
        for b in range(nbars):
            beat0 = (bar + b) * c.beats_per_bar
            deg = prog[((b // bpc) % len(prog))]
            tones = chord_tones(root, c.scale, deg, pr["sevenths"])
            # pad / chords
            if b % bpc == 0:
                v = voice_lead(prev_voicing, tones, 52 + vs, 74 + vs)
                prev_voicing = v
                sketch = sketches.SKETCHES.get(c.style)
                if sketch:
                    for offset, duration in sketch.chords:
                        for i, pitch in enumerate(sorted(v)):
                            delay = (i * .035 if c.style == "acoustic" else
                                     i * .18 if c.style == "guitar_instrumental" else 0)
                            c.notes.append(Note(beat0 + offset / 4 + delay, duration / 4 - delay,
                                                pitch, (.4 + .2 * energy) * (.86 if offset else 1), "pad"))
                elif c.style not in GENRE_CHORDS:
                    for p in v:
                        c.notes.append(Note(beat0, 4.0 * bpc, p, 0.45 + 0.2 * energy, "pad"))
            c.notes.extend(chord_hits(c.style, beat0, prev_voicing, energy))
            # bass
            if "bass" in has and sec != "intro" or (sec == "intro" and energy > 0.5):
                c.notes.extend(_bass_bar(c, rng, beat0, tones[0] - 12 if tones[0] - 12 >= 28 else tones[0], energy))
            # arp
            if "arp" in has and sec in ("A", "B", "A2", "B2") and energy >= 0.7:
                arp = sorted(prev_voicing) + [prev_voicing[0] + 12]
                step = 0.5 if c.tempo < 110 else 0.25
                for i in range(int(4 / step)):
                    c.notes.append(Note(beat0 + i * step, step * 0.9, arp[i % len(arp)] + 12, 0.35 * energy, "arp"))
            # melody: develop the motif across a 4-bar phrase, snap to chord tones on strong beats
            sparse = c.style in {"meditation", "minimalist", "afro_tech", "dubstep"}
            if mel_on and (not sparse or b % 2 == 0):
                ph = develop(motif, rng, plan[b % 4])
                if rng.uniform() < 0.15:
                    ph = develop(ph, rng, "rhythm")
                anchor = min(mel_pool, key=lambda p: abs(p - (tones[0] + 24 if last_pitch is None else last_pitch)))
                ai = mel_pool.index(anchor)
                if c.style == "meditation":
                    ph = ph[:1]
                for o, d, s in ph:
                    idx = int(np.clip(ai + s, 0, len(mel_pool) - 1))
                    p = mel_pool[idx]
                    if o % 2 == 0:  # strong beat -> nearest chord tone
                        ct = [q for q in mel_pool if q % 12 in {t % 12 for t in tones}]
                        p = min(ct, key=lambda q: abs(q - p))
                    c.notes.append(Note(beat0 + o, d * 0.95, p, (0.55 + 0.35 * energy) * rng.uniform(0.85, 1.0),
                                        "melody"))
                    last_pitch = p
            # drums
            if pr["drums"] and sec not in ("intro", "break"):
                c.notes.extend(_drum_bar(pr["drums"], rng, beat0, energy, sec))
            elif pr["drums"] and sec == "break" and rng.uniform() < 0.5:
                c.notes.append(Note(beat0, 0.25, 42, 0.25, "drums"))
        bar += nbars


def chord_hits(style, beat0, voicing, energy):
    """One bar of the genre's chord rhythm; empty for genres that hold their chords."""
    return [Note(beat0 + o, d, p, (0.45 + 0.2 * energy) * (1.0 if o == 0 else 0.9), "pad")
            for o, d in GENRE_CHORDS.get(style, ()) for p in voicing]


def _bass_bar(c, rng, beat0, root_pitch, energy):
    style = c.style
    if style == "amapiano":  # syncopated, pitch-dropping percussive bass on off-beats
        pattern = [(0.75, 0.5), (1.5, 0.5), (2.75, 0.75), (3.5, 0.5)] if rng.uniform() < 0.6 else \
                  [(0, 0.5), (1.25, 0.5), (2.5, 0.5), (3.25, 0.75)]
        return [Note(beat0 + o, d, root_pitch + (7 if i == 2 and rng.uniform() < 0.3 else 0), 0.8, "bass")
                for i, (o, d) in enumerate(pattern)]
    if style in ("ambient", "atmospheric", "focus"):
        return [Note(beat0, 4.0, root_pitch, 0.5 * energy + 0.2, "bass")]
    if style == "electronic":
        return [Note(beat0 + o, 0.4, root_pitch + (12 if o % 1 else 0), 0.7, "bass") for o in (0.5, 1.5, 2.5, 3.5)]
    if style in GENRE_BASS:  # (onset, dur, interval above the chord root) per bar
        pats = GENRE_BASS[style]
        pat = pats[0] if len(pats) == 1 or rng.uniform() < 0.7 else pats[1]
        return [Note(beat0 + o, d, root_pitch + iv, 0.72 * (0.85 + 0.15 * energy), "bass") for o, d, iv in pat]
    pat = [(0, 1.5), (1.5, 0.5), (2, 1.5), (3.5, 0.5)]
    return [Note(beat0 + o, d * 0.9, root_pitch + (7 if i == 3 else 0), 0.65, "bass") for i, (o, d) in enumerate(pat)]


DRUM_KITS = {  # GM-ish note numbers: 36 kick, 38 snare, 39 clap, 42 closed hat, 46 open hat, 70 shaker, 37 rim
    "four_floor": {36: [0, 1, 2, 3], 39: [1, 3], 42: [0.5, 1.5, 2.5, 3.5], 46: []},
    "chill": {36: [0, 2.5], 38: [1, 3], 42: [0, 0.5, 1, 1.5, 2, 2.5, 3, 3.5]},
    "lofi": {36: [0, 2.25, 2.5], 38: [1, 3], 42: [0, 0.5, 1, 1.5, 2, 2.5, 3, 3.5]},
    "soft": {36: [0, 2], 37: [3], 70: [0.5, 1.5, 2.5, 3.5]},
    "game": {36: [0, 1.5, 2], 38: [1, 3], 42: [0, 0.5, 1, 1.5, 2, 2.5, 3, 3.5]},
    "cinematic": {36: [0], 38: [2], 70: []},
    "amapiano": {36: [0, 1, 2, 3], 37: [0.75, 2.75], 70: [0.25, 0.5, 1.25, 1.5, 2.25, 2.5, 3.25, 3.5], 39: [1, 3]},
    # 63/64 high/low conga, 47 low tom (GM numbers, synthetic voices in synth.drum)
    "house": {36: [0, 1, 2, 3], 39: [1, 3], 46: [0.5, 1.5, 2.5, 3.5], 42: [0.25, 0.75, 1.25, 1.75, 2.25, 2.75, 3.25, 3.75]},
    "deep_house": {36: [0, 1, 2, 3], 39: [1, 3], 70: [0.25, 0.5, 0.75, 1.25, 1.5, 1.75, 2.25, 2.5, 2.75, 3.25, 3.5, 3.75],
                   37: [1.75, 3.5]},
    "tech_house": {36: [0, 1, 2, 3], 39: [1, 3], 46: [0.5, 1.5, 2.5, 3.5],
                   42: [0, 0.25, 0.75, 1, 1.25, 1.75, 2, 2.25, 2.75, 3, 3.25, 3.75], 37: [0.75, 2.25]},
    "afro_house": {36: [0, 1, 2, 3], 39: [1, 3], 70: [0.25, 0.5, 0.75, 1.25, 1.5, 1.75, 2.25, 2.5, 2.75, 3.25, 3.5, 3.75],
                   37: [0, 0.75, 1.5, 2.5, 3.0], 63: [0.5, 1.75, 2.5, 3.75], 64: [1.25, 3.25]},
    "gqom": {36: [0, 0.75, 1.5, 2.5, 3.25], 47: [1, 2.75, 3.5], 39: [2], 37: [0.5, 1.25, 2.25, 3.75],
             70: [0.25, 0.75, 1.25, 1.75, 2.25, 2.75, 3.25, 3.75]},
    "ukg_2step": {36: [0, 2.5], 38: [1, 3], 42: [0.25, 0.5, 0.75, 1.25, 1.5, 1.75, 2.25, 2.5, 2.75, 3.25, 3.5, 3.75],
                  37: [1.75, 3.75]},
    # NI "How to make techno": kick on every beat, hat on every off-beat, clap on 2 and 4, plus "a few extra
    # snare hits and an additional syncopated hi-hat" (positions below are a design choice)
    "techno": {36: [0, 1, 2, 3], 39: [1, 3], 46: [0.5, 1.5, 2.5, 3.5], 42: [0.75, 2.25, 3.75], 38: [3.75],
               37: [1.75, 3.25]},
    # NI "How to produce a drum and bass track": snares on beats 2 and 4, kicks on the 1st and 6th 8th notes,
    # shuffles on every 8th; the extra phrase-end snare is arrangement.PHRASE_END. 37 rim: design choice
    "dnb": {36: [0, 2.5], 38: [1, 3], 42: [0, 0.5, 1, 1.5, 2, 2.5, 3, 3.5], 37: [1.75, 3.25]},
}

GENRE_BASS = {  # bar patterns: (onset beat, duration beats, interval above the chord root)
    "house": [[(0.5, 0.4, 0), (1.5, 0.4, 0), (2.5, 0.4, 0), (3.5, 0.4, 12)],
              [(0.5, 0.4, 0), (1.5, 0.4, 12), (2.5, 0.4, 0), (3.25, 0.2, 7), (3.5, 0.4, 0)]],
    "deep_house": [[(0, 1.4, 0), (1.5, 0.5, 0), (2.5, 1.0, 7), (3.5, 0.4, 0)],
                   [(0, 0.9, 0), (1.0, 0.4, 12), (1.5, 1.4, 0), (3.0, 0.9, 10)]],
    "tech_house": [[(0.5, 0.2, 0), (1.5, 0.2, 0), (1.75, 0.2, 0), (2.5, 0.2, 0), (3.5, 0.2, 0), (3.75, 0.2, 0)]],
    "afro_house": [[(0, 0.6, 0), (0.75, 0.4, 0), (1.5, 0.6, 7), (2.5, 0.4, 0), (3.0, 0.6, 12)],
                   [(0.5, 0.4, 0), (1.25, 0.6, 0), (2.0, 0.4, 7), (2.75, 0.6, 0)]],
    "gqom": [[(0, 1.2, 0), (1.5, 0.6, 0), (2.75, 0.9, -2)]],
    "ukg_2step": [[(0, 0.6, 0), (0.75, 0.4, 12), (1.5, 0.4, 0), (2.5, 0.6, 7), (3.25, 0.4, 0)],
                  [(0, 0.4, 0), (1.0, 0.4, 12), (1.75, 0.6, 0), (2.5, 0.4, 0), (3.5, 0.4, 10)]],
    # design choices (no source): techno bass rolls between the kicks; d&b bass follows the 1 and 6th-8th kicks
    "techno": [[(0.5, 0.2, 0), (0.75, 0.2, 0), (1.5, 0.2, 0), (1.75, 0.2, 0), (2.5, 0.2, 0), (2.75, 0.2, 0),
                (3.5, 0.2, 0), (3.75, 0.2, 12)]],
    "dnb": [[(0, 1.4, 0), (2.5, 1.0, 0), (3.5, 0.4, 7)], [(0, 0.6, 0), (0.75, 0.6, 0), (2.5, 1.4, -2)]],
}


DRUM_KITS.update({k: sketches.drum_pattern(v) for k, v in sketches.SKETCHES.items() if v.kick})
GENRE_BASS.update({k: [sketches.bass_phrase(k, v, a) for a in (False, True)]
                   for k, v in sketches.SKETCHES.items() if v.low})


def _drum_bar(kit, rng, beat0, energy, sec):
    out = []
    for note, onsets in DRUM_KITS[kit].items():
        for o in onsets:
            if note in (42, 70) and rng.uniform() > 0.55 + 0.45 * energy:
                continue
            vel = (0.9 if note == 36 else 0.7 if note in (38, 39) else 0.4) * rng.uniform(0.85, 1.0)
            out.append(Note(beat0 + o, 0.25, note, vel * (0.7 + 0.3 * energy), "drums"))
    if sec in ("B", "B2") and rng.uniform() < 0.25:  # fill
        out += [Note(beat0 + 3 + i * 0.25, 0.2, 38, 0.4 + 0.1 * i, "drums") for i in range(4)]
    return out


def repetition_ratio(c: Composition) -> float:
    """Share of melody bars that exactly duplicate an earlier bar (symbolic)."""
    bars = {}
    for n in c.notes:
        if n.track == "melody":
            b = int(n.start // c.beats_per_bar)
            bars.setdefault(b, []).append((round(n.start % 4, 3), n.pitch))
    seen, dup = set(), 0
    for b in sorted(bars):
        key = tuple(sorted(bars[b]))
        dup += key in seen
        seen.add(key)
    return dup / max(1, len(bars))
