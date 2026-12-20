---
tags: [audioforge, manual]
updated: 2026-12-06
---

# Production Manual

How to produce audio with AudioForge on the laptop. Back to [[AudioForge Index]].

Run everything from `C:\dev\thandofrans28-ship-it\AUDIOFORGE` with the venv Python, `.venv\Scripts\python.exe`.

## Rules for this laptop

The laptop has an i5-1135G7, 7.7 GB RAM and no discrete GPU.

- **One heavy render at a time.** On 2026-12-06, two parallel 20-min renders left only 0.8 GB RAM free.
- Light work can run beside a render: research, documentation, analysis scripts.
- Check memory before starting a render: `python -m app.cli jobs` shows memory headroom, free physical RAM, disk and every running job.
  - Renders start only with ≥ 3 GB headroom (twice the 1.57 GB peak measured on 2026-12-06), and never beside another render.
  - Low physical RAM (0.7–0.9 GB is normal here) only slows renders through paging.
- Generated audio is git-ignored. It is **not backed up** anywhere else yet.

## Commands

| Goal | Command | Output |
|---|---|---|
| One track (music, ambient, sleep, noise, game) | `python -m app.cli produce --engine music --style cinematic --duration 120` | `releases/<job>/` |
| Long-form mode piece | `python -m app.cli longform --mode sleep --minutes 480 --seed 1` (options `--timbre v2`, `--bed brown`, `--no-mp3`) | `releases/longform-*/` FLAC (+ MP3) |
| QA any WAV/FLAC | `python -m app.cli qa FILE --profile ambient` | printed report |
| Deep audit | `python -m app.audio.audio_audit FILE` | `reports/audio-audit/` |
| Five acceptance demos | `python -m app.cli demo` | `releases/demo-*` |
| List releases | `python -m app.cli list` | printed |
| Zero-cost and health report | `python -m app.cli status` | printed |
| Dashboard | `python -m app.cli dashboard` → <http://127.0.0.1:8765> | — |
| Harmony / width A/B | `python scripts/transition_ab.py MODE MINUTES VARIANTS SEEDS` | `benchmarks/runs/transition-ab/`, `reports/experiments/` |
| Variety metrics | `python scripts/variety_probe.py RELEASE_DIR...` | JSON lines |
| Stereo width metrics | `python scripts/width_probe.py RELEASE_DIR...` | JSON lines |
| Vault check / sync | `python scripts/vault_check.py [--sync]` | `VAULT OK` or a list of problems |
| Free-model second opinion | `python -m app.integrations.free_agent --file F "question"` | verified-free route only, cost 0 |
| Tests | `python -m pytest` (~4 min on the laptop) | — |

## Every release package

- master FLAC, MP3 and loop or preview files where relevant;
- `manifest.json` (seed, settings, every movement for long-form);
- `audit.json` (loudness, true peak, gates);
- rights audit.

The status stops at `AWAITING_HUMAN_APPROVAL`. Nothing is uploaded.

## What is not in the CLI yet

- **Harmony variants and width glide:** experiment-only (`transition_ab.py`). The defaults stay v1 / fresh / no glide until Thando listens and approves.
- **Album or batch generation, artwork and distributor-ready metadata:** not built. See [[Commercial Strategy]].
