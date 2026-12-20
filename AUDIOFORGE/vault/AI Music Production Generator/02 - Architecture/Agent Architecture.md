# Agent Architecture
| Agent | Where | Role | Can reject? |
|---|---|---|---|
| Main Claude Code session | — | architect, implementer, reconciles agent findings | — |
| audio-researcher (Sonnet) | `.claude/agents/` | primary-source research into this vault | no |
| rights-auditor (Sonnet, read-only) | `.claude/agents/` | independent licence/provenance review | **yes** |
| qa-reviewer (Sonnet) | `.claude/agents/` | code and QA-report review; runs tests | **yes** |
| OmniRoute free agents | laptop | intended for research/review | **not in use**: no verified free-only route ([[AI Agent Research]]) |

Deterministic checks are code, not agents: quality gates, rights audit, guard hook (`scripts/guard.py` blocks paid-API hosts, publishing and OmniRoute auto-routing).
Skills (`.claude/skills/`): generate-music, generate-ambience, master-audio, quality-check, rights-audit, improve-generator, prepare-release, research-audio. Each maps to a working CLI command.
Note: `AUDIOFORGE/.claude` loads when Claude Code is opened **inside** the AUDIOFORGE folder.
