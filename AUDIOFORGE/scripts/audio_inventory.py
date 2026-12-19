"""Write reports/audio-inventory.md: every audio file under releases/, benchmarks/runs/ and production/,
with its real properties read from the file (not from a manifest).

Run: .venv\\Scripts\\python.exe scripts/audio_inventory.py
"""
import sys
from collections import Counter
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from app.core.library import inventory  # noqa: E402


def fmt_dur(s):
    if s is None:
        return "-"
    s = int(round(s))
    return f"{s // 3600}:{s % 3600 // 60:02d}:{s % 60:02d}"


def main() -> int:
    rows = inventory(ROOT)
    bad = [r for r in rows if not r.get("ok")]
    total = sum(r.get("size_bytes", 0) for r in rows)
    lines = [
        "# Audio inventory",
        "",
        f"Generated {datetime.now():%Y-%m-%d %H:%M} by `scripts/audio_inventory.py` from the files themselves "
        "(soundfile; ffprobe for MP3 duration). All audio is git-ignored; this list is the record.",
        "",
        f"- Files: {len(rows)}; total {total / 1e9:.2f} GB.",
        f"- Unreadable, empty or missing: {len(bad)}.",
        "",
        "| Area | Files | GB |",
        "|---|---|---|",
    ]
    by_area = Counter(r["area"] for r in rows)
    for a, n in by_area.items():
        gb = sum(r.get("size_bytes", 0) for r in rows if r["area"] == a) / 1e9
        lines.append(f"| {a} | {n} | {gb:.2f} |")
    lines += ["", "## Problems", ""]
    lines += [f"- `{Path(r['path']).relative_to(ROOT).as_posix()}`: {r.get('error')}" for r in bad] or ["None."]
    lines += ["", "## Files", "",
              "| File | Format | Bits | Rate | Ch | Duration | MB | Browser | Manifest |",
              "|---|---|---|---|---|---|---|---|---|"]
    for r in rows:
        rel = Path(r["path"]).relative_to(ROOT).as_posix()
        lines.append("| `{}` | {} | {} | {} | {} | {} | {:.1f} | {} | {} |".format(
            rel, r.get("subtype") or r.get("error", "-"), r.get("bit_depth") or "-", r.get("sample_rate") or "-",
            r.get("channels") or "-", fmt_dur(r.get("duration_s")), r.get("size_bytes", 0) / 1e6,
            "yes" if r.get("browser_playable") else "no", "yes" if r.get("manifest") else "no"))
    out = ROOT / "reports" / "audio-inventory.md"
    out.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"{len(rows)} files, {total / 1e9:.2f} GB, {len(bad)} problems -> {out.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
