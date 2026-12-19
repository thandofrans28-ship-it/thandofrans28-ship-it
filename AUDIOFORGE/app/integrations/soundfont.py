"""Sampled-instrument rendition of a release's MIDI: FluidSynth + a General MIDI SoundFont (mission Part 3/6).

    .venv\\Scripts\\python.exe -m app.integrations.soundfont releases\\<job> [--sf2 PATH]

Renders <job>/<slug>.mid through FluidSynth, masters it with the release's own profile and runs the same QA.
Output goes to production/soundfont/<job>/ (never into the release folder: the procedural master stays the release).
Tools are found from config/integrations.json, overridable with AUDIOFORGE_FLUIDSYNTH and AUDIOFORGE_SF2.
The SoundFont is a third-party asset: see config/asset-registry.json before using a rendition in a release.
"""
from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path

from app.core.io import ROOT

CONFIG = ROOT / "config" / "integrations.json"


def tool(name: str) -> Path | None:
    env = {"fluidsynth": "AUDIOFORGE_FLUIDSYNTH", "sf2": "AUDIOFORGE_SF2"}[name]
    p = os.environ.get(env) or json.loads(CONFIG.read_text(encoding="utf-8")).get("soundfont", {}).get(name)
    return Path(p) if p and Path(p).is_file() else None


def render_midi(mid: Path, wav: Path, sf2: Path, fluidsynth: Path, sr: int = 48000, gain: float = 0.5) -> Path:
    wav.parent.mkdir(parents=True, exist_ok=True)
    r = subprocess.run([str(fluidsynth), "-ni", "-q", "-g", str(gain), "-r", str(sr), "-F", str(wav), str(sf2),
                        str(mid)], capture_output=True, text=True, timeout=1800)
    if r.returncode or not wav.exists() or wav.stat().st_size < 1024:
        raise RuntimeError(f"fluidsynth failed ({r.returncode}): {(r.stderr or r.stdout).strip()[-300:]}")
    return wav


def rendition(release: Path, sf2: Path | None = None) -> dict:
    from app.audio.analysis import analyse
    from app.mastering.master import master, quality_gate
    fs, sf2 = tool("fluidsynth"), sf2 or tool("sf2")
    if not fs or not sf2:
        return {"ok": False, "error": "FluidSynth or SoundFont not found (config/integrations.json)"}
    m = json.loads((release / "manifest.json").read_text(encoding="utf-8"))
    midi = m.get("files", {}).get("midi")
    if not midi:
        return {"ok": False, "error": "release has no MIDI (only music releases do)"}
    out = ROOT / "production" / "soundfont" / release.name
    raw, mst = out / "raw.wav", out / f"{Path(midi).stem}-gm.wav"
    render_midi(release / midi, raw, sf2, fs, sr=m["plan"].get("sample_rate", 48000))
    mres = master(raw, mst, m["plan"]["profile"], m["plan"].get("bit_depth"))
    qa = analyse(mst, m["plan"].get("sample_rate", 48000), None)
    gate = quality_gate(qa, m["plan"]["profile"])
    res = {"ok": True, "release": release.name, "file": str(mst.relative_to(ROOT)), "soundfont": sf2.name,
           "mastering": mres, "gate_passed": gate["passed"], "failures": gate["failures"],
           "lufs": qa.get("integrated_lufs"), "true_peak_dbtp": qa.get("true_peak_dbtp"),
           "duration_s": qa.get("duration_s")}
    (out / "rendition.json").write_text(json.dumps(res, indent=1, default=str), encoding="utf-8")
    raw.unlink()  # the unmastered render is re-made in seconds
    return res


if __name__ == "__main__":
    args = sys.argv[1:]
    sf = Path(args[args.index("--sf2") + 1]) if "--sf2" in args else None
    res = rendition(Path(args[0]), sf)
    print(json.dumps(res, indent=1, default=str))
    sys.exit(0 if res.get("ok") else 1)
