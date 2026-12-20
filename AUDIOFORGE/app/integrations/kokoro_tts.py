"""Kokoro-82M text-to-speech, local, through sherpa-onnx (Apache-2.0 weights; see config/dependency-register.json).

    .venv\\Scripts\\python.exe -m app.integrations.kokoro_tts "Hello world" out.wav [--speaker 0]

Model folder: config/integrations.json -> "kokoro".model_dir, overridable with AUDIOFORGE_KOKORO_DIR. It must hold
model.onnx, voices.bin and tokens.txt (the sherpa-onnx kokoro-en-v0_19 package).

sherpa-onnx 2.x removed espeak-ng, so the model is silent without a pronunciation list: "kokoro".lexicon
(lexicon-en-us.txt) is required, and "kokoro".rules (english_tn.fst) is optional and reads out numbers and dates.
Both are on the sherpa-onnx `tts-models` release page. Nothing is downloaded here. If a required part is missing,
`available()` is False and `synthesize` raises.
"""
from __future__ import annotations

import json
import os
import sys
from pathlib import Path

import numpy as np
import soundfile as sf

from app.core.io import ROOT

CONFIG = ROOT / "config" / "integrations.json"
FILES = ("model.onnx", "voices.bin", "tokens.txt")


def model_dir() -> Path | None:
    p = os.environ.get("AUDIOFORGE_KOKORO_DIR")
    if not p and CONFIG.is_file():
        p = json.loads(CONFIG.read_text(encoding="utf-8")).get("kokoro", {}).get("model_dir")
    d = Path(p) if p else None
    return d if d and all((d / f).is_file() for f in FILES) else None


def extra(name: str) -> Path | None:
    """An optional file named in config/integrations.json -> "kokoro" ("lexicon" or "rules")."""
    p = os.environ.get(f"AUDIOFORGE_KOKORO_{name.upper()}")
    if not p and CONFIG.is_file():
        p = json.loads(CONFIG.read_text(encoding="utf-8")).get("kokoro", {}).get(name)
    return Path(p) if p and Path(p).is_file() else None


def available() -> bool:
    try:
        import sherpa_onnx  # noqa: F401
    except ImportError:
        return False
    return model_dir() is not None and extra("lexicon") is not None


def load(threads: int = 2):
    """The loaded voice engine. Reuse it when reading many lines: loading takes several seconds."""
    d = model_dir()
    if d is None:
        raise FileNotFoundError("Kokoro model folder not found: set AUDIOFORGE_KOKORO_DIR or config/integrations.json")
    lexicon, rules = extra("lexicon"), extra("rules")
    if lexicon is None:
        raise FileNotFoundError("Kokoro needs lexicon-en-us.txt: set \"kokoro\".lexicon in config/integrations.json")
    import sherpa_onnx
    cfg = sherpa_onnx.OfflineTtsConfig(model=sherpa_onnx.OfflineTtsModelConfig(
        kokoro=sherpa_onnx.OfflineTtsKokoroModelConfig(
            model=str(d / "model.onnx"), voices=str(d / "voices.bin"), tokens=str(d / "tokens.txt"),
            lexicon=str(lexicon)),
        num_threads=threads, provider="cpu"), rule_fsts=str(rules) if rules else "")
    return sherpa_onnx.OfflineTts(cfg)


def synthesize(text: str, wav: Path, speaker: int = 0, speed: float = 1.0, threads: int = 2, engine=None) -> Path:
    """Render `text` to a mono WAV (the model's own sample rate, 24 kHz). Returns the path."""
    audio = (engine or load(threads)).generate(text, sid=speaker, speed=speed)
    x = np.asarray(audio.samples, dtype=np.float32)
    if x.size == 0:
        raise RuntimeError("Kokoro returned no samples")
    wav.parent.mkdir(parents=True, exist_ok=True)
    sf.write(str(wav), x, audio.sample_rate, subtype="PCM_16")
    return wav


if __name__ == "__main__":
    a = [x for x in sys.argv[1:] if not x.startswith("--")]
    sp = int(sys.argv[sys.argv.index("--speaker") + 1]) if "--speaker" in sys.argv else 0
    if "--speaker" in sys.argv:
        a.remove(str(sp))
    print(synthesize(a[0], Path(a[1]), speaker=sp))
