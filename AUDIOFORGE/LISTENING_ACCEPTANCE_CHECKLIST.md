# AudioForge — Human Listening & Mastering Acceptance Checklist

> **Purpose:** Automated DSP gates (`dsp_audit.py`, `test_longform.py`, `test_audio_audit.py`) verify numerical loudness (`LUFS-I`), true-peak ceiling (`dBTP`), stereo correlation, crest factor, spectral balance, and click-free sample continuity at movement boundaries. **Automated DSP metrics NEVER substitute for human listening sign-off** before commercial YouTube upload, streaming distribution, or sample-pack release.

---

## 1. Automated Gate Prerequisite (Must Pass Before Human Listening)

Run inside `C:\Dev\thandofrans28-ship-it\AUDIOFORGE`:

```powershell
.\.venv\Scripts\python.exe -m pytest --tb=short -q
py -3.12 C:\Dev\thandofrans28-ship-it\AUDIOFORGE\dsp_audit.py
```

Required objective bounds:
- Integrated loudness: within genre target window (e.g., `-14.0 ± 1.5 LUFS` for YouTube/streaming masters; `-20` to `-14 LUFS` for ambient/focus beds).
- True peak (`4x` oversampled): `<= -1.0 dBTP` (`0` inter-sample clipping).
- Stereo correlation: `>= +0.20` (mono-compatible on phone speakers).
- Crest factor: `>= 7.5 dB` (not brick-walled or lifelessly crushed).
- Boundary continuity: `0` clicks/DC jumps across `longform.py` equal-power movement crossfades.

---

## 2. Human Listening Environment Requirements

Listen on **at least two** playback systems before marking a render `PRODUCTION RELEASED — APPROVED`:
1. **Closed-back studio headphones or nearfield monitors** (check sub-bass `30–80 Hz`, stereo imaging, reverb tails, transient click artifacts).
2. **Phone speaker / mono laptop speaker** (check mono translation, log-drum punch at `70–150 Hz`, hi-hat/shaker harshness at `5–10 kHz`).

---

## 3. Genre-Specific Perceptual Rubric

### A. Afro House / Afro-Tech / Amapiano-Adjacent Grooves
- [ ] **Kick & Sub Relationship:** Kick punch (`55–90 Hz`) and sub/log-drum fundamental sit cleanly without phase cancellation or muddy low-mid build-up (`180–320 Hz`).
- [ ] **Percussion Pocket & Swing:** Shakers, rimshots, congas, and off-beat hats carry authentic polyrhythmic groove rather than rigid robotic quantization.
- [ ] **Harmonic & Pad Warmth:** Minor-7th / Dorian chord voicings feel lush and atmospheric without masking percussion transients.
- [ ] **Arrangement Arc:** Intro, breakdown, tension build, and drop transitions feel intentional every 8–16 bars (no static loop fatigue).

### B. Deep House / Focus / Ambient Longform (`longform.py`)
- [ ] **Movement Crossfades (`crossfade_s`):** Listen specifically across every movement timestamp (`M1 -> M2`, `M2 -> M3`, etc.) — harmonic key modulation (circle-of-fifths walk) and rhythmic density shifts feel organic with zero audible pops, tempo lurches, or reverb cutoffs.
- [ ] **Ambient Bed Balance:** Pink/vinyl/rain texture beds sit subtly beneath musical elements (`-28` to `-22 dBFS`) and never sound like broadband white-noise hiss during quiet breakdowns.
- [ ] **30–60 Minute Ear Fatigue Check:** Spot-check `00:00`, `10:00`, `25:00`, `45:00`, and final fade-out (`last 15s`) for high-frequency ear fatigue (`2.5–6 kHz`).

### C. Voice Studio Narration & YouTube Mix
- [ ] **Intelligibility & Prosody:** Spoken narration is clear, natural in pacing, free of robotic syllable clipping, and pronounced accurately on proper nouns / South African terms.
- [ ] **Ducking & Headroom:** Background music sits `12–18 dB` below voice RMS so every word is effortless to understand on mobile speakers without captions.

---

## 4. Sign-Off Record Template

| Render / Episode File | SHA-256 (First 12) | Duration | LUFS-I / dBTP | Headphones Pass | Phone Mono Pass | Listener | Date | Verdict |
|---|---|---|---|---|---|---|---|---|
| `afro_house_showcase_92s.wav` | *(record hash)* | `92.0s` | `-13.8 LUFS` / `-1.0 dBTP` | `[ ]` | `[ ]` | Thando | `YYYY-MM-DD` | `PENDING_HUMAN_LISTEN` |
| `ep01_v2_final.mp4` (audio track) | *(record hash)* | `54.7s` | `-14.2 LUFS` / `-1.2 dBTP` | `[ ]` | `[ ]` | Thando | `YYYY-MM-DD` | `PENDING_HUMAN_LISTEN` |
