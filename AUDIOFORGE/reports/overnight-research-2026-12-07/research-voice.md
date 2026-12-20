# Voice tools for AudioForge: licence and platform research

Date of research: 2026-12-07. Read-only. Nothing installed, nothing run. Tool calls used: 32 of 35.
Status key: VERIFIED = read on the primary source this session. LIKELY = primary source, but the date or version is old or unclear. UNVERIFIED = secondary source, search snippet only, or not found.
Note on dates: most HF pages fetched show no "last updated" date, so they are marked "undated".

## Bottom line

1. The default VoiceStudio voice engine (OmniVoice, `k2-fsa/OmniVoice`) has CC-BY-NC weights. Its outputs cannot be used in anything sold or monetised. The app is AGPL-3.0, so the app itself is fine to run.
2. Commercially licensed, CPU-capable speech engines exist (Supertonic-3 under OpenRAIL-M with use limits, Pocket TTS under CC-BY-4.0 metadata, Kitten under Apache-2.0 metadata). None of them is a singing engine, and none is verified for CPU RAM use.
3. No singing path with verified commercially usable base weights was found. RVC and Applio code is MIT, but the RVC base-weight licence was not found. Nothing here is verified to train or run acceptably on this laptop (i5-1135G7, no GPU, 7.7 GB RAM).

## 1. VoiceStudio (`debpalash/VoiceStudio`, local commit 18cd8c3, 2026-10-27)

| Claim | Quote | URL | Status |
|---|---|---|---|
| App licence is AGPL-3.0 | "VoiceStudio is **free and open-source software, licensed under the GNU Affero General Public License, Version 3 (AGPL-3.0)**." | C:\dev\_later\free-repos\VoiceStudio\LICENSE-NOTICE.md (local, commit 18cd8c3); upstream: https://github.com/debpalash/VoiceStudio/blob/main/LICENSE | VERIFIED (local file; GitHub page not fetched) |
| Commercial use of the app is allowed | "That **includes commercial and internal business use** of the application itself. Model weights, tokenizers, and other third-party assets retain their own terms" | C:\dev\_later\free-repos\VoiceStudio\LICENSE-NOTICE.md | VERIFIED (local) |
| Bundled `omnivoice/` code is Apache-2.0 | "is **separately licensed under Apache License 2.0**" | C:\dev\_later\free-repos\VoiceStudio\LICENSE-NOTICE.md | VERIFIED (local) |
| Default weights: `k2-fsa/OmniVoice`, non-commercial | "The default `k2-fsa/OmniVoice` model card identifies its code as Apache-2.0 and pretrained weights as CC-BY-NC." | C:\dev\_later\free-repos\VoiceStudio\LICENSE-NOTICE.md | VERIFIED (local, quotes the card) |
| Same, read on the HF card | "Our code is released under the Apache 2.0 License." / "The pre-trained model is licensed under the CC-BY-NC due to constraints from its training data (e.g., Emilia)." | https://huggingface.co/k2-fsa/OmniVoice | VERIFIED (fetched 2026-12-07; undated). CC version not stated on the card. |
| OmniVoice card prohibits unauthorised cloning | "Users are strictly prohibited from using this model for unauthorized voice cloning, voice impersonation" | https://huggingface.co/k2-fsa/OmniVoice | VERIFIED (undated) |
| OmniVoice card gives no CPU or RAM figure | Card lists NVIDIA GPU and Apple Silicon PyTorch builds only. | https://huggingface.co/k2-fsa/OmniVoice | VERIFIED (absence on card) |
| Audio tokenizer terms: Boson Higgs Audio 2 Community Licence (based on Llama 3 licence) | "If the products or services using the materials exceed 100,000 annual active users ... you must request an expanded license from Boson AI." Section 1(b)(v) bars using "the Higgs Materials or any output or results of the Higgs Materials" "to improve any other large language model." Section 5(b): you own derivative works. Attribution and copy needed on redistribution. | https://huggingface.co/k2-fsa/OmniVoice/blob/main/audio_tokenizer/LICENSE (dated text version June 20, 2025 per fetch) | VERIFIED (fetched; the page is `main`, not the pinned commit c5fdb5cc, so the pinned file may differ: LIKELY) |
| Tokenizer repo id | `eustlb/higgs-audio-v2-tokenizer` (repair/training path) listed as a component | C:\dev\_later\free-repos\VoiceStudio\docs\licensing\model-license-data.json | VERIFIED (local data, checked_at 2026-10-03) |
| VoiceStudio's own review status | "No commercial clearance is asserted by the initial inventory." | C:\dev\_later\free-repos\VoiceStudio\LICENSE-NOTICE.md | VERIFIED (local) |
| Optional engines download other weights | Breeze-TTS-2 Q8_0 (upstream v1.1 "expressly restricts commercial use of self-hosted outputs") and Sortformer 4spk v1 (CC-BY-NC-4.0) | C:\dev\_later\free-repos\VoiceStudio\backend\config\model_licenses.json (local data) | VERIFIED (local); upstream text not fetched |
| Telemetry is OFF by default in the app code | "`analytics_enabled` preference, which defaults to **False**. A default install transmits nothing" and "`OMNIVOICE_ANALYTICS_DISABLED=1` is a hard kill switch that outranks both." | C:\dev\_later\free-repos\VoiceStudio\backend\core\analytics.py lines 1-25 (local code, not run) | VERIFIED (code read; not runtime-tested) |
| How to turn it off | Decline at first run; the code kill switch is env var `OMNIVOICE_ANALYTICS_DISABLED=1`. Settings route is in `backend/api/routers/settings.py`. | C:\dev\_later\free-repos\VoiceStudio\backend\core\analytics.py | VERIFIED (code) |
| Other telemetry libraries present (Sentry, Amplitude, Plausible, PostHog) | Named in the audit only. Default state of each not checked. | C:\dev\thandofrans28-ship-it\AUDIOFORGE\reports\voice-repo-audit-2026-12-06.md | UNVERIFIED (not checked in code) |
| CPU use is supported, but slow | "No dedicated GPU: 'fully usable on the CPU, slower'; setup installs the small CPU build of PyTorch (about 5 GB free disk)" | https://github.com/debpalash/VoiceStudio README (local copy: C:\dev\_later\free-repos\VoiceStudio\README.md, table row "No dedicated GPU") | VERIFIED (local README; no RAM figure given) |
| RAM need | Not found in README. Performance page linked: docs/performance.md (not read). | C:\dev\_later\free-repos\VoiceStudio\README.md | UNVERIFIED (gap; docs/performance.md not read) |
| Singing | Not mentioned. Features listed: voice cloning, voice design, video dubbing, dictation, transcription, audiobooks. | C:\dev\_later\free-repos\VoiceStudio\README.md line 7 | VERIFIED (absence of singing in README; speech-only by feature list) |
| Voice conversion | Not listed as a feature. Cloning and design only. | C:\dev\_later\free-repos\VoiceStudio\README.md | VERIFIED (absence) |
| Output-use terms | No app-level output licence. "Model weights, tokenizers, and other third-party assets retain their own terms." Model Manager notices cover commercial output use and voice consent. | C:\dev\_later\free-repos\VoiceStudio\LICENSE-NOTICE.md | VERIFIED (local) |
| Installer | Documented installer is pipe-to-shell. Not used or checked. | C:\dev\thandofrans28-ship-it\AUDIOFORGE\reports\voice-repo-audit-2026-12-06.md | VERIFIED (audit note) |

