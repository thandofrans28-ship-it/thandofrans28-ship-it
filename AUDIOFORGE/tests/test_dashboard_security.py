"""Security regression tests for the local dashboard's request checks (no server needed)."""
import socket

import pytest

from app.dashboard.server import BIND, host_allowed, json_content_type, origin_allowed

P = 8765


@pytest.mark.parametrize("origin,ok", [
    ("http://127.0.0.1:8765", True),          # valid loopback origin
    ("http://localhost:8765", True),          # valid localhost origin
    (None, True),                             # missing Origin: CLI/scripts (form CSRF blocked by JSON rule)
    ("null", False),                          # sandboxed iframe / file:// page
    ("http://evil.example", False),           # untrusted external origin
    ("http://localhost.evil.example:8765", False),  # unexpected hostname
    ("http://127.0.0.1:9999", False),         # unexpected port
    ("https://127.0.0.1:8765", False),        # wrong scheme (server is plain http)
    ("ftp://127.0.0.1:8765", False),          # invalid scheme
    ("http://[::1]:8765", False),             # IPv6 loopback: server does not listen on ::1
    ("http://127.0.0.1:8765/path", False),    # malformed (origins carry no path)
    ("127.0.0.1:8765", False),                # malformed (no scheme)
    ("evil//127.0.0.1:8765", False),          # string-split trick the old check accepted
    ("", False),
])
def test_origin_validation(origin, ok):
    assert origin_allowed(origin, P) is ok


@pytest.mark.parametrize("host,ok", [
    ("127.0.0.1:8765", True), ("localhost:8765", True),
    (None, False), ("", False), ("evil.example", False), ("evil.example:8765", False),
    ("127.0.0.1:9999", False), ("[::1]:8765", False), ("127.0.0.1", False), ("LOCALHOST:8765x", False),
])
def test_host_validation(host, ok):
    assert host_allowed(host, P) is ok


@pytest.mark.parametrize("ct,ok", [
    ("application/json", True), ("application/json; charset=utf-8", True), ("Application/JSON", True),
    ("text/plain", False), ("application/x-www-form-urlencoded", False), ("multipart/form-data", False),
    ("application/jsonx", False), (None, False), ("", False),
])
def test_only_json_posts_accepted(ct, ok):
    assert json_content_type(ct) is ok


def test_server_binds_ipv4_loopback_only():
    assert BIND == "127.0.0.1"
    assert socket.inet_aton(BIND)[0] == 127
