"""Knowledge-vault facts computed from the files themselves: where the vault is, whether Obsidian has it
registered, and the real link graph of the AudioForge notes.

Obsidian's own vault list is %APPDATA%/obsidian/obsidian.json; a folder Obsidian has opened as a vault has
a `.obsidian/` config folder. A wikilink [[Name]] resolves to any note named Name.md anywhere in the vault
(Obsidian's shortest-path rule), so links are resolved against the whole vault, not just the project folder.
"""
from __future__ import annotations

import json
import os
import re
from collections import Counter
from pathlib import Path

VAULT = Path.home() / "Obsidian" / "ThandoVault"
PROJECT = "40-Projects/AI Music Production Generator"
LINK = re.compile(r"\[\[([^\]|#]+)(?:#[^\]|]*)?(?:\|[^\]]*)?\]\]")
CODE = re.compile(r"```.*?```|`[^`\n]*`", re.S)
MIN_REAL_BYTES = 200  # a note below this (after front matter) is counted as a placeholder, not knowledge


def registered_vaults() -> list[dict]:
    p = Path(os.environ.get("APPDATA", Path.home() / "AppData" / "Roaming")) / "obsidian" / "obsidian.json"
    try:
        d = json.loads(p.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return []
    return [{"path": v.get("path"), "open": v.get("open", False)} for v in d.get("vaults", {}).values()]


def _body(text: str) -> str:
    if text.startswith("---"):
        end = text.find("\n---", 3)
        if end != -1:
            return text[end + 4:]
    return text


def graph(vault: Path = VAULT, project: str = PROJECT) -> dict:
    """Notes, resolved links, broken links, orphans and hubs for the project folder inside the vault."""
    root = vault / project
    by_name: dict[str, list[Path]] = {}
    for p in vault.rglob("*.md"):
        by_name.setdefault(p.stem.lower(), []).append(p)
    notes = sorted(root.rglob("*.md"))
    out_links: dict[Path, set[Path]] = {}
    broken: list[dict] = []
    total_links = 0
    for n in notes:
        text = CODE.sub("", n.read_text(encoding="utf-8", errors="replace"))
        targets = set()
        for raw in LINK.findall(text):
            name = raw.strip()
            name = name[:-3] if name.lower().endswith(".md") else name
            hit = by_name.get(Path(name).name.lower())
            total_links += 1
            if hit:
                targets.add(hit[0])
            else:
                broken.append({"note": str(n.relative_to(vault)), "link": raw})
        out_links[n] = targets
    inbound = Counter(t for src, ts in out_links.items() for t in ts if t != src)
    inside = set(notes)
    linked_in = {t for n, ts in out_links.items() for t in ts if t in inside and t != n}
    orphans = [str(n.relative_to(vault)) for n in notes if not out_links[n] and n not in linked_in]
    placeholders = [str(n.relative_to(vault)) for n in notes
                    if len(_body(n.read_text(encoding="utf-8", errors="replace")).strip().encode()) < MIN_REAL_BYTES]
    hubs = [{"note": str(p.relative_to(vault)), "inbound": c} for p, c in inbound.most_common(8) if p in inside]
    return {"vault": str(vault), "project_dir": str(root), "notes": len(notes),
            "bytes": sum(n.stat().st_size for n in notes), "links": total_links,
            "resolved_links": total_links - len(broken), "broken_links": broken,
            "linked_notes": len(inside) - len(orphans), "orphans": orphans,
            "placeholders": placeholders, "hubs": hubs,
            "newest": max((n.stat().st_mtime for n in notes), default=None)}


def summary(vault: Path = VAULT) -> dict:
    reg = registered_vaults()
    norm = lambda s: os.path.normcase(os.path.abspath(s)) if s else ""  # noqa: E731
    is_registered = any(norm(v["path"]) == norm(str(vault)) for v in reg)
    g = graph(vault) if (vault / PROJECT).is_dir() else None
    return {"vault": str(vault), "exists": vault.is_dir(),
            "vault_notes_total": sum(1 for _ in vault.rglob("*.md")) if vault.is_dir() else 0,
            "opened_by_obsidian_before": (vault / ".obsidian").is_dir(),
            "registered_in_obsidian": is_registered, "obsidian_vaults": reg,
            "home_note": str(vault / PROJECT / "00 - Command Centre" / "AudioForge Index.md"),
            "graph": g and {k: (len(v) if isinstance(v, list) and k in ("broken_links", "orphans", "placeholders") else v)
                            for k, v in g.items()}}
