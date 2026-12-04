# Audio Pipeline
1. Render: float32 WAV, 5 s chunks (ambient) or in memory (music ≤ 15 min, game).
2. Master (two-pass): measure BS.1770 integrated loudness, then apply gain to the profile target.
   - Music and game: look-ahead true-peak limiter (4× oversampled detection, 5 ms look-ahead, 120 ms release).
   - Ambient, sleep and noise: **no limiter**. Gain is reduced if needed so true peak stays under the ceiling (restrained dynamics; no pumping).
   - DC removed.
3. Analyse: peak, true peak (4× resample), integrated LUFS (gated), LRA proxy, RMS, DC, silence fraction (deliberate fades excluded), leading/trailing silence, max rise per 100 ms, clicks (>6 kHz spike vs local RMS), L/R balance and correlation, sample-rate and duration checks, loop-join continuity.
4. Gate per profile → pass, failures, warnings. A failure blocks release.

Loudness verified against EBU Tech 3341 case 1 (stereo 1 kHz at -23 dBFS reads -23.0 LUFS; test-pinned at 44.1 and 48 kHz).
Profiles: [[Quality Metrics]].