## 2. Catalogue engines: weights licence, commercial use, CPU

Commercial status here = what the licence text says. It is not legal advice, and it does not cover every component.

| Engine / repo | Weights licence (as read) | Commercial use | CPU | URL | Status |
|---|---|---|---|---|---|
| OmniVoice `k2-fsa/OmniVoice` (default) | CC-BY-NC (version unstated); code Apache-2.0 | **No** (non-commercial) | Not stated on card | https://huggingface.co/k2-fsa/OmniVoice | VERIFIED |
| Supertonic `Supertone/supertonic-3` | OpenRAIL-M (BigScience Open RAIL-M, dated 18 Aug 2022). Sample code MIT. | Not prohibited on its face; RAIL-M use restrictions apply. Attachment A(g) bans impersonation "(e.g. deepfakes) others without their consent"; A(e) requires disclosure that content is machine generated. Output accountability is on the user (Sec. 6). | Card: "Supertonic 3 runs fast on CPU" and "does not require a GPU." No RAM figure. | https://huggingface.co/Supertone/supertonic-3 ; licence text https://huggingface.co/Supertone/supertonic-3/blob/main/LICENSE | VERIFIED (licence); CPU claim is vendor wording |
| Pocket TTS `kyutai/pocket-tts` | Card metadata "License: cc-by-4.0". Code/weights split not stated. | CC-BY-4.0 type permits commercial use with attribution, but the card text does not say so. Card bans "voice impersonation or cloning without explicit and lawful consent." | Yes: "designed to run on CPU"; "Uses only 2 CPU cores"; ~6x real time on a MacBook Air M4 CPU (vendor benchmark). | https://huggingface.co/kyutai/pocket-tts | LIKELY (metadata; licence file not read) |
| Kitten `KittenML/kitten-tts-mini-0.8` | Card metadata "License: apache-2.0". No licence section. | Apache-2.0 type; card has no commercial text. | Card usage sample: "This high quality TTS model works without a GPU." No CPU speed. | https://huggingface.co/KittenML/kitten-tts-mini-0.8 | LIKELY (metadata) |
| VoxCPM2 `openbmb/VoxCPM2` | Apache-2.0 | **Yes**: "Released under the Apache-2.0 license, free for commercial use" | **Not CPU-verified.** Card: "VRAM ~8 GB"; RTF ~0.3 on RTX 4090. No CPU statement. | https://huggingface.co/openbmb/VoxCPM2 | VERIFIED (licence); CPU = gap |
| CosyVoice `FunAudioLLM/Fun-CosyVoice3-0.5B-2512` | Card metadata "License: apache-2.0". No licence section. Card has an "academic purposes only" disclaimer. | Apache-2.0 type; card has no commercial text, so this rests on the metadata. | No CPU statement on card. | https://huggingface.co/FunAudioLLM/Fun-CosyVoice3-0.5B-2512 | LIKELY (metadata; card disclaimer conflicts with commercial reading, so check the repo LICENSE) |
| IndexTTS `IndexTeam/IndexTTS-2.5` | "bilibili Model Use License Agreement" (not OSI). Sec. 2.2: large-scale users (>100 million MAU, or affiliates, or annual revenue above RMB 1 billion) must request a separate licence; "You are not authorized to exercise any of the rights under this Agreement unless and until" it is granted. Sec. 1.5 makes "model outputs" part of a Derivative Work. Sec. 3.4(c): "You may not Use the bilibili indextts2 or any Derivative Work to improve any AI model." Sec. 4.1(d): output must not violate law. | Conditional: allowed below the large-user thresholds on this reading (my inference from Sec. 2.2). Output and fine-tuning restrictions apply. | **No.** Card: "Requires Python 3.10–3.11, an NVIDIA GPU, and roughly 6 GB of VRAM." | https://huggingface.co/IndexTeam/IndexTTS-2.5 ; https://huggingface.co/IndexTeam/IndexTTS-2.5/blob/main/LICENSE | VERIFIED (licence text); the reading "allowed below thresholds" = UNVERIFIED inference |
| GPT-SoVITS `lj1995/GPT-SoVITS` (catalogued) | Not checked. | Not checked. | Not checked. | Not fetched | UNVERIFIED (gap) |
| Kokoro, Chatterbox, other catalogue entries | Not checked beyond the local data list. | Not checked. | Not checked. | Not fetched | UNVERIFIED (gap) |

