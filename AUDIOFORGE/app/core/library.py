"""Audio library: every finished audio file on disk, read from the files themselves (not from job records).

One entry per release folder (`releases/<job>/manifest.json`), with its master and browser preview:
- the master is the highest-quality file the manifest names (FLAC, else WAV);
- the preview is a browser-friendly MP3. Most releases already carry one (the pipeline encodes it once);
  `ensure_preview()` encodes a missing one once with FFmpeg and records it in `preview.json`, so playing a
  track never re-encodes anything.

Cache keys include the manifest, preview sidecar and referenced media.
"""
from __future__ import annotations

import hashlib
import json
import shutil
import subprocess
from pathlib import Path

import soundfile as sf

from app.core.io import ROOT

AUDIO_EXT = {".flac", ".wav", ".mp3", ".ogg", ".opus", ".m4a"}
BROWSER_OK = {".mp3", ".flac", ".wav", ".ogg", ".opus", ".m4a"}  # Chromium/Edge/Firefox play these natively
PREVIEW_TOLERANCE_S = 0.5  # MP3 encoders pad a few frames; also allow 0.2 % of the length
_CACHE: dict[Path, tuple[tuple, dict]] = {}


def _ffprobe_duration(p: Path) -> float | None:
    fp = shutil.which("ffprobe")
    if not fp:
        return None
    r = subprocess.run([fp, "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(p)],
                       capture_output=True, text=True, timeout=30)
    try:
        return float(r.stdout.strip())
    except ValueError:
        return None


def file_info(p: Path) -> dict:
    """Real properties of one audio file. 'ok' is False if it is missing, empty or unreadable."""
    out = {"file": p.name, "path": str(p), "exists": p.is_file()}
    if not out["exists"]:
        return out | {"ok": False, "error": "missing"}
    st = p.stat()
    out.update(size_bytes=st.st_size, modified=st.st_mtime)
    if st.st_size == 0:
        return out | {"ok": False, "error": "empty file"}
    try:
        i = sf.info(str(p))
    except (RuntimeError, sf.LibsndfileError) as e:  # corrupt or unsupported
        return out | {"ok": False, "error": f"unreadable: {e}"}
    dur = i.duration
    if p.suffix.lower() == ".mp3":
        # libsndfile estimates MP3 length from the header and drifts on long files (8 h preview: 28 843 s
        # reported, 28 800 s real, 2026-12-06); ffprobe reads the real duration
        dur = _ffprobe_duration(p) or dur
    bits = {"PCM_16": 16, "PCM_24": 24, "PCM_32": 32, "FLOAT": 32, "DOUBLE": 64}.get(i.subtype)
    return out | {"ok": i.frames > 0, "format": i.format, "subtype": i.subtype, "bit_depth": bits,
                  "sample_rate": i.samplerate, "channels": i.channels, "duration_s": round(dur, 3),
                  "browser_playable": p.suffix.lower() in BROWSER_OK}


def _entry(manifest_path: Path) -> dict:
    rel = manifest_path.parent
    d = json.loads(manifest_path.read_text(encoding="utf-8"))
    files = d.get("files") or {}
    master_name = files.get("master_flac") or files.get("master_wav")
    preview_name = files.get("mp3")
    side = rel / "preview.json"
    if not preview_name and side.exists():
        preview_name = json.loads(side.read_text(encoding="utf-8")).get("file")
    qa = d.get("qa") or {}
    gen = d.get("generation_settings") or {}
    plan = d.get("plan") or {}
    e = {"job": d.get("job", rel.name), "dir": str(rel), "title": d.get("title") or rel.name,
         "engine": d.get("engine"), "mode": d.get("mode"),
         "genre": gen.get("style") or plan.get("style") or plan.get("preset") or d.get("mode"),
         "seed": d.get("selected_seed", d.get("seed")), "status": d.get("status"),
         "release_ready": d.get("release_ready"), "approved": d.get("approved_by_human", False),
         "created": d.get("created_utc"), "duration_s": qa.get("duration_s") or d.get("duration_s"),
         "qa": {"passed": (d.get("quality_gate") or {}).get("passed"), "lufs": qa.get("integrated_lufs"),
                "true_peak_dbtp": qa.get("true_peak_dbtp"), "lra_lu": qa.get("loudness_range_lu")},
         "master": file_info(rel / master_name) if master_name else None,
         "preview": file_info(rel / preview_name) if preview_name else None,
         "assets": [a.get("file") for a in d.get("assets") or [] if a.get("file")],
         "artwork": files.get("thumbnail") or files.get("artwork")}
    from app.core.metadata import build  # pure; also covers old releases written before metadata.json existed
    md = d.get("metadata") or build(d)
    e["meta"] = {k: md.get(k) for k in ("album", "track_number", "track_count", "bpm", "key", "mood",
                                        "preset_name", "preset_version", "batch_id", "master_format")}
    m, pv = e["master"], e["preview"]
    e["preview_matches_master"] = (abs(m["duration_s"] - pv["duration_s"]) <= max(PREVIEW_TOLERANCE_S, m["duration_s"] * 0.002)
                                   if m and pv and m.get("ok") and pv.get("ok") else None)
    e["playable"] = bool((pv and pv.get("ok")) or (m and m.get("ok") and m.get("browser_playable")) or e["assets"])
    return e


def _fingerprint(mp: Path, entry: dict) -> tuple:
    """Detect a missing, replaced or truncated export even if the manifest stayed put."""
    paths = [mp, mp.parent / "preview.json"]
    for kind in ("master", "preview"):
        if entry.get(kind):
            paths.append(Path(entry[kind]["path"]))
    def stamp(path):
        try:
            stat = path.stat()
            return stat.st_mtime_ns, stat.st_size
        except OSError:
            return None
    return tuple(stamp(path) for path in paths)


def scan(root: Path = ROOT, include_cancelled: bool = False) -> list[dict]:
    """All releases, newest first. Re-reads a release when metadata or media change.
    A cancelled render keeps its partial files and CANCELLED manifest on disk (never deleted), but it is not a
    finished track, so it stays out of the library unless include_cancelled is set."""
    out = []
    for mp in (root / "releases").glob("*/manifest.json"):
        hit = _CACHE.get(mp)
        if hit is None or hit[0] != _fingerprint(mp, hit[1]):
            try:
                entry = _entry(mp)
            except (OSError, ValueError, TypeError, AttributeError) as ex:
                entry = {"job": mp.parent.name, "dir": str(mp.parent), "title": mp.parent.name,
                         "error": f"bad manifest: {ex}", "playable": False}
            hit = (_fingerprint(mp, entry), entry)
            _CACHE[mp] = hit
        if include_cancelled or hit[1].get("status") != "CANCELLED":
            out.append(hit[1])
    out.sort(key=lambda e: e.get("created") or "", reverse=True)
    return out


def version(entries: list[dict]) -> str:
    """Short hash of the library: the dashboard re-renders the list only when this changes."""
    blob = json.dumps([(e["job"], e.get("status"), e.get("playable"), e.get("master"), e.get("preview")) for e in entries])
    return hashlib.sha1(blob.encode()).hexdigest()[:12]


def ensure_preview(rel: Path, bitrate: str = "192k") -> dict:
    """Make sure a release has a browser preview. Encodes once (FFmpeg) only if none exists."""
    e = _entry(rel / "manifest.json")
    if e["preview"] and e["preview"].get("ok"):
        return {"job": e["job"], "action": "exists", "preview": e["preview"]["file"]}
    m = e["master"]
    if not m or not m.get("ok"):
        return {"job": e["job"], "action": "no usable master", "error": (m or {}).get("error", "no master in manifest")}
    ff = shutil.which("ffmpeg")
    if not ff:
        return {"job": e["job"], "action": "skipped", "error": "ffmpeg not found"}
    out = rel / (Path(m["file"]).stem + "-preview.mp3")
    tmp = out.with_suffix(".part.mp3")
    subprocess.run([ff, "-v", "error", "-y", "-i", m["path"], "-codec:a", "libmp3lame", "-b:a", bitrate, str(tmp)],
                   check=True)
    tmp.replace(out)  # never leave a half-written preview under the real name
    info = file_info(out)
    (rel / "preview.json").write_text(json.dumps({"file": out.name, "master": m["file"], "bitrate": bitrate,
                                                  "master_duration_s": m["duration_s"],
                                                  "preview_duration_s": info.get("duration_s")}, indent=1),
                                      encoding="utf-8")
    return {"job": e["job"], "action": "encoded", "preview": out.name}


def inventory(root: Path = ROOT, roots: tuple[str, ...] = ("releases", "benchmarks/runs", "production")) -> list[dict]:
    """Every audio file under the given folders, with its real properties and nearest manifest (if any)."""
    rows = []
    for r in roots:
        for p in sorted((root / r).rglob("*")):
            if p.suffix.lower() not in AUDIO_EXT or not p.is_file() or p.name.endswith(".part.mp3"):
                continue
            info = file_info(p)
            man = next((q / "manifest.json" for q in p.parents if (q / "manifest.json").exists()
                        and root in q.parents), None)
            info["manifest"] = str(man) if man else None
            info["area"] = r
            rows.append(info)
    return rows
