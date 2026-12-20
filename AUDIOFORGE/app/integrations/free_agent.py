"""Fail-closed client for verified free OmniRoute routes (research / review agents only).

    python -m app.integrations.free_agent "question"            # first permitted route
    python -m app.integrations.free_agent --file prompt.txt

Route classes (config/free-model-registry.json "status"):
  VERIFIED_FREE        permitted
  PAID                 blocked
  UNKNOWN              blocked (anything without an explicit status is UNKNOWN)
  FREE_TIER_EXHAUSTED  blocked until its quota reset time (set at runtime from a 429)
  UNAVAILABLE          skipped for this call; the next VERIFIED_FREE route is tried
There is no paid fallback: only VERIFIED_FREE routes are ever called.

Every reply must come from exactly the registered provider and model (x-omniroute-provider,
x-omniroute-model). The cost header must be readable. A non-zero cost is accepted only on a route
whose header is registered as a list-price estimate ("cost_header": "list_price_estimate") AND
whose free access was verified (e.g. no billing account linked); it is logged as an estimate.
Anything else raises PaidRouteError and the reply is discarded.

Free tiers may use prompts to train or improve products, so prompts that look like they carry
secrets or personal data are refused before sending (SensitiveDataError). Every call is logged to
logs/free-agent.jsonl (route, latency, tokens, cost; never the prompt).
The generator never depends on this module.
"""
from __future__ import annotations

import argparse
import base64
import json
import mimetypes
import os
import re
import time
import urllib.error
import urllib.request
from pathlib import Path
from contextlib import contextmanager
from datetime import datetime, timezone

from app.core.io import ROOT

GATEWAY = "http://localhost:20128/v1/chat/completions"
REGISTRY = ROOT / "config" / "free-model-registry.json"
LOG = ROOT / "logs" / "free-agent.jsonl"
STATE = ROOT / "logs" / "free-agent-state.json"  # runtime quota/availability marks, git-ignored

VERIFIED_FREE, PAID, UNKNOWN = "VERIFIED_FREE", "PAID", "UNKNOWN"
FREE_TIER_EXHAUSTED, UNAVAILABLE = "FREE_TIER_EXHAUSTED", "UNAVAILABLE"
DEFAULT_EXHAUSTED_S = 3600

