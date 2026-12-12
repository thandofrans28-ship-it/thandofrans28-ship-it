---
tags: [audioforge, models, performance]
updated: 2026-12-06
---

# Model Performance

**Audio models:** none are in use. AudioForge's sound is procedural, so there is no neural audio model to
measure. The candidates are listed in [[Model Register]].

**Render performance** of the procedural engine on this laptop (i5-1135G7, 7.7 GB RAM, no GPU),
measured 2026-12-06:

| Work | Time | Note |
|---|---|---|
| One 200 s study movement | 136 s | Profiled: 102 s is additive synthesis of pad notes. |
| 20 min long-form (earlier runs) | about 224 s | About ×5–6.5 faster than real time; peak RAM about 1.4 GB. |
| 60 s music track, 2 candidates | about 1.5–2 min | Genre demo runs, 2026-12-06. |

**Language-model routes** (second opinions only):

- Scores: `reports/agent-benchmark-results.md`.
- Failures: `reports/agent-performance.md`.

Related: [[Quality Metrics]] · [[Benchmark Results]] · [[Instrument Library]]
