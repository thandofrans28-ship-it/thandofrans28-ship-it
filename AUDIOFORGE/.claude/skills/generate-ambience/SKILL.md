---
name: generate-ambience
description: Produce an ambient, sleep or noise soundscape from a preset or custom layers, optionally as a seamless loop.
---
1. Presets: `python -c "from app.engines.presets import *; print(AMBIENT_PRESETS.keys(), SLEEP_PRESETS.keys(), NOISE_PRESETS.keys())"`.
2. Run `.venv/bin/python -m app.cli produce --engine <ambient|sleep|noise> --preset <name> --duration <s> [--loop]`, or write a brief JSON with a `layers` list and pass `--brief`.
3. Sleep content: use the sleep engine (restrained -30 LUFS profile, no thunder).
4. Report the QA line and the folder. Whale-like and bird-like layers are synthetic; keep that label.
