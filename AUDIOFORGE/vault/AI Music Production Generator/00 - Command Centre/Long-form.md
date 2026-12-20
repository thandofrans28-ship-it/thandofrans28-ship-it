---
tags: [audioforge, longform]
updated: 2026-12-06
---

# Long-form

`app/core/longform.py` makes hours of sleep, study, work or dining music. It streams the audio to a
24-bit FLAC, one movement at a time.

- It never loops a short file. Every movement is a fresh composition.
- Joins between movements are equal-power crossfades.
- Each movement is levelled to the mode's loudness target.

| Mode | Styles | Movement | Crossfade | Profile | Drops | Preset lengths (min) |
|---|---|---|---|---|---|---|
| sleep | ambient, atmospheric | 150–200 s | 30 s | sleep | drums, arp; 30 % of the melody kept | 30–600 |
| study | focus, lofi, ambient | 150–200 s | 10 s | background | arp; 60 % of the melody kept | 30–360 |
| work | focus, background, chill | 150–200 s | 8 s | background | — | 30–360 |
| dining | chill, background, lofi | 150–200 s | 8 s | background | — | 15–120 |

## Options

- **Beds:** `brown`, `pink`, `white`, `soft_pink`, `sleep_brown_rain`, `sleep_ocean_drone`,
  `sleep_soft_wind`. One continuous texture plays under every movement, 8 LU below the music.
- **Harmony experiments:** `fresh` (the default) and the `carry` and `hold_*` variants. Results are in
  [[Experiment Log]] and `reports/experiments/consolidated-report-2026-12-06.md`.
- **Candidates, not promoted:**
  - `hold_bsection` with width glide, for work, dining and study;
  - `fresh`, for sleep.
- **Blind listening pack:** `benchmarks/runs/listening-pack-2026-12-06/`. It waits for Thando's scores.

## Verified on 2026-12-06

- **Playback.**
  - 8 h, 30 min and 60 min releases start in 0.1–0.4 s in the dashboard.
  - A seek to any hour takes under 0.1 s.
  - Details: `reports/playback-acceptance-2026-12-06.md`.
- **Cancel.**
  - Before the fix, a cancel took 1 min 53 s, because the flag was only read between movements.
  - Now the render polls the flag before every note. A live cancel took effect in 0.5 s.
  - The record shows `cancelled`. The manifest shows `CANCELLED`, `release_ready: false`.
- **Render cost.** A 200 s study movement renders in about 136 s on this laptop.

Related: [[Music Engine]] · [[Sleep Audio Production]] · [[Noise Generation]] · [[System Status]]
