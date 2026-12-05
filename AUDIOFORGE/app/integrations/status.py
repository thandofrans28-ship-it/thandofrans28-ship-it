"""Zero-cost status and system health. Detects OmniRoute but never sends it a request."""
from __future__ import annotations

import json
import shutil
import socket
from pathlib import Path

from app.core.io import ROOT, software_versions

REGISTRY = ROOT / "config" / "free-model-registry.json"


def omniroute_detected() -> dict:
    port_open = False
    try:
        with socket.create_connection(("127.0.0.1", 20128), timeout=0.3):
            port_open = True
    except OSError:
        pass
    return {"cli_on_path": bool(shutil.which("omniroute")), "local_port_20128_open": port_open}


def free_agents_available() -> list:
    """Routes classed VERIFIED_FREE and not currently exhausted/unavailable (see free_agent.py)."""
    from app.integrations.free_agent import permitted_routes
    return permitted_routes()


def report() -> dict:
    deps = json.loads((ROOT / "config" / "dependency-register.json").read_text(encoding="utf-8"))["runtime"]
    releases = sorted((ROOT / "releases").glob("*/manifest.json"), key=lambda p: p.stat().st_mtime)
    last = json.loads(releases[-1].read_text(encoding="utf-8")) if releases else None
    du = shutil.disk_usage(ROOT)
    from app.dashboard.server import PIDFILE
    return {
        "cost": {
            "additional_spend": "R0",
            "paid_apis_called": 0,
            "components": {
                "audio generation": "LOCAL - procedural NumPy/SciPy synthesis, no network",
                "mastering + QA": "LOCAL",
                "artwork": "LOCAL - NumPy PNG",
                "video/MP3": "LOCAL - FFmpeg if installed (optional)",
                "dashboard": "LOCAL - Python stdlib http.server on 127.0.0.1",
                "research agents": "LIMITED - Claude Code subagents inside the user's existing plan; no extra spend",
                "OmniRoute free agents": ("NOT USED - no verified free-only route" if not free_agents_available()
                                          else "LIMITED FREE QUOTA - verified routes only, cost-checked per reply "
                                               "(app/integrations/free_agent.py)"),
                "neural music models": "NOT INSTALLED - none verified free + commercially licensed + feasible on 8 GB RAM",
            },
        },
        "omniroute": omniroute_detected(),
        "verified_free_routes": free_agents_available(),
        "dependencies": {k: f"{v['licence']} · {v['classification']}" for k, v in deps.items()},
        "health": {"disk_free_gb": round(du.free / 1e9, 1), "releases": len(releases),
                   "last_release": {k: last.get(k) for k in ("job", "status", "created_utc")} if last else None,
                   "dashboard_pidfile": PIDFILE.exists(), "software": software_versions()},
    }
