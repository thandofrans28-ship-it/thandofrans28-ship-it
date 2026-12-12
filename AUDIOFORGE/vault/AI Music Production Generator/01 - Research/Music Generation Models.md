# Music Generation Models and Libraries

Research date: 2026-12-04 (first pass), re-verified 2026-12-05 against primary sources (Hugging Face model cards, GitHub repos/LICENSE files, Stability AI licence page). Date last checked for every source below: 2026-12-04/05 unless stated.
Related: [[Approved Models]], [[Open Source Repositories]]

Target: Windows laptop, 7.7 GB RAM, 2 cores free, Intel Iris Xe, no CUDA, no discrete GPU.

## Method limits (read first)

- First pass (cloud session) could not reach huggingface.co. Re-check on 2026-12-05 read the Hugging Face model cards through a scraping service (some pages were cache copies dated 2026-12-03/04). Model cards were read; model repo licence *files* were not opened except where stated. No model or package was downloaded.
- Stable Audio Open's licence file on Hugging Face is gated (HTTP 401); the licence text was read from stability.ai instead (the card links it as the licence).
- Last-commit dates now come from the GitHub API (`gh api`), checked 2026-12-05. `pushed_at` can be newer than the default-branch commit date because it counts any branch.
- Status labels: VERIFIED = primary source seen; CORRECTED = earlier note was wrong, old -> new shown; UNVERIFIED = still not confirmed, reason given.
- Nothing here is legal advice. Code licence is not weight licence is not output terms.

## Summary table

| Name | Code licence | Weight licence | Min hardware (documented) | Feasible on target laptop? | Classification | Recommendation |
|---|---|---|---|---|---|---|
| ACE-Step v1 (3.5B) | Apache-2.0 | Apache-2.0 (HF card) | GPU; RTF figures only for A100/4090/3090/M2 Max | No (no CPU figure, 3.5B) | CORRECTED: was UNVERIFIED | Not for this laptop |
| ACE-Step v1.5 | MIT | MIT (HF card) | DiT-only >=4 GB VRAM; CPU-only inference documented as supported but "significantly slower" | Possible but untested; RAM tight | CORRECTED: was Apache-2.0 / UNVERIFIED | Investigate later, benchmark first |
| MusicGen / AudioCraft | MIT | CC-BY-NC 4.0 | GPU, 16 GB recommended | No; weights non-commercial anyway | NON-COMMERCIAL | Reject |
| Stable Audio Open 1.0 | MIT (tools) | Stability AI Community License | not stated | Unknown; likely heavy (1B params, F32) | Conditional commercial | Investigate later |
| YuE (v1 and YuE2) | Apache-2.0 | v1: Apache-2.0; YuE2: CC BY-NC 4.0 + creator permission | 24 GB VRAM NVIDIA | No | CORRECTED: v1 weights not NC | Reject for this laptop |
| mido | MIT | n/a | pure Python | Yes | APPROVED | Use now |
| pretty_midi | MIT | n/a | pure Python | Yes | APPROVED | Use now |
| music21 | BSD 3-clause | n/a (corpus own terms) | pure Python | Yes | APPROVED WITH CONDITIONS | Use now (optional) |
| Pedalboard | GPL-3.0 | n/a | CPU, Windows wheels | Yes | APPROVED WITH CONDITIONS | Investigate later |

## 1. ACE-Step (v1 and v1.5)

