# Failed Experiments
| Date | What | Result | Lesson |
|---|---|---|---|
| 2026-12-04 | Fade regions included in silence/rise gates | every faded track "failed" | exclude deliberate fades from gates |
| 2026-12-04 | Limiter boxcar with zero padding | short SFX landed at -7 dBTP instead of -1.5 | edge-pad |
| 2026-12-04 | Seeding by `hash(asset)` | not reproducible across runs (Python hash salt) | use crc32 |
| 2026-12-04 | Same seed across styles | identical title/key/progression in every style | mix the style into the seed |
| 2026-12-04 | Improvement score v1 | +0.000 for a real audio change | add a continuous margin term |
