"""Run every brief in an experiment file through the full pipeline, then deep-audit each master.

    python scripts/run_experiment.py benchmarks/experiments/underwater-ab.json

Writes reports/experiments/<file-stem>.json with the pipeline result and audit per brief.
Bounded: one produce() per brief, each with the brief's own fixed candidate count.
"""
import json
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from app.audio.audio_audit import audit  # noqa: E402
from app.core.io import ROOT  # noqa: E402
from app.core.pipeline import load_settings, produce  # noqa: E402

KEEP = ("integrated_lufs", "true_peak_dbtp", "max_rise_db_per_100ms", "click_events", "lr_correlation",
        "mono_folddown_loss_db", "spectral_centroid_hz", "rolloff85_hz", "band_energy_pct", "repetition")


def main(path: str) -> int:
    exp = Path(path)
    results = []
    for b in json.loads(exp.read_text(encoding="utf-8"))["briefs"]:
        t = time.time()
        settings = load_settings()  # stable settings, plus any per-brief override such as {"music.air_db": 3}
        for key, value in b.pop("settings_override", {}).items():
            section, name = key.split(".")
            settings[section][name] = value
        m = produce(b, settings=settings)
        row = {"id": b["id"], "job": m["job"], "status": m["status"], "release_ready": m["release_ready"],
               "selected_seed": m.get("selected_seed"), "elapsed_s": round(time.time() - t, 1)}
        wav = next((ROOT / "releases" / m["job"]).glob("*.wav"), None)
        if wav:
            a = audit(wav)
            row["audit"] = {k: a.get(k) for k in KEEP}
        results.append(row)
        print(json.dumps({k: row[k] for k in ("id", "status", "selected_seed", "elapsed_s")}))
    out = ROOT / "reports" / "experiments" / f"{exp.stem}.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(results, indent=2, default=str), encoding="utf-8")
    print(out)
    return 0 if all(r["release_ready"] for r in results) else 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
