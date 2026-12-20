"""Kokoro TTS backend: one short real render. Skipped (not failed) where sherpa-onnx or the model is absent."""
import numpy as np
import pytest
import soundfile as sf

from app.integrations import kokoro_tts


def test_model_dir_needs_all_files(tmp_path, monkeypatch):
    monkeypatch.setenv("AUDIOFORGE_KOKORO_DIR", str(tmp_path))
    assert kokoro_tts.model_dir() is None
    with pytest.raises(FileNotFoundError):
        kokoro_tts.synthesize("hi", tmp_path / "x.wav")


def test_missing_lexicon_is_named(tmp_path, monkeypatch):
    for f in kokoro_tts.FILES:
        (tmp_path / f).write_bytes(b"x")
    monkeypatch.setenv("AUDIOFORGE_KOKORO_DIR", str(tmp_path))
    monkeypatch.setenv("AUDIOFORGE_KOKORO_LEXICON", str(tmp_path / "absent.txt"))
    assert kokoro_tts.model_dir() == tmp_path and not kokoro_tts.available()
    with pytest.raises(FileNotFoundError, match="lexicon-en-us.txt"):
        kokoro_tts.synthesize("hi", tmp_path / "x.wav")


@pytest.mark.skipif(not kokoro_tts.available(), reason="sherpa-onnx, the Kokoro model or its lexicon is not installed")
def test_renders_short_clip(tmp_path):
    out = kokoro_tts.synthesize("Hello from AudioForge.", tmp_path / "kokoro.wav")
    x, sr = sf.read(out)
    assert len(x) / sr > 0.5
    assert np.abs(x).max() > 0.01 and np.sqrt(np.mean(x ** 2)) > 0.001
