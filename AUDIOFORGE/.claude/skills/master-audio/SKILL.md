---
name: master-audio
description: Master an existing WAV with a content profile and report before/after.
---
1. Profiles live in `config/mastering-profiles.json` (sleep, ambient, noise, music, game_sfx, game_loop).
2. `.venv/bin/python -c "from app.mastering.master import master; print(master(__import__(\"pathlib\").Path(\"in.wav\"), __import__(\"pathlib\").Path(\"out.wav\"), \"<profile>\"))"`
3. Then run the quality-check skill on out.wav. Never pick a profile only to pass a gate.
