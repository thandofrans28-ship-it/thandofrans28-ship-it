---
tags: [audioforge, licences, rights]
updated: 2026-12-06
---

# Licensing Register

The binding registers are files in the repository. A note can drift; the files are what the code checks.

| Register | File | Rule |
|---|---|---|
| Dependencies | `config/dependency-register.json` | Every Python and system dependency, with its licence. UNVERIFIED means blocked. |
| Assets | `config/asset-registry.json` | Every external file needs its licence, source URL, date and classification before use. Only APPROVED files may be used. |
| Free model routes | `config/free-model-registry.json` | Only routes with `verified_free: true` may be called. They give second opinions and are never a gate. |

## What AudioForge ships today

- Only original procedural audio from its own code.
- Dependencies: NumPy, SciPy, soundfile, mido, FFmpeg (optional). Their licences are in the dependency
  register.
- No samples, no external models, no voice.

## Candidates and their status

See [[Open Source Research 2026-12-06]] for the full table. Code licences were re-checked through the
GitHub API on 2026-12-06.

- **Copyleft. Local tools only, never shipped inside a product:**
  - GPL-3.0: pedalboard, Matchering, Surge XT;
  - AGPL-3.0: Essentia, VoiceStudio.
- **Non-commercial weights. Rejected for releases:** MusicGen/AudioCraft, YuE, madmom models,
  VoiceStudio's default OmniVoice weights.
- **Licence unknown. Blocked:** GeneralUser GS, Demucs weights, RVC, GPT-SoVITS and CosyVoice weights,
  the XTTS CPML text, Stable Audio Open (gated).

## Rules

- Permission to download is not permission to use commercially.
- A code licence, a weight licence and output terms are three different things.
- Never claim output is copyright-free or monetisable.
- Gated model licences are accepted only with Thando's approval.

Related: [[Model Register]] · [[Approved Tools]] · [[Approved Models]] · [[Restricted Assets]] · [[Asset Provenance]] · [[Attribution Register]]
