# Agent performance

## Run 2026-12-04 (initial research, Phase One)
OmniRoute free agents: **not available** (laptop unreachable; see omniroute-capability-audit.md).
Fallback used, as the brief allows ("conduct the remaining work yourself"): Claude Code `researcher`
subagents (Sonnet) inside the existing plan, so no additional spend. 4 ran concurrently, one division each.

| Agent | Division | Tool calls | Tokens | Duration | Wrote | Main blocker |
|---|---|---|---|---|---|---|
| A | Music-generation models | 20 | 34k | 65 s | Music Generation Models.md | huggingface.co blocked → weight licences unread |
| B | Ambient & sleep DSP | 39 | 48k | 123 s | Ambient Audio Research.md, Sleep Audio Research.md | AAP, WHO, CCRMA hosts blocked → safety figures UNVERIFIED |
| C | Engineering + OmniRoute | 21 | 37k | 83 s | AI Agent Research.md, Audio Engineering.md | ffmpeg.org, blender.org blocked |
| D | Distribution & compliance | 6 | 28k | 32 s | Monetisation Compliance.md, Distribution Research.md | YouTube Help, Spotify Support, Freesound blocked → **no policy text quoted** |

Assessment: A and C were useful (licences, OmniRoute paid-fallback finding). B gave technique notes, but its safety numbers are unverified. D was mostly blocked. Its gaps are carried as UNVERIFIED items in the release checklist.

## Run 2026-12-04/05 (laptop, re-verification with open internet)
OmniRoute free agents: **still not used.** The server and 11 providers exist, but OmniRoute can fall back to paid models even for an explicit model (emergency hop on 402; sibling models; second key). See `omniroute-free-routing-research.md`. No route meets `config/free-model-registry.json` until Thando confirms the billing state.
Used instead: 3 Claude Code general-purpose subagents on Sonnet 5.5 (Thando approved Sonnet agents 2026-12-05), one non-overlapping file set each. All 3 hit the 5-hour usage limit mid-task and were resumed from their saved state after the reset; none restarted from scratch.

| Agent | Scope | Tool calls | Tokens | Duration | UNVERIFIED before → after | Notable result |
|---|---|---|---|---|---|---|
| Models | 4 model and licence notes | 14 | 241k | 361 s | 15 → 7 | ACE-Step 1.5 weights MIT; YuE v1 Apache-2.0 (was listed as non-commercial); Stable Audio Open community licence |
| Policies | 3 compliance notes + loudness sources | 4* | 196k | 123 s* | 14 → 6 | YouTube "inauthentic content" (renamed 2025-07-15); Spotify −14 LUFS, −1/−2 dBTP rule verified |
| OmniRoute + DSP | routing research + 5 DSP notes | 97 | 259k | 754 s | 21 → 14 | Emergency paid-fallback path found in installed source; 2 factual corrections |
*after the resume only.

Main session, same day: the official distributor pages for CD Baby (refuses AI and music-less ambient), TuneCore (no 100 % AI works) and DistroKid (accepts with rules), checked directly.

Assessment: all three were useful and produced checkable, sourced edits. Cost: about 700k subagent tokens. The OmniRoute agent's 97 tool calls were the least efficient, but it found the most important risk.

## OmniRoute free agent: first verified route (2026-12-05)
Route `openrouter/nvidia/nemotron-3.5-lightning:free`, called only through `app/integrations/free_agent.py` (fail-closed: the served model must end in `:free` and `x-omniroute-response-cost` must be exactly 0). Every call is logged in `logs/free-agent.jsonl` (no prompts stored). All calls cost $0.

| Task (role) | Latency | Tokens in/out | Result | Main-session verdict |
|---|---|---|---|---|
| Route test | 27 s | 21 / 20 | served by openrouter, `strategy=single`, cost 0 | route verified |
| Security review of dashboard hardening (QA) | 40 s, 57 s | 415 / 2500, 6000 | **empty**: all tokens spent on hidden reasoning, even with `effort=low` | fixed by sending `reasoning: {enabled: false}` |
| Same review, reasoning off | 10.4 s | 415 / 381 | 5 "bypasses" | **0 of 5 valid** (Host/Origin cannot be forged by a browser; missing Host is already refused; query string is never used as a path; no `do_OPTIONS` is the intended CSRF block) |
| DSP brightness ideas (audio research) | 6.9 s | 200 / 155 | 3 suggestions | 1 useful (high shelf = existing `air_db`), 1 weak, 1 factually wrong (tanh adds odd, not even, harmonics); missed the root cause given in the prompt (lead lowpass) |

Assessment: zero-cost and fast once reasoning is off, but unreliable on correctness. Use it only for cheap brainstorming or second opinions, and verify every claim in the main session. Never use it for security sign-off or as a gate. Daily cap: 50 requests on this account.

