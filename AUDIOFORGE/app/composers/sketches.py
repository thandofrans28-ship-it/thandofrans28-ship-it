"""Original instrumental sketches. The tempo ranges are artistic choices, not sourced definitions.

Sixteenth-note positions are zero based. Bass and chord gestures stay independent of drum
accents. Pad and lead names describe the synthetic instrument, never a recorded performance.
"""
from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Sketch:
    name: str
    family: str
    tempo: tuple[int, int]
    scale: str
    harmony: str
    lead: str
    low: str | None
    swing16: float
    density: float
    kick: tuple[int, ...]
    back: tuple[int, ...]
    top: tuple[int, ...]
    bass: tuple[int, ...]
    # Chord attacks and durations, measured in sixteenths.
    chords: tuple[tuple[int, int], ...]
    description: str
    colour: int = 42
    snare: int = 38


DANCE = "Electronic and dance"
SA = "African and South African"
BEATS = "Hip-hop and contemporary"
INSTR = "Instrumental and cinematic"
FOUR = (0, 4, 8, 12)
TWO = (4, 12)
OFF = (2, 6, 10, 14)
EIGHTS = tuple(range(0, 16, 2))
HALF = ((0, 6), (8, 6))
SUSTAIN = ((0, 15),)
STAB = ((0, 3), (6, 2), (11, 3))
SKETCHES = {
    "private_school_amapiano": Sketch("Private-school amapiano", SA, (109, 113), "dorian", "keys", "keys_hi",
        "logdrum", .55, .30, FOUR, (7, 15), (1, 2, 5, 6, 9, 10, 13, 14), (3, 6, 11, 14),
        ((0, 5), (7, 3), (12, 2)), "Soft electric keys answer a syncopated log drum with a sparse rim accent.", 70, 37),
    "afro_tech": Sketch("Afro-tech", SA, (119, 124), "minor", "pad", "bell", "sub", .51, .24,
        FOUR, (3, 6, 10, 13), (2, 5, 7, 9, 11, 14), (0, 5, 10), SUSTAIN,
        "Long dark chords, a heavy three-accent bass figure and high congas.", 63, 47),
    "progressive_house": Sketch("Progressive house", DANCE, (123, 127), "minor", "strings", "pluck", "bass",
        .50, .50, FOUR, TWO, OFF, OFF, SUSTAIN, "Long string chords and a pulsing offbeat bass.", 46, 39),
    "trance": Sketch("Trance", DANCE, (134, 140), "minor", "pad", "lead", "bass", .50, .57,
        FOUR, TWO, OFF, (1,2,3,5,6,7,9,10,11,13,14,15), HALF, "Rolling sixteenths under an arpeggiated lead.", 46, 39),
    "liquid_dnb": Sketch("Liquid drum and bass", DANCE, (168, 174), "dorian", "keys", "bell", "sub", .51, .34,
        (0,10), TWO, EIGHTS, (0,7,12), ((0,10),(11,4)), "Fast broken drums beneath sustained sub and floating keys."),
    "future_garage": Sketch("Future garage", DANCE, (128, 134), "minor", "pad", "keys_hi", "sub", .60, .28,
        (0,7,10), TWO, (1,3,6,9,11,14,15), (0,6,11), ((1,7),(10,5)), "Late chords and swung shaker gaps.",70,37),
    "breakbeat": Sketch("Breakbeat", DANCE, (128, 136), "minor", "keys", "lead", "bass", .54, .43,
        (0,3,7,10,14), TWO, EIGHTS, (0,3,10,13), STAB, "Broken kick clusters and clipped electric piano."),
    "dubstep": Sketch("Dubstep", DANCE, (138, 142), "harmonic_minor", "strings", "lead", "sub", .50, .18,
        (0,6,13), (8,), (0,2,5,7,10,12,14), (0,6,10,13), ((0,6),(9,4)), "Half-time snare with rests between sub phrases."),
    "downtempo": Sketch("Downtempo", DANCE, (82, 94), "minor", "pad", "bell", "sub", .54, .25,
        (0,10), (4,13), OFF, (0,9), SUSTAIN, "Slow sustained chords and a displaced rim.",70,37),
    "hip_hop": Sketch("Hip-hop", BEATS, (84, 96), "minor", "keys", "pluck", "sub", .56, .32,
        (0,6,10,15), TWO, EIGHTS, (0,6,10), HALF, "Spaced melodic phrases with a pickup into the next bar."),
    "trap": Sketch("Trap", BEATS, (136, 148), "harmonic_minor", "pad", "bell", "sub", .50, .24,
        (0,3,7,12,14), (8,), (0,2,4,6,7,8,10,12,13,14,15), (0,3,7,12,14), SUSTAIN,
        "Bell motif, half-time clap, a closing hat roll and long sub hits.",42,39),
    "boom_bap": Sketch("Boom bap", BEATS, (86, 94), "dorian", "keys", "keys_hi", "bass", .61, .31,
        (0,5,7,10), TWO, (0,2,3,6,8,10,11,14), (0,7,10,15), ((0,3),(7,2),(10,3)), "Swung, chopped key accents and dry backbeat."),
    "rnb": Sketch("R&B", BEATS, (72, 84), "dorian", "keys", "keys_hi", "sub", .57, .36,
        (0,6,11), TWO, (2,5,7,10,13,14), (0,6,11,15), ((0,8),(10,5)), "Sustained electric piano with understated rim hits.",42,37),
    "neo_soul": Sketch("Neo-soul", BEATS, (76, 90), "dorian", "keys", "pluck", "bass", .59, .35,
        (0,7,9), (4,12), (1,2,5,8,10,13,15), (0,3,7,9,14), ((0,5),(6,2),(9,4),(15,1)), "Short passing chords over syncopated bass.",70,37),
    "pop": Sketch("Pop", BEATS, (100, 118), "major", "keys", "lead", "bass", .50, .58,
        (0,6,8,14), TWO, EIGHTS, (0,4,8,14), HALF, "A bright major hook with two chord attacks per bar.",42,39),
    "synth_pop": Sketch("Synth-pop", BEATS, (110, 122), "mixolydian", "pad", "lead", "bass", .50, .52,
        FOUR, TWO, EIGHTS, EIGHTS, SUSTAIN, "Eighth-note bass pulse, sustained pad and bright synth hook.",42,39),
    "funk": Sketch("Funk", BEATS, (98, 112), "mixolydian", "keys", "pluck", "bass", .54, .45,
        (0,3,6,10,13), TWO, (0,1,2,5,6,7,9,10,13,14,15), (0,3,5,7,10,12,15),
        ((1,1),(3,2),(6,1),(10,2),(14,1)), "Percussive chord chops with octave bass pickups."),
    "soul": Sketch("Soul", BEATS, (80, 96), "major", "strings", "keys", "bass", .56, .43,
        (0,8,11), TWO, OFF, (0,6,8,11,14), HALF, "String swells, electric keys and a moving bass line.",70,39),
    "orchestral": Sketch("Orchestral", INSTR, (78, 96), "harmonic_minor", "strings", "strings", "bass", .50, .38,
        (0,), (8,14), (), (0,8), SUSTAIN, "Synthetic string ensemble study with low tom punctuation.",42,47),
    "piano": Sketch("Piano", INSTR, (68, 84), "major", "keys", "keys_hi", None, .50, .42,
        (),(),(),(), ((0,7),(8,5),(14,2)), "Electric piano study, with a high-register answer. Synthesized keys."),
    "classical_inspired": Sketch("Classical-inspired", INSTR, (90, 106), "harmonic_minor", "strings", "keys_hi", None,
        .50,.49, (),(),(),(), HALF, "Broken plucked arpeggios under a harmonic-minor keyboard line."),
    "acoustic": Sketch("Acoustic", INSTR, (86, 102), "major", "pluck", "keys", None, .50,.34,
        (),(),(),(), ((0,4),(6,2),(8,3),(14,2)), "Acoustic-inspired synthesized strings with a staggered strum."),
    "jazz_inspired": Sketch("Jazz-inspired", INSTR, (100, 116), "dorian", "keys", "keys_hi", "bass", .63,.42,
        (0,10), (4,12), (0,4,6,8,12,14), FOUR, ((0,3),(6,2),(13,2)), "A moving bass under off-beat comping and brushed accents.",70,37),
    "guitar_instrumental": Sketch("Guitar instrumental", INSTR, (88, 100), "mixolydian", "pluck", "pluck", None,
        .51,.48, (),(),(),(), ((0,4),(4,4),(8,4),(12,4)), "Synthetic plucked strings alternate a picking figure and melody."),
    "minimalist": Sketch("Minimalist", INSTR, (74, 86), "lydian", "keys", "bell", None, .50,.15,
        (),(),(),(), ((0,2),(5,2),(10,2)), "A repeated three-pulse keys figure and sparse bell notes."),
    "meditation": Sketch("Meditation", INSTR, (52, 64), "major", "pad", "bell", None, .50,.10,
        (),(),(),(), SUSTAIN, "Slow pad with occasional bell responses and no drums."),
}