### 1a. ACE-Step v1.5 (current)
- Source: ACE-Step-1.5 README, https://github.com/ACE-Music/ACE-Step-1.5 (the `ace-step/ACE-Step-1.5` org name also appears in the citation). Publication date: undated page; checked 2026-12-05. Tech report arXiv 2602.00744, "Published Jan 31" on the HF paper page.
- Source: LICENSE, https://raw.githubusercontent.com/ACE-Music/ACE-Step-1.5/main/LICENSE ; Hugging Face card, https://huggingface.co/ACE-Step/Ace-Step1.5 (resolves to ACE-Music/Ace-Step1.5); install guide, https://github.com/ACE-Music/ACE-Step-1.5/blob/main/docs/en/INSTALL.md . Checked 2026-12-05.
- Findings:
  - Code licence: MIT ("MIT License, Copyright (c) 2026 ACEStep"). VERIFIED (LICENSE URL above). CORRECTED for v1.5: old note said Apache-2.0 (that is v1).
  - Weight licence: model card header states "License: [MIT]". VERIFIED (HF card URL above). CORRECTED: old -> "README silent, UNVERIFIED"; new -> MIT per HF card. The licence *file* inside the weight repo was not opened.
  - Commercial use / outputs: the card says "You can strictly use the generated music for commercial purposes" and describes training data as licensed, royalty-free/public-domain and synthetic. VERIFIED as the publisher's claim (HF card). It is a developer statement, not an indemnity; training-data legality is not independently checked. The README licence section also tells users to verify originality.
  - Hardware: README/card say "less than 4GB of VRAM"; INSTALL requirements table: Python 3.11-3.12, "VRAM >=4GB for DiT-only mode; >=6GB for LLM+DiT", "Disk ~10GB for core models". CPU: INSTALL "CPU-Only Mode" section: "ACE-Step can run on CPU for inference only, but performance will be significantly slower"; DiT-only (LLM disabled) supported. Intel XPU listed as supported. VERIFIED. No CPU speed figure, no system-RAM figure. Whether an Iris Xe iGPU counts as supported "Intel XPU" is not stated: UNVERIFIED (reason: the docs name Intel GPUs without listing Iris Xe; needs a test).
  - Download size: INSTALL says ~10 GB for core models; a merged PR text in the repo says duplicate installs use "~46GB of model checkpoints" (all models). VERIFIED as stated; actual DiT-only download not measured.
  - Python: 3.11-3.12 only, matches the project venv rule (never the 3.15 alpha).
  - Maintenance: default-branch last commit 2026-08-29 (GitHub API), `pushed_at` 2026-11-08; not archived. VERIFIED. (Earlier note: 271 commits was for v1.)
- Technical implications: only the 2B turbo DiT with the LLM off is a realistic candidate, on CPU, with 7.7 GB RAM. Weights are ~4.7 GB for the 2B DiT (README). Feasibility: possible but untested; expect slow generation and memory pressure. Not benchmarked here, so no speed claim is made.
- Licence implications: MIT code and MIT-labelled weights; commercial use is stated as permitted. Still register in `config/asset-registry.json` with the licence file text before use (rights rule), and treat output as unproven for copyright claims.
- Reliability: high for licences (primary, but weights licence file not opened), medium for hardware (docs, not measured).

### 1b. ACE-Step v1 (3.5B)
- Source: HF card https://huggingface.co/ACE-Step/ACE-Step-v1-3.5B (resolves to ACE-Music/ACE-Step-v1-3.5B), checked 2026-12-05; GitHub https://github.com/ace-step/ACE-Step , LICENSE Apache-2.0.
- Findings: Code Apache-2.0 VERIFIED. Weights: card says "License: Apache 2.0". VERIFIED; CORRECTED from UNVERIFIED. Card says nothing explicit on commercial output beyond the licence; "Out-of-scope: generating copyrighted content without permission". Hardware: card gives real-time-factor only for A100, RTX 4090, RTX 3090 and M2 Max (M2 Max 27 steps 2.27x); no CPU figure; the GitHub README's "Reduced Max VRAM to 8GB" (first pass) remains the only VRAM number. Last commit 2026-02-15, repo not updated since v1.5.
- Feasibility: no. 3.5B model, no CPU path documented; superseded by 1.5.

## 2. Meta AudioCraft / MusicGen

- Source: https://github.com/facebookresearch/audiocraft (README, LICENSE, LICENSE_weights); HF card https://huggingface.co/facebook/musicgen-small . Checked 2026-12-05. HF paper page: arXiv 2306.05284 published Jun 8, 2023.
- Findings:
  - Code: MIT (repo licence per GitHub API: MIT). VERIFIED.
  - Weights: HF card: "Code is released under MIT, model weights are released under CC-BY-NC 4.0." LICENSE_weights read in full: Creative Commons Attribution-NonCommercial 4.0. VERIFIED (both URLs). The model card was read, closing the first-pass gap.
  - Hardware: README (first pass, still the source): "AudioCraft requires a GPU with at least 16 GB of memory" for medium; HF card shows the small checkpoint is 0.6B params (F32) and does not state a hardware floor. The README GPU requirement was not re-opened on 2026-12-05; kept as first-pass VERIFIED text.
  - Training data: card says licensed (Meta Music Initiative Sound Collection, Shutterstock, Pond5).
  - Maintenance: last default-branch commit 2025-03-13, `pushed_at` 2026-03-03, not archived (GitHub API). VERIFIED. Slow.
