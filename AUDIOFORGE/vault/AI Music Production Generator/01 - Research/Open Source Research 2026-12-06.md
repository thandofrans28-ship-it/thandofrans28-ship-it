---
tags: [audioforge, research, licences, oss]
updated: 2026-12-06
---

# Open Source Research 2026-12-06

Candidates for the music, analysis, mastering, playback and voice parts of AudioForge.

**How it was checked:**

- A Sonnet research agent read each repository page or model card. Its quotes and status labels are
  kept in the last column.
- The main session then re-read every repository's code licence from the GitHub API
  (`gh api repos/<owner>/<repo>`: `license.spdx_id`, `archived`, last push) on 2026-12-06.
- A code licence is not a weight licence, and neither says what you may do with the output. See
  [[Music Tools and Licences 2026-12-06]] and [[Approved Models]].
- **Cost: R0 for every row.** All are free downloads; the one exception is noted (Essentia's commercial
  licence).
- None of these is installed. AudioForge uses none of them today.

## Corrections the API check found

- **GPT-SoVITS:** the agent's URL `RVC-Boss/GPT-SoVITS` is now a fork (147 stars) of
  `bilibili/GPT-SoVITS` (MIT, 64 439 stars). Use the bilibili repository.
- **CosyVoice:** `FunAudioLLM/CosyVoice` redirects to `QwenAudio/CosyVoice` (Apache-2.0).
- **pyloudnorm:** the agent's `ildoonet/pyloudnorm` does not exist (404). The real repository is
  `csteinmetz1/pyloudnorm` (MIT).
- **madmom** and **so-vits-svc-fork:** GitHub reports `NOASSERTION`. Its licence detector cannot name
  their licence files. madmom's README says BSD for code; read so-vits-svc-fork's LICENSE before any use.
- **ACE-Step:** `ace-step/ACE-Step` resolves to `ACE-Music/ACE-Step` (Apache-2.0).
- **seed-vc:** archived (read-only) and GPL-3.0.

## Table

