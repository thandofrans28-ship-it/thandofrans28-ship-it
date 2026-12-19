"""Deep audit of any audio file (WAV, MP3, FLAC...): everything `analysis.analyse` measures,
plus codec/bitrate, spectral balance, stereo/mid-side, mono fold-down and repetition.

    python -m app.audio.audio_audit FILE [FILE ...] --out reports/audio-audit

Writes FILE-stem.json and FILE-stem.md per input. Non-WAV input is decoded once with FFmpeg
to a temporary 32-bit float WAV (FFmpeg is optional elsewhere; it is required for MP3 here).
"""
from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import tempfile
from pathlib import Path

import numpy as np
import soundfile as sf
from scipy import signal

from app.audio.analysis import analyse

BANDS = [(0, 20), (20, 60), (60, 250), (250, 500), (500, 2000), (2000, 6000), (6000, 22050)]


def probe(path: Path) -> dict:
    """Container facts from ffprobe; empty dict when ffprobe is absent."""
    if not shutil.which("ffprobe"):
        return {}
    r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "a:0", "-show_entries",
                        "stream=codec_name,sample_rate,channels,bit_rate,bits_per_sample:format=bit_rate,duration",
                        "-of", "json", str(path)], capture_output=True, text=True, timeout=60)
    if r.returncode:
        return {"probe_error": r.stderr.strip()[:200]}
    d = json.loads(r.stdout)
    s = (d.get("streams") or [{}])[0]
    br = s.get("bit_rate") or d.get("format", {}).get("bit_rate")
    return {"codec": s.get("codec_name"), "bitrate_kbps": round(int(br) / 1000) if br else None,
            "container_duration_s": float(d.get("format", {}).get("duration", 0) or 0)}


def decode_to_wav(path: Path, tmpdir: Path) -> Path:
    if path.suffix.lower() == ".wav":
        return path
    if not shutil.which("ffmpeg"):
        raise SystemExit(f"FFmpeg is needed to decode {path.suffix} files")
    out = tmpdir / (path.stem + ".wav")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(path), "-c:a", "pcm_f32le", str(out)], check=True)
    return out


def spectral(x: np.ndarray, sr: int) -> dict:
    """Band energy shares, centroid, bandwidth and 85 % rolloff of the mono sum (Welch PSD)."""
    m = x.mean(axis=1)
    f, p = signal.welch(m, sr, nperseg=min(len(m), 1 << 15))
    total = float(p.sum()) + 1e-30
    shares = {f"{lo}-{hi}Hz": round(100 * float(p[(f >= lo) & (f < hi)].sum()) / total, 4) for lo, hi in BANDS}
    centroid = float((f * p).sum() / total)
    bandwidth = float(np.sqrt(((f - centroid) ** 2 * p).sum() / total))
    rolloff = float(f[np.searchsorted(np.cumsum(p) / total, 0.85)])
    return {"band_energy_pct": shares, "spectral_centroid_hz": round(centroid, 1),
            "spectral_bandwidth_hz": round(bandwidth, 1), "rolloff85_hz": round(rolloff, 1)}


def stereo(x: np.ndarray) -> dict:
    if x.shape[1] < 2:
        return {"mono_source": True}
    l, r = x[:, 0], x[:, 1]
    mid, side = (l + r) / 2, (l - r) / 2
    rms = lambda v: float(np.sqrt((v ** 2).mean())) + 1e-12
    stereo_rms = np.sqrt((rms(l) ** 2 + rms(r) ** 2) / 2)
    return {"mid_side_ratio_db": round(20 * np.log10(rms(mid) / rms(side)), 2),
            "mono_folddown_loss_db": round(20 * np.log10(stereo_rms / rms(mid)), 2)}


