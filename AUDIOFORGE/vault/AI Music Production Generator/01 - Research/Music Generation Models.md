# Music Generation Models and Libraries

Research date: 2026-12-04. Date last checked for every source below: 2026-12-04.
Related: [[Approved Models]], [[Open Source Repositories]]

Target: Windows laptop, 8 GB RAM, probably no discrete GPU (unconfirmed).

## Method limits (read first)

- huggingface.co did not resolve from the research session (host outside the allowed network list). No Hugging Face model card was read. Every weight-licence claim for ACE-Step, MusicGen (model card), Stable Audio Open and YuE-on-HF is therefore taken from the GitHub README or marked UNVERIFIED.
- GitHub pages gave commit counts but not last-commit dates. The GitHub API returned 403. Maintenance is judged from PyPI upload dates and README news where available, otherwise UNVERIFIED.
- Status labels: VERIFIED = primary source seen this session; UNVERIFIED = not seen on a primary source.

## Summary table

| Name | Code licence | Weight licence | Min hardware | Classification | Recommendation |
|---|---|---|---|---|---|
| ACE-Step | Apache-2.0 | UNVERIFIED (README silent) | "Reduced Max VRAM to 8GB" (GPU); CPU-only not documented | UNVERIFIED (weights) | Investigate later |
| MusicGen / AudioCraft | MIT | CC-BY-NC 4.0 | GPU, 16 GB recommended for medium | NON-COMMERCIAL | Reject for production |
| Stable Audio Open (stable-audio-tools) | MIT | UNVERIFIED (gated on HF) | VRAM not stated | UNVERIFIED | Investigate later |
| YuE (multimodal-art-projection) | Apache 2.0 | CC BY-NC 4.0 with additional creator permission | 24 GB VRAM NVIDIA GPU | NON-COMMERCIAL | Reject |
| mido | MIT | n/a | pure Python | APPROVED | Use now |
| pretty_midi | MIT | n/a | pure Python | APPROVED | Use now |
| music21 | BSD 3-clause | n/a (corpus has own terms) | pure Python | APPROVED WITH CONDITIONS | Use now (optional) |
| Pedalboard | GPL-3.0 | n/a | CPU, Windows wheels | APPROVED WITH CONDITIONS | Investigate later |

## 1. ACE-Step

- Source: ACE-Step README, https://github.com/ace-step/ACE-Step . Also fetched https://github.com/ACE-Music/ACE-Step (loaded with no redirect; README clones from the lowercase org). Publication date: undated page; README news dated 2026.01.28.
- Source: LICENSE file, https://raw.githubusercontent.com/ace-step/ACE-Step/main/LICENSE .
- Findings:
  - Code licence: "This project is licensed under Apache License 2.0". LICENSE file opens "Apache License / Version 2.0, January 2004". VERIFIED.
  - Weights licence: README links to Hugging Face and ModelScope but states no weight licence. UNVERIFIED.
  - Commercial use of outputs: no explicit statement. README licence section mentions "applications in creative production, education, and entertainment" but does not address commercial use. UNVERIFIED.
  - Hardware: "Reduced Max VRAM to 8GB, making it more compatible with consumer devices" (May 2025 update). README says "Offload model weights to CPU to save GPU memory." No CPU-only inference mode or RAM figure stated. Windows with NVIDIA needs CUDA PyTorch (example cu126).
  - Disk size: not stated.
  - Maintenance: 271 commits; Releases section empty; news item "Released ACE-Step v1.5" dated 2026.01.28. Last commit date not seen.
- Technical implications: GPU-oriented. On a CPU-only 8 GB laptop it is probably impractically slow or fails; UNVERIFIED, test needed.
- Licence implications: code is permissive; weights and output terms must be read on the Hugging Face model card before any commercial use.
- Reliability: high for code licence, none for weights.
- Outstanding: HF model card licence; CPU-only speed; v1.5 weights licence; disk size.
- Offline: yes after weights download (inferred, UNVERIFIED). Free without usage charges: yes (local).
- Pros: modern, long-form music, permissive code. Cons: GPU-class, heavy. Integration: high.

## 2. Meta AudioCraft / MusicGen