Local catalogue data (`backend/config/model_licenses.json`, checked_at 2026-10-03) lists `KittenML/kitten-tts-mini-0.8`, `openbmb/VoxCPM2`, `FunAudioLLM/Fun-CosyVoice3-0.5B-2512`, `IndexTeam/IndexTTS-2.5`, `Supertone/supertonic-3`, `kyutai/pocket-tts`. I grepped the ids but did not read their stored review fields, so the local `commercial_use` flags for these are not reported above. Do not treat them as checked.

## 3. Singing-voice and own-voice training options

| Option | Code licence | Pretrained base weights | CPU feasibility | URL | Status |
|---|---|---|---|---|---|
| RVC (`RVC-Project/Retrieval-based-Voice-Conversion-WebUI`) | MIT, "Copyright (c) 2023 liujing04" | `lj1995/VoiceConversionWebUI` (f0G/f0D, hubert/rmvpe): card shows "License: mit" but the README is empty and names no base-model licence. **Base-weight licence not found.** | Not verified. Training is GPU-heavy in its docs (not read). | https://github.com/RVC-Project/Retrieval-based-Voice-Conversion-WebUI/blob/main/LICENSE ; https://huggingface.co/lj1995/VoiceConversionWebUI | Code VERIFIED; weights UNVERIFIED (gap); CPU UNVERIFIED |
| Applio (`IAHispano/Applio`) | MIT | Not checked | Not verified | https://github.com/IAHispano/Applio/blob/main/LICENSE | Code VERIFIED; rest UNVERIFIED |
| so-vits-svc fork (`voicepaw/so-vits-svc-fork`) | File contains MIT and Apache-2.0 text | Not checked | Not verified | https://github.com/voicepaw/so-vits-svc-fork/blob/main/LICENSE | Code VERIFIED (fork only; canonical `svc-develop-team/so-vits-svc` not fetched) |
| DiffSinger (`openvpi/DiffSinger`) | Apache License 2.0 | Voicebank/pretrained licence not on the page | Not verified | https://github.com/openvpi/DiffSinger/blob/main/LICENSE | Code VERIFIED; voicebank UNVERIFIED |
| OpenUtau (`stakira/OpenUtau`) | Not fetched (URL on `master` returned 404) | Voicebank licence varies per bank | Not verified | — | UNVERIFIED (gap) |
| NNSVS (`nnsvs/nnsvs`) | Not fetched (URL on `main` returned 404) | — | Not verified | — | UNVERIFIED (gap) |