def repetition(x: np.ndarray, sr: int, block_s: float = 2.0, min_lag_s: float = 10.0) -> dict:
    """Highest similarity between log-band spectra of 2 s blocks at least `min_lag_s` apart.
    Near 1.0 with low `spectral_flux` = static texture; it flags copy-paste looping only together
    with `max_block_corr` (waveform correlation), which is ~0 for independent noise."""
    m = x.mean(axis=1)
    n = int(block_s * sr)
    k = len(m) // n
    if k < 3:
        return {"blocks": k}
    blocks = m[: k * n].reshape(k, n)
    spec = np.abs(np.fft.rfft(blocks * np.hanning(n), axis=1))
    edges = np.unique(np.geomspace(1, spec.shape[1] - 1, 33).astype(int))
    bandspec = np.log10(np.add.reduceat(spec, edges, axis=1) + 1e-9)
    z = bandspec - bandspec.mean(axis=1, keepdims=True)
    z /= np.linalg.norm(z, axis=1, keepdims=True) + 1e-12
    sim = z @ z.T
    lag = int(np.ceil(min_lag_s / block_s))
    far = np.triu(np.ones_like(sim, dtype=bool), lag)
    i, j = np.unravel_index(np.where(far, sim, -2).argmax(), sim.shape)
    a, b = blocks[i] - blocks[i].mean(), blocks[j] - blocks[j].mean()
    corr = float((a * b).sum() / (np.linalg.norm(a) * np.linalg.norm(b) + 1e-12))
    flux = float(np.mean(np.linalg.norm(np.diff(bandspec, axis=0), axis=1)))
    return {"blocks": k, "max_spectral_similarity": round(float(sim[i, j]), 3),
            "at_s": [round(i * block_s, 1), round(j * block_s, 1)],
            "max_block_corr": round(corr, 3), "spectral_flux": round(flux, 3)}


def fades(x: np.ndarray, sr: int) -> dict:
    """Level of first/last 0.5 s relative to the body (negative = faded)."""
    db = lambda v: 20 * np.log10(float(np.sqrt((v ** 2).mean())) + 1e-12)
    h = int(0.5 * sr)
    body = db(x[h:-h]) if len(x) > 4 * h else db(x)
    return {"head_vs_body_db": round(db(x[:h]) - body, 1), "tail_vs_body_db": round(db(x[-h:]) - body, 1)}


def audit(path: Path, base_report: dict | None = None, max_seconds: float = 600.0) -> dict:
    """base_report: an analysis.analyse() result for the same file, reused instead of a second pass.
    Spectral, stereo and repetition metrics read at most max_seconds (memory: 600 s stereo float64
    is about 420 MB); level, loudness and click metrics from analyse() always cover the whole file."""
    path = Path(path)
    with tempfile.TemporaryDirectory() as td:
        wav = decode_to_wav(path, Path(td))
        rep = dict(base_report) if base_report else analyse(wav, loop=True)
        rep["file"] = path.name  # never a full path: reports are committed to a public repo
        if not base_report:
            rep["subtype"] = sf.info(str(path)).subtype if path.suffix.lower() == ".wav" else rep["subtype"] + " (decoded)"
        info = sf.info(str(wav))
        x, sr = sf.read(str(wav), frames=int(info.samplerate * max_seconds), always_2d=True, dtype="float64")
        rep["spectral_window_s"] = round(len(x) / sr, 1)
    rep.update(probe(path))
    rep.update(spectral(x, sr))
    rep.update(stereo(x))
    rep["repetition"] = repetition(x, sr)
    rep["fades"] = fades(x, sr)
    return rep


# Advisory thresholds: project heuristics from the 2026-12-04 audit of the cloud outputs, not standards.
# They never block a release (gates in config/mastering-profiles.json do that); they flag what a
# human should listen for.
ADVISORY = {"max_sub20_pct": 5.0, "max_mono_loss_db": 3.0, "min_music_above_2k_pct": 5.0,
            "max_block_corr": 0.9}


