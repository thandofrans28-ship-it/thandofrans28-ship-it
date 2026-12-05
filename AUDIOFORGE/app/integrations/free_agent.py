"""Fail-closed client for verified free OmniRoute routes (research / review agents only).

    python -m app.integrations.free_agent "question"            # first verified route
    python -m app.integrations.free_agent --file prompt.txt

Rules (config/free-model-registry.json, .claude/rules/zero-cost.md):
- Only routes listed under "routes" with verified_free=true are ever called.
- Every response must report a cost of exactly 0 (x-omniroute-response-cost) and be served by
  a ':free' model. Anything else raises PaidRouteError and is logged; the answer is discarded.
- Every call is appended to logs/free-agent.jsonl (model, latency, tokens, cost; never the prompt).
The generator never depends on this: it is optional review/research help.
"""
from __future__ import annotations

import argparse
import json
import time
import urllib.error
import urllib.request
from datetime import datetime, timezone

from app.core.io import ROOT
from app.integrations.status import free_agents_available

GATEWAY = "http://localhost:20128/v1/chat/completions"
LOG = ROOT / "logs" / "free-agent.jsonl"


class PaidRouteError(RuntimeError):
    """The gateway served something that is not provably free. Treated as a failure."""


def _log(rec: dict) -> None:
    LOG.parent.mkdir(parents=True, exist_ok=True)
    with open(LOG, "a", encoding="utf-8") as f:
        f.write(json.dumps(rec) + "\n")


def check_free(model_served: str, cost_header: str | None) -> None:
    if not str(model_served).endswith(":free"):
        raise PaidRouteError(f"served by non-free model {model_served!r}")
    try:
        cost = float(cost_header)
    except (TypeError, ValueError):
        raise PaidRouteError(f"no readable cost header ({cost_header!r})") from None
    if cost != 0.0:
        raise PaidRouteError(f"response cost {cost} is not 0")


def ask(prompt: str, max_tokens: int = 1500, timeout: float = 180) -> dict:
    routes = free_agents_available()
    if not routes:
        raise RuntimeError("no verified free route in config/free-model-registry.json")
    errors = []
    for route in routes:  # bounded: one attempt per verified route, no retries
        body = {"model": route["route"], "max_tokens": max_tokens, "temperature": 0.2,
                # nemotron otherwise spends the whole budget on hidden reasoning and returns no text
                # (observed 2026-12-05: 6000/6000 reasoning tokens even with effort=low)
                "reasoning": {"enabled": False},
                "messages": [{"role": "user", "content": prompt}]}
        req = urllib.request.Request(GATEWAY, data=json.dumps(body).encode(),
                                     headers={"Content-Type": "application/json"}, method="POST")
        t = time.time()
        rec = {"utc": datetime.now(timezone.utc).isoformat(), "route": route["route"]}
        try:
            with urllib.request.urlopen(req, timeout=timeout) as r:
                d = json.loads(r.read())
                served = r.headers.get("x-omniroute-model") or d.get("model", "")
                cost = r.headers.get("x-omniroute-response-cost")
            rec.update(seconds=round(time.time() - t, 1), served=served, cost=cost, usage=d.get("usage"))
            check_free(served, cost)
            text = ((d.get("choices") or [{}])[0].get("message") or {}).get("content") or ""
            rec["ok"] = bool(text.strip())
            _log(rec)
            if text.strip():
                return {"text": text, "route": route["route"], "seconds": rec["seconds"], "usage": d.get("usage")}
            errors.append(f"{route['route']}: empty reply")
        except PaidRouteError as e:
            rec.update(ok=False, error=f"PAID_ROUTE_BLOCKED: {e}")
            _log(rec)
            raise
        except (urllib.error.URLError, TimeoutError, OSError, ValueError) as e:
            rec.update(ok=False, seconds=round(time.time() - t, 1), error=str(e)[:300])
            _log(rec)
            errors.append(f"{route['route']}: {e}")
    raise RuntimeError("all verified free routes failed: " + "; ".join(errors))


def main(argv=None):
    ap = argparse.ArgumentParser(prog="free_agent")
    ap.add_argument("prompt", nargs="?")
    ap.add_argument("--file")
    ap.add_argument("--max-tokens", type=int, default=1500)
    a = ap.parse_args(argv)
    prompt = open(a.file, encoding="utf-8").read() if a.file else a.prompt
    r = ask(prompt, a.max_tokens)
    print(f"[{r['route']} · {r['seconds']} s · {r['usage']}]\n{r['text']}")


if __name__ == "__main__":
    main()
