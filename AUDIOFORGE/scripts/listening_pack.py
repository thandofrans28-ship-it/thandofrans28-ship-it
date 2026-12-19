"""Blind listening pack: short excerpts around the same movement joins of each variant.

    python scripts/listening_pack.py OUT_DIR MODE SEED VARIANT... [--joins 1,3] [--pad 20]

For each join, every variant's excerpt gets a random letter, so the listener does not know which is
which. The letters are in key.json; open it only after scoring. Reads the master FLACs in
benchmarks/runs/transition-ab/releases. Writes FLAC excerpts (1 s fades) plus sheet.md.
"""
import argparse
import json
import random
from pathlib import Path

import numpy as np
import soundfile as sf

ROOT = Path(__file__).resolve().parents[1]
RELEASES = ROOT / "benchmarks" / "runs" / "transition-ab" / "releases"


def excerpt(flac: Path, centre_s: float, pad_s: float) -> tuple[np.ndarray, int]:
    info = sf.info(str(flac))
    sr = info.samplerate
    a = max(0, int((centre_s - pad_s) * sr))
    b = min(info.frames, int((centre_s + pad_s) * sr))
    x, _ = sf.read(str(flac), start=a, stop=b, dtype="float32", always_2d=True)
    f = min(sr, len(x) // 2)
    ramp = np.linspace(0.0, 1.0, f, dtype=np.float32)[:, None]
    x[:f] *= ramp
    x[len(x) - f:] *= ramp[::-1]
    return x, sr


def build(out: Path, mode: str, seed: int, variants: list[str], joins: list[int], pad: float, rng: random.Random) -> dict:
    out.mkdir(parents=True, exist_ok=True)
    key, lines = {}, []
    for j in joins:
        letters = list("ABCDEFGH"[: len(variants)])
        rng.shuffle(letters)
        lines.append(f"\n## {mode} seed {seed}, join {j}\n\n| clip | smooth join? (1-5) | still interesting? (1-5) | notes |\n|---|---|---|---|")
        for v, letter in sorted(zip(variants, letters), key=lambda t: t[1]):
            rel = RELEASES / f"tab-{mode}-20-s{seed}-{v}"
            m = json.loads((rel / "manifest.json").read_text(encoding="utf-8"))
            t = m["boundaries_s"][j]
            x, sr = excerpt(rel / f"{rel.name}.flac", t, pad)
            name = f"{mode}-s{seed}-join{j}-{letter}.flac"
            sf.write(str(out / name), x, sr, subtype="PCM_16")
            key[name] = {"variant": v, "join_at_s": round(t, 2), "release": rel.name}
            lines.append(f"| {name} | | | |")
    return {"key": key, "sheet": lines}


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("out")
    p.add_argument("mode")
    p.add_argument("seed", type=int)
    p.add_argument("variants", nargs="+")
    p.add_argument("--joins", default="1,3")
    p.add_argument("--pad", type=float, default=20.0)
    a = p.parse_args()
    out = Path(a.out)
    r = build(out, a.mode, a.seed, a.variants, [int(j) for j in a.joins.split(",")], a.pad, random.Random(a.seed))
    kp = out / "key.json"
    key = json.loads(kp.read_text(encoding="utf-8")) if kp.exists() else {}
    key.update(r["key"])
    kp.write_text(json.dumps(key, indent=1), encoding="utf-8")
    sheet = out / "sheet.md"
    head = "" if sheet.exists() else ("# Blind listening sheet\n\nPlay each clip; the join is in the middle (at 20 s). "
                                     "Score before opening key.json.\n")
    with sheet.open("a", encoding="utf-8") as f:
        f.write(head + "\n".join(r["sheet"]) + "\n")
    print(f"{len(r['key'])} clips -> {out}")


if __name__ == "__main__":
    main()
