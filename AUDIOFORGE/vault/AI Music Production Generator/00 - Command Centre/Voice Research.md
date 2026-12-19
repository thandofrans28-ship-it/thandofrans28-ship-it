---
tags: [audioforge, voice, research, privacy]
updated: 2026-12-06
---

# Voice Research

Full audit: `reports/voice-repo-audit-2026-12-06.md`.

## The local voice repository

- Path: `C:\dev\_later\free-repos\VoiceStudio`. Remote: `debpalash/VoiceStudio`, commit `18cd8c3` of
  2026-10-27.
- It is **not installed**: no venv, no node_modules. Nothing was run.

| Layer | Licence |
|---|---|
| App code | AGPL-3.0 |
| `omnivoice/` package | Apache-2.0 |
| Default OmniVoice weights | **CC-BY-NC**, so non-commercial |
| Audio tokenizer | Separate Higgs Audio 2 and Llama terms, not reviewed |

- Hardware: it works on CPU, slowly, and needs about 5 GB of disk for CPU PyTorch.
- Risks:
  - The documented installer is pipe-to-shell. Do not use it.
  - Paid-API keys are optional and must stay unset (R0).
  - Telemetry is present. Decline analytics at first run.

## Privacy rules (in force)

- Voice samples, references and voice models stay on the laptop.
- They go in `AUDIOFORGE/voice-data/`, which is git-ignored and tested with `git check-ignore`.
- Never send them to OmniRoute, free online agents or any third party.
- Nothing is recorded, trained or uploaded unless Thando starts it.
- Use only Thando's own voice, or a voice with written consent. No artist imitation.

## Other voice options

See [[Open Source Research 2026-12-06]].

- OpenVoice (MIT code and weights, "free for commercial use") has the clearest licence.
- Applio is MIT.
- RVC, GPT-SoVITS (canonical repository: `bilibili/GPT-SoVITS`) and CosyVoice have no stated weight
  licence.

## Decisions waiting for Thando

1. Install VoiceStudio at all?
2. If yes, accept non-commercial default weights, or choose a model with a commercial licence first?

Related: [[Licensing Register]] · [[Model Register]] · [[AudioForge Index]]