## OmniRoute free agent: Gemini route (2026-12-05)
`gemini/gemini-3.5-flash-lite`, verified after Thando confirmed no billing is linked to the Gemini project. Every reply passed the guard (provider gemini, exact model, cost 0). Gemini 2.5 Flash and Flash-Lite return 404 for new users.

| Task (role) | Latency | Tokens in/out (reasoning) | Main-session verdict |
|---|---|---|---|
| Security review (same prompt nemotron got) | 11.5 s | 430 / 1495 (1438) | truncated: thinking used the budget; its first point (IPv6 bypass) was invalid, since `[::1]` is refused and the server binds 127.0.0.1 |
| Same review, 5000-token budget | 20.0 s | 430 / 4355 (4188) | 3 points: **1 valid hardening, applied** (parse Origin with `urlparse`); 1 accurate description of a deliberate trade-off (missing Origin, kept for CLI/scripts); 1 style point. No false claims |
| Brightness DSP ideas (same prompt nemotron got) | 26.2 s | 177 / 1757 (1559) | **3 of 3 valid**, ranked well: lead lowpass to 8f0+3000 Hz (the root cause), reverb damping to 8.5 kHz, a high shelf (= `air_db`). Implemented as `music.open_arrangement` (off by default, A/B for listening) |
| Licensing review of `dependency-register.json` | 32.3 s | 1236 / 2810 (2646) | Mostly right; 1 error (Stable Audio Open "no issue": its community licence has conditions). It also exposed that the register itself was stale on ACE-Step, Stable Audio Open and YuE; **register corrected**, with ACE-Step 1.5 MIT re-confirmed on the HF card |

Assessment: clearly better than nemotron. Accurate DSP advice and a useful second opinion on security and licensing, but it still makes errors, so every claim gets checked. Thinking uses about 90 % of output tokens, so give it a budget of 5000. It is the default (first) route; nemotron is the fallback for brainstorming only.

## Ground-truth benchmark (2026-12-05, `scripts/agent_benchmark.py`)
11 fixed tasks with automatic strict scoring (research, two reasoning, code, security vuln, a security false-positive trap, two licensing, JSON, an adversarial false premise, tool calling). Full table: `agent-benchmark-results.md`.
- **Gemini 3.5 Flash-Lite: 11/11**, mean 10.2 s, about 465 output tokens per reply (mostly thinking). Its adversarial answer ("pink noise has equal energy per octave") is correct per octave band; the first checker wrongly failed it, so it was rescored from the stored answer with no new request.
- **Nemotron 3.5 Lightning: 9/11**, mean 3.4 s, 26 tokens. Its 2 failures are genuine: it called a fullmatch-whitelisted filename vulnerable, claiming `../../etc/passwd` passes `[A-Za-z0-9_-]{1,64}`, which is false; and it accepted the false premise ("pink noise rises +3 dB").
- Both returned a correct structured tool call. Both completed every task.
- Caveat: short closed questions measure a floor, not open-ended reliability. On open-ended reviews Gemini erred once in 4 tasks and Nemotron got 0/5 security claims right. Roles stay as before: Gemini for review, research and licensing second opinions; Nemotron for fast brainstorming only. Never a gate.

## Free-tier failures
- 2026-12-05 `openrouter/google/gemma-4-31b-it:free`: 429 `model_cooldown` ("All credentials ... are cooling down"). It failed closed, with no paid fallback. Hypothesis, not checked: another session using the same gateway had used up that model's free quota.
- 2026-12-05 nemotron: 2 empty replies (reasoning consumed the budget), $0 each.

## Agents inventory, 12 Dec 2026 (mission 15.1)
What was actually used in the 12 Dec session, and how it went. Every result was checked in the main session before use.

| Agent / tool | Used for | Result |
|---|---|---|
| OmniRoute `gemini/gemini-3.5-flash-lite` via `free_agent.py` | second opinion on the album planner (`batch.plan_album`) | 1 reply, 16.8 s, cost 0, guard passed. Two points (one scale for the whole album can sound samey; a linear tempo ramp is mechanical). Recorded, not acted on: no listening evidence either way. 2 earlier calls failed closed because the gateway was still starting (`WinError 10061`), $0 |
| Claude Haiku subagents (2, read-only) | checking the 7 Dec distributor and voice-licence drafts against source pages | Results reviewed; claims that reached the `VERIFICATION-*` reports were re-checked by the main session |
| Built-in browser | playback acceptance runs 5-7 (48/48 starts and seeks), distributor and licence pages | Worked. The DistroKid help page is behind a Cloudflare bot check: not bypassed, left unverified |
| Firecrawl search/scrape | distributor and VoiceStudio source pages | Worked for most pages; contradictions recorded in the two `VERIFICATION-*-2026-12-12.md` files |
| `uvx ruff` | Python audit lint pass | Worked; ruff is not added to the project |

Not used: Workflow tool (rule), any route not in `config/free-model-registry.json`, any paid model.
Startup note: `omniroute.cmd` needs about 45 s before it accepts requests; a probe with a shorter timeout kills it (exit 143). Start it in the background, then call.
