"""Verify the Obsidian copy of the AUDIOFORGE vault matches the repository copy.

Checks, in order:
  1. the Obsidian vault folder exists;
  2. every note in the repo vault exists in Obsidian with identical bytes (SHA-256);
  3. every [[wiki-link]] in the project notes resolves to a note in the project folder;
  4. the commit hashes named in AUDIOFORGE_SYSTEM_STATUS.md exist in git history.
  5. the Command Centre mirrors of AUDIOFORGE_SYSTEM_STATUS.md and AUDIOFORGE_CONTINUATION.md are current.
Notes that exist only in Obsidian are listed (someone may have edited there) but are not errors.

    python scripts/vault_check.py [OBSIDIAN_PROJECT_DIR]          -> exit 0 when all checks pass
    python scripts/vault_check.py --sync [OBSIDIAN_PROJECT_DIR]   -> refresh mirrors, copy repo vault to
        Obsidian (never over a note edited in Obsidian after the repo copy), then check
"""
import hashlib
import re
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PROJECT = "AI Music Production Generator"
REPO_VAULT = ROOT / "vault" / PROJECT
DEFAULT_OBSIDIAN = Path.home() / "Obsidian" / "ThandoVault" / "40-Projects" / PROJECT
LINK = re.compile(r"\[\[([^\]|#]+)(?:#[^\]|]*)?(?:\|[^\]]*)?\]\]")
CODE = re.compile(r"```.*?```|`[^`\n]*`", re.S)
CENTRE = "00 - Command Centre"
MIRRORS = {"AUDIOFORGE_SYSTEM_STATUS.md": "System Status.md", "AUDIOFORGE_CONTINUATION.md": "Session Continuation.md"}


def _sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def sync(obsidian: Path, repo_vault: Path = REPO_VAULT, root: Path = ROOT) -> dict:
    """Refresh the mirrors, then copy repo notes to Obsidian. A note changed in Obsidian more recently than
    its repo copy is left alone and reported, so an edit made in Obsidian is never overwritten."""
    for src, dst in MIRRORS.items():
        if (root / src).exists():
            (repo_vault / CENTRE).mkdir(parents=True, exist_ok=True)
            shutil.copyfile(root / src, repo_vault / CENTRE / dst)
    copied, kept = [], []
    for p in sorted(repo_vault.rglob("*.md")):
        rel = p.relative_to(repo_vault)
        o = obsidian / rel
        if o.exists() and _sha(o) == _sha(p):
            continue
        if o.exists() and o.stat().st_mtime > p.stat().st_mtime:
            kept.append(rel.as_posix())
            continue
        o.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(p, o)
        copied.append(rel.as_posix())
    return {"copied": copied, "kept_newer_in_obsidian": kept}


def check(obsidian: Path, repo_vault: Path = REPO_VAULT, status: Path = ROOT / "AUDIOFORGE_SYSTEM_STATUS.md") -> dict:
    out = {"obsidian": str(obsidian), "missing": [], "differs": [], "obsidian_only": [], "broken_links": [],
           "unknown_commits": [], "stale_mirrors": [], "notes": 0}
    for src, dst in MIRRORS.items():
        s, m = status.parent / src, repo_vault / CENTRE / dst
        if s.exists() and (not m.exists() or _sha(s) != _sha(m)):
            out["stale_mirrors"].append(dst)
    if not obsidian.is_dir():
        out["error"] = "obsidian folder not found"
        return out
    repo = {p.relative_to(repo_vault).as_posix(): p for p in repo_vault.rglob("*.md")}
    obs = {p.relative_to(obsidian).as_posix(): p for p in obsidian.rglob("*.md")}
    out["notes"] = len(repo)
    for rel, p in sorted(repo.items()):
        if rel not in obs:
            out["missing"].append(rel)
        elif _sha(p) != _sha(obs[rel]):
            out["differs"].append(rel)
    out["obsidian_only"] = sorted(set(obs) - set(repo))
    names = {Path(r).stem for r in repo}
    for rel, p in sorted(repo.items()):
        text = CODE.sub("", p.read_text(encoding="utf-8"))  # Obsidian does not link inside code
        for target in LINK.findall(text):
            t = Path(target.strip()).name
            if t not in names and t.removesuffix(".md") not in names:
                out["broken_links"].append(f"{rel} -> [[{target.strip()}]]")
    if status.exists():
        for h in sorted(set(re.findall(r"`([0-9a-f]{7,40})`", status.read_text(encoding="utf-8")))):
            r = subprocess.run(["git", "cat-file", "-e", f"{h}^{{commit}}"], cwd=ROOT, capture_output=True)
            if r.returncode != 0:
                out["unknown_commits"].append(h)
    return out


def ok(r: dict) -> bool:
    return "error" not in r and not (r["missing"] or r["differs"] or r["broken_links"] or r["unknown_commits"]
                                     or r["stale_mirrors"])


if __name__ == "__main__":
    import json
    args = [a for a in sys.argv[1:] if a != "--sync"]
    target = Path(args[0]) if args else DEFAULT_OBSIDIAN
    if "--sync" in sys.argv:
        if not target.is_dir():
            sys.exit(f"obsidian folder not found: {target}")
        print(json.dumps(sync(target), indent=2))
    res = check(target)
    print(json.dumps(res, indent=2))
    print("VAULT OK" if ok(res) else "VAULT CHECK FAILED")
    sys.exit(0 if ok(res) else 1)
