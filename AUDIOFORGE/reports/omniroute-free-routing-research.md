# OmniRoute free-only routing research

Date: 2026-12-04 · OmniRoute 3.8.50 (npm global) · Rule: R0, no paid API, no paid fallback.
No chat or completion request was sent. No credential command was run. `omniroute` was offline during this research (`omniroute simulate` returned "OmniRoute server is offline"), so no live routing result exists.

Status key: VERIFIED = read on the named page or file this session. SECONDARY = fetched through a summarising tool, wording not re-read verbatim. GAP = not found.

## Part A. Fallback with an explicit provider/model (not an `auto/*` combo)

**Short answer: yes, it can still go elsewhere.** No official doc says so in one place; the answer comes from the shipped source (local file, version 3.8.50), so it is VERIFIED against code, not against docs.

| # | Finding | Source | Status |
|---|---|---|---|
| A1 | A request with no combo (`comboName` empty) runs `handleSingleModelChat`. On HTTP 402 or a body containing a budget keyword ("insufficient funds", "quota exceeded", "billing", "payment required", "out of credits", "credit limit", ...), it makes **one** emergency hop to `nvidia/openai/gpt-oss-120b`, output capped at 4096 tokens, skipped when the request has `tools`. Code comment calls that model "$0.00/M tokens" but the code never checks the price. | local `C:\Users\thand\AppData\Roaming\npm\node_modules\omniroute\src\sse\handlers\chat.ts` lines 2097-2154 and `open-sse\services\emergencyFallback.ts` lines 1-60 | VERIFIED (code) |
| A2 | **Disable switch: `OMNIROUTE_EMERGENCY_FALLBACK=false` (or `0`).** Default is enabled. Read through a feature-flag resolver with a 500 ms cache. It can also be toggled on the dashboard Feature Flags page (per RESILIENCE_GUIDE). | `emergencyFallback.ts` lines 11-12, 17-18; https://raw.githubusercontent.com/diegosouzapw/OmniRoute/release%2Fv3.8.50/docs/architecture/RESILIENCE_GUIDE.md | VERIFIED (code); dashboard toggle SECONDARY |
| A3 | Same-account transport retry: on a retryable pre-output 5xx the explicit (non-combo) path retries the same connection once after a short wait. Same provider, same model. | `chat.ts` lines 2230-2266 | VERIFIED (code) |
| A4 | **Account fallback.** If a provider has more than one connection, a failure on one connection moves to the next connection of the same provider ("trying fallback account", `excludedConnectionIds`). So two keys under one provider (one free, one paid) is a leak path. | `chat.ts` ~lines 2085-2095, 2268; RESILIENCE_GUIDE (connection cooldown: "other connections for that provider can still serve") | VERIFIED (code) |
| A5 | **Model-family fallback.** On model-not-available (400 or 404), siblings in the same family are tried (`modelFamilyFallback.ts`; gemini-3-pro list seen). Could move to a different model id within the provider. | `open-sse\services\modelFamilyFallback.ts` lines 1-47 | VERIFIED (header and first templates); whether it applies to every provider GAP |
| A6 | `globalFallbackModel` setting: applies only after a combo is exhausted with 502/503. Not on the explicit path. Keep it empty. | `chat.ts` lines 1138-1146 | VERIFIED (code) |
| A7 | A bare model id (no `provider/` prefix) may resolve to a combo of the same name ("a combo named after a bare model id ... is an intentional, supported pattern"). Always send `provider/model`. | https://raw.githubusercontent.com/diegosouzapw/OmniRoute/main/docs/routing/AUTO-COMBO.md (via web search summary) | SECONDARY |
| A8 | README: fallback "across 4 provider tiers while an eligible healthy target remains" applies to `auto/*`; only `auto/subscription` fails closed. | existing `reports/omniroute-capability-audit.md` row 14 (README) | VERIFIED earlier |
| A9 | `omniroute simulate` is a documented dry run ("show which providers would be selected without calling upstream"). Options: `-m/--model`, `--combo`, `--file`, `--explain` ("Print fallback tree and cost range to stderr"). **Needs the server running; it was offline, so its output for an explicit model is UNKNOWN.** | local `omniroute simulate --help`; offline error on a real attempt | VERIFIED (help); output GAP |
| A10 | No flag named "no-fallback", "strict model" or "free-only" exists in README or the `open-sse` folders I could search. The Grep over `open-sse` timed out, so absence is not proven. | local Grep (incomplete) | GAP |

