# Quality Metrics
Per profile, from `config/mastering-profiles.json`:
| Profile | Target | Ceiling | Limiter | Key gates | Source status |
|---|---|---|---|---|---|
| sleep | -30 LUFS ±1 | -3 dBTP | no | rise ≤ 6 dB/100 ms, 0 clicks | project choice |
| ambient | -23 LUFS ±1 | -1 dBTP | no | rise ≤ 10 dB/100 ms, 0 clicks (unless fire/rain) | EBU R128, UNVERIFIED here |
| noise | -26 LUFS ±1 | -3 dBTP | no | rise ≤ 4 | project choice |
| music | -14 LUFS ±1.5 (soft) | -1 dBTP | yes | clipping, DC, balance | Spotify reference, UNVERIFIED here |
| game_sfx | peak -1.5 dBTP | -1 dBTP | yes | clipping, DC | project choice |
| game_loop | -20 LUFS | -1 dBTP | yes | loop join | project choice |
Candidate score = 100 − 25/failure − 4/warning − 2×|LUFS error| − 0.5/click − transient-margin term (v2) + 10×novelty (vs earlier releases, capped at 1.5) + music repetition term.
These measure technical cleanliness only. They do not measure musical value.
