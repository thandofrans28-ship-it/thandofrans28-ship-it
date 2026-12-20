"""Incremental, verified backup of AUDIOFORGE's generated files to a destination folder (mission 13.2).

    backup.py run DEST [--classes A,B,D] [--git-bundle] [--prefix releases/x]   copy new/changed files, hash every copy, record a version
    backup.py verify DEST                                 re-hash every file the latest version lists
    backup.py restore DEST TARGET [--prefix releases/x]   copy files back into TARGET (never overwrites a different file)
    backup.py status DEST                                 last version, file count, size, age

DEST should be a different physical drive: a copy on the same SSD protects against deletion, not against the SSD dying.
Nothing at DEST is ever deleted or overwritten with different bytes: a changed source file is written to
DEST/AUDIOFORGE-backup/files/<path> only if that path is new, otherwise to a versioned name next to it.
Classes come from backup_manifest.py (A owner, B master, C derived, D evidence, E scratch, F private voice-data).
Default classes A,B,F + user presets: what cannot be re-made from code. F stays local: never point DEST at a cloud folder.
"""
import argparse
import csv
import hashlib
import json
import shutil
import subprocess
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from backup_manifest import ROOT, iter_files, sha256  # noqa: E402

DEFAULT_CLASSES = "A,B,F"
EXTRA = ("config/user-presets",)  # git-ignored owner input, not under the manifest areas


def _box(dest: Path) -> Path:
    return Path(dest) / "AUDIOFORGE-backup"


def _state(box: Path) -> dict:
    p = box / "state.json"
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else {"files": {}, "versions": []}


def _sources(root: Path, classes: set, state: dict, prefix: str = ""):
    """(class, rel, size, sha256, mtime). Re-hash only files whose size or mtime changed since the last run."""
    rows = list(iter_files(root, hash_files=False))
    for area in EXTRA:
        base = root / area
        if base.exists():
            rows += [("A", p.relative_to(root).as_posix(), p.stat().st_size, None, p.stat().st_mtime)
                     for p in sorted(base.rglob("*")) if p.is_file()]
    for c, rel, size, _, mtime in rows:
        if c not in classes or not rel.startswith(prefix):
            continue
        old = state["files"].get(rel)
        same = old and old["bytes"] == size and old["mtime"] == mtime
        yield c, rel, size, (old["sha256"] if same else sha256(root / rel)), mtime


