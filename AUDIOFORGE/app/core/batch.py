"""Batches and albums: many produce jobs fed through the normal one-at-a-time render queue.

A batch is one JSON file in logs/batches/ (git-ignored). Each item is an ordinary produce brief, validated
by pipeline.plan when the batch is created. A feeder (tick(), called every few seconds by the dashboard)
submits pending items while the queue has room, follows each item's job in the registry, and resumes after a
dashboard restart: an item whose job died with the old dashboard goes back to pending and is submitted again.
Nothing is copied: export writes a playlist, a CSV and a metadata file that point at the release folders.

An album is a batch planned by plan_album(): one style, one scale, keys that move by fifths, tempos and an
energy arc that rise to a climax at ~70 % of the running order and fall to the ending, and a seed per track.
The arc only uses knobs the engine really has (tempo, key); it does not claim more control than that.
"""
from __future__ import annotations

import csv
import hashlib
import io
import json
import os
import random
import re
import threading
import time
from pathlib import Path

from app.core.io import ROOT

BATCH_DIR = ROOT / "logs" / "batches"
MAX_ITEMS = 50
BATCH_ID = re.compile(r"b\d{8}-\d{6}-[0-9a-f]{6}")
FINAL = {"done", "failed", "cancelled", "duplicate"}
LOCK = threading.RLock()  # the feeder thread and API handlers both rewrite batch files


def _hash(brief: dict) -> str:
    """What makes two items the same render: the brief without its descriptive metadata."""
    from app.core.pipeline import META_KEYS
    core = {k: v for k, v in brief.items() if k not in META_KEYS and k != "title"}
    return hashlib.sha1(json.dumps(core, sort_keys=True).encode()).hexdigest()[:12]


def _path(bid: str) -> Path:
    if not BATCH_ID.fullmatch(bid):
        raise ValueError("bad batch id")
    return BATCH_DIR / f"{bid}.json"


def _save(b: dict) -> None:
    BATCH_DIR.mkdir(parents=True, exist_ok=True)
    p = _path(b["id"])
    tmp = p.with_suffix(".tmp")
    tmp.write_text(json.dumps(b, indent=1), encoding="utf-8")
    os.replace(tmp, p)


