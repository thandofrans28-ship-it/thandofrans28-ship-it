# Current Status (2026-12-04)

- Engines working: music (10 styles), ambient (8 presets), sleep (3), noise (4), game SFX (10 assets).
- Tests: 62/62 pass. Settings: **stable-2**.
- Acceptance demo: 5/5 outputs passed QA and rights, all **AWAITING_HUMAN_APPROVAL** (none approved, none published):

| Output | Folder | LUFS / peak |
|---|---|---|
| Distant Horizon (cinematic music, 72 s) | `releases/accept-music-cinematic/` | −14.0 / −1.30 dBTP |
| Deep Underwater Soundscape 102000 (120 s) | `releases/accept-ambient-ocean/` | −23.0 / −6.18 |
| Sleep Brown Rain Night 103001 (180 s) | `releases/accept-sleep-rain/` | −30.0 / −14.79 |
| Brown Noise 104000 (60 s loop) | `releases/accept-noise-brown/` | −26.0 / −12.12 |
| Game audio pack (10 SFX) | `releases/accept-game-pack/` | −1.5 dBTP each |

- Extra: `dash-forest-morning` (45 s), produced through the dashboard job API.
- Built and run in a Linux cloud container, **not yet on the Windows laptop**.
- Spend: **R0**.
