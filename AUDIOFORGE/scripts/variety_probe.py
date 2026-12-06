"""Musical variety of a long-form release: symbolic (the notes) and acoustic (the master).

Symbolic metrics rebuild each movement's notes from its manifest entry (longform.compose_movement, no
audio), placed at the movement's start in the file. Acoustic metrics reuse transition_probe's
per-second features of the actual master. Variety is measured per dimension, so a constant key is not
taken to mean a constant progression, nor a constant progression a monotonous piece.

    python scripts/variety_probe.py RELEASE_DIR [...]     -> prints JSON per release
"""
import json
import math
import sys
from collections import Counter
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))
from app.composers import theory  # noqa: E402
from app.core import longform  # noqa: E402
import transition_probe as tp  # noqa: E402

WIN_S = 30  # window for instrumentation, dynamics, texture and repetition


def _entropy(c: Counter) -> float:
    n = sum(c.values())
    return -sum(v / n * math.log2(v / n) for v in c.values()) if n else 0.0


def notes_in_seconds(rel: Path) -> tuple[list[dict], float]:
    """Every kept note of every movement as dicts with absolute start/dur in seconds."""
    m = json.loads((rel / "manifest.json").read_text(encoding="utf-8"))
    starts = [0.0] + list(m["boundaries_s"])
    out = []
    for j, mv in enumerate(m["movements"]):
        mv = dict(mv)
        c = longform.compose_movement(m["mode"], mv)
        spb = 60.0 / c.tempo
        for n in c.notes:
            out.append({"t": starts[j] + n.start * spb, "d": n.dur * spb, "p": n.pitch, "v": n.vel,
                        "track": n.track, "mv": j, "style": mv["style"], "beat": n.start, "spb": spb,
                        "key": c.key_root, "scale": c.scale})
    return out, float(m["duration_s"])


def symbolic(notes: list[dict], dur: float) -> dict:
    pads = sorted((n for n in notes if n["track"] == "pad"), key=lambda n: n["t"])
    chords = []  # (time, pitch-class set) per chord onset
    for n in pads:
        if chords and abs(chords[-1][0] - n["t"]) < 1e-6:
            chords[-1][1].add(n["p"] % 12)
        else:
            chords.append([n["t"], {n["p"] % 12}])
    seq = [frozenset(s) for _, s in chords]
    changes = sum(a != b for a, b in zip(seq, seq[1:]))
    bigrams = Counter(zip(seq, seq[1:]))
    mel = sorted((n for n in notes if n["track"] == "melody"), key=lambda n: n["t"])
    iv = [b["p"] - a["p"] for a, b in zip(mel, mel[1:]) if a["mv"] == b["mv"]]
    grams = [tuple(iv[i:i + 4]) for i in range(len(iv) - 3)]
    seen, recur, new_by_min = set(), 0, Counter()
    gram_t = [mel[i + 1]["t"] for i in range(len(grams))]
    for g, t in zip(grams, gram_t):
        if g in seen:
            recur += 1
        else:
            new_by_min[int(t // 60)] += 1
        seen.add(g)
    mins = int(dur // 60)
    per_min = [new_by_min.get(k, 0) for k in range(mins)]
    reg = [np.median([n["p"] for n in mel if k * 60 <= n["t"] < (k + 1) * 60] or [np.nan]) for k in range(mins)]
    # instrumentation: active (style, track) pairs per window (a style change swaps the instruments)
    nw = int(dur // WIN_S)
    sets = [frozenset((n["style"], n["track"]) for n in notes if w * WIN_S <= n["t"] < (w + 1) * WIN_S) for w in range(nw)]
    inst_changes = sum(a != b for a, b in zip(sets, sets[1:]))
    # rhythm: per bar onset pattern of all non-pad tracks, quantised to 1/4 beat, positions within the bar
    bars = {}
    for n in notes:
        if n["track"] == "pad":
            continue
        key = (n["mv"], int(n["beat"] // 4))
        bars.setdefault(key, set()).add((n["track"], round((n["beat"] % 4) * 4) / 4))
    pats = Counter(frozenset(v) for v in bars.values())
    # long-term repetition: bars (melody pitches + chord) identical to an earlier bar, across the whole piece
    full = {}
    for n in notes:
        if n["track"] in ("melody", "pad"):
            key = (n["mv"], int(n["beat"] // 4))
            full.setdefault(key, []).append((n["track"], round(n["beat"] % 4, 3), n["p"]))
    seenb, dup = set(), 0
    for k in sorted(full):
        b = tuple(sorted(full[k]))
        dup += b in seenb
        seenb.add(b)
    return {
        "chord_sets_unique": len(set(seq)),
        "chord_transition_diversity": round(len(bigrams) / max(1, sum(bigrams.values())), 3),
        "harmonic_rhythm_per_min": round(changes / (dur / 60), 2),
        "motif_recurrence": round(recur / max(1, len(grams)), 3),
        "melody_4gram_entropy_bits": round(_entropy(Counter(grams)), 2),
        "new_melody_4grams_per_min_median": float(np.median(per_min)) if per_min else 0.0,
        "new_melody_4grams_per_min_last_third": float(np.median(per_min[2 * mins // 3:])) if per_min else 0.0,
        "register_median_std_semitones": round(float(np.nanstd(reg)), 2),
        "register_range_p5_p95": [float(np.percentile([n["p"] for n in mel], q)) for q in (5, 95)] if mel else None,
        "instrumentation_changes_per_10min": round(inst_changes / (dur / 600), 2),
        "rhythm_patterns_unique_share": round(len(pats) / max(1, sum(pats.values())), 3),
        "rhythm_pattern_entropy_bits": round(_entropy(pats), 2),
        "bar_repetition_share": round(dup / max(1, len(full)), 3),
    }


def acoustic(master: Path) -> dict:
    f = tp.features(master)
    nw = len(f["level"]) // WIN_S
    cut = lambda x: x[: nw * WIN_S].reshape(nw, WIN_S, *x.shape[1:])  # noqa: E731
    lv = 10 * np.log10(np.mean(10 ** (cut(f["level"]) / 10), axis=1))
    cen = cut(f["centroid"]).mean(axis=1)
    hi = cut(f["high"]).mean(axis=1)
    ch = cut(f["chroma"]).mean(axis=1)
    ch = ch / (np.linalg.norm(ch, axis=1, keepdims=True) + 1e-20)
    sim = ch @ ch.T
    lag = 120 // WIN_S  # compare with windows at least 2 min earlier
    best = [sim[i, : i - lag + 1].max() for i in range(lag, nw)]
    body = slice(1, nw - 1)  # skip fade-in/out windows
    return {
        "dynamics_std_db_30s": round(float(np.std(lv[body])), 2),
        "texture_centroid_std_oct_30s": round(float(np.std(cen[body])), 3),
        "texture_high_band_std_db_30s": round(float(np.std(hi[body])), 2),
        "chroma_repeat_share_cos_0p98": round(float(np.mean(np.array(best) > 0.98)), 3) if best else None,
        "chroma_best_earlier_match_median": round(float(np.median(best)), 4) if best else None,
    }


def probe(rel: Path) -> dict:
    notes, dur = notes_in_seconds(rel)
    master = sorted(rel.glob("*.flac"))[0]
    return {"release": rel.name, "symbolic": symbolic(notes, dur), "acoustic": acoustic(master)}


if __name__ == "__main__":
    for a in sys.argv[1:]:
        print(json.dumps(probe(Path(a))), flush=True)
