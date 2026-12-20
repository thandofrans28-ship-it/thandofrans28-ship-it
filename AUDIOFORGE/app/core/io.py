"""File I/O: audio (soundfile), PNG (stdlib zlib), hashes, software versions."""
from __future__ import annotations

import hashlib
import json
import platform
import shutil
import struct
import subprocess
import zlib
from pathlib import Path

import numpy as np
import soundfile as sf

ROOT = Path(__file__).resolve().parents[2]

SUBTYPES = {16: "PCM_16", 24: "PCM_24", 32: "FLOAT"}


def open_writer(path: Path, sr: int, channels: int = 2, bit_depth: int = 24) -> sf.SoundFile:
    path.parent.mkdir(parents=True, exist_ok=True)
    return sf.SoundFile(str(path), "w", samplerate=sr, channels=channels,
                        subtype=SUBTYPES[bit_depth], format="WAV")


def write_wav(path: Path, data: np.ndarray, sr: int, bit_depth: int = 24) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    sf.write(str(path), np.asarray(data, dtype=np.float32), sr, subtype=SUBTYPES[bit_depth])
    return path


def iter_blocks(path: Path, block_seconds: float = 10.0):
    with sf.SoundFile(str(path)) as f:
        bs = int(f.samplerate * block_seconds)
        while True:
            x = f.read(bs, dtype="float64", always_2d=True)
            if not len(x):
                break
            yield x, f.samplerate


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def write_png(path: Path, rgb: np.ndarray) -> Path:
    """Write an HxWx3 uint8 array as PNG with only the stdlib."""
    rgb = np.ascontiguousarray(rgb, dtype=np.uint8)
    h, w, _ = rgb.shape
    raw = b"".join(b"\x00" + rgb[y].tobytes() for y in range(h))

    def chunk(tag: bytes, data: bytes) -> bytes:
        return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    png = b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0))
    png += chunk(b"IDAT", zlib.compress(raw, 6)) + chunk(b"IEND", b"")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(png)
    return path


def ffmpeg_path() -> str | None:
    return shutil.which("ffmpeg")


def software_versions() -> dict:
    import scipy
    v = {"python": platform.python_version(), "numpy": np.__version__, "scipy": scipy.__version__,
         "soundfile": sf.__version__, "libsndfile": sf.__libsndfile_version__,
         "platform": platform.platform()}
    try:
        import mido
        v["mido"] = mido.__version__ if hasattr(mido, "__version__") else "installed"
    except ImportError:
        v["mido"] = None
    ff = ffmpeg_path()
    if ff:
        try:
            out = subprocess.run([ff, "-version"], capture_output=True, text=True, timeout=10).stdout
            v["ffmpeg"] = out.split("\n")[0]
        except Exception:  # noqa: BLE001
            v["ffmpeg"] = "present, version unknown"
    else:
        v["ffmpeg"] = None
    return v


def git_commit() -> str | None:
    try:
        return subprocess.run(["git", "rev-parse", "--short", "HEAD"], cwd=ROOT, capture_output=True,
                              text=True, timeout=5).stdout.strip() or None
    except Exception:  # noqa: BLE001
        return None


def dump_json(path: Path, obj) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, indent=2, default=str), encoding="utf-8")
    return path