- Feasibility on target: no for the README path (GPU required); small may run on CPU via Transformers but irrelevant because non-commercial.
- Licence implications: NonCommercial weights bar commercial release of outputs under the plain reading of CC BY-NC; rights decision stays reject.
- Reliability: high. Recommendation: reject.

## 3. Stable Audio Open (stable-audio-open-1.0)

- Source: HF card https://huggingface.co/stabilityai/stable-audio-open-1.0 (page itself public, files gated; checked 2026-12-04 cache). Licence: https://stability.ai/community-license-agreement ("Last Updated: July 5, 2024"), checked 2026-12-05. Paper arXiv 2407.14358, published Jul 19, 2024. Code: https://github.com/Stability-AI/stable-audio-tools .
- Findings:
  - Code: MIT (GitHub API licence MIT; LICENSE and LICENSES present). VERIFIED. Last commit/`pushed_at` 2026-05-26 / 2026-11-01; not archived.
  - Weights: HF card "License: Stability AI Community License". VERIFIED. CORRECTED: old note said "from memory ... UNVERIFIED"; new -> confirmed, with the card note "For commercial use, please refer to https://stability.ai/license".
  - Terms (Community License text read): free for research, non-commercial and limited commercial use; the stated intent preserves free access for people or organisations with annual revenue under US $1,000,000; commercial users "must register" with Stability AI; licences terminate if you or affiliates exceed $1,000,000 annual revenue (then request an enterprise licence); must give "Powered by Stability AI" attribution and the Notice text when distributing; you own outputs "to the extent permitted by applicable law"; may not use outputs to create or improve a foundational generative AI model; AUP applies. VERIFIED. The gated HF LICENSE.md was not readable (401), so it is unconfirmed that the HF file is byte-identical to the stability.ai page: UNVERIFIED (reason: gated, needs an HF login).
  - Hardware: card has no VRAM figure; says up to 47 s stereo 44.1 kHz; 1B params, F32 tensors; example code falls back to `device = "cpu"`. VERIFIED as stated. CPU speed and RAM: UNVERIFIED (reason: not documented, not measured).
  - Training data: 486,492 recordings, 472,618 Freesound and 13,874 FMA, CC0/CC BY/CC Sampling+ (card); card says the model is better at sound effects and field recordings than music.
- Feasibility on target: unknown; ~1B F32 weights (~4 GB) plus T5 encoder on 7.7 GB RAM is plausible only with care. Not tested.
- Licence implications: usable commercially only after registering with Stability AI and while revenue is under $1M; the registration step is a form/identity action Thando must do himself. Attribution obligations apply. Never claim output is copyright-free.
- Reliability: high for terms, medium for hardware. Recommendation: investigate later; a use for ambience/foley textures only.

## 4. YuE

- Source (current main, YuE2): https://github.com/multimodal-art-projection/YuE README + MODEL_LICENSE, checked 2026-12-05. Source (v1): HF card https://huggingface.co/m-a-p/YuE-s1-7B-anneal-en-cot , checked 2026-12-04 cache; paper arXiv 2503.08638, published Mar 11, 2025.
- Findings:
  - Code, agent skill, docs: Apache-2.0 (YuE2 README; GitHub API Apache-2.0). VERIFIED. Last commit/`pushed_at` 2026-11-01. The original YuE code lives on the `YuE-v1` branch.
  - Weights, YuE2 (main branch): README: "CC BY-NC 4.0 with additional creator permission" (MODEL_LICENSE). VERIFIED (README). Terms table: personal users, content creators and musicians may use YuE2 and monetise outputs with no fees or royalties; academic research and education are free for non-commercial use; companies must contact the team for a commercial weights licence. VERIFIED as the README table (full MODEL_LICENSE text not opened).
  - Weights, YuE v1 (HF cards): "released under the Apache License, Version 2.0", commercial projects encouraged, attribution to "YuE by HKUST/M-A-P" encouraged. VERIFIED. CORRECTED: first-pass note and [[Approved Models]] said YuE weights are CC BY-NC (that is YuE2 only; v1 is Apache-2.0 on the HF cards).
  - Hardware: README quick start "Linux, Python 3.12, NVIDIA GPU with BF16 support and 24 GB VRAM"; Windows, AMD, Apple and Intel paths are labelled experimental. VERIFIED. Card shows 6B-parameter BF16 stage-1 model.
