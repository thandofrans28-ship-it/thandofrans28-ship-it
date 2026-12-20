"""Original procedural artwork, spectrograms and audio-reactive video (FFmpeg filters).

Every visual is generated from the release seed and the audio's own spectrum,
so each release gets its own palette and pattern. No external images are used.
"""
from __future__ import annotations

import colorsys
import subprocess
from pathlib import Path

import numpy as np
import soundfile as sf
from scipy import signal

from app.core.io import ffmpeg_path, write_png

PATTERNS = ["waves", "rings", "bands", "field", "aurora"]


def palette(seed: int, mood_hue: float | None = None, n: int = 4) -> np.ndarray:
    rng = np.random.default_rng([seed, 2027])
    h0 = mood_hue if mood_hue is not None else rng.uniform()
    spread = rng.uniform(0.05, 0.25)
    cols = []
    for i in range(n):
        h = (h0 + spread * i * rng.choice([-1, 1])) % 1.0
        s = rng.uniform(0.35, 0.8)
        v = 0.12 + 0.8 * i / (n - 1)
        cols.append(colorsys.hsv_to_rgb(h, s, v))
    return np.array(cols)


def _ramp(pal: np.ndarray, t: np.ndarray) -> np.ndarray:
    t = np.clip(t, 0, 1) * (len(pal) - 1)
    i = np.minimum(t.astype(int), len(pal) - 2)
    f = (t - i)[..., None]
    return pal[i] * (1 - f) + pal[i + 1] * f


def artwork(path: Path, seed: int, spectrum: np.ndarray | None = None, size=(1080, 1080),
            mood_hue: float | None = None, pattern: str | None = None) -> dict:
    rng = np.random.default_rng([seed, 3001])
    w, h = size
    pal = palette(seed, mood_hue)
    pattern = pattern or PATTERNS[int(rng.integers(len(PATTERNS)))]
    y, x = np.mgrid[0:h, 0:w] / max(w, h)
    spec = spectrum if spectrum is not None and len(spectrum) else rng.uniform(0, 1, 12)
    spec = (spec - spec.min()) / (np.ptp(spec) + 1e-9)
    if pattern == "waves":
        f = sum(np.sin((x * (3 + 6 * s) + y * rng.uniform(1, 4)) * np.pi * 2 + rng.uniform(0, 6)) * (0.3 + s)
                for s in spec[:6])
    elif pattern == "rings":
        cx, cy = rng.uniform(0.3, 0.7, 2)
        r = np.hypot(x - cx, y - cy)
        f = sum(np.sin(r * (20 + 40 * s) + rng.uniform(0, 6)) for s in spec[:5]) + np.exp(-r * 4) * 3
    elif pattern == "bands":
        f = np.interp(y + 0.08 * np.sin(x * 9 + rng.uniform(0, 6)), np.linspace(0, 1, len(spec)), spec) * 4
    elif pattern == "field":
        f = np.zeros_like(x)
        for _ in range(7):
            cx, cy, s = rng.uniform(0, 1), rng.uniform(0, 1), rng.uniform(0.05, 0.3)
            f += np.exp(-((x - cx) ** 2 + (y - cy) ** 2) / (2 * s * s)) * rng.uniform(0.5, 2)
        f += 0.3 * np.sin(x * 40 * spec.mean() + y * 30)
    else:  # aurora
        f = np.zeros_like(x)
        for k, s in enumerate(spec[:5]):
            curve = 0.5 + 0.25 * np.sin(x * (2 + k) * np.pi + rng.uniform(0, 6)) * (0.5 + s)
            f += np.exp(-((y - curve) ** 2) / (0.002 + 0.01 * s)) * (1 - y)
    f = (f - f.min()) / (np.ptp(f) + 1e-9)
    img = _ramp(pal, f)
    vign = 1 - 0.45 * (np.hypot(x - 0.5, y - 0.5 * h / w) ** 2) * 2
    img = np.clip(img * vign[..., None] + rng.normal(0, 0.012, img.shape), 0, 1)
    write_png(path, (img * 255).astype(np.uint8))
    return {"pattern": pattern, "palette_rgb": (pal * 255).round().astype(int).tolist(), "size": list(size)}