def advisories(rep: dict, engine: str) -> list[str]:
    out = []
    b = rep.get("band_energy_pct", {})
    sub = b.get("0-20Hz", 0.0)
    if sub > ADVISORY["max_sub20_pct"]:
        out.append(f"{sub:.1f} % of power is below 20 Hz: mostly inaudible, costs headroom (low cut?)")
    mono = rep.get("mono_folddown_loss_db")
    if mono is not None and mono > ADVISORY["max_mono_loss_db"]:
        out.append(f"mono fold-down loses {mono:.1f} dB: check on a phone speaker")
    hi = b.get("2000-6000Hz", 0.0) + b.get("6000-22050Hz", 0.0)
    if engine == "music" and hi < ADVISORY["min_music_above_2k_pct"]:
        out.append(f"only {hi:.1f} % of power above 2 kHz: may sound dull (air_db / open_arrangement)")
    corr = rep.get("repetition", {}).get("max_block_corr")
    if corr is not None and corr > ADVISORY["max_block_corr"]:
        out.append(f"waveform repeats (block correlation {corr:.2f}): possible copy-paste loop")
    return out


def to_markdown(r: dict) -> str:
    bands = "\n".join(f"| {k} | {v:.4f} |" for k, v in r["band_energy_pct"].items())
    rows = [("Codec / bitrate", f"{r.get('codec')} / {r.get('bitrate_kbps')} kbps"),
            ("Duration", f"{r['duration_s']} s"), ("Sample rate / channels", f"{r['sample_rate']} / {r['channels']}"),
            ("Peak / true peak", f"{r['peak_dbfs']} dBFS / {r['true_peak_dbtp']} dBTP"),
            ("RMS (L, R)", f"{r['rms_dbfs']} dBFS"), ("Integrated loudness", f"{r['integrated_lufs']} LUFS"),
            ("Loudness range (proxy)", f"{r['loudness_range_lu']} LU"),
            ("Samples ≥ 0 dBFS", r["clipping_samples_over_0dbfs"]), ("DC offset", r["dc_offset"]),
            ("Click events", r["click_events"]), ("Silence fraction", r["silence_fraction"]),
            ("Max rise per 100 ms", f"{r['max_rise_db_per_100ms']} dB"),
            ("L/R correlation", r.get("lr_correlation")), ("Mid/side ratio", f"{r.get('mid_side_ratio_db')} dB"),
            ("Mono fold-down loss", f"{r.get('mono_folddown_loss_db')} dB"),
            ("Spectral centroid / bandwidth", f"{r['spectral_centroid_hz']} / {r['spectral_bandwidth_hz']} Hz"),
            ("85 % rolloff", f"{r['rolloff85_hz']} Hz"), ("Loop join (jump ratio, level step)", r.get("loop")),
            ("Fades (head, tail vs body)", r["fades"]), ("Repetition", r["repetition"])]
    table = "\n".join(f"| {k} | {v} |" for k, v in rows)
    return (f"# Audio audit: {Path(r['file']).name}\n\n| Measure | Value |\n|---|---|\n{table}\n\n"
            f"## Energy by band (% of mono-sum power)\n\n| Band | % |\n|---|---|\n{bands}\n\n"
            "Integrated loudness uses this project's BS.1770 implementation; true peak is 4x oversampled.\n"
            "These numbers measure technical properties only, not musical value.\n")


def main(argv=None):
    ap = argparse.ArgumentParser(prog="audio_audit")
    ap.add_argument("files", nargs="+")
    ap.add_argument("--out", default="reports/audio-audit")
    a = ap.parse_args(argv)
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    for f in a.files:
        r = audit(Path(f))
        stem = Path(f).stem
        (out / f"{stem}.json").write_text(json.dumps(r, indent=2, default=str), encoding="utf-8")
        (out / f"{stem}.md").write_text(to_markdown(r), encoding="utf-8")
        print(f"{stem}: {out / (stem + '.md')}")


if __name__ == "__main__":
    main()