SENSITIVE = [  # outbound data guard: refuse rather than leak to a free tier
    (re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----"), "private key"),
    (re.compile(r"\b(sk|rk|pk)-[A-Za-z0-9_-]{16,}"), "API key"),
    (re.compile(r"\bAIza[0-9A-Za-z_-]{30,}"), "Google API key"),
    (re.compile(r"\bgh[pousr]_[A-Za-z0-9]{30,}"), "GitHub token"),
    (re.compile(r"(?i)\b(password|passwd|secret|api[_-]?key|token)\s*[:=]\s*\S{6,}"), "credential assignment"),
    (re.compile(r"[\w.+-]+@[\w-]+\.[\w.-]+"), "email address"),
    (re.compile(r"\b\d{13}\b"), "13-digit number (possible SA ID)"),
]


class PaidRouteError(RuntimeError):
    """The gateway served something that is not provably free. Treated as a failure."""


class SensitiveDataError(ValueError):
    """The prompt looks like it carries secrets or personal data; it is not sent."""


def _log(rec: dict) -> None:
    LOG.parent.mkdir(parents=True, exist_ok=True)
    with open(LOG, "a", encoding="utf-8") as f:
        f.write(json.dumps(rec) + "\n")


def _state() -> dict:
    try:
        return json.loads(STATE.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}


def _mark(route: str, status: str, until: float) -> None:
    s = _state()
    s[route] = {"status": status, "until": until}
    STATE.parent.mkdir(parents=True, exist_ok=True)
    STATE.write_text(json.dumps(s), encoding="utf-8")


def route_status(route: dict, now: float | None = None, state: dict | None = None) -> str:
    """Effective class of a route right now: registry status, overridden by an unexpired runtime mark."""
    now = time.time() if now is None else now
    state = _state() if state is None else state
    mark = state.get(route.get("route"), {})
    if mark.get("until", 0) > now and mark.get("status") in (FREE_TIER_EXHAUSTED, UNAVAILABLE):
        return mark["status"]
    status = route.get("status", UNKNOWN)
    return status if status in (VERIFIED_FREE, PAID, UNKNOWN) else UNKNOWN


def permitted_routes(routes: list[dict] | None = None, now: float | None = None, state: dict | None = None) -> list:
    if routes is None:
        routes = json.loads(REGISTRY.read_text(encoding="utf-8")).get("routes", [])
    return [r for r in routes if route_status(r, now, state) == VERIFIED_FREE]


def check_sensitive(prompt: str) -> None:
    for rx, what in SENSITIVE:
        if rx.search(prompt):
            raise SensitiveDataError(f"prompt contains a {what}; not sent to a free-tier model")


def check_free(route: dict, provider: str | None, model_served: str | None, cost_header: str | None) -> dict:
    """The reply must come from exactly the registered provider and model; see module docstring for cost."""
    if route.get("status") != VERIFIED_FREE:
        raise PaidRouteError(f"route class {route.get('status', UNKNOWN)} is not permitted")
    if provider != route["provider"]:
        raise PaidRouteError(f"served by provider {provider!r}, registered {route['provider']!r}")
    if model_served != route["served_model"]:
        raise PaidRouteError(f"served model {model_served!r}, registered {route['served_model']!r}")
    try:
        cost = float(cost_header)
    except (TypeError, ValueError):
        raise PaidRouteError(f"no readable cost header ({cost_header!r})") from None
    if cost < 0:
        raise PaidRouteError(f"negative cost header {cost}")
    if cost == 0.0:
        return {"cost": 0.0, "cost_kind": "zero"}
    if route.get("cost_header") == "list_price_estimate":
        return {"cost": cost, "cost_kind": "list_price_estimate_on_verified_free_access"}
    raise PaidRouteError(f"response cost {cost} is not 0 on a route whose cost header is authoritative")


def _retry_after(err_body: str) -> float:
    try:
        e = json.loads(err_body).get("error", {})
        return float(e.get("reset_seconds") or DEFAULT_EXHAUSTED_S)
    except (ValueError, AttributeError, TypeError):
        return DEFAULT_EXHAUSTED_S


def image_content(prompt: str, images: list) -> list:
    """OpenAI-style content: the prompt, then each local image as a data URI. The data guard reads text only,
    so the caller must have looked at every image before sending it."""
    parts = [{"type": "text", "text": prompt}]
    for path in images:
        mime = mimetypes.guess_type(str(path))[0] or ""
        if not mime.startswith("image/"):
            raise SystemExit(f"--image: not an image file: {path}")
        with open(path, "rb") as f:
            data = base64.b64encode(f.read()).decode()
        parts.append({"type": "image_url", "image_url": {"url": f"data:{mime};base64,{data}"}})
    return parts


LOCK = Path.home() / ".free_agent.lock"  # shared by every session and checkout on this machine
BUSY_WAITS = (5, 15, 30)


@contextmanager
def _one_call_at_a_time():
    """OmniRoute answers 503 chat_admission_busy to overlapping calls. The OS drops the lock if a process dies."""
    with open(LOCK, "a+b") as f:
        if os.name != "nt":
            import fcntl
            fcntl.flock(f, fcntl.LOCK_EX)
            yield
            return
        import msvcrt
        while True:
            f.seek(0)
            try:
                msvcrt.locking(f.fileno(), msvcrt.LK_NBLCK, 1)
                break
            except OSError:
                time.sleep(0.5)
        try:
            yield
        finally:
            f.seek(0)
            msvcrt.locking(f.fileno(), msvcrt.LK_UNLCK, 1)


def call(route: dict, *args, **kwargs) -> dict:
    """_call_once, one at a time, retrying only the gateway's "busy" 503."""
    for wait in (*BUSY_WAITS, None):
        with _one_call_at_a_time():
            r = _call_once(route, *args, **kwargs)
        if not r.get("busy") or wait is None:
            return r
        time.sleep(wait)


def _call_once(route: dict, prompt: str, max_tokens: int = 5000, timeout: float = 180, extra: dict | None = None,
         images: list | None = None) -> dict:
    """One guarded request to one permitted route. Returns {ok, text, message, seconds, usage, ...}.
    Raises PaidRouteError (never swallowed) and SensitiveDataError; other failures return ok=False."""
    check_sensitive(prompt)
    if route_status(route) != VERIFIED_FREE:
        raise PaidRouteError(f"route {route.get('route')} is {route_status(route)}, not VERIFIED_FREE")
    body = {"model": route["route"], "max_tokens": max_tokens, "temperature": 0.2,
            # nemotron otherwise spends the whole budget on hidden reasoning and returns no text
            "reasoning": {"enabled": False},
            "messages": [{"role": "user", "content": image_content(prompt, images) if images else prompt}],
            **(extra or {})}
    req = urllib.request.Request(GATEWAY, data=json.dumps(body).encode(),
                                 headers={"Content-Type": "application/json"}, method="POST")
    t = time.time()
    rec = {"utc": datetime.now(timezone.utc).isoformat(), "route": route["route"]}
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            d = json.loads(r.read())
            served = r.headers.get("x-omniroute-model")
            provider = r.headers.get("x-omniroute-provider")
            cost = r.headers.get("x-omniroute-response-cost")
        rec.update(seconds=round(time.time() - t, 1), provider=provider, served=served, cost=cost,
                   usage=d.get("usage"))
        rec.update(check_free(route, provider, served, cost))
        msg = (d.get("choices") or [{}])[0].get("message") or {}
        text = msg.get("content") or ""
        rec["ok"] = bool(text.strip() or msg.get("tool_calls"))
        _log(rec)
        return {**rec, "text": text, "message": msg}
    except PaidRouteError as e:
        rec.update(ok=False, error=f"PAID_ROUTE_BLOCKED: {e}")
        _log(rec)
        raise
    except urllib.error.HTTPError as e:
        body_txt = e.read().decode(errors="replace")[:500]
        if e.code == 429:
            _mark(route["route"], FREE_TIER_EXHAUSTED, time.time() + _retry_after(body_txt))
        elif e.code == 503 and "chat_admission_busy" in body_txt:
            rec["busy"] = True  # our own overlap, not an outage: do not mark the route
        elif e.code >= 500 or e.code == 408:
            _mark(route["route"], UNAVAILABLE, time.time() + 300)
        rec.update(ok=False, seconds=round(time.time() - t, 1), status=e.code, error=body_txt[:300])
    except (urllib.error.URLError, TimeoutError, OSError, ValueError) as e:
        _mark(route["route"], UNAVAILABLE, time.time() + 300)
        rec.update(ok=False, seconds=round(time.time() - t, 1), error=str(e)[:300])
    _log(rec)
    return {**rec, "text": "", "message": {}}


def ask(prompt: str, max_tokens: int = 5000, timeout: float = 180, images: list | None = None) -> dict:  # Gemini thinks with ~90 % of output
    check_sensitive(prompt)
    routes = permitted_routes()
    if images:  # only Gemini is tested to read images; a text-only model could invent what it "sees"
        routes = [r for r in routes if r.get("provider") == "gemini"]
    if not routes:
        raise RuntimeError("no permitted (VERIFIED_FREE, not exhausted) route in config/free-model-registry.json")
    errors = []
    for route in routes:  # bounded: one attempt per permitted route, no retries, never a paid route
        r = call(route, prompt, max_tokens, timeout, images=images)
        if r["ok"] and r["text"].strip():
            return {"text": r["text"], "route": route["route"], "seconds": r["seconds"],
                    "usage": r.get("usage"), "cost_kind": r.get("cost_kind")}
        errors.append(f"{route['route']}: {r.get('error') or 'empty reply'}"[:200])
    raise RuntimeError("all permitted free routes failed (no paid fallback): " + "; ".join(errors))


def build_prompt(question: str | None, file_text: str | None) -> str:
    """Question first, then the file. Before 2026-12-06 --file silently dropped the question."""
    if not (question or file_text):
        raise SystemExit("give a prompt, --file, or both")
    return "\n\n".join(p for p in (question, file_text) if p)


def main(argv=None):
    ap = argparse.ArgumentParser(prog="free_agent")
    ap.add_argument("prompt", nargs="?")
    ap.add_argument("--file")
    ap.add_argument("--image", action="append", help="local image to send (repeatable); check it yourself first")
    ap.add_argument("--max-tokens", type=int, default=5000)
    a = ap.parse_args(argv)
    prompt = build_prompt(a.prompt, open(a.file, encoding="utf-8").read() if a.file else None)
    r = ask(prompt, a.max_tokens, images=a.image)
    print(f"[{r['route']} · {r['seconds']} s · {r['cost_kind']} · {r['usage']}]\n{r['text']}")


if __name__ == "__main__":
    main()
