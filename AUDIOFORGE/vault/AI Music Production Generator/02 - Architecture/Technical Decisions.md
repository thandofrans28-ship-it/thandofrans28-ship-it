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
