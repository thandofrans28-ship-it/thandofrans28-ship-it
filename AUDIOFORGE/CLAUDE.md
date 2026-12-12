# AUDIOFORGE

Local-first procedural audio generator: music, ambient, sleep, noise, game audio.
Python 3.11+, NumPy/SciPy/soundfile/mido. FFmpeg optional (MP3, video).

## Commands
```bash
.venv/bin/python -m pytest                         # whole suite (~35 s Linux cloud, ~220 s Thando's laptop)
.venv/bin/python -m app.audio.audio_audit FILE...  # deep audit of any WAV/MP3 -> reports/audio-audit
.venv/bin/python scripts/run_experiment.py benchmarks/experiments/X.json   # controlled A/B
.venv/bin/python -m app.integrations.free_agent "question"   # verified-free OmniRoute model, fail-closed; verify its claims
.venv/bin/python -m app.cli produce --engine ambient --preset rain_night --duration 60
.venv/bin/python -m app.cli demo                   # five acceptance outputs
.venv/bin/python -m app.cli improve --cycles 1     # bounded experiment
.venv/bin/python -m app.cli status                 # zero-cost + health
```
Windows: `.\run.ps1 [-Mode dashboard|demo|produce|improve|test|status]`, `.\stop.ps1`; the venv
python is `.venv\Scripts\python.exe`. Build the venv with Python 3.11–3.13, never the default `py`
on Thando's laptop (a 3.15 alpha). The laptop has no discrete GPU and 7.7 GB RAM.

## Rules that never bend
- R0 extra spend. No paid API, paid model, paid fallback. OmniRoute auto-combos can
  fall back to paid tiers (README), so only routes in `config/free-model-registry.json`
  with `verified_free: true` may be called (2026-12-06: Gemini 3.5 Flash-Lite and Nemotron :free;
  second opinions only, never a gate).
- Every external asset must be in `config/asset-registry.json` as APPROVED before use;
  every dependency in `config/dependency-register.json`. UNVERIFIED = blocked.
- Synthetic sounds are labelled synthetic (whale-like, bird-like). No artist imitation,
  no copyrighted lyrics or samples.
- Nothing is uploaded or published. Releases stop at AWAITING_HUMAN_APPROVAL.
- The improvement loop may only change `tunable` keys in `config/improvement-policy.json`.
  Never let it edit gates, profiles, rights rules or the policy.

## Layout
`app/engines` ambient/noise/game · `app/composers` music theory + synth ·
`app/audio/analysis.py` QA · `app/mastering` profiles + gates · `app/core/pipeline.py`
orchestration · `app/core/improve.py` experiments · `app/dashboard` local UI.
Research and decisions: `vault/AI Music Production Generator/`.

## Working here
- Change a loudness target or gate in `config/mastering-profiles.json`, with its source.
- A change to `analysis.py` or `master.py` needs a test that pins the number.
- Generated audio, releases and benchmark runs are git-ignored; never commit them.