def preset(key, s):
    roles = {"pad": s.harmony, "melody": s.lead}
    if s.low:
        roles["bass"] = s.low
    if key in {"classical_inspired", "trance", "progressive_house"}:
        roles["arp"] = "pluck"
    return dict(tempo=s.tempo, scales=[s.scale], sevenths=key not in {"trance", "dubstep", "trap", "pop", "classical_inspired"},
                swing=0.0, swing16=s.swing16, bars_per_chord=1, drums=key if s.kick else None, roles=roles,
                density=s.density, reverb=.32 if not s.kick else .17, sketch=True)


def bass_phrase(key, s, answer):
    result = []
    for i, start in enumerate(s.bass):
        end = s.bass[i+1] if i+1 < len(s.bass) else 16
        length = min(end-start, 2 if s.low == "logdrum" else 6 if s.low == "sub" else 4)
        lift = i == len(s.bass)-1 and answer
        note = (12 if key in {"funk", "trance", "synth_pop"} else 7) if lift else 0
        if key == "jazz_inspired":
            note = (0,7,12,7)[i] if answer else (0,7,0,12)[i]
        result.append((start/4, length*.225, note))
    return result


def drum_pattern(s):
    return {pitch: [v/4 for v in pattern] for pitch,pattern in
            [(36,s.kick),(s.snare,s.back),(s.colour,s.top)] if pattern}