Consequences for R0:
1. With `OMNIROUTE_EMERGENCY_FALLBACK=false`, one provider connection per provider, and `globalFallbackModel` empty, an explicit `provider/model` request has no cross-provider path in the code I read (A1, A6). A5 (sibling models, same provider) remains; a free model's family siblings should be checked.
2. NVIDIA is not among the connected providers, so the A1 hop would likely fail for lack of credentials, but that is an inference, not a test.
3. Where the free path returns 402 or 429, a fallback may not charge; the risk is only the same-provider paths (A3-A5) and mis-keyed connections.
4. Before the first real call: start the server (Thando's step), run `omniroute simulate "x" -m openrouter/<id>:free --explain` and read the fallback tree.

## Part B. OpenRouter `:free`

| # | Finding | Source | Status |
|---|---|---|---|
| B1 | `:free` is a separate catalog entry per model, with its own pricing, context length and endpoints. The docs say free variants give access "without cost". | https://openrouter.ai/docs/guides/routing/model-variants/free | VERIFIED (SECONDARY wording) |
| B2 | Public models API today (GET, no key): 472 models, 12 ids ending `:free`, all with `pricing.prompt = 0` and `pricing.completion = 0`. Four non-`:free` ids also priced 0: `stealth/tinsel-alpha`, `google/lyria-3-pro-preview`, `google/lyria-3-clip-preview`, `openrouter/free`. | `Invoke-RestMethod https://openrouter.ai/api/v1/models`, run 2026-12-04 | VERIFIED |
| B3 | Free-model limits: **20 requests/min**. Daily: **50** with fewer than 10 credits ever purchased, **1,000** with at least 10. Depends on all-time purchased credits, not on balance. | https://openrouter.ai/docs/api-reference/limits ; https://openrouter.ai/docs/faq | VERIFIED |
| B4 | At the limit: `429` with `error_type: rate_limit_exceeded`, headers `X-RateLimit-*`, maybe `Retry-After`. The page does not say whether a 429 is charged; a 429 returned before generation implies no tokens, but that is my inference. | limits page | VERIFIED (429); charge GAP |
| B5 | A negative account balance can cause `402` errors, including for free models. Free-model requests are exempt from the in-flight spending budget. | limits page | VERIFIED |
| B6 | Docs do not state outright "`:free` costs $0 on an account that holds credits". The evidence is (a) per-token price 0 in the models API (B2), (b) the free-limit tiers by purchased credits (B3) which only make sense if free calls are allowed with credits. Treat as strongly implied, not quoted. | limits + FAQ + models API | PARTIAL |
| B7 | **Paid-fallback trap:** if a `:free` model sits in a `models` fallback array and is rate-limited or unavailable, OpenRouter tries the next entry and bills it at its own price. To stay free, list only `:free` models, or use `openrouter/free` alone (falls back only to free models). Never send a `models` array or `route: "fallback"` that includes a paid id. | https://openrouter.ai/docs/guides/routing/model-variants/free | VERIFIED (secondary wording) |
| B8 | FAQ: free models are "usually not suitable for production use". Free-endpoint providers may log prompts: not checked, GAP. | https://openrouter.ai/docs/faq | SECONDARY |

The 12 live `:free` ids (all text-only, 2026-12-04): `~recursive/flint-latest:free`, `recursive/flint-v1.1:free`, `scaledown/toolcall:free`, `baidu/ernie-5.5-flash-preview:free`, `liquid/lfm-3-1.7b:free`, `particle-ai/particle-1:free`, `nvidia/nemotron-3.5-super-vl:free`, `nvidia/nemotron-3.5-lightning:free`, `nvidia/nemotron-3-ultra-550b-a55b:free`, `nvidia/nemotron-3-nano-omni-30b-a3b-reasoning:free`, `google/gemma-4-26b-a4b-it:free`, `google/gemma-4-31b-it:free`. This list churns; re-query before use.
`omniroute models openrouter` could not be used (server offline).

## Part C. Other providers

| Provider | Free tier? | Billed without a deliberate upgrade? | At the limit | Source | Status |
|---|---|---|---|---|---|
| **gemini** (Google AI Studio API) | Yes, per-model "free of charge" Standard tier (e.g. Flash-Lite, Flash, TTS, embeddings; Pro and image models not free). Free-tier content "used to improve our products". | "Free tier doesn't require billing"; moving to paid requires linking a Cloud Billing account and prepaying at least $5. The page does not say "never charged" in words. | `429 RESOURCE_EXHAUSTED`, wait/retry | https://aistudio.google.com/docs/pricing ; https://aistudio.google.com/docs/billing ; https://aistudio.google.com/docs/rate-limits | VERIFIED. Which project the OmniRoute key belongs to: only Thando can see (a key from a billing-linked project is paid) |
| **cloudflare-ai** (Workers AI) | Yes, 10,000 Neurons/day, reset 00:00 UTC | Workers Free has no overage ("N/A - Upgrade to Workers Paid"); Paid bills $0.011 per 1,000 Neurons above 10,000/day. Some models need Workers Paid or prepaid AI Gateway credits. | Operations fail with an error on Free | https://developers.cloudflare.com/workers-ai/platform/pricing/ | VERIFIED. Card requirement GAP; account plan unknown |
| **groq** | Free tier exists (console has Free and Developer tabs) | Developer tier needs a payment method; "after downgrading to Free, usage-based charges stop". Whether the Free tier needs a card: **not stated**. | `429`, `retry-after` seconds; no charge mentioned | https://console.groq.com/docs/rate-limits ; https://console.groq.com/docs/billing-faqs | PARTIAL. Free limits numbers GAP; card GAP |
| **mistral** | **No free API use.** Help page: Free mode has "no API usage"; Free-mode API keys fail with HTTP `402` (code 2314); API needs pay-as-you-go prepaid credits or a plan with API usage. | n/a | 402 | https://docs.mistral.ai/deployment/laplateforme/tier/ (fetched summary) | SECONDARY. Conflicts with older "Experiment plan" lore; do not use |
| **ollama-cloud** | **Not free.** Pricing page: "Pay as you go" at $0 base but "per token for every cloud model"; credits can be bought; Pro $20/mo, Max $100/mo. No included free cloud credits listed. | Yes: pay-per-token plan. | not stated | https://ollama.com/pricing (fetched summary) | SECONDARY. Do not use |
| **aihorde** | Yes. Free, community-run, non-profit. Anonymous key `0000000000` has lowest priority; kudos cannot be bought or sold. | No payment mechanism for use (donations optional, not required) | Queue wait or request expiry, no charge | https://github.com/Haidra-Org/AI-Horde (README, fetched summary); https://aihorde.net/faq (question list only) | SECONDARY. Text model ids and quality GAP |
| openai, deepseek, moonshot, zai | Not researched here. Normally pay-as-you-go APIs. | Likely yes | n/a | n/a | GAP: treat as paid until proven otherwise |

## Recommended candidate free routes

None of these goes into `config/free-model-registry.json` as `verified_free: true` until every condition for its row holds and a small test is logged in `reports/agent-performance.md`.

Global conditions (all routes):
- G1. Request names `provider/model` explicitly. Never `auto/*`, never a combo, never a bare model id (A7).
- G2. `OMNIROUTE_EMERGENCY_FALLBACK=false` set before the server starts (A2); `globalFallbackModel` empty (A6).
- G3. Exactly one connection per provider in OmniRoute (A4).
- G4. `omniroute simulate -m <id> --explain` run with the server up and its fallback tree shows no other provider.
- G5. The AUDIOFORGE guard hook stays on; no `tools` field needed.

| Route | Conditions beyond global |
|---|---|
| `openrouter/google/gemma-4-31b-it:free` | Price fields 0 (B2). Send no `models` array or `route: fallback` (B7). Stay within 20 req/min and 50/day (1,000/day only if at least 10 credits were ever purchased). Account balance must not be negative (B5). Re-check the id exists that day. |
| `openrouter/google/gemma-4-26b-a4b-it:free` | Same as above. |
| `openrouter/nvidia/nemotron-3.5-lightning:free` | Same as above. Optional alternate; others in the 12-id list qualify under the same conditions. |
| `gemini/<a model whose pricing row says free-of-charge>` (for example a Flash-Lite model; exact OmniRoute id from `omniroute models gemini`, GAP) | Thando confirms the Google project behind the key has **no billing account linked**. Free-tier data may be used to improve Google products: send no private data. Stay under free rate limits (429 is the failure mode). |
| `cloudflare-ai/@cf/<model>` (exact id GAP) | Thando confirms the Cloudflare account is on **Workers Free**, not Workers Paid, and the chosen model is not one that "requires Workers Paid". Stay under 10,000 Neurons/day. |
| `aihorde/<text model>` (exact id GAP) | Anonymous or registered key; accept long queues. Quality unproven. |

Excluded: mistral and ollama-cloud (paid per evidence above), groq (card and free limits unverified; add only after the Groq console limits page is read while signed in), openai, deepseek, moonshot, zai (paid until shown otherwise).

## Open gaps (named, not guessed)
1. `omniroute simulate` output for an explicit model: server offline.
2. Whether any hidden setting makes explicit routes fail closed: search of `open-sse` incomplete.
3. Groq free-tier numbers and card requirement.
4. Exact OmniRoute ids for gemini, cloudflare-ai, aihorde models.
5. Whether OpenRouter charges a 429, and whether free endpoints log prompts.
6. Billing state of every connected key: only Thando can check.