No singing path was verified with commercially usable base weights. The owner's own voice would still need a trained model, and the training data would stay in `voice-data/` as the audit already requires.

## 4. Platform rules on synthetic voices

Search summaries only. The pages were not fetched, so each line is UNVERIFIED until read.

| Platform | Rule (as the search summary states it) | URL | Status |
|---|---|---|---|
| Spotify | "Vocal impersonation is only allowed in music on Spotify when the impersonated artist has authorized the usage." AI disclosures go through DDEX credits, announced 2025-09-25. | https://newsroom.spotify.com/2025-09-25/spotify-strengthens-ai-protections/ | UNVERIFIED (search snippet; primary URL surfaced but not fetched) |
| YouTube | Altered or synthetic realistic content must be disclosed. "Cloning your own voice for voiceovers or dubs is on the exempt list"; cloning someone else's voice needs disclosure. Likeness removal possible on request. Rules announced Nov 2023, launched Mar 2024. | https://support.google.com/youtube/answer/14328491 | UNVERIFIED (search summary; page not fetched) |
| DistroKid | Summaries say AI-assisted music is accepted when rights are clear; impersonation and mass-generated spam are not. Whether AI disclosure is mandatory is unclear across sources. A single site reports a UMG lawsuit (2026-09-15); not corroborated and not relied on here. | https://www.digitalmusicnews.com/2026/05/14/distrokid-ai-credit-disclosure-what-it-looks-like/ (lead only); DistroKid Help Center not fetched | UNVERIFIED |

## What I could not verify, and what would settle it

- VoiceStudio RAM need and real CPU speed: read docs/performance.md, or run it on the laptop (not done, per the brief).
- Default telemetry beyond PostHog (Sentry, Amplitude, Plausible): grep the dependency and first-run code.
- Pinned-revision licences: the HF pages were read at `main`, not at the pinned commits in `model_licenses.json`. Re-read the pinned URLs.
- Pocket TTS, Kitten and CosyVoice: read each repo's LICENSE file, not only the card metadata.
- RVC base-weight licence: find a licence statement from the upstream base-model source. None is on the HF card.
- OpenUtau and NNSVS: fetch the correct branch and paths.
- Platform rules: fetch the Spotify, YouTube and DistroKid pages directly.
- DistroKid lawsuit claim: confirm from a court record or a primary news source before any use.

## Exact decision for the owner

1. **Speech only, commercial-capable, no VoiceStudio.** Use a commercially licensed engine with a verified licence (Supertonic-3 under OpenRAIL-M, or VoxCPM2 under Apache-2.0 if a GPU is available later; neither has a verified CPU RAM figure). Consequence: output is usable commercially, but OpenRAIL-M use limits and the impersonation and disclosure rules apply; Pocket TTS and Kitten need their licence files read first. Each one needs a row in `config/dependency-register.json` and `config/asset-registry.json` as APPROVED before use.
2. **Install VoiceStudio for personal experiments only.** The AGPL app is fine, and telemetry is off by default. Consequence: OmniVoice CC-BY-NC weights and the Higgs/Llama tokenizer terms mean nothing generated with them goes into a sold, monetised or released AudioForge track. Mark every such file as non-commercial in the asset registry. Do not use the pipe-to-shell installer.
3. **Own-voice singing: hold.** Code is MIT or Apache-2.0 (RVC, Applio, DiffSinger), but no commercially cleared base weights are verified and CPU training is unverified. Consequence: the code licence does not clear the pretrained model. Keep it blocked until a base-weight licence is found in writing, and keep all voice data in `voice-data/`.
