"""v1 vs v2 timbre on identical compositions (same style, seed, length, reverb). Objective measures only:
it cannot say which sounds better. Each pair is loudness-matched to -16 LUFS before spectral measures.

Usage: python scripts/timbre_ab.py [seconds]   -> reports/experiments/timbre-v1-v2.json (+ .md table)
Optional: --wav writes the loudness-matched pairs to benchmarks/runs/timbre-ab/ for blind listening.
"""
import json
import sys
from pathlib import Path

import numpy as np
import soundfile as sf

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from app.audio import audio_audit  # noqa: E402
from app.composers import synth, theory  # noqa: E402
from app.core.longform import loudness_lufs  # noqa: E402

SR = 44100
STYLES = ["ambient", "atmospheric", "cinematic", "electronic", "lofi", "focus"]
SEEDS = [11, 22, 33]


def measure(x):
    x = x * 10 ** ((-16 - loudness_lufs(x)) / 20)
    sp = audio_audit.spectral(x, SR)
    st = audio_audit.stereo(x)
    b = sp["band_energy_pct"]
    rms = np.sqrt((x ** 2).mean())
    return x, {"centroid_hz": sp.get("spectral_centroid_hz"),
               "pct_above_2k": round(sum(v for k, v in b.items() if k in ("2000-6000Hz", "6000-22050Hz")), 2),
               "pct_below_250": round(sum(v for k, v in b.items() if k.split("-")[0] in ("0", "20", "60")), 2),
               "crest_db": round(float(20 * np.log10(np.abs(x).max() / rms)), 2),
               "mid_side_db": st.get("mid_side_ratio_db"), "mono_loss_db": st.get("mono_folddown_loss_db")}


def main(argv):
    seconds = float(argv[0]) if argv and not argv[0].startswith("-") else 30.0
    wav = "--wav" in argv
    out_dir = ROOT / "benchmarks" / "runs" / "timbre-ab"
    rows = []
    for style in STYLES:
        pr = theory.PRESETS[style]
        for seed in SEEDS:
            c = theory.compose(style, seed, seconds)
            row = {"style": style, "seed": seed}
            for timbre in ("v1", "v2"):
                x = synth.render(c, SR, seed, pr["reverb"], pr.get("lofi", False), timbre=timbre, keep_stems=False)["mix"]
                xm, row[timbre] = measure(x)
                if wav:
                    out_dir.mkdir(parents=True, exist_ok=True)
                    sf.write(out_dir / f"{style}-{seed}-{timbre}.wav", xm.astype(np.float32), SR, subtype="PCM_24")
            rows.append(row)
            print(style, seed, row["v1"]["pct_above_2k"], "->", row["v2"]["pct_above_2k"], flush=True)
    (ROOT / "reports" / "experiments").mkdir(parents=True, exist_ok=True)
    (ROOT / "reports" / "experiments" / "timbre-v1-v2.json").write_text(json.dumps(rows, indent=2), encoding="utf-8")
    keys = ["centroid_hz", "pct_above_2k", "pct_below_250", "crest_db", "mid_side_db", "mono_loss_db"]
    md = ["| style | " + " | ".join(f"{k} v1 → v2" for k in keys) + " |", "|---|" + "---|" * len(keys)]
    for style in STYLES:
        rs = [r for r in rows if r["style"] == style]
        cells = []
        for k in keys:
            a = np.mean([r["v1"][k] for r in rs])
            b = np.mean([r["v2"][k] for r in rs])
            cells.append(f"{a:.2f} → {b:.2f}")
        md.append(f"| {style} | " + " | ".join(cells) + " |")
    (ROOT / "reports" / "experiments" / "timbre-v1-v2.md").write_text(
        f"# Timbre v1 vs v2 (means of seeds {SEEDS}, {seconds:g} s each, loudness-matched to -16 LUFS)\n\n"
        "Objective measures only; they do not show which sounds better.\n\n" + "\n".join(md) + "\n", encoding="utf-8")
    print("\n".join(md))


if __name__ == "__main__":
    main(sys.argv[1:])
