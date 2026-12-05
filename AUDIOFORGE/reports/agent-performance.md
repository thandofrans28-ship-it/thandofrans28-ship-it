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

## Free-tier failures
None recorded: no free-tier route was called.
