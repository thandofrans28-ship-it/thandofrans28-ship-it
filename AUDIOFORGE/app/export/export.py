"""Exports: MIDI (mido), MP3/video via FFmpeg when present, metadata JSON."""
from __future__ import annotations

import subprocess
from pathlib import Path

from app.composers.theory import Composition
from app.core.io import ffmpeg_path

TRACK_PROGRAMS = {"pad": 89, "melody": 0, "arp": 46, "bass": 33, "fx": 119}  # GM programs (0-based); 119 reverse cymbal


def export_midi(c: Composition, path: Path) -> Path:
    import mido
    tpb = 480
    mf = mido.MidiFile(ticks_per_beat=tpb)
    meta = mido.MidiTrack()
    meta.append(mido.MetaMessage("track_name", name=c.title, time=0))
    meta.append(mido.MetaMessage("set_tempo", tempo=mido.bpm2tempo(c.tempo), time=0))
    meta.append(mido.MetaMessage("time_signature", numerator=4, denominator=4, time=0))
    mf.tracks.append(meta)
    tracks = sorted({n.track for n in c.notes})
    ch_free = iter([i for i in range(16) if i != 9])
    for name in tracks:
        tr = mido.MidiTrack()
        ch = 9 if name == "drums" else next(ch_free)
        tr.append(mido.MetaMessage("track_name", name=name, time=0))
        if ch != 9:
            tr.append(mido.Message("program_change", program=TRACK_PROGRAMS.get(name, 0), channel=ch, time=0))
        ev = []
        for n in c.notes:
            if n.track != name:
                continue
            on = int(round(n.start * tpb))
            off = max(on + 1, int(round((n.start + n.dur) * tpb)))
            v = max(1, min(127, int(n.vel * 127)))
            ev.append((on, 1, mido.Message("note_on", note=n.pitch, velocity=v, channel=ch)))
            ev.append((off, 0, mido.Message("note_off", note=n.pitch, velocity=0, channel=ch)))
        ev.sort(key=lambda e: (e[0], e[1]))
        last = 0
        for t, _, m in ev:
            tr.append(m.copy(time=t - last))
            last = t
        mf.tracks.append(tr)
    path.parent.mkdir(parents=True, exist_ok=True)
    mf.save(str(path))
    return path


def export_mp3(wav: Path, mp3: Path, bitrate: str = "256k", tags: dict | None = None) -> Path | None:
    ff = ffmpeg_path()
    if not ff:
        return None
    cmd = [ff, "-y", "-loglevel", "error", "-i", str(wav), "-codec:a", "libmp3lame", "-b:a", bitrate]
    for k, v in (tags or {}).items():
        cmd += ["-metadata", f"{k}={v}"]
    cmd.append(str(mp3))
    r = subprocess.run(cmd, capture_output=True, text=True, timeout=1800)
    return mp3 if r.returncode == 0 and mp3.exists() else None


def tag_wav(wav: Path, tags: dict) -> bool:
    """Write RIFF INFO tags (title, artist, comment...) into a WAV via soundfile."""
    import soundfile as sf
    try:
        with sf.SoundFile(str(wav), "r+") as f:
            for k in ("title", "artist", "comment", "date", "software", "genre"):
                if k in tags:
                    setattr(f, k, str(tags[k])[:250])
        return True
    except Exception:  # noqa: BLE001
        return False
