"""FluidSynth + SoundFont adapter (app/integrations/soundfont.py). Skips where the tools are not installed (CI)."""
import mido
import pytest
import soundfile as sf

from app.integrations import soundfont


def test_missing_tools_fail_closed(tmp_path, monkeypatch):
    monkeypatch.setenv("AUDIOFORGE_FLUIDSYNTH", str(tmp_path / "nope.exe"))
    monkeypatch.setattr(soundfont, "CONFIG", tmp_path / "none.json")
    (tmp_path / "none.json").write_text("{}")
    assert soundfont.tool("fluidsynth") is None
    assert soundfont.rendition(tmp_path)["ok"] is False


@pytest.mark.skipif(not (soundfont.tool("fluidsynth") and soundfont.tool("sf2")), reason="FluidSynth/SoundFont not installed")
def test_midi_renders_to_audible_stereo(tmp_path):
    mf = mido.MidiFile(ticks_per_beat=480)
    tr = mido.MidiTrack()
    tr.append(mido.Message("program_change", program=0, channel=0, time=0))
    for n in (60, 64, 67):
        tr.append(mido.Message("note_on", note=n, velocity=100, channel=0, time=0))
        tr.append(mido.Message("note_off", note=n, velocity=0, channel=0, time=480))
    mf.tracks.append(tr)
    mid = tmp_path / "c.mid"
    mf.save(str(mid))
    wav = soundfont.render_midi(mid, tmp_path / "c.wav", soundfont.tool("sf2"), soundfont.tool("fluidsynth"))
    x, sr = sf.read(wav, always_2d=True)
    assert sr == 48000 and x.shape[1] == 2 and abs(x).max() > 0.01
