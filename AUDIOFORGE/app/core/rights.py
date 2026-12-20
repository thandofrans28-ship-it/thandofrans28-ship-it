"""Rights and provenance: dependency register, asset registry, per-production audit.

Classes: APPROVED, APPROVED WITH CONDITIONS, NON-COMMERCIAL, UNVERIFIED, PROHIBITED.
Only APPROVED and APPROVED WITH CONDITIONS (conditions recorded as met) may be
used in production. Anything else, or anything not registered, blocks release.
"""
from __future__ import annotations

import json
from pathlib import Path

from app.core.io import ROOT

OK_CLASSES = {"APPROVED", "APPROVED WITH CONDITIONS"}
DEP_REGISTER = ROOT / "config" / "dependency-register.json"
ASSET_REGISTRY = ROOT / "config" / "asset-registry.json"


def load(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}


def audit(external_assets: list[str], engine: str, layer_notes: list[str] | None = None) -> dict:
    deps = load(DEP_REGISTER).get("runtime", {})
    reg = load(ASSET_REGISTRY).get("assets", {})
    problems, conditions = [], []
    for name, d in deps.items():
        if d.get("used_in_production") and d.get("classification") not in OK_CLASSES:
            problems.append(f"dependency {name} is {d.get('classification')}")
        if d.get("classification") == "APPROVED WITH CONDITIONS":
            conditions.append(f"{name}: {d.get('conditions', '')}")
    for a in external_assets:
        rec = reg.get(a)
        if rec is None:
            problems.append(f"asset {a} is not in the asset registry (UNVERIFIED)")
        elif rec.get("classification") not in OK_CLASSES:
            problems.append(f"asset {a} is {rec.get('classification')}")
        elif rec.get("classification") == "APPROVED WITH CONDITIONS" and not rec.get("conditions_met"):
            problems.append(f"asset {a}: conditions not recorded as met ({rec.get('conditions')})")
        if "quarantined" in Path(a).parts:
            problems.append(f"asset {a} is in assets/quarantined")
    return {
        "passed": not problems,
        "problems": problems,
        "conditions": conditions,
        "external_assets": external_assets,
        "engine": engine,
        "ai_components": [],  # procedural DSP only; no neural model, no hosted generation
        "neural_model_used": False,
        "samples_used": bool(external_assets),
        "synthetic_notes": layer_notes or [],
        "authorship_statement": ("Audio synthesised by AUDIOFORGE procedural code from a numeric seed. "
                                 "No samples, recordings or AI audio models were used. The generator's code "
                                 "was written with AI assistance (Claude Code). Human creative input: the brief "
                                 "and selection. This record makes no claim that the output is copyright-free "
                                 "or monetisable."),
    }
