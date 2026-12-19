"""The free-agent client must fail closed on anything not provably free. No network used."""
import io
import threading
import time
import urllib.error

import pytest

from app.integrations import free_agent as fa
from app.integrations.free_agent import PaidRouteError, SensitiveDataError, check_free

OR = {"route": "openrouter/nvidia/nemotron-3.5-lightning:free", "provider": "openrouter",
      "served_model": "nvidia/nemotron-3.5-lightning:free", "status": "VERIFIED_FREE", "cost_header": "authoritative"}
GEM = {"route": "gemini/gemini-3.5-flash-lite", "provider": "gemini", "served_model": "gemini-3.5-flash-lite",
       "status": "VERIFIED_FREE", "cost_header": "list_price_estimate"}


# 1. verified free route
def test_verified_free_route_at_zero_cost_is_permitted():
    assert check_free(OR, "openrouter", "nvidia/nemotron-3.5-lightning:free", "0.0000000000")["cost"] == 0.0
    assert fa.permitted_routes([OR], state={}) == [OR]


# 2. paid route and 3. unknown route (explicit and missing status)
@pytest.mark.parametrize("status", ["PAID", "UNKNOWN", None, "SOMETHING_ELSE"])
def test_paid_or_unknown_routes_are_never_permitted(status):
    r = {**OR, "status": status} if status else {k: v for k, v in OR.items() if k != "status"}
    assert fa.permitted_routes([r], state={}) == []
    with pytest.raises(PaidRouteError):
        check_free(r, "openrouter", "nvidia/nemotron-3.5-lightning:free", "0")


# 4. missing provider, 5. changed model id, 6. malformed cost header
@pytest.mark.parametrize("provider,model,cost", [
    (None, "nvidia/nemotron-3.5-lightning:free", "0"),
    ("openrouter", "nvidia/nemotron-3.5-lightning", "0"),            # paid sibling / changed id
    ("openrouter", "nvidia/nemotron-3.6-lightning:free", "0"),       # changed id
    ("openrouter", "nvidia/nemotron-3.5-lightning:free", "n/a"),
    ("openrouter", "nvidia/nemotron-3.5-lightning:free", None),
    ("openrouter", "nvidia/nemotron-3.5-lightning:free", "-1"),
])
def test_unprovable_replies_are_blocked(provider, model, cost):
    with pytest.raises(PaidRouteError):
        check_free(OR, provider, model, cost)


# 7. positive list-price estimate on a verified free route
def test_list_price_estimate_allowed_only_where_registered_as_estimate():
    assert check_free(GEM, "gemini", "gemini-3.5-flash-lite", "0.0042")["cost_kind"] == \
        "list_price_estimate_on_verified_free_access"
    with pytest.raises(PaidRouteError):  # same number on an authoritative header = a real charge
        check_free(OR, "openrouter", "nvidia/nemotron-3.5-lightning:free", "0.0042")


# 8. exhausted free quota, 9. unavailable free provider
def test_exhausted_and_unavailable_routes_are_skipped_until_their_mark_expires():
    now = time.time()
    state = {OR["route"]: {"status": "FREE_TIER_EXHAUSTED", "until": now + 60},
             GEM["route"]: {"status": "UNAVAILABLE", "until": now + 60}}
    assert fa.permitted_routes([OR, GEM], now=now, state=state) == []
    assert fa.permitted_routes([OR, GEM], now=now + 61, state=state) == [OR, GEM]


# 10. attempted paid fallback (OmniRoute's emergency hop, or another provider)
@pytest.mark.parametrize("provider,model", [("nvidia", "openai/gpt-oss-120b"),
                                            ("openai", "gpt-5"), ("gemini", "gemini-3.5-pro")])
def test_paid_fallback_is_blocked(provider, model):
    for route in (OR, GEM):
        with pytest.raises(PaidRouteError):
            check_free(route, provider, model, "0")


