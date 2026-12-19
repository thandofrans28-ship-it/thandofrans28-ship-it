---
tags: [audioforge, architecture, map]
updated: 2026-12-06
---

# System Map

The full component map with every path is the repository file `PROJECT_MAP.md`.

```
 Dashboard (127.0.0.1:8765)            CLI (python -m app.cli)
   studio page, persistent player        produce / longform / jobs / qa ...
        |  HTTP + Range (206)                   |
   server.py ── job queue ── render child process (below-normal priority)
        |                                       |
   library.py (real file facts)          pipeline.py / longform.py
   knowledge.py (vault graph)              theory.py → synth.py → analysis.py → master.py
   genres.py (support matrix)              rights.py → export.py → visuals.py
        |                                       |
   releases/<job>/  (git-ignored audio)   logs/jobs/  (shared job registry)
```

## Where to look

| Question | Note or file |
|---|---|
| What runs and what is broken | [[System Status]] |
| How music is made | [[Music Engine]], [[Instrument Library]], [[Genre Taxonomy]] |
| Hours-long audio | [[Long-form]] |
| Noise and ambient | [[Noise Generation]], [[Ambient Production]], [[Sleep Audio Production]] |
| Why it was built this way | [[Technical Decisions]], [[System Architecture]], [[Audio Pipeline]], [[Data Flow]] |
| What may be used | [[Licensing Register]], [[Model Register]] |
| Voice | [[Voice Research]] |
| Experiments and QA | [[Experiment Log]], [[Benchmark Results]], [[Quality Metrics]] |
| Running jobs on this laptop | [[Production Manual]] |
| Releasing and money | [[Release Checklist]], [[Commercial Strategy]], [[Eligibility and AI Disclosure 2026-12-06]] |
| Picking up the next session | [[Session Continuation]] |

Related: [[AudioForge Index]]
