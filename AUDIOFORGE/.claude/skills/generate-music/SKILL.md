---
name: generate-music
description: Compose and produce an original procedural music track (styles: ambient, cinematic, electronic, chill, lofi, atmospheric, focus, background, game, amapiano).
---
1. Pick a style and duration from the request; choose an unused seed (`python -m app.cli list`).
2. Run `.venv/bin/python -m app.cli produce --engine music --style <style> --duration <s> --seed <n> --variations 3`.
3. Report title, key, tempo, progression (from `releases/<job>/manifest.json` generation_settings), QA line and the release folder. Exit code 2 means QA failed: report the failures, do not retry endlessly.
4. Never imitate a named artist. MIDI and stems are in the release folder for DAW finishing.
