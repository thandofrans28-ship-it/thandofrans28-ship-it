"""Unified AudioForge Studio Desktop Application Launcher (Phase 2).

Starts the local AudioForge + Voice Studio server on 127.0.0.1 if not already healthy,
waits for /api/health, and opens a clean native desktop app window (frameless --app mode).
"""
from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PORT = int(os.environ.get("AUDIOFORGE_PORT", "8765"))
URL = f"http://127.0.0.1:{PORT}"


def is_healthy(port: int = PORT) -> bool:
    try:
        with urllib.request.urlopen(f"http://127.0.0.1:{port}/api/health", timeout=1.5) as r:
            return r.status == 200 and json.loads(r.read().decode("utf-8")).get("ok") is True
    except Exception:
        return False


def ensure_server(port: int = PORT) -> bool:
    if is_healthy(port):
        return True
    py = ROOT / ".venv" / "Scripts" / "python.exe"
    exe = str(py if py.exists() else sys.executable)
    flags = subprocess.DETACHED_PROCESS | subprocess.CREATE_NEW_PROCESS_GROUP if os.name == "nt" else 0
    subprocess.Popen(
        [exe, "-c", f"from app.dashboard.server import serve; serve({port})"],
        cwd=str(ROOT),
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
        creationflags=flags,
    )
    for _ in range(30):
        if is_healthy(port):
            return True
        time.sleep(0.25)
    return False


def find_app_browser() -> str | None:
    candidates = [
        r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
        r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
        r"C:\Program Files\Google\Chrome\Application\chrome.exe",
        r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
    ]
    for c in candidates:
        if Path(c).exists():
            return c
    return shutil.which("msedge") or shutil.which("chrome")


def launch_desktop(port: int = PORT) -> int:
    if not ensure_server(port):
        print(f"ERROR: AudioForge Studio server failed to start on port {port}", file=sys.stderr)
        return 1
    browser = find_app_browser()
    url = f"http://127.0.0.1:{port}/#studio"
    if browser:
        subprocess.Popen([browser, f"--app={url}", "--window-size=1280,820"])
    else:
        import webbrowser
        webbrowser.open(url)
    return 0


if __name__ == "__main__":
    raise SystemExit(launch_desktop())