def test_no_paid_route_is_ever_tried_when_all_free_routes_are_down(monkeypatch):
    monkeypatch.setattr(fa, "permitted_routes", lambda: [])
    with pytest.raises(RuntimeError, match="no permitted"):
        fa.ask("hello")


@pytest.mark.parametrize("text", ["-----BEGIN RSA PRIVATE KEY-----", "key sk-abcdefghijklmnopqrstuv",
                                  "AIza" + "x" * 35, "ghp_" + "a" * 36, "password = hunter2secret",
                                  "mail me at someone@example.com", "id " + "9" * 13])  # 13 digits, built at runtime, not ID-shaped
def test_sensitive_prompts_are_refused_before_sending(text):
    with pytest.raises(SensitiveDataError):
        fa.check_sensitive(f"review this: {text}")


def test_ordinary_code_prompt_passes_the_data_guard():
    fa.check_sensitive("def f(x):\n    return x * 2  # 44100 Hz, -14 LUFS, seed 101")


def test_registry_routes_carry_class_and_cost_header_kind():
    import json
    reg = json.loads(fa.REGISTRY.read_text(encoding="utf-8"))
    for r in reg["routes"]:
        assert r["status"] in ("VERIFIED_FREE", "PAID", "UNKNOWN") and r["provider"] and r["served_model"]
        assert r["cost_header"] in ("authoritative", "list_price_estimate")
    assert all(c["status"] == "UNKNOWN" for c in reg["candidates_not_yet_verified"])


def test_build_prompt_keeps_question_with_file():
    assert fa.build_prompt("Review this.", "code") == "Review this.\n\ncode"
    assert fa.build_prompt(None, "code") == "code"
    assert fa.build_prompt("q", None) == "q"
    with pytest.raises(SystemExit):
        fa.build_prompt(None, None)


def test_images_go_only_to_the_gemini_route_and_are_never_tried_elsewhere(monkeypatch, tmp_path):
    png = tmp_path / "a.png"
    png.write_bytes(b"\x89PNG")
    part = fa.image_content("what is this", [png])[1]
    assert part["image_url"]["url"].startswith("data:image/png;base64,")
    tried = []
    monkeypatch.setattr(fa, "permitted_routes", lambda: [OR, GEM])
    monkeypatch.setattr(fa, "call", lambda route, *a, **k: tried.append(route["provider"]) or {"ok": False, "text": ""})
    with pytest.raises(RuntimeError):
        fa.ask("what is this", images=[png])
    assert tried == ["gemini"]


def test_busy_503_is_retried_and_never_marks_the_route(monkeypatch, tmp_path):
    marks, sent = [], []

    def busy(req, timeout):
        sent.append(1)
        raise urllib.error.HTTPError(req.full_url, 503, "busy", {}, io.BytesIO(b'{"error":{"code":"chat_admission_busy"}}'))

    monkeypatch.setattr(fa.urllib.request, "urlopen", busy)
    monkeypatch.setattr(fa, "LOCK", tmp_path / "lock")
    monkeypatch.setattr(fa, "BUSY_WAITS", (0, 0))
    monkeypatch.setattr(fa, "route_status", lambda r, *a: fa.VERIFIED_FREE)
    monkeypatch.setattr(fa, "_mark", lambda *a: marks.append(a))
    monkeypatch.setattr(fa, "_log", lambda rec: None)
    assert fa.call(GEM, "hello")["ok"] is False
    assert len(sent) == 3 and marks == []


def test_only_one_call_holds_the_lock(monkeypatch, tmp_path):
    monkeypatch.setattr(fa, "LOCK", tmp_path / "lock")
    entered = threading.Event()

    def second():
        with fa._one_call_at_a_time():
            entered.set()

    with fa._one_call_at_a_time():
        th = threading.Thread(target=second)
        th.start()
        assert not entered.wait(1)
    assert entered.wait(3)
    th.join()

