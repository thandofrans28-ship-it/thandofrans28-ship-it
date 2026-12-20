# AUDIOFORGE

A local-first, zero-additional-cost generator for original **music, ambient soundscapes, sleep audio, white/pink/brown noise and game audio**. Every sound is synthesised from a numeric seed: there are no samples, no recordings and no AI audio models. Each output is mastered per content type and checked by technical QA. It is then packaged with artwork, video, metadata and a rights/provenance record, and stops at **human approval**. Nothing is ever uploaded.

> Passing QA means the file is technically clean. It does not mean the music is good, copyright-free, or monetisable. A person listens and decides.

## Quick start

**Windows (PowerShell)**
```powershell
cd AUDIOFORGE
.\run.ps1 -Mode test        # first run creates .venv and installs 4 pinned packages
.\run.ps1 -Mode demo        # produces the five acceptance outputs into releases\
.\run.ps1                   # dashboard at http://127.0.0.1:8765
.\stop.ps1                  # stops the dashboard and any running job
```

**Linux / macOS**
```bash
cd AUDIOFORGE
./run.sh test && ./run.sh demo && ./run.sh      # ./stop.sh to stop
```

FFmpeg is optional. Without it you still get WAV, MIDI, stems, artwork and QA; MP3 and video are skipped, with a warning.

## One-command generation
```bash
python -m app.cli produce --engine ambient --preset ocean_shore --duration 600 --seed 7
python -m app.cli produce --engine sleep   --preset sleep_brown_rain --duration 3600
python -m app.cli produce --engine noise   --preset brown --duration 1800 --loop
python -m app.cli produce --engine music   --style lofi --duration 150 --seed 3 --variations 4
python -m app.cli produce --engine game    --seed 5
python -m app.cli produce --brief my-brief.json          # full control, incl. custom layers
```
(On Windows, use `.venv\Scripts\python` in place of `python`, or use `.\run.ps1 -Mode produce ...`.)

Exit code 0 means release-ready. Exit code 2 means QA or the rights audit blocked it (the reasons are in the output).

### Brief format
```json
{"engine": "ambient", "title": "Harbour at Night", "duration": 900, "seed": 42, "variations": 3, "loop": false,
 "layers": [{"type": "rain", "gain_db": -5, "density": 0.6, "brightness": 0.4},
            {"type": "ocean", "gain_db": -8, "movement": 0.4},
            {"type": "drone", "gain_db": -24, "movement": 0.1}]}
```
Layer types: `noise` (with `color` white/pink/brown, `low_hz`, `high_hz`), `rain`, `wind`, `ocean`, `underwater`, `whale` (**synthetic**), `forest` (**synthetic** birds), `fire`, `thunder`, `drone`/`space`.
Every layer takes `gain_db, intensity, density, brightness, modulation, movement, width` (0–1).
Music styles: ambient, cinematic, electronic, chill, lofi, atmospheric, focus, background, game, amapiano.

## Other commands
| Command | What it does |
|---|---|
| `python -m app.cli qa FILE --profile ambient` | technical QA of any WAV |
| `python -m app.cli list` | release packages and their status |
| `python -m app.cli approve JOB --reason "..."` / `reject` | human decision (approval refused if QA/rights failed) |
| `python -m app.cli improve --cycles 1` | one bounded experiment (see below) |
| `python -m app.cli status` | zero-cost report + system health |
| `python -m app.cli dashboard` / `stop` | local UI on 127.0.0.1 |

## What a release folder contains
`<title>.wav` (24-bit, RIFF-tagged) · `.mp3` · `.mp4` (audio-reactive, seed-chosen style) · `artwork.png` · `thumbnail.png` · `spectrogram.png` · `qa.json` · `rights.json` · `provenance.json` (seed, settings, software versions, git commit, SHA-256 of every file) · `manifest.json` · music adds `.mid` and `stems/`.

## Mastering profiles
`config/mastering-profiles.json`: sleep −30 LUFS / −3 dBTP, ambient −23 / −1, noise −26 / −3, music −14 / −1 (limiter), game_sfx peak −1.5 dBTP, game_loop −20. Each target names its source. Where that source could not be read this session, the target is marked UNVERIFIED.

## Self-improvement (bounded)
`improve` tests **one** change from `config/improvement-policy.json` per cycle, on fixed benchmark briefs (same seeds). A change is promoted only if the score improves by at least 0.5 with no drop in pass rate **and** the held-out briefs do not regress. Previous stable configs are kept in `config/history/`. The hard cap is 10 cycles plus a time budget. The loop cannot touch gates, profiles, rights rules or its own policy. History: `reports/improvement-history.md`.

## Zero-cost and rights
- Runtime dependencies: numpy, scipy, soundfile, mido (BSD/MIT; libsndfile LGPL). See `config/dependency-register.json`.
- No network at runtime. No OmniRoute calls: its README documents fallback to paid tiers and no free-only mode (`reports/omniroute-capability-audit.md`).
- External assets must be registered in `config/asset-registry.json`, or the release is blocked.
- Neural models (ACE-Step, MusicGen, Stable Audio Open, YuE) are evaluated but **not installed**; see `reports/environment-audit.md`.

## Tests
`python -m pytest`: 62 tests covering loudness (EBU Tech 3341 reference), noise spectral slopes, every layer, style and game asset, the limiter ceiling, loop continuity, click/clip/DC/silence detection, MIDI round-trip, rights blocking, reproducibility, failure recovery, bounded retries, improvement caps and the dashboard endpoints.

## Project layout
```
app/      engines (ambient/noise/game) · composers (music) · audio (QA) · mastering · visualisation
          export · core (pipeline, rights, improve, io, dsp) · dashboard · integrations · cli.py
config/   stable.json · mastering-profiles.json · improvement-policy.json · registries
benchmarks/ briefs/ heldout/ acceptance.json benchmark-results.json
reports/  environment audit, OmniRoute audit, agent performance, test results, improvement history
vault/    Obsidian-ready knowledge base ("AI Music Production Generator/")
.claude/  agents, skills, rules, guard hook (load when Claude Code is opened in this folder)
```

## Known limitations
See `reports/limitations.md`.
