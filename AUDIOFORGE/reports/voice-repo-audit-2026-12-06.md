# Voice repository audit — 2026-12-06

## How it was found

Only folders where projects or downloads are kept were searched:

- `C:\dev` (including `_archive` and `_later`)
- the home folder (top levels)
- Downloads, Desktop and Documents (local and OneDrive)
- `C:\tools`

Two passes, both to depth 4:

1. Folder names matching known voice-cloning projects: RVC, so-vits, OpenVoice, XTTS/Coqui, Applio,
   Seed-VC, GPT-SoVITS, Fish-Speech, StyleTTS, Tortoise, Bark, F5-TTS, CosyVoice, Chatterbox, Kokoro.
2. The `origin` remote of every git repository (66 repositories), plus a keyword check of each README.

Shell history, credentials and unrelated private folders were not opened.

**Result: one voice repository.**

| Field | Value |
|---|---|
| Path | `C:\dev\_later\free-repos\VoiceStudio` |
| Remote | `https://github.com/debpalash/VoiceStudio.git` |
| Local commit | `18cd8c3`, 2026-10-27 |
| Size | 4 548 files, 90 MB working tree, 49 MB git pack (from the existing `inspect_report.json` and `git count-objects`) |
| Installed? | **No.** No `.venv`, no `node_modules`. Nothing was installed or run in this audit. |

## What it is (from its README and LICENSE-NOTICE; not run)

- It is a desktop and web application: Electron frontend, FastAPI backend, optional mobile builds.
- Features: voice cloning, voice design, video dubbing, dictation, transcription, audiobooks.
- It also has a local API and an MCP server.
- Default engine: `k2-fsa/OmniVoice`. Other engines are optional downloads.

## Licences: three layers, and they differ

| Layer | Licence | Meaning for AUDIOFORGE |
|---|---|---|
| VoiceStudio application code | **AGPL-3.0-only** | Free to use. If a modified version is offered to others over a network, its full source must be offered too. AUDIOFORGE's own code is not affected as long as VoiceStudio stays a separate program. |
| Bundled `omnivoice/` package | Apache-2.0 | Permissive. |
| Default OmniVoice **model weights** | **CC-BY-NC** (per its model card, as quoted in LICENSE-NOTICE) | **Non-commercial only.** Speech made with these weights may not be used in anything sold or monetised. |
| Audio tokenizer | Separate Boson Higgs Audio 2 and Meta Llama community terms | Not reviewed. Blocked until read at source. |

VoiceStudio's own notice says it asserts no commercial clearance for any model. Under the AUDIOFORGE
rights rule, every model stays **UNVERIFIED and blocked** until its licence is read at the source and
recorded in `config/dependency-register.json`.

## Hardware (from the README; not measured)

- NVIDIA GPU: CUDA acceleration.
- No dedicated GPU: "fully usable on the CPU, slower". Setup installs the CPU build of PyTorch, which
  needs about 5 GB of free disk.
- This laptop has no discrete GPU and 7.7 GB of RAM. Expect slow CPU-only generation. Load PyTorch only
  when no render is running (one heavy job at a time).

## Risks found in the files

- The documented installer is pipe-to-shell (`irm https://voicestudio.sh/install.ps1 | iex`). **Do not
  use it.** If the owner decides to install, build from this checked-out source after reading
  `scripts/install.ps1`.
- Optional integrations name `ELEVENLABS_API_KEY`, `OPENAI_API_KEY`, `GEMINI_API_KEY`, `GROQ_API_KEY`,
  `ANTHROPIC_API_KEY`, `HF_TOKEN`.
  - Those are paid or remote services. Under the R0 rule, leave every key unset.
  - Never route voice audio to those services, to OmniRoute or to a free online agent.
- Telemetry libraries are present (PostHog, Sentry, Amplitude, Plausible). The README says usage
  analytics requires consent. Decline it at first run.

## Privacy rules for voice data (in force now)

- Voice samples, reference recordings and trained voice models stay on this laptop.
- They go in `AUDIOFORGE/voice-data/`. That folder is in `.gitignore` from today, so it can never be
  committed to this public repository.
- Nothing has been recorded, trained or uploaded. Only the owner may start any of that.
- Use only the owner's own voice, or a voice with written consent. Never a third party's voice without
  permission. Never an artist imitation.

## Integration design (optional and removable; not built)

- VoiceStudio stays a separate program, so the AGPL does not reach AUDIOFORGE's code.
- AUDIOFORGE would only read a finished vocal file that the owner exports into `voice-data/`. It would
  treat that file as an input asset:
  - registered in `config/asset-registry.json` with licence, consent and model;
  - blocked while any of those is UNVERIFIED.
- Removing the integration means deleting `voice-data/` and its registry entries. No AUDIOFORGE code
  depends on VoiceStudio.

## Decisions for the owner

1. Install it at all? (CPU-only, about 5 GB of disk, slow.)
2. If yes: accept that the default weights are non-commercial, or look for a commercially licensed
   model first.
