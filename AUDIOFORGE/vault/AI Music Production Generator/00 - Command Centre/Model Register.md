---
tags: [audioforge, models]
updated: 2026-12-06
---

# Model Register

## Audio models in use

**None.** Every sound is procedural (see [[Instrument Library]]). No neural audio model has been
downloaded, accepted or run.

## Language-model routes in use

- Only the routes in `config/free-model-registry.json` with `verified_free: true` may be called. On
  2026-12-06 those are Gemini 3.5 Flash-Lite and Nemotron :free, via OmniRoute.
- They are used for research and review second opinions only. They are never a quality gate.
- Their claims are re-verified by the main session.
- They never receive private data, keys or voice audio.
- Benchmark: `reports/agent-benchmark-results.md`.
- Failures: `reports/agent-performance.md`.

## Claude sub-agents used in this project

- Sonnet research agents gathered the genre and open-source research. Their claims carry status labels.
  The main session re-checked the code licences through the GitHub API.
- Haiku agents may do bounded chores only. The main session reviews every result.

## Candidate audio models (not approved)

| Model | Weights licence | Laptop fit | Status |
|---|---|---|---|
| ACE-Step | apache-2.0 | GPU needed | TEST later on a GPU |
| DiffRhythm | Apache-2.0 | 8 GB VRAM | TEST later on a GPU |
| MusicGen | CC-BY-NC 4.0 | — | REJECTED |
| YuE | CC BY-NC 4.0 (conflict) | 24 GB VRAM | REJECTED |
| Stable Audio Open | community licence (gated) | CPU slow | MONITOR; gated licence needs approval |
| OmniVoice (VoiceStudio default) | CC-BY-NC | CPU slow | Owner decision; see [[Voice Research]] |

Related: [[Licensing Register]] · [[Approved Models]] · [[Music Generation Models]] · [[Model Performance]]
