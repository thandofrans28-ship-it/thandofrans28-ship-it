# Environment audit

## Update 2026-12-04: audited on the Windows laptop (local Claude Code session)

| Item | Value | Implication |
|---|---|---|
| OS | Windows 11 Home Single Language 10.0.26300 | `run.ps1` / `stop.ps1` path |
| CPU | Intel Core i5-1135G7, 4 cores / 8 threads | Test suite ~220 s, demo ~800 s (about 6x the cloud) |
| RAM | 7.7 GB, **0.7 GB free** at audit time | Keep renders chunked (they are); close other apps for long renders |
| GPU | Intel Iris Xe, 2 GB shared, **no CUDA** | Neural music models: postpone (see gap analysis #11) |
| Disk | 108 GB free on C: | Not a constraint |
| Python | launcher default 3.15.0a4 (alpha); 3.12.10 installed; 3.11.15 via uv | venv built on 3.12; `run.ps1` fixed to pick 3.12/3.13/3.11 |
| FFmpeg | 8.1.2 full build (gyan.dev, GPL build) | MP3 + MP4 work; APPROVED WITH CONDITIONS (GPL build: keep it a separate tool, never bundle) |
| Node / npm | 26.8.1 / 11.19.0 | OmniRoute runtime |
| Git / gh | 2.52.0 / 2.95.0, gh logged in | PR inspection works |
| OmniRoute | 3.8.50, server on :20128, 11 provider connections (aihorde, cloudflare-ai, deepseek, gemini, groq, mistral, moonshot, ollama-cloud, openai, openrouter, zai) | No route verified free; none used (see `omniroute-capability-audit.md`) |
| Obsidian | Installed. App registers `C:\Users\thand\OneDrive\Documents\Obsidian Vault`; Thando's CLAUDE.md names `C:\Users\thand\Obsidian\ThandoVault` (no `.obsidian` folder) | Vault copy waits on Thando's choice |
| Blender, LMMS, SoX | not found | Not needed: FFmpeg + NumPy cover visuals and audio |

Reusable now: everything in `app/` (verified by 70 tests and the 5-output demo on this machine).
Unsuitable for this hardware: GPU neural generation (MusicGen, ACE-Step).

---

Date: 2026-12-04 · Auditor: Claude Code (cloud session)

## The most important finding

This build ran in a **Claude Code cloud container (Linux)**, not on the intended Windows laptop.
The laptop is listed in Remote Control, but none of its folders could be attached: the service
reported every folder as "not available" to cloud sessions. So, honestly:

| Item the brief asked to audit | Status |
|---|---|
| Windows laptop hardware (CPU, RAM, GPU, disk) | **Not audited.** Not reachable from this session. The brief states ~8 GB RAM; GPU unknown. |
| OmniRoute installation on the laptop | **Not audited.** Not present in the container. |
| Obsidian vault on the laptop | **Not located.** A clearly-labelled local Obsidian-ready vault was created at `AUDIOFORGE/vault/` instead. It is **not** integrated into your existing vault. |
| Installed audio apps on the laptop (LMMS, Cakewalk, REAPER, Blender, Audacity) | **Not audited.** |

Re-run the audit on the laptop with `.\run.ps1 -Mode status` (software and disk) and fill in the hardware rows below.

## Development container (where everything was built and tested)

| Item | Value |
|---|---|
| OS | Ubuntu 24.04.5 LTS (Linux 6.18, x86_64) |
| CPU | Intel Xeon @ 2.30 GHz, 4 cores |
| RAM | 15 GiB (no swap) |
| GPU | none (`nvidia-smi` absent) |
| Disk free | ~60 GB |
| Python | 3.13.18 (project venv in `AUDIOFORGE/.venv`) |
| Node / npm | 22.23.5 / 10.9.9 |
| Git | 2.43.0 |
| FFmpeg | 6.1.1 (Ubuntu build; libx264, libmp3lame, aac encoders present) |
| LMMS, Blender, SoX, REAPER, Obsidian, OmniRoute | not installed |
| PowerShell (`pwsh`) | not installed → `run.ps1` / `stop.ps1` were written but **not executed**; `run.sh` / `stop.sh` were tested instead |
| Network | outbound via an allow-listed proxy; several research hosts were blocked (support.google.com, support.spotify.com, freesound.org, huggingface.co, ffmpeg.org, blender.org, ebu.ch…) |
| MCP servers connected | many (Gmail, Calendar, Notion, Drive, Firecrawl, Canva, Figma, etc.); **none are audio tools**, none were needed, none were used |

## Target laptop: what the design assumes (from the brief, unverified)

| Item | Assumption | Design consequence |
|---|---|---|
| OS | Windows | `run.ps1` / `stop.ps1`; pure-Python wheels (numpy, scipy, soundfile bundles libsndfile on Windows) |
| RAM | ~8 GB | All renders are chunked (5 s blocks): a 1-hour soundscape uses the same memory as a 10-second one. Music renders in memory, but only for pieces up to ~15 min. |
| GPU | unknown, assume none | No neural model required. Engine E is optional and **not installed**. |

## Answers to the six audit questions

1. **Already installed (container):** Python 3.13, FFmpeg, Git, Node.
2. **Reusable:** FFmpeg for MP3, video and thumbnails; Python for everything else.
3. **Installed for the project:** numpy 2.5.5, scipy 1.18.1, soundfile 0.14.0 (+ libsndfile 1.2.2), mido 1.3.3, and pytest 9.2.0 (dev only), all inside `.venv`. No global installs.
4. **Unsuitable for this hardware:** MusicGen medium (16 GB GPU recommended; weights are also CC-BY-NC), YuE (24 GB VRAM; weights CC-BY-NC). ACE-Step's own README mentions an 8 GB *VRAM* figure; running it on CPU only is undocumented.
5. **Works immediately:** all five procedural engines (music, ambient, sleep, noise, game), mastering, QA, artwork, MP3, video, and the dashboard.
6. **Postponed until better hardware, or until licences are verified:** neural music generation (ACE-Step, Stable Audio Open), Blender 3D visualisers, and REAPER automation (REAPER is paid software after its evaluation period, so it is excluded under the R0 rule).

## Laptop checklist (to do on Windows)

- [ ] `winget install Python.Python.3.12` (or python.org installer), then `.\run.ps1 -Mode test`
- [ ] Optional FFmpeg for MP3/video: an LGPL or GPL build from the links on ffmpeg.org; add it to PATH
- [ ] Record: RAM, GPU/VRAM (`dxdiag`), free disk. Then time one run of `.\run.ps1 -Mode demo`
- [ ] Find the Obsidian vault (Obsidian → Settings → About → "Vault path") and copy or symlink `vault/AI Music Production Generator/` into it
- [ ] OmniRoute: run `omniroute --help` and list connected providers **without printing keys**. Add a route to `config/free-model-registry.json` only after its free tier is confirmed and no card is attached
