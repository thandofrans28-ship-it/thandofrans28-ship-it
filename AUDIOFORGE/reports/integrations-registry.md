# Integrations registry — 12 Dec 2026 (mission Part 3)

What is installed on Thando's laptop and what AudioForge actually does with it. Versions read from the machine on 12 Dec 2026.
Licences: `config/dependency-register.json` (software) and `config/asset-registry.json` (sound files). Tool paths: `config/integrations.json`.
"Integrated" means AudioForge calls it in a workflow that ran today or has a test. An installed tool that nothing calls is marked so.

| Tool | Purpose | Version | Location | Licence | Commercial use | Integration | Test / evidence | Resources | Limits |
|---|---|---|---|---|---|---|---|---|---|
| Python venv | runtime | 3.12.10 | `AUDIOFORGE/.venv` | PSF | yes | core | 247+ tests | — | never the default `py` (3.15 alpha) |
| NumPy / SciPy / soundfile / mido | DSP, I/O, MIDI | 2.5.5 / 1.18.1 / 0.14.0 / 1.3.3 | venv | BSD-3 / BSD-3 / BSD-3 (libsndfile LGPL-2.1) / MIT | yes | core | full suite; `pip-audit`: no known vulnerabilities | light | — |
| FFmpeg | MP3, MP4, audio-reactive video, probe | 8.1.2 full build (gyan.dev, winget) | `%LOCALAPPDATA%\Microsoft\WinGet\Packages\Gyan.FFmpeg…` | LGPL/GPL by build | yes, as an external program | **integrated** (`export.py`, `visuals.py`, `library.py`) | every release has MP3 + MP4 | light | — |
| **FluidSynth** | sampled-instrument rendition of release MIDI | **2.6.3** (official release zip, 22 Nov 2026) | `C:\tools\fluidsynth\v2.6.3\…\bin\fluidsynth.exe` | LGPL-2.1 | yes, as an external program | **integrated today**: `app/integrations/soundfont.py` (MIDI → FluidSynth → master → QA) | `tests/test_soundfont.py` (2 pass); amapiano demo s1 rendition: QA gate passed, −14.04 LUFS, −1.3 dBTP, 75.1 s, 20 s total | ~2 s per minute of music | output lives in `production/soundfont/`, never replaces the release master |
| **GeneralUser GS** SoundFont | 128 GM instruments + drum kits | v2.0.3, 32,319,396 bytes, SHA-256 `9575028C…` | `C:\tools\soundfonts\` | GeneralUser GS License v2.0: commercial music use allowed | **owner decision**: author cannot vouch for every sample's origin | used by FluidSynth adapter | as above | 32 MB | not in any release until Thando decides |
| OmniRoute | free LLM gateway for second opinions | 3.8.50 (npm global) | npm global | MIT | n/a (no audio) | **integrated** (`app/integrations/free_agent.py`, fail-closed) | `reports/agent-performance.md` | Node process ~600 MB | needs ~45 s to start; only 2 verified-free routes |
| VoiceStudio (OmniVoice) | local TTS | repo installed, Python 3.11 venv; **weights not downloaded** | `C:\dev\_later\free-repos\VoiceStudio` | AGPL-3.0 code; CC-BY-NC weights | **no** (weights non-commercial) | not integrated | 2 download attempts failed (connection) | 2.4 GB weights | owner B4 |
| ruff, pip-audit | lint, dependency audit | ruff 0.17.7; pip-audit (latest via uvx) | run through `uvx`, not installed in the project | MIT / Apache-2.0 | n/a | dev tools | `reports/python-audit-2026-12-12.md`, `reports/security-audit-2026-12-12.md` | — | — |
| git + `git bundle` | source backup inside the backup tool | Git for Windows | system | GPL-2.0 | n/a | **integrated** (`scripts/backup.py --git-bundle`) | drill bundle passed `git bundle verify` | — | — |
| robocopy | — | Windows built-in | system | — | — | not used: `scripts/backup.py` copies and hashes in one pass | — | — | — |

## Evaluated, not installed

| Tool | Why not |
|---|---|
| MusicGen / AudioCraft | weights CC-BY-NC (no commercial use); medium model needs a 16 GB GPU |
| ACE-Step 1.5 | licence fine (MIT); lightest mode targets a ≤6 GB-VRAM GPU; this laptop has Intel Iris Xe (shared memory, no CUDA). Waits on Thando (vault Technical Decisions #10) |
| Stable Audio Open | community licence has conditions; GPU-oriented |
| SoX, LAME, FLAC CLI | FFmpeg already covers conversion, MP3 and FLAC; a second converter adds nothing |
| Audacity, LMMS, Ardour, MuseScore | GUI applications: AudioForge cannot drive them headless, so they would be installed but not integrated. Stems + MIDI already open in any of them by hand |
| SuperCollider, Csound, Pure Data | capable synthesis engines, but replacing the NumPy synth is a rewrite; no measured weakness it would fix yet |
| restic / rclone | `scripts/backup.py` does incremental, verified, versioned copies to a local drive; rclone's value is cloud sync, which needs owner approval (private audio) |
| winget `fluidsynth` | not in the winget catalogue (checked 12 Dec); installed from the official GitHub release instead |