def run(dest: Path, root: Path = ROOT, classes: str = DEFAULT_CLASSES, git_bundle: bool = False,
        prefix: str = "") -> dict:
    box = _box(dest)
    (box / "files").mkdir(parents=True, exist_ok=True)
    state, t0 = _state(box), time.time()
    version = time.strftime("%Y%m%d-%H%M%S")
    copied = skipped = nbytes = 0
    listing = []
    for c, rel, size, digest, mtime in _sources(root, set(classes.split(",")), state, prefix):
        old = state["files"].get(rel)
        target = box / "files" / rel
        if old and old["sha256"] == digest and (box / old["stored"]).exists():
            skipped += 1
            stored = old["stored"]
        else:
            if target.exists():  # same path, different bytes: keep the old copy, store this one beside it
                target = target.with_name(f"{target.stem}.v{version}{target.suffix}")
            target.parent.mkdir(parents=True, exist_ok=True)
            tmp = target.with_name(target.name + ".partial")
            shutil.copy2(root / rel, tmp)
            if sha256(tmp) != digest:
                raise OSError(f"copy of {rel} does not match its source hash")
            tmp.replace(target)
            stored = target.relative_to(box).as_posix()
            copied += 1
            nbytes += size
        state["files"][rel] = {"class": c, "bytes": size, "mtime": mtime, "sha256": digest, "stored": stored}
        listing.append([c, rel, size, digest, stored])
    if git_bundle:
        b = box / "git" / f"repo-{version}.bundle"
        b.parent.mkdir(parents=True, exist_ok=True)
        r = subprocess.run(["git", "bundle", "create", str(b), "--all"], cwd=root, capture_output=True, text=True,
                           timeout=600)
        if r.returncode:
            raise OSError(f"git bundle failed: {r.stderr.strip()[:300]}")
    with (box / f"version-{version}.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["class", "path", "bytes", "sha256", "stored"])
        w.writerows(listing)
    summary = {"version": version, "files": len(listing), "copied": copied, "skipped": skipped,
               "copied_gb": round(nbytes / 2**30, 3), "classes": classes, "seconds": round(time.time() - t0, 1),
               "git_bundle": git_bundle}
    state["versions"].append(summary)
    (box / "state.json").write_text(json.dumps(state, indent=1), encoding="utf-8")
    return summary


def _latest(box: Path) -> Path:
    vs = sorted(box.glob("version-*.csv"))
    if not vs:
        raise FileNotFoundError(f"no backup version in {box}")
    return vs[-1]


def verify(dest: Path) -> dict:
    box = _box(dest)
    bad, missing, n = [], [], 0
    with _latest(box).open(encoding="utf-8") as f:
        for row in csv.DictReader(f):
            n += 1
            p = box / row["stored"]
            if not p.exists():
                missing.append(row["path"])
            elif sha256(p) != row["sha256"]:
                bad.append(row["path"])
    return {"version": _latest(box).stem[8:], "files": n, "ok": not bad and not missing, "mismatched": bad,
            "missing": missing}


def restore(dest: Path, target: Path, prefix: str = "") -> dict:
    box, n, same, conflicts = _box(dest), 0, 0, []
    with _latest(box).open(encoding="utf-8") as f:
        for row in csv.DictReader(f):
            if not row["path"].startswith(prefix):
                continue
            out = Path(target) / row["path"]
            if out.exists():
                if sha256(out) == row["sha256"]:
                    same += 1
                else:
                    conflicts.append(row["path"])  # never overwrite a different file
                continue
            out.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(box / row["stored"], out)
            if sha256(out) != row["sha256"]:
                raise OSError(f"restored {row['path']} does not match the backup hash")
            n += 1
    return {"restored": n, "already_identical": same, "conflicts": conflicts}


def status(dest: Path) -> dict:
    st = _state(_box(dest))
    if not st["versions"]:
        return {"backed_up": False}
    last = st["versions"][-1]
    age_h = (time.time() - time.mktime(time.strptime(last["version"], "%Y%m%d-%H%M%S"))) / 3600
    return {"backed_up": True, "last_version": last["version"], "age_hours": round(age_h, 1), "files": last["files"],
            "gb": round(sum(f["bytes"] for f in st["files"].values()) / 2**30, 2), "versions": len(st["versions"])}


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("run"); r.add_argument("dest"); r.add_argument("--classes", default=DEFAULT_CLASSES)
    r.add_argument("--git-bundle", action="store_true"); r.add_argument("--prefix", default="")
    sub.add_parser("verify").add_argument("dest")
    s = sub.add_parser("restore"); s.add_argument("dest"); s.add_argument("target"); s.add_argument("--prefix", default="")
    sub.add_parser("status").add_argument("dest")
    a = ap.parse_args(argv)
    if a.cmd == "run":
        if Path(a.dest).resolve().is_relative_to(ROOT.resolve()):
            ap.error("DEST must be outside the AUDIOFORGE folder")
        out = run(Path(a.dest), classes=a.classes, git_bundle=a.git_bundle, prefix=a.prefix)
    elif a.cmd == "verify":
        out = verify(Path(a.dest))
    elif a.cmd == "restore":
        out = restore(Path(a.dest), Path(a.target), a.prefix)
    else:
        out = status(Path(a.dest))
    print(json.dumps(out, indent=1))
    return 0 if out.get("ok", True) and not out.get("conflicts") else 1


if __name__ == "__main__":
    sys.exit(main())