def load(bid: str) -> dict | None:
    try:
        return json.loads(_path(bid).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None


def list_batches() -> list[dict]:
    if not BATCH_DIR.exists():
        return []
    out = [load(p.stem) for p in sorted(BATCH_DIR.glob("b*.json"), reverse=True)]
    return [b for b in out if b]


def create(name: str, briefs: list[dict], kind: str = "batch", album: dict | None = None) -> dict:
    """Validate every brief and register a batch. Identical renders inside one batch are refused."""
    from app.core.pipeline import plan
    name = str(name or "").strip()[:80] or "untitled"
    if not 1 <= len(briefs) <= MAX_ITEMS:
        raise ValueError(f"a batch needs 1-{MAX_ITEMS} items")
    stamp = time.strftime("%Y%m%d-%H%M%S")
    bid = f"b{stamp}-{hashlib.sha1((name + repr(briefs)).encode()).hexdigest()[:6]}"
    items, seen = [], set()
    for n, brief in enumerate(briefs, 1):
        brief = dict(brief)
        brief.pop("id", None)  # the pipeline names the release
        brief["batch_id"] = bid
        plan(brief)  # raises ValueError on a bad brief: the whole batch is refused, nothing is queued
        h = _hash(brief)
        if h in seen:
            raise ValueError(f"item {n} is the same render as an earlier item (change its seed)")
        seen.add(h)
        items.append({"n": n, "brief": brief, "hash": h, "state": "pending", "job": None, "release": None})
    b = {"id": bid, "name": name, "kind": kind, "album": album, "created": time.time(), "state": "active",
         "items": items}
    with LOCK:
        _save(b)
    return b


def _sync(b: dict, registry: dict[str, dict]) -> None:
    """Copy each submitted item's job state from the job registry."""
    for it in b["items"]:
        if it["state"] not in ("queued", "running") or not it["job"]:
            continue
        j = registry.get(it["job"])
        if j is None:
            continue
        if j["state"] == "died":  # the dashboard that owned it stopped: safe to render again
            it.update(state="pending", job=None, note="resubmitted after the dashboard restarted")
        elif j["state"] in ("queued", "running"):
            it["state"] = j["state"]
        else:
            it["state"] = j["state"]
            it["release"] = (j.get("result") or {}).get("job")
            if j.get("error"):
                it["error"] = str(j["error"])[:300]


def tick(submit, list_jobs) -> None:
    """One feeder pass over every active batch. submit(kind, args) -> job (raises OverflowError when the
    queue is full, FileExistsError for a duplicate); list_jobs(limit) -> registry jobs."""
    with LOCK:
        active = [b for b in list_batches() if b["state"] == "active"]
        if not active:
            return
        registry = {j["id"]: j for j in list_jobs(500)}
        for b in active:
            _sync(b, registry)
            for it in b["items"]:
                if it["state"] != "pending":
                    continue
                try:
                    job = submit("produce", it["brief"])
                except OverflowError:
                    break  # queue full; the next tick continues
                except FileExistsError as e:
                    it.update(state="duplicate", error=str(e))
                    continue
                it.update(state="queued", job=job["id"])
            if all(it["state"] in FINAL for it in b["items"]):
                b["state"] = "done"
                b["finished"] = time.time()
            _save(b)


def cancel(bid: str, n: int | None, cancel_job) -> dict:
    """Cancel one item (n) or every unfinished item (n=None). cancel_job(job_id) stops a queued/running job."""
    with LOCK:
        b = load(bid)
        if b is None:
            raise KeyError(bid)
        for it in b["items"]:
            if (n is None or it["n"] == n) and it["state"] not in FINAL:
                if it["job"]:
                    cancel_job(it["job"])
                it["state"] = "cancelled"
        if n is None or all(it["state"] in FINAL for it in b["items"]):
            b["state"] = "cancelled" if n is None else "done"
        _save(b)
        return b


def export(bid: str, root: Path = ROOT) -> dict:
    """Playlist (M3U8), CSV and metadata JSON for the finished items. Writes 3 small files; copies no audio."""
    b = load(bid)
    if b is None:
        raise KeyError(bid)
    rows = []
    for it in sorted(b["items"], key=lambda x: x["n"]):
        if not it.get("release"):
            continue
        rel = root / "releases" / it["release"]
        try:
            m = json.loads((rel / "manifest.json").read_text(encoding="utf-8"))
        except (OSError, ValueError):
            continue
        files = m.get("files") or {}
        audio = files.get("master_flac") or files.get("master_wav") or files.get("mp3")
        meta = m.get("metadata") or {}
        rows.append({"n": it["n"], "release": it["release"], "title": m.get("title"), "status": m.get("status"),
                     "duration_s": (m.get("qa") or {}).get("duration_s"), "file": f"../../releases/{it['release']}/{audio}",
                     "metadata": meta})
    out = BATCH_DIR / bid
    out.mkdir(parents=True, exist_ok=True)
    m3u = ["#EXTM3U"] + [f"#EXTINF:{int(r['duration_s'] or -1)},{r['title']}\n{r['file']}" for r in rows]
    (out / "playlist.m3u8").write_text("\n".join(m3u) + "\n", encoding="utf-8")
    buf = io.StringIO()
    w = csv.writer(buf)
    w.writerow(["n", "release", "title", "status", "duration_s", "bpm", "key", "seed", "album", "track_number"])
    for r in rows:
        md = r["metadata"]
        w.writerow([r["n"], r["release"], r["title"], r["status"], r["duration_s"], md.get("bpm"), md.get("key"),
                    md.get("seed"), md.get("album"), md.get("track_number")])
    (out / "tracks.csv").write_text(buf.getvalue(), encoding="utf-8")
    (out / "metadata.json").write_text(json.dumps({"batch": b["id"], "name": b["name"], "album": b.get("album"),
                                                   "tracks": rows}, indent=1), encoding="utf-8")
    return {"dir": str(out), "tracks": len(rows), "files": ["playlist.m3u8", "tracks.csv", "metadata.json"]}


def arc(n: int, peak: float = 0.7) -> list[float]:
    """Energy 0..1 per track: rises to 1 at `peak` of the running order, falls to the last track.
    Intro and ending sit low; one track is just an intro-level 0.5."""
    if n == 1:
        return [0.5]
    top = max(1, round(peak * (n - 1)))  # the track nearest the peak position is the climax
    return [round(0.15 + 0.85 * (i / top if i <= top else (n - 1 - i) / (n - 1 - top)), 3) for i in range(n)]


def plan_album(title: str, style: str, tracks: int, duration: float = 120.0, seed: int = 1,
               key_root: int | None = None, names: list[str] | None = None, mood: str | None = None,
               variations: int = 2) -> list[dict]:
    """Briefs for an album: shared style and scale; keys move by fifths with the energy (brighter at the
    climax, home at the ends); tempo follows the energy inside the style's own range; one seed per track."""
    from app.composers import theory
    if style not in theory.PRESETS:
        raise ValueError(f"unknown style {style!r}")
    if not 2 <= tracks <= 20:
        raise ValueError("an album has 2-20 tracks")
    pr = theory.PRESETS[style]
    rng = random.Random(seed)
    lo, hi = pr["tempo"]
    scale = rng.choice(pr["scales"])
    home = rng.randrange(12) if key_root is None else int(key_root) % 12
    energy = arc(tracks)
    briefs = []
    for i, e in enumerate(energy):
        fifths = round(2 * (e - energy[0]) / (1 - energy[0])) if energy[0] < 1 else 0
        briefs.append({"engine": "music", "style": style, "duration": duration, "seed": seed * 100 + i + 1,
                       "variations": variations, "tempo": round(lo + e * (hi - lo), 1),
                       "key_root": (home + 7 * fifths) % 12, "scale": scale,
                       "title": (names[i] if names and i < len(names) and names[i] else f"{title} {i + 1:02d}"),
                       "album": title, "track_number": i + 1, "track_count": tracks,
                       **({"mood": mood} if mood else {})})
    return briefs


def demo() -> None:
    a = arc(7)
    assert a[0] == a[-1] == 0.15 and max(a) == 1.0 and a.index(1.0) in (4,), a
    b = plan_album("T", "ambient", 7, seed=3, key_root=0)
    lo, hi = __import__("app.composers.theory", fromlist=["x"]).PRESETS["ambient"]["tempo"]
    assert all(lo <= x["tempo"] <= hi for x in b) and b[0]["key_root"] == b[-1]["key_root"] == 0
    assert {x["key_root"] for x in b} <= {0, 7, 2} and len({x["seed"] for x in b}) == 7
    print("batch demo ok")


if __name__ == "__main__":
    demo()
