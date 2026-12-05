# Next Actions

1. **You:** listen to the 5 demo outputs in `AUDIOFORGE/releases/accept-*`, then approve or reject each one (`.\.venv\Scripts\python.exe -m app.cli approve JOB --reason "..."`) with a 1–5 rating.
2. **You:** compare `releases/exp-uw-A-dark` with `releases/exp-uw-B-detailed`. Say which one sounds better; that decides whether `detail` becomes the underwater default.
3. **You:** pick the Obsidian vault for this folder: `C:\Users\thand\Obsidian\ThandoVault\40-Projects\` (named in your CLAUDE.md) or `OneDrive\Documents\Obsidian Vault` (the one the Obsidian app opens).
4. **You:** for each OmniRoute provider you believe is free, confirm on its billing page that no card or paid key is attached. Only after that can a route be registered.
5. **You:** compare `releases/exp-music-air0` with `releases/exp-music-air6` (+6 dB air shelf). If the brighter one is better, set `music.air_db` in `config/stable.json`. The next code step after that is the lead voice's 4f+800 Hz lowpass.
6. **You:** decide on ACE-Step 1.5 (MIT weights, the only licence-compatible neural model). It's a multi-GB download and would swap heavily on 7.7 GB RAM; test plan in [[Technical Decisions]] #10.
7. **You:** distributor. CD Baby refuses this content and TuneCore refuses 100 % AI works; DistroKid accepts with rules ([[Release Checklist]]).
8. Remaining UNVERIFIED research: about 27 items across notes (model CPU speeds, some DSP safety figures, YouTube loudness, which has no official page).
