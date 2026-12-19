"""Backup audit (mission 12.1): classify every generated file, checksum it, find duplicates. Copies nothing.

Classes (defined here, 12 Dec 2026; the mission named six classes but did not define them):
  A owner      owner input that cannot be re-created: listening sheets, answer keys, approved releases
  B master     release masters and their records (manifest, metadata, QA, rights, provenance JSON)
  C derived    files re-made from a master in minutes: MP3 previews, MP4, PNG art, MIDI, stems
  D evidence   benchmark and experiment runs (re-creatable only by re-running hours of experiments)
  E scratch    production candidates and cancelled partial renders (re-creatable from seed and code)
  F private    voice-data/ (local only: never to a cloud or a free model)
Code and docs are in git and pushed to GitHub, so they are not listed.

    .venv\\Scripts\\python.exe scripts\\backup_manifest.py      -> logs/backup/manifest-<date>.csv + summary JSON
"""
import csv
import hashlib
import json
import shutil
import sys
import time
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
AREAS = ("releases", "benchmarks/runs", "production", "voice-data")
DERIVED = {".mp3", ".mp4", ".png", ".mid", ".jpg"}


def sha256(p: Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def release_state(d: Path, cache: dict) -> dict:
    if d not in cache:
        try:
            m = json.loads((d / "manifest.json").read_text(encoding="utf-8"))
        except (OSError, ValueError):
            m = {}
        cache[d] = {"approved": bool(m.get("approved_by_human")), "cancelled": m.get("status") == "CANCELLED"}
    return cache[d]


def classify(p: Path, rel: Path, cache: dict, root: Path = ROOT) -> str:
    top = rel.parts[0]
    if top == "voice-data":
        return "F"
    if top == "benchmarks":
        return "A" if p.name in ("sheet.md", "key.json") or "scores" in p.name else "D"
    if top == "production":
        return "E"
    st = release_state(root / "releases" / rel.parts[1], cache)
    if st["approved"]:
        return "A"
    if st["cancelled"]:
        return "E"
    if "stems" in rel.parts or p.suffix.lower() in DERIVED:
        return "C"
    return "B"


def iter_files(root: Path = ROOT, hash_files: bool = True):
    """Yield (class, posix relative path, bytes, sha256 or None, mtime) for every generated file under root."""
    cache = {}
    for area in AREAS:
        base = root / area
        if not base.exists():
            continue
        for p in sorted(base.rglob("*")):
            if not p.is_file() or p.name == ".gitkeep":
                continue
            rel = p.relative_to(root)
            st = p.stat()
            yield (classify(p, rel, cache, root), rel.as_posix(), st.st_size,
                   sha256(p) if hash_files else None, st.st_mtime)


def main():
    t0 = time.time()
    out_dir = ROOT / "logs" / "backup"
    out_dir.mkdir(parents=True, exist_ok=True)
    day = time.strftime("%Y-%m-%d")
    by_hash = defaultdict(list)
    totals = defaultdict(lambda: [0, 0])
    with (out_dir / f"manifest-{day}.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["class", "path", "bytes", "sha256", "modified_utc"])
        for c, rel, size, digest, mtime in iter_files(ROOT):
            w.writerow([c, rel, size, digest, time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(mtime))])
            totals[c][0] += 1
            totals[c][1] += size
            by_hash[(digest, size)].append(rel)
    dups = {k[0]: v for k, v in by_hash.items() if len(v) > 1}
    dup_bytes = sum(k[1] * (len(v) - 1) for k, v in by_hash.items() if len(v) > 1)
    disk = shutil.disk_usage(ROOT)
    summary = {"date": day, "seconds": round(time.time() - t0, 1),
               "classes": {c: {"files": n, "gb": round(b / 2**30, 2)} for c, (n, b) in sorted(totals.items())},
               "total_gb": round(sum(b for _, b in totals.values()) / 2**30, 2),
               "duplicate_groups": len(dups), "duplicate_extra_gb": round(dup_bytes / 2**30, 2),
               "duplicates_sample": dict(list(dups.items())[:10]),
               "disk_free_gb": round(disk.free / 2**30, 1), "disk_total_gb": round(disk.total / 2**30, 1)}
    (out_dir / f"summary-{day}.json").write_text(json.dumps(summary, indent=1), encoding="utf-8")
    print(json.dumps({k: v for k, v in summary.items() if k != "duplicates_sample"}, indent=1))


if __name__ == "__main__":
    sys.exit(main())
