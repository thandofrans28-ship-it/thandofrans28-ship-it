"""Phase 7 — Reusable Personal Content Video Workflow (`video_workflow.py`).

Non-destructive local clip organizer & captioning helper for Thando's personal brand:
- Imports source footage by copying into `projects/<slug>/raw/` and recording SHA-256 hashes
  (original files are NEVER modified or deleted).
- Generates timed `.srt` subtitles from a plain-text script with configurable words-per-second.
- Produces a structured project manifest ready for CapCut / DaVinci Resolve / PyAV export.
"""
from __future__ import annotations

import hashlib
import json
import shutil
from datetime import datetime, timezone
from pathlib import Path
from typing import List


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def generate_srt(script_text: str, words_per_sec: float = 2.6, max_words_per_cue: int = 6) -> str:
    words = [w for w in script_text.split() if w.strip()]
    cues: List[str] = []
    t = 0.0
    idx = 1
    for i in range(0, len(words), max_words_per_cue):
        chunk = words[i : i + max_words_per_cue]
        dur = max(0.8, len(chunk) / max(words_per_sec, 0.5))
        t_end = t + dur

        def fmt(sec: float) -> str:
            ms = int(round((sec - int(sec)) * 1000))
            s = int(sec)
            h, rem = divmod(s, 3600)
            m, s = divmod(rem, 60)
            return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"

        cues.append(f"{idx}\n{fmt(t)} --> {fmt(t_end)}\n{' '.join(chunk)}\n")
        t = t_end
        idx += 1
    return "\n".join(cues)


def init_video_project(base_dir: Path, slug: str, source_clips: List[Path], script_text: str) -> dict:
    proj = base_dir / slug
    raw_dir = proj / "raw"
    out_dir = proj / "exports"
    raw_dir.mkdir(parents=True, exist_ok=True)
    out_dir.mkdir(parents=True, exist_ok=True)

    imported = []
    for clip in source_clips:
        if not clip.exists():
            continue
        dst = raw_dir / clip.name
        shutil.copy2(clip, dst)
        imported.append({"original": str(clip), "copy": str(dst), "sha256": sha256_file(dst), "bytes": dst.stat().st_size})

    srt_path = proj / f"{slug}.srt"
    srt_path.write_text(generate_srt(script_text), encoding="utf-8")

    manifest = {
        "slug": slug,
        "created_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "originals_preserved": True,
        "clips": imported,
        "captions_srt": str(srt_path),
        "exports_dir": str(out_dir),
    }
    (proj / "manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    return manifest
