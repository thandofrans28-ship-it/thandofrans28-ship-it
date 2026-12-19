"""User presets: named, versioned produce briefs in config/user-presets/<name>/v<N>.json.

Every save writes a new version; nothing is overwritten or deleted, so history and restore are free.
Built-in presets (music styles, ambient/sleep/noise presets) are read-only: a user preset may not take
their names. A preset is validated with pipeline.plan before it is saved, so it always renders.
"""
from __future__ import annotations

import json
import re
import time
from pathlib import Path

from app.core.io import ROOT

DIR = ROOT / "config" / "user-presets"
NAME = re.compile(r"[a-z0-9][a-z0-9_-]{0,39}")
DESCRIPTIVE = ("title", "batch_id", "id")  # per-render fields that do not belong in a preset


def _builtin() -> set[str]:
    from app.composers import theory
    from app.engines import presets
    return set(theory.PRESETS) | set(presets.AMBIENT_PRESETS) | set(presets.SLEEP_PRESETS) | set(presets.NOISE_PRESETS)


def _check(name: str) -> str:
    if not NAME.fullmatch(name or ""):
        raise ValueError("preset name: lowercase letters, digits, '-' and '_' (max 40)")
    return name


def versions(name: str, root: Path | None = None) -> list[int]:
    d = (root or DIR) / _check(name)
    return sorted(int(p.stem[1:]) for p in d.glob("v*.json") if p.stem[1:].isdigit()) if d.is_dir() else []


def get(name: str, version: int | None = None, root: Path | None = None) -> dict:
    vs = versions(name, root)
    if not vs:
        raise KeyError(name)
    v = vs[-1] if version is None else int(version)
    if v not in vs:
        raise KeyError(f"{name} v{v}")
    return json.loads(((root or DIR) / name / f"v{v}.json").read_text(encoding="utf-8"))


def save(name: str, brief: dict, note: str = "", root: Path | None = None) -> dict:
    """Validate and store a new version. Returns the stored record."""
    from app.core.pipeline import plan
    _check(name)
    if name in _builtin():
        raise ValueError(f"{name!r} is a built-in preset (read-only); choose another name")
    brief = {k: v for k, v in brief.items() if k not in DESCRIPTIVE}
    plan(brief)
    vs = versions(name, root)
    v = (vs[-1] + 1) if vs else 1
    rec = {"name": name, "version": v, "saved": time.strftime("%Y-%m-%dT%H:%M:%S"), "note": str(note)[:200],
           "brief": brief}
    d = (root or DIR) / name
    d.mkdir(parents=True, exist_ok=True)
    p = d / f"v{v}.json"
    with p.open("x", encoding="utf-8") as f:  # "x": never overwrite an existing version
        json.dump(rec, f, indent=1)
    return rec


def list_all(root: Path | None = None) -> list[dict]:
    base = root or DIR
    if not base.is_dir():
        return []
    out = []
    for d in sorted(p for p in base.iterdir() if p.is_dir() and NAME.fullmatch(p.name)):
        vs = versions(d.name, root)
        if vs:
            latest = get(d.name, root=root)
            out.append({"name": d.name, "versions": vs, "latest": latest})
    return out


def restore(name: str, version: int, root: Path | None = None) -> dict:
    """Make an old version current by saving it again as a new version (history is kept)."""
    old = get(name, version, root)
    return save(name, old["brief"], note=f"restored from v{version}", root=root)


def duplicate(src: str, dst: str, root: Path | None = None) -> dict:
    return save(dst, get(src, root=root)["brief"], note=f"copy of {src}", root=root)


def compare(name: str, a: int, b: int, root: Path | None = None) -> dict:
    """{key: [value in a, value in b]} for every brief key that differs."""
    x, y = get(name, a, root)["brief"], get(name, b, root)["brief"]
    return {k: [x.get(k), y.get(k)] for k in sorted(set(x) | set(y)) if x.get(k) != y.get(k)}


def brief_for(name: str, version: int | None = None, root: Path | None = None) -> dict:
    """The brief to render, tagged with the preset name and version for the release metadata."""
    rec = get(name, version, root)
    return rec["brief"] | {"preset_name": name, "preset_version": rec["version"]}
