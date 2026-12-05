# OmniRoute capability audit

Date: 2026-12-04 · Source: research note `vault/.../01 - Research/AI Agent Research.md` (Agent C)

## What could be checked
| Question | Finding | Status |
|---|---|---|
| Repo | https://github.com/cheaper-inference/OmniRoute (resolves; diegosouzapw/OmniRoute points to the same project) | VERIFIED (GitHub page) |
| Licence | MIT ("OmniRoute is MIT-licensed and self-hostable") | VERIFIED (README) |
| What it is | Local OpenAI-compatible gateway/router, API at `http://localhost:20128/v1` | VERIFIED (README) |
| Install | `npm install -g omniroute`, then `omniroute` | VERIFIED (README) |
| Claude Code integration | MCP: `omniroute mcp enable --transport streamable-http`, then `claude mcp add --transport http omniroute http://localhost:20128/api/mcp/stream --header "Authorization: Bearer <key>"`; also `omniroute configure <tool>` / `omniroute run <tool>` | VERIFIED (README text), **not executed** |
| Free-only routing mode | **None documented.** `auto/cheap` is "Cheapest per token first" — a preference, not a restriction | VERIFIED absence in README sections read; a custom combo might do it: UNVERIFIED |
| Paid-fallback risk | **Yes.** README: "fall back across 4 provider tiers while an eligible healthy target remains" (Subscription, API Key, Cheap, Free). Only `auto/subscription` "fails closed" | VERIFIED (README) |
| Some free tiers need a card | e.g. Cerebras (per README / provider notes) | LIKELY |

## Local check on the laptop (2026-12-04)
- `omniroute --version`: **3.8.50**. Server answering on `localhost:20128`.
- `omniroute providers list` (names only, no keys read or printed): 11 active connections: aihorde,
  cloudflare-ai, deepseek, gemini, groq, mistral, moonshot ("Kimi Primary"), ollama-cloud, openai,
  openrouter, zai.
- Real CLI commands exist for the next step: `providers test <name>`, `models <provider>`, `quota`,
  `cost`, and `simulate` (a dry run that calls nothing upstream). `omniroute auth` exports **decrypted credentials**, so never run it.
- **No test request was sent.** A route is free only if the provider's free tier is confirmed and no
  card or paid key sits behind that connection. Only Thando can see the billing state. openai,
  deepseek, moonshot and zai are usually pay-as-you-go APIs, so a request through them may cost money.
- Result: the registry still holds 0 routes. AUDIOFORGE runs fully without OmniRoute.
- Update 2026-12-05 (`omniroute-free-routing-research.md`): an explicit model is **not** fail-closed in 3.8.50. On a 402 or billing error it makes one emergency hop to `nvidia/openai/gpt-oss-120b` (off with `OMNIROUTE_EMERGENCY_FALLBACK=false`), and it may use a second key or sibling models. Five candidate free routes are listed in `config/free-model-registry.json` under `candidates_not_yet_verified`, each with the billing condition Thando must confirm.

## What the cloud session could not check
- Your OmniRoute installation (it ran in a container). Superseded by the local check above.

## Decision
1. AUDIOFORGE never sends requests to OmniRoute automatically. `app/integrations/status.py` only checks whether the CLI is on PATH and whether port 20128 is open.
2. `config/free-model-registry.json` holds **zero** routes. A route goes in only after: (a) the provider's own pricing page confirms the free tier, (b) no card or paid key is attached to that provider in OmniRoute, (c) a small test succeeds and is logged in `reports/agent-performance.md`.
3. Never use `auto/*` combos other than a combo you built that contains only verified free providers.
4. The guard hook (`scripts/guard.py`) blocks shell commands that call OmniRoute `auto/` or combo routing.

## To finish on the laptop (about 10 minutes)
```powershell
omniroute --help            # confirm the real command set; do not trust this file's list blindly
omniroute providers         # if that command exists: note providers only, never keys
```
Then, for each provider you believe is free: open its pricing page, confirm the free tier, and check that no card is on file. Add it to the registry with `verified_free: true`, the URL and the date.
