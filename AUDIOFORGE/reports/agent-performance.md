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

## Free-tier failures
None recorded: no free-tier route was called.