- Feasibility on target: no. 24 GB VRAM class, 7B-scale models.
- Licence implications: the licence terms differ by model generation and by user type (individual creator vs company); register whichever is ever used with exact version. Moot on this laptop.
- Reliability: high. Recommendation: reject for this machine.

## 5. mido

- Source: https://github.com/mido/mido and https://pypi.org/pypi/mido/json
- "Mido is released under the terms of the MIT license." Latest PyPI 1.3.3, uploaded 2024-10-25. No release in about 13 months, so maintenance is slow; the library is small and stable. (First-pass finding, not re-checked this round; out of the unconfirmed list.)
- Pure Python, offline, free. Integration: low. APPROVED. Recommendation: use now.

## 6. pretty_midi

- Source: https://github.com/craffel/pretty-midi and https://pypi.org/pypi/pretty_midi/json
- MIT (LICENSE.txt). Latest PyPI 0.2.11.post0, uploaded 2026-07-28. Depends on numpy and mido; synthesis helpers need fluidsynth (separate licence, LGPL, not checked: UNVERIFIED, reason: out of scope this round).
- Integration: low. APPROVED. Recommendation: use now.

## 7. music21

- Source: https://github.com/cuthbertLab/music21 and https://pypi.org/pypi/music21/json
- "Released under the BSD (3-clause) license." Earlier versions: "before v2 can also be used under the LGPL license."
- Latest stable 10.5.2 uploaded 2026-10-28; pre-release 11.0.0b14 uploaded 2026-10-31. Actively maintained.
- Corpus: scores have their own copyrights and licences; the README says the music is believed public domain in most places but encodings are "either public domain or used by permission". A no-corpus build exists. Condition: do not redistribute corpus material without checking.
- Heavy install (corpus), slow import. Classification APPROVED WITH CONDITIONS. Recommendation: use now only if theory analysis is needed.

## 8. Spotify Pedalboard

- Source: https://github.com/spotify/pedalboard and https://pypi.org/pypi/pedalboard/json
- README: "`pedalboard` is licensed under the GNU General Public License v3." Bundled JUCE (dual-licensed) and LAME ("LGPLv2, upgraded to GPLv3 for inclusion").
- Windows: PyPI classifier "Operating System :: Microsoft :: Windows"; amd64 wheels; VST3 supported. Latest PyPI 0.9.26 (upload date not read: UNVERIFIED, reason: out of scope this round, low risk).
- Licence implications: GPL-3.0 is copyleft. Using it inside AUDIOFORGE makes the combined distributed work GPL-3.0 compatible. Generated audio is not itself covered (general GPL understanding, not stated by the source; legal review advised). Fine for a private or GPL-licensed tool; a problem if AUDIOFORGE is distributed closed-source.
- Classification APPROVED WITH CONDITIONS. Recommendation: investigate later (effects/reverb for ambient output).

## Open questions

1. ACE-Step v1.5 real CPU speed and peak RAM on this laptop (benchmark needed); whether Iris Xe works via the Intel XPU path.
2. ACE-Step v1.5 weight-repo LICENSE file (card says MIT; file not opened).
3. Stable Audio Open: HF-hosted LICENSE.md vs stability.ai text (gated), CPU speed, RAM.
4. YuE2 full MODEL_LICENSE text and creator-permission wording.
5. Pedalboard 0.9.26 release date; fluidsynth licence.
6. Confirmed: the laptop has no discrete GPU (per project CLAUDE.md), so question 5 of the first pass is closed.