def spectrogram_png(wav: Path, path: Path, seed: int, max_seconds: float = 300, size=(1200, 400)) -> Path:
    info = sf.info(str(wav))
    x, sr = sf.read(str(wav), frames=int(min(info.duration, max_seconds) * info.samplerate), always_2d=True)
    m = x.mean(axis=1)
    f, t, z = signal.stft(m, sr, nperseg=2048, noverlap=1024)
    mag = 20 * np.log10(np.abs(z) + 1e-9)
    # log-frequency rows
    rows = np.geomspace(30, sr / 2, size[1])
    idx = np.clip(np.searchsorted(f, rows), 0, len(f) - 1)
    img = mag[idx][::-1]
    cols = np.linspace(0, img.shape[1] - 1, size[0]).astype(int)
    img = img[:, cols]
    img = np.clip((img - (img.max() - 80)) / 80, 0, 1)
    rgb = _ramp(palette(seed), img)
    write_png(path, (rgb * 255).astype(np.uint8))
    return path


def render_video(audio: Path, art: Path, out: Path, seed: int, max_seconds: float | None = None,
                 size=(1280, 720)) -> dict:
    """Audio-reactive video: artwork + seed-chosen FFmpeg visualiser overlay. Needs FFmpeg."""
    ff = ffmpeg_path()
    if not ff:
        return {"ok": False, "reason": "FFmpeg not found; video skipped"}
    rng = np.random.default_rng([seed, 5003])
    pal = (palette(seed)[-1] * 255).astype(int)
    col = "0x%02x%02x%02x" % tuple(pal)
    w, h = size
    mode = ["waves", "spectrum", "freqs"][int(rng.integers(3))]
    if mode == "waves":
        vis = f"[1:a]showwaves=s={w}x{h // 4}:mode=cline:rate=25:colors={col}@0.8,format=rgba[v]"
        pos = f"overlay=0:{h - h // 4 - 40}"
    elif mode == "spectrum":
        vis = (f"[1:a]showspectrum=s={w}x{h // 3}:mode=combined:slide=scroll:color=intensity:scale=log,"
               f"format=rgba,colorchannelmixer=aa=0.55[v]")
        pos = f"overlay=0:{h - h // 3}"
    else:
        vis = f"[1:a]showfreqs=s={w}x{h // 4}:mode=line:fscale=log:colors={col},format=rgba,colorchannelmixer=aa=0.7[v]"
        pos = f"overlay=0:{h - h // 4 - 30}"
    flt = f"[0:v]scale={w}:{h}:force_original_aspect_ratio=increase,crop={w}:{h},format=rgba[bg];{vis};[bg][v]{pos},format=yuv420p[out]"
    cmd = [ff, "-y", "-loglevel", "error", "-loop", "1", "-framerate", "25", "-i", str(art), "-i", str(audio),
           "-filter_complex", flt, "-map", "[out]", "-map", "1:a", "-c:v", "libx264", "-preset", "veryfast",
           "-tune", "stillimage", "-crf", "28", "-c:a", "aac", "-b:a", "192k", "-shortest"]
    if max_seconds:
        cmd += ["-t", str(max_seconds)]
    cmd.append(str(out))
    r = subprocess.run(cmd, capture_output=True, text=True, timeout=3600)
    ok = r.returncode == 0 and out.exists() and out.stat().st_size > 0
    return {"ok": ok, "mode": mode, "file": str(out) if ok else None, "error": r.stderr[-400:] if not ok else None,
            "preview_only": bool(max_seconds)}


def thumbnail(art: Path, out: Path) -> Path | None:
    ff = ffmpeg_path()
    if not ff:
        return None
    r = subprocess.run([ff, "-y", "-loglevel", "error", "-i", str(art), "-vf",
                        "scale=1280:720:force_original_aspect_ratio=increase,crop=1280:720", str(out)],
                       capture_output=True, timeout=120)
    return out if r.returncode == 0 else None
