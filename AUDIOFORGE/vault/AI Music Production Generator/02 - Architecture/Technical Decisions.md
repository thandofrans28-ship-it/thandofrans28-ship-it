# Technical Decisions
| # | Decision | Why | Date |
|---|---|---|---|
| 1 | Procedural synthesis is the production engine | R0, works offline on 8 GB RAM / no GPU, full provenance | 2026-12-04 |
| 2 | No neural music model installed (Engine E deferred) | MusicGen & YuE weights are NON-COMMERCIAL and need 16–24 GB GPU; ACE-Step weight licence and CPU feasibility UNVERIFIED (HF blocked) — see [[Music Generation Models]] | 2026-12-04 |
| 3 | In-house BS.1770 instead of pyloudnorm | one fewer dependency; verified against EBU reference | 2026-12-04 |
| 4 | No limiter on ambient/sleep/noise | avoids pumping; brief asks for restrained dynamics | 2026-12-04 |
| 5 | OmniRoute not called by code | README documents paid-tier fallback; no free-only mode — [[AI Agent Research]] | 2026-12-04 |
| 6 | No code copied from reference repos | algonoise has no licence; ambient-forge/noisebox LICENSE files not found | 2026-12-04 |
| 7 | Stdlib HTTP dashboard | no web framework dependency; CLI stays primary | 2026-12-04 |
| 8 | REAPER excluded | paid licence after evaluation → violates R0 | 2026-12-04 |
| 9 | Improvement score v2 adds a continuous transient-margin term | v1 measured +0.000 for a change that did alter the audio: the metric only saw gate flips | 2026-12-04 |
| 10 | Decision 2 revised: ACE-Step 1.5 is the only licence-compatible neural candidate (weights MIT per HF card). **Not downloaded yet.** Its lightest mode (2B turbo DiT, no LM, INT8 + full CPU offload) targets GPUs with 6 GB VRAM or less; CPU is supported but no speed is published (https://github.com/ace-step/ACE-Step-1.5/blob/main/docs/en/GPU_COMPATIBILITY.md, checked 2026-12-05). This laptop has 7.7 GB RAM and was measured at 0.2–0.7 GB free with commit at 20.8/31.7 GB. A multi-GB weight plus PyTorch download that would swap heavily is not justified without Thando's go-ahead. Test plan if approved: separate venv in `models/`, 2B turbo only, one 10 s clip, record wall time and peak RAM; integrate only if one clip takes under ~5 min and the machine stays usable | Master prompt: no large download before verifying feasibility; continuation prompt: explain storage and hardware first | 2026-12-05 |
| 11 | Dashboard hardened: Host allow-list (DNS rebinding), same-origin and JSON-only POSTs (CSRF), job ids restricted to `[A-Za-z0-9_-]{1,64}` (path traversal), no inline JS handlers built from data | Automated security review of the cloud code; any website could otherwise drive `127.0.0.1:8765` | 2026-12-05 |
| 12 | Underwater 25 Hz low cut promoted to the preset; thunder per-strike peak cap promoted via the improve loop (stable-3); music `air_db` added but kept at 0 | Measured gains for the first two; the third is a taste call for human listening ([[Experiment Log]]) | 2026-12-05 |
