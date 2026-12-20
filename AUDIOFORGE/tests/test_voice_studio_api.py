"""Unit tests for Phase 2 unified AudioForge + Voice Studio API and Desktop Launcher."""
from __future__ import annotations

import json
import sys
import threading
import urllib.request
from http.server import ThreadingHTTPServer
from pathlib import Path

import pytest

from app.dashboard.server import H
from app.desktop_launcher import find_app_browser


def test_voice_studio_api_list_and_synthesize():
    srv = ThreadingHTTPServer(("127.0.0.1", 0), H)
    port = srv.server_address[1]
    t = threading.Thread(target=srv.serve_forever, daemon=True)
    t.start()
    try:
        # 1. GET /api/voice/files
        req = urllib.request.Request(f"http://127.0.0.1:{port}/api/voice/files", headers={"Host": f"127.0.0.1:{port}"})
        with urllib.request.urlopen(req, timeout=5) as resp:
            assert resp.status == 200
            data = json.loads(resp.read().decode("utf-8"))
            assert "clips" in data

        if sys.platform != "win32":
            return  # the rest speaks through Windows' own System.Speech
        # 2. POST /api/voice/synthesize
        payload = json.dumps({"name": "pytest_voice", "rate": 0, "text": "AudioForge Studio voice check."}).encode("utf-8")
        preq = urllib.request.Request(
            f"http://127.0.0.1:{port}/api/voice/synthesize",
            data=payload,
            method="POST",
            headers={
                "Host": f"127.0.0.1:{port}",
                "Origin": f"http://127.0.0.1:{port}",
                "Content-Type": "application/json",
            },
        )
        with urllib.request.urlopen(preq, timeout=35) as presp:  # the server allows Windows 30 s
            assert presp.status == 201
            out = json.loads(presp.read().decode("utf-8"))
            assert out["bytes"] > 1000
            wav_path = Path(__file__).resolve().parents[1] / out["rel"]
            assert wav_path.exists()
            wav_path.unlink(missing_ok=True)
    finally:
        srv.shutdown()
        srv.server_close()


@pytest.mark.skipif(sys.platform != "win32", reason="looks for Edge or Chrome in Windows folders")
def test_desktop_launcher_finds_browser():
    assert find_app_browser() is not None
