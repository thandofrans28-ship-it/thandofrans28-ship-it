"""Can the genres be told apart from their notes alone? Leave-one-seed-out nearest-centroid test, no audio needed.

python -m scripts.genre_confusion [seeds]

Three scores: "all parts", "no drums" (chords, melody, bass, arp) and "chords and melody" alone. Tempo is never used, so a genre
cannot pass on speed alone. This checks separation, not authenticity: only a listener can judge that.
"""
import sys

import numpy as np

from app.composers.theory import PRESETS, compose

GENRES = ("house", "deep_house", "tech_house", "afro_house", "amapiano", "gqom", "ukg_2step", "techno", "dnb",
          "lofi", "chill", "cinematic")
MUSIC = ("pad", "melody", "bass", "arp")
SCOPES = {"all parts": (*MUSIC, "drums"), "no drums": MUSIC, "chords and melody": ("pad", "melody")}


def features(style: str, seed: int, parts: tuple) -> np.ndarray:
    c = compose(style, seed, 90)  # the real song form, builds and drops included
    bars = sum(b for _, b in c.sections)
    out = []
    for track in [t for t in MUSIC if t in parts]:
        n = [x for x in c.notes if x.track == track]
        grid = np.bincount([int(round(x.start * 4)) % 16 for x in n], minlength=16) / bars
        length = np.median([x.dur for x in n]) if n else 0.0
        pitch = np.median([x.pitch for x in n]) / 12 if n else 0.0
        out += [*np.minimum(grid, 4), np.log1p(length) * 2, pitch]
    if "drums" in parts:
        kit = [x for x in c.notes if x.track == "drums"]
        for p in (36, 38, 39, 42, 46):
            out += list(np.bincount([int(round(x.start * 4)) % 16 for x in kit if x.pitch == p], minlength=16) / bars)
    return np.array(out, float)


def confusion(parts: tuple, seeds=range(1, 13), genres=GENRES) -> np.ndarray:
    x = np.array([[features(g, s, parts) for s in seeds] for g in genres])
    total, k = x.sum(axis=1), x.shape[1]
    m = np.zeros((len(genres),) * 2, int)
    for g in range(len(genres)):
        for s in range(k):
            centres = total / k
            centres[g] = (total[g] - x[g, s]) / (k - 1)
            m[g, int(np.argmin(((centres - x[g, s]) ** 2).sum(axis=1)))] += 1
    return m


if __name__ == "__main__":
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 12
    missing = [g for g in GENRES if g not in PRESETS]
    assert not missing, missing
    for name, parts in SCOPES.items():
        m = confusion(parts, range(1, n + 1))
        print(f"\n{name}: {np.trace(m) / m.sum():.0%} right (guessing = {1 / len(GENRES):.0%})")
        for i, g in enumerate(GENRES):
            wrong = ", ".join(f"{GENRES[j]} {m[i, j]}" for j in np.argsort(-m[i]) if j != i and m[i, j])
            print(f"  {g:11s} {m[i, i]:2d}/{n}  {wrong}")
