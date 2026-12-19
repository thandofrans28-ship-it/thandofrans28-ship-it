"""The listening pack must cut the same join of every variant, centre it, fade the edges, and keep the
letter key consistent with the files."""
import json
import random
import sys
from pathlib import Path

import numpy as np
import soundfile as sf

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import listening_pack as lp  # noqa: E402


def test_clips_centred_on_join_faded_and_keyed(tmp_path, monkeypatch):
    sr = 8000
    monkeypatch.setattr(lp, "RELEASES", tmp_path / "rel")
    for v, level in (("base", 0.1), ("x", 0.2)):
        d = tmp_path / "rel" / f"tab-work-20-s1-{v}"
        d.mkdir(parents=True)
        sf.write(str(d / f"{d.name}.flac"), np.full((sr * 60, 2), level, np.float32), sr)
        (d / "manifest.json").write_text(json.dumps({"boundaries_s": [10.0, 30.0]}))
    r = lp.build(tmp_path / "out", "work", 1, ["base", "x"], [1], 5.0, random.Random(0))
    assert len(r["key"]) == 2 and {k["variant"] for k in r["key"].values()} == {"base", "x"}
    for name, k in r["key"].items():
        x, got_sr = sf.read(str(tmp_path / "out" / name))
        assert got_sr == sr and len(x) == 10 * sr and k["join_at_s"] == 30.0
        assert abs(x[0, 0]) < 1e-3 and abs(x[-1, 0]) < 1e-3          # faded edges
        level = 0.1 if k["variant"] == "base" else 0.2
        assert abs(x[len(x) // 2, 0] - level) < 1e-3                  # key matches file content