| Name | Repository | Licence (code; API 2026-12-06) | Model licence | Requirements | Windows | Integration into AudioForge | Cost | Limitations | Recommendation |
|---|---|---|---|---|---|---|---|---|---|
| ACE-Step | github.com/ACE-Music/ACE-Step | Apache-2.0 | apache-2.0 (Hugging Face card) | GPU; "max VRAM 8 GB" (news item); CPU not stated | Yes (GUI) | Separate tool. Would render candidate stems; AudioForge QA and rights gates still apply. | R0 | Output terms not stated; no GPU on this laptop | TEST later, on a GPU machine only |
| DiffRhythm | github.com/ASLP-lab/DiffRhythm | Apache-2.0 | Apache-2.0 (README: code and DiT weights) | At least 8 GB VRAM | Yes (.bat) | As ACE-Step | R0 | 8 GB VRAM; output terms not stated | TEST later, GPU only |
| AudioCraft / MusicGen | github.com/facebookresearch/audiocraft | MIT | **CC-BY-NC 4.0** | PyTorch; GPU in practice | Not stated | None | R0 | Weights non-commercial | REJECT for releases |
| YuE | github.com/multimodal-art-projection/YuE | Apache-2.0 | CC BY-NC 4.0 "with additional creator permission"; the conflict is unresolved | 24 GB VRAM by default | Experimental | None | R0 | VRAM; licence conflict | REJECT (laptop); re-read the licence before any reconsideration |
| Stable Audio Open 1.0 | huggingface.co/stabilityai/stable-audio-open-1.0 | n/a (model card) | stable-audio-community (LICENSE.md not read) | CUDA, else CPU (slow) | Not stated | None until the licence is read; it is **gated** | R0 under the community tier (as stated, not verified) | Gated licence acceptance needs Thando's approval | MONITOR |
| basic-pitch | github.com/spotify/basic-pitch | Apache-2.0 | Not stated separately | CPU, ONNX on Windows | Yes | Audio to MIDI for analysis and stems research | R0 | Model licence unverified | TEST for analysis |
| pedalboard | github.com/spotify/pedalboard | **GPL-3.0** | n/a | CPU, wheels for amd64 | Yes | Effects in an optional script, not shipped in the app | R0 | GPL-3 copyleft if distributed | TEST (local use only) |
| Matchering | github.com/sergree/matchering | **GPL-3.0** | n/a | 4 GB RAM, Python 3.8+ | Yes | Reference mastering against our own masters only, never someone else's track | R0 | GPL-3; needs a reference track the owner has rights to | MONITOR |
| Demucs | github.com/adefossez/demucs | MIT | "not clear" (README) | CPU ≈ 1.5× track length | Yes | Stem separation of our own renders only | R0 | Weights unclear; maintainer stopped active work | REJECT for release output |
| librosa | github.com/librosa/librosa | ISC | n/a | CPU | Yes | Analysis features (tempo, onset) for QA | R0 | Adds a dependency | INTEGRATE only if QA needs it (stdlib and NumPy first) |
| pyloudnorm | github.com/csteinmetz1/pyloudnorm | MIT | n/a | CPU | Yes | Cross-check of our own LUFS meter | R0 | None found | TEST as a cross-check in tests |
| Essentia | github.com/MTG/essentia | **AGPL-3.0** | Not stated | CPU | Yes | None | Commercial licence is paid | AGPL | REJECT |
| madmom | github.com/CPJKU/madmom | NOASSERTION (README: BSD) | **CC BY-NC-SA 4.0** models | CPU | Not stated | None | R0 | Models non-commercial | REJECT models |
| wavesurfer.js | github.com/katspaugh/wavesurfer.js | BSD-3-Clause | n/a | Browser | n/a | Waveform view in the dashboard (would be the dashboard's first JS dependency) | R0 | New dependency | MONITOR: the native `<audio>` player meets P0 |
| howler.js | github.com/goldfire/howler.js | MIT | n/a | Browser | n/a | Not needed | R0 | — | NOT NEEDED: native `<audio>` with Range works (tested) |
| Surge XT | github.com/surge-synthesizer/surge | GPL-3.0 | n/a | CPU synth | Yes | External renderer for richer instruments (MIDI in, WAV out) | R0 | GPL-3 if distributed; needs a host to render | TEST as an external tool |
| GeneralUser GS | github.com/mrbumpy409/GeneralUser-GS | NONE in API | Licence text not read | — | — | Sample-based instruments | R0 | Licence unknown | BLOCKED until the licence is read |
| OpenVoice | github.com/myshell-ai/OpenVoice | MIT | MIT, "free for commercial use" (README) | Not stated | Not stated | Voice: separate tool, owner's own voice only | R0 | Consent and disclosure | MONITOR (voice phase) |
| Applio | github.com/IAHispano/Applio | MIT | MIT for repository weights | CUDA image only stated | Yes | Voice, as OpenVoice | R0 | Community models carry their own terms | MONITOR |
| RVC WebUI | github.com/RVC-Project/Retrieval-based-Voice-Conversion-WebUI | MIT | Not stated | CPU option | Yes | None | R0 | Weights unstated; likeness risk | REJECT for release output |
| GPT-SoVITS | **github.com/bilibili/GPT-SoVITS** | MIT | Not stated | CPU inference works | Yes | None yet | R0 | Weights unstated | MONITOR |
| so-vits-svc-fork | github.com/voicepaw/so-vits-svc-fork | NOASSERTION | Not stated | 4 GB VRAM to train | Yes | None | R0 | "No longer maintained" | REJECT |
| seed-vc | github.com/Plachtaa/seed-vc | GPL-3.0, **archived** | Not stated | GPU recommended | Yes | None | R0 | Archived | REJECT |
| CosyVoice | **github.com/QwenAudio/CosyVoice** | Apache-2.0 | Not stated | Not stated | Not stated | None | R0 | Weights licence missing | REJECT for now |
| VoiceStudio (local clone) | github.com/debpalash/VoiceStudio | AGPL-3.0 | Default OmniVoice weights **CC-BY-NC** | CPU works, slow; ~5 GB disk | Yes | See [[Voice Research]] | R0 | Non-commercial default weights | Owner decision |

## Gaps (not checked)

FluidSynth, pyfluidsynth, FluidR3_GM, DawDreamer, pretty_midi, music21, the Coqui TTS repository,
the XTTS CPML text, and Stable Audio Open's LICENSE.md.

mido is already a dependency. Its licence is recorded in `config/dependency-register.json`.

## Related

[[Open Source Repositories]] · [[Music Generation Models]] · [[Licensing Register]] · [[Model Register]] · [[AudioForge Index]]
