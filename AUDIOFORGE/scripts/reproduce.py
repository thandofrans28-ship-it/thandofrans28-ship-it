"""Re-render a release from its manifest and check the audio is the same (mission 20, step 18).

    .venv\\Scripts\\python.exe scripts\\reproduce.py releases\\<job>     -> JSON verdict, exit 0 when identical

Uses the manifest's plan, selected seed and (when recorded) the exact pipeline settings; renders the selected
candidate once, masters it the same way, and compares samples with the release master (tags are ignored).
Writes only to a temporary folder. A different code commit is reported, because it can change the sound.
"""
import json
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np
import soundfile as sf

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from app.core import pipeline  # noqa: E402


def code_changed_since(commit: str | None) -> bool | None:
    if not commit:
        return None
    r = subprocess.run(["git", "diff", "--quiet", commit, "--", "app", "config"], cwd=ROOT, capture_output=True,
                       timeout=30)
    return None if r.returncode not in (0, 1) else r.returncode == 1


def reproduce(release: Path) -> dict:
    m = json.loads((release / "manifest.json").read_text(encoding="utf-8"))
    if m.get("engine") == "game":
        return {"release": release.name, "supported": False, "reason": "game packs hold several assets; not covered"}
    p = dict(m["plan"], layers=m.get("layers") or [])
    settings = m.get("settings_used")
    out = {"release": release.name, "seed": m["selected_seed"], "settings_recorded": settings is not None,
           "manifest_commit": m.get("git_commit"), "code_changed_since_commit": code_changed_since(m.get("git_commit"))}
    settings = settings or pipeline.load_settings()
    with tempfile.TemporaryDirectory() as td:
        raw, mst = Path(td) / "raw.wav", Path(td) / "master.wav"
        pipeline._render_candidate(p, m["selected_seed"], raw, settings)
        pipeline.master(raw, mst, p["profile"], p["bit_depth"])
        a, sr_a = sf.read(mst, always_2d=True)
        b, sr_b = sf.read(release / m["files"]["master_wav"], always_2d=True)
    out["same_shape"] = a.shape == b.shape and sr_a == sr_b
    out["max_abs_diff"] = float(np.max(np.abs(a - b))) if out["same_shape"] else None
    # 24-bit masters: one LSB is 2**-23; anything at or below that is the same audio
    out["identical"] = bool(out["same_shape"] and out["max_abs_diff"] <= 2 ** -23)
    return out


if __name__ == "__main__":
    res = reproduce(Path(sys.argv[1]))
    print(json.dumps(res, indent=1))
    sys.exit(0 if res.get("identical") else 1)
