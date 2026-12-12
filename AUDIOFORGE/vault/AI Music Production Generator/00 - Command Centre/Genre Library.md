---
tags: [audioforge, genres]
updated: 2026-12-06
---

# Genre Library

An honest map of what each style or mode does in code today. Back to [[AudioForge Index]].

A preset is not the same as genre support. A genre counts as supported only when its tempo, rhythm, harmony, instrumentation, arrangement, dynamics and mastering target are all genre-specific **and** a human has listened and agreed.

## Composer presets (`app/composers/theory.py` `PRESETS`)

| Preset | Defined in code | Human listening verdict |
|---|---|---|
| ambient | tempo, scales, voicing, drum kit | demo-1 awaiting approval |
| cinematic | tempo 70–92, minor / harmonic minor / dorian, sparse kit | demo-2 awaiting approval |
| electronic | tempo 118–128, four-on-the-floor kit | demo-3 awaiting approval |
| chill | swing, chill kit | none yet |
| lofi | lofi kit, swing | none yet |
| atmospheric | tempo 64–80, sevenths | none yet |
| focus | used by study and work | none yet |
| background | tempo 88–104, major / mixolydian | none yet |
| game | game kit, loopable | demo-4 awaiting approval |
| amapiano | log-drum-style kit pattern | none yet. Needs a listener who knows the genre |

## Long-form modes (`app/core/longform.py` `MODES`)

| Mode | Styles drawn from | Demo |
|---|---|---|
| sleep | ambient, atmospheric; tempo 52–60, quiet melody | 8 h demo, awaiting approval |
| study | focus, lofi, ambient | 30 min demo |
| work | focus, background, chill | 60 min demo |
| dining | chill, background, lofi | 60 min demo |

## Engines outside the composer

- **ambient** and **sleep** presets: `app/engines/presets.py`.
- **noise**: white, pink and brown noise.
- **game**: SFX packs and loops.

All of these are synthetic and labelled as synthetic.

## Requested but not built

These genres were requested and have no genre-specific implementation:

- house, techno, trance;
- drum and bass, synthwave;
- hip-hop instrumentals, jazz-inspired;
- orchestral, classical-inspired, acoustic-inspired;
- minimalist, experimental, film.

These modes were also requested and do not exist: reading, meditation, relaxation, gaming, exercise, creative work.

Each one needs its own rhythm, harmony and instrument work, and a listening check. Adding a preset name alone would not count.