- Source: https://github.com/facebookresearch/audiocraft (README). Undated page; 253 commits, Releases empty, 371 open issues.
- Source: https://github.com/facebookresearch/audiocraft/blob/main/docs/MUSICGEN.md
- Findings:
  - Code: "The code in this repository is released under the MIT license as found in the LICENSE file." VERIFIED.
  - Weights: "The models weights in this repository are released under the CC-BY-NC 4.0 license as found in the LICENSE_weights file." VERIFIED (README). Model card on HF not read.
  - Hardware: "AudioCraft requires a GPU with at least 16 GB of memory" for the medium model; "we recommend 16GB"; "you must have a GPU." Smaller GPUs can handle shorter sequences or the small model.
  - Training data not provided: "we do NOT provide any of the datasets".
  - Maintenance: last commit date not seen; UNVERIFIED.
- Technical: not viable on CPU-only 8 GB. Licence: non-commercial weights bar commercial production.
- Reliability: high. Outstanding: archived status and last commit date.
- Offline: yes after download. Free: yes. Integration: medium. Recommendation: reject.

## 3. Stable Audio Open

- Source: https://github.com/Stability-AI/stable-audio-tools (undated; 181 commits).
- Findings:
  - Code: MIT (sidebar and LICENSE file). VERIFIED.
  - Weights: README only says to accept the terms "once you've accepted the terms for the model on Hugging Face". Licence text not seen. From memory (not verified this session) the weights fall under the Stability AI Community Licence with a revenue threshold. UNVERIFIED, do not rely on it.
  - VRAM: not specified.
  - Last commit: not determinable.
- Outstanding: HF model card licence, commercial threshold, hardware, 47-second clip limit (memory, unverified).
- Offline after gated download. Integration: medium. Recommendation: investigate later after HF access.

## 4. YuE

- Source: https://github.com/multimodal-art-projection/YuE (README, undated; 229 commits).
- Findings:
  - Code, agent skill and docs: "Apache 2.0".
  - Weights: "CC BY-NC 4.0 with additional creator permission" (MODEL_LICENSE). Bars illegal, harmful, deceptive or unethical uses.
  - Hardware: "NVIDIA GPU with BF16 support and 24 GB VRAM" for the quick start; Windows, AMD, Apple, Intel paths are experimental (docs/hardware.md, not read).
  - Commercial: personal users, content creators and musicians may use YuE2 and monetise outputs with no fees; academic use limited to non-commercial; companies must contact the team for a commercial weights licence. Fetched summary, wording paraphrased by the tool, exact quote not captured; re-read MODEL_LICENSE before relying on it.
- Technical: far beyond an 8 GB CPU laptop. Recommendation: reject.

## 5. mido

- Source: https://github.com/mido/mido and https://pypi.org/pypi/mido/json
- "Mido is released under the terms of the MIT license." Latest PyPI 1.3.3, uploaded 2024-10-25. No release in about 13 months, so maintenance is slow; the library is small and stable.
- Pure Python, offline, free. Integration: low. APPROVED. Recommendation: use now.

## 6. pretty_midi

- Source: https://github.com/craffel/pretty-midi and https://pypi.org/pypi/pretty_midi/json
- MIT (LICENSE.txt). Latest PyPI 0.2.11.post0, uploaded 2026-07-28. Depends on numpy and mido; synthesis helpers need fluidsynth (separate licence, LGPL, not checked).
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
- Windows: PyPI classifier "Operating System :: Microsoft :: Windows"; amd64 wheels; VST3 supported. Latest PyPI 0.9.26 (upload date not read).
- Licence implications: GPL-3.0 is copyleft. Using it inside AUDIOFORGE makes the combined distributed work GPL-3.0 compatible. Generated audio is not itself covered (general GPL understanding, not stated by the source; legal review advised). Fine for a private or GPL-licensed tool; a problem if AUDIOFORGE is distributed closed-source.
- Classification APPROVED WITH CONDITIONS. Recommendation: investigate later (effects/reverb for ambient output).

## Open questions

1. ACE-Step, Stable Audio Open weights licences and output terms (needs huggingface.co access).
2. ACE-Step CPU-only feasibility and disk size.
3. Last-commit dates for all GitHub repos (API 403).
4. Pedalboard 0.9.26 release date.
5. Whether the laptop has a discrete GPU.
