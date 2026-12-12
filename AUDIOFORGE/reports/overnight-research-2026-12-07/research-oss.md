# OSS research: new candidates for AudioForge (2026-12-07)

Read-only. Nothing installed or downloaded. Scope: candidates NOT already in
`Open Source Research 2026-12-06.md` and `Music Tools and Licences 2026-12-06.md`,
plus gap items those notes listed (pretty_midi, music21, FluidSynth wrapper,
pyloudnorm, GeneralUser GS licence file) and status changes.

**Method.** Code licence and activity: `gh api repos/OWNER/REPO` (`license.spdx_id`,
`pushed_at`, `archived`, stars). Wheels and PyPI licence: `https://pypi.org/pypi/NAME/json`,
filtered for `win_amd64`, `py3-none-any` and `cp311/312/313`. Weights and licence
text: read from the repo's LICENSE or README via `gh api`. Where GitHub and PyPI
disagree, the row says so. Tool calls used: about 15 of 45.

**Rules applied.** No licence = reject for code reuse. GPL/AGPL: separate tool only,
never copied in. Nothing here is a legal opinion.

## Pedalboard (already in vault, status re-checked)

- Code licence: **GPL-3.0** (GitHub API, pushed 2026-11-09, not archived). PyPI metadata agrees: "GNU GENERAL PUBLIC LICENSE".
- Windows wheels: present for cp311 (59), cp312 (37), cp313 (13), so the install works on Thando's 3.11–3.13 setup.
- Status: **unchanged**. Use it only in a separate, local script. Do not ship it in the app.

## Status changes to existing rows

- **GeneralUser GS:** the vault's API result (`NONE`) is because the licence is in `documentation/LICENSE.txt`, not at the repo root. The file exists (2317 bytes) and says: "use without restriction for your own music creation, private or commercial", with a sample-provenance caveat. Gap closed. The caveat is real: the author cannot verify every sample.
- **stable-audio-tools (code):** `stability-ai/stable-audio-tools` is **MIT** (GitHub API, pushed 2026-11-01). Previously UNVERIFIED. The model-weights licence (Stability Community, USD 1M revenue cap) is unchanged. Gated and GPU.
- **pyloudnorm:** MIT, confirmed (PyPI `license_expression`). Repo is `csteinmetz1/pyloudnorm`.
- **pretty_midi:** MIT (GitHub and PyPI), pushed 2026-11-08. Gap closed.
- **music21:** BSD-3-Clause (GitHub and PyPI), pushed 2026-11-18. Gap closed.
- **FluidSynth Python wrapper:** `nwhitehead/pyfluidsynth` is LGPL-2.1 (GitHub, pushed 2026-11-23). PyPI 1.4.0 has an sdist only (no Windows wheel), so it needs the native fluidsynth DLL. Gap closed.
- **Essentia, madmom:** unchanged (rejected in the 2026-12-06 note).

## New candidates

Columns: Name | Repo | Code licence (SPDX, API) | Weights licence | Commercial use | Last push / archived | Key deps | Windows wheels | CPU-only OK | Difficulty | Benefit to AudioForge | Recommendation

| Name | Repo | Code licence | Weights | Commercial | Last push / archived | Key deps | Windows wheels | CPU | Difficulty | Benefit | Recommendation |
|---|---|---|---|---|---|---|---|---|---|---|---|
| beat_this | github.com/CPJKU/beat_this | MIT (LICENSE file, read) | MIT; README says "code and published model weights are released under MIT". Training data has some copyrighted/CC-limited files; the README says the user must assess that | Yes, on the MIT reading (the training-data caveat is noted) | pushed 2026-05-28, not archived | PyTorch | py3-none-any (PyPI `beat-this` 1.1.0) | Yes (torch on CPU; README shows device option) | Med (torch dep) | Beat and downbeat tracking for QA and tempo checks. A permissive alternative to madmom, whose models are CC BY-NC-SA | **TRIAL**, in tests or dev only; the torch dependency stays out of the core |
| libebur128 / pyebur128 | github.com/jiixyj/libebur128 (C lib, MIT, pushed 2026-11-20). `jiixyj/pyebur128` returns 404 on GitHub | MIT (C lib). PyPI `pyebur128` 0.1.1: license MIT | n/a | Yes | libebur128 pushed 2026-11-20, not archived | C library; Python binding | cp311, cp312 win_amd64 | Yes | Low | Independent EBU R128 (integrated LUFS, true peak) reference to cross-check our own meter and gates | **TRIAL**, tests only. A second implementation pins our numbers. The GitHub repo for the binding moved, so cite the PyPI page |
| pyo | github.com/belangeo/pyo | LGPL-3.0 (API) | n/a | Yes under LGPL. Dynamic linking; a modified library needs LGPL terms | pushed 2026-10-26, not archived | C DSP core, PortAudio | cp311, cp312, cp313 win_amd64 (plus generic win_amd64) | Yes | Med | C-speed oscillators, FM, wavetable, granular and reverb, which NumPy does slowly. Potential speed-up for the synth engine | **TRIAL** as a benchmark against the NumPy synth. Adopt only if the speed-up is measured and the LGPL terms are accepted |
| music21 | github.com/cuthbertLab/music21 | BSD-3-Clause | n/a | Yes | pushed 2026-11-18, not archived | numpy, matplotlib and others (heavy) | py3-none-any (PyPI 10.5.2) | Yes | Low–Med | Music theory helpers and MusicXML export for notation hand-off. Overlaps the existing `app/composers` theory code | **TRIAL** for MusicXML export only; keep it out of the core unless needed |
| pyfluidsynth (+ fluidsynth CLI) | github.com/nwhitehead/pyfluidsynth | LGPL-2.1 (API) | Uses GeneralUser GS (LICENSE.txt, free commercial) | Yes. LGPL: dynamic linking | pushed 2026-11-23, not archived | Native libfluidsynth DLL | **No Windows wheel** (PyPI sdist only) | Yes | Med (native DLL) | MIDI to WAV rendering with a free SoundFont. Gap closed | **TRIAL** using the fluidsynth CLI through `subprocess` (no wrapper needed). The wrapper is not worth an extra dependency |
| DawDreamer | github.com/DBraun/DawDreamer | GPL-3.0 | n/a | Yes for output. Shipping the library triggers GPL source duties | pushed 2026-11-01, not archived | JUCE-based host, VST3 | cp311 (7), cp312 (4), cp313 (2) win_amd64 | Yes (offline render) | Med | Offline render of VST3 instruments (Surge XT, Vital) and effect graphs to WAV, from a dev script. Overlaps pedalboard | **TRIAL as a separate local tool only**. Never ship it |
| Csound + ctcsound | github.com/csound/csound (LGPL-2.1, pushed 2026-12-06). github.com/csound/ctcsound (LGPL-2.1, pushed 2023-05-31) | LGPL-2.1 | n/a | Yes under LGPL | csound active; ctcsound stale (2023) | Csound native build | **ctcsound: sdist only, no Windows wheel** | Yes | High | Mature synthesis language (FM, granular, physical models). Installation is the cost | **WATCH.** Reject for now: no Windows wheel and a stale binding |
| partitura | github.com/CPJKU/partitura | Apache-2.0 | n/a | Yes | pushed 2026-11-27, not archived | numpy, scipy, others | sdist only on PyPI (pure Python) | Yes | Med | Symbolic MIDI/MusicXML analysis (key, voice, alignment) for QA of generated scores | **WATCH.** Useful if we ever analyse scores; not needed for generation |
| python-soxr | github.com/dofuuz/python-soxr | GitHub says NOASSERTION; PyPI `license_expression` LGPL-2.1-or-later | n/a | Yes under LGPL | pushed 2026-11-29, not archived | native libsoxr | cp311, cp312 win_amd64 | Yes | Low | High-quality resampling | **REJECT for now.** `scipy.signal.resample_poly` (SciPy is already a dependency) covers it. Stdlib-first |
| sounddevice | github.com/spatialaudio/python-sounddevice | MIT | n/a | Yes | pushed 2026-11-14, not archived | PortAudio (bundled on Windows) | Yes (PyPI wheels) | Yes | Low | Live playback of long-form streams, only if the dashboard needs live preview | **WATCH.** The generator is offline; the dashboard's native `<audio>` player meets P0 |
| TinySoundFont | github.com/schellingb/TinySoundFont | MIT | n/a | Yes | pushed 2026-11-16, not archived | Single C header | None (needs a C build or DLL) | Yes | High | SF2 rendering without the FluidSynth DLL | **WATCH.** Fallback only if FluidSynth proves hard to ship |
| stable-audio-tools | github.com/Stability-AI/stable-audio-tools | MIT (verified this session) | Stability Community (see vault) | Code yes; weights per the Stability licence | pushed 2026-11-01, not archived | PyTorch, diffusers | Not checked | No (GPU) | High | Code is now clean; weights are the blocker | **WATCH**, GPU only (see vault) |
| pretty_midi | github.com/craffel/pretty-midi | MIT | n/a | Yes | pushed 2026-11-08, not archived | mido, numpy | pure Python | Yes | Low | Reading generated MIDI for note and tempo QA. Gap closed | **WATCH.** `mido` (already a dependency) covers the need; add only if QA needs note-level analysis |

## Rejected or watch-only (new candidates)

| Name | Reason |
|---|---|
| **abjad** (`abjad/abjad`) | **Licence conflict.** GitHub says GPL-3.0; PyPI metadata says MIT. Reject until the LICENSE file is read. Not needed anyway |
| mingus | GPL-3.0 (GitHub and PyPI). Separate tool only. We have our own theory code |
| aubio | GPL-3.0. Its only Windows wheel on PyPI is cp35 (stale). Reject |
| pyAudioAnalysis | Apache-2.0 and active, but a heavy dependency set (sklearn, hmmlearn, eyed3, pydub). Reject for the core; watch for QA features |
| auraloss | Apache-2.0, but last push 2024-07 and it needs PyTorch. Reject |
| torchcrepe | MIT, but PyTorch-based pitch tracking. Watch for monophonic QA only |
| crepe (`marl/crepe`) | MIT, stale (2024-08), TensorFlow. Reject |
| pyrubberband / rubberband | pyrubberband ISC, but it calls the rubberband CLI. Rubberband is GPL-2.0 (or a commercial licence). Separate tool only; reject for the core |
| pysndfx (`carlthome/python-audio-effects`) | **Archived** (true). Calls the sox binary. Reject |
| midi2audio | MIT, but a thin wrapper over the fluidsynth CLI. Call `subprocess` directly instead |
| miditoolkit | MIT, last push 2024-06. Stale; `mido` covers it |
| MIDIUtil | GitHub NOASSERTION; last push 2022-04. Reject |
| python-rtmidi | Realtime MIDI I/O, which the offline generator does not need. Reject |
| pydub | MIT, but needs the ffmpeg binary. FFmpeg is already optional in AudioForge. Reject |
| Faust (`grame-cncm/faust`) | GitHub NOASSERTION; COPYING not found at the root, so its licence is unverified. High integration cost. Reject for now |
| GitHub key-detection repos (`openmirlab/skey-infer`, `dmckean44/keysh`, etc.) | MIT, but 0–1 stars and recent. Not vetted. Do not use without a proper review |
| RPP writer, drum-synthesis libraries | Search returned no mature Python project. Recommendation: write the RPP text format (plain text) and drum synthesis (NumPy) in-house. Stdlib-first |

## Integration ranking (top 10, best first)

1. **beat_this** (MIT code and weights): clean beat and downbeat QA without madmom's non-commercial models. Put it in tests, not the core.
2. **libebur128 / pyebur128** (MIT): a second EBU R128 implementation that pins our LUFS and true-peak gates in tests.
3. **pyo** (LGPL-3.0-or-later): C-speed FM, wavetable and granular DSP, with Windows wheels for 3.11–3.13. Benchmark against NumPy before adopting.
4. **pyfluidsynth / fluidsynth CLI** (LGPL-2.1): MIDI to WAV with GeneralUser GS (free commercial). Use the CLI via `subprocess`; there is no Windows wheel for the wrapper.
5. **music21** (BSD-3-Clause): MusicXML export for notation hand-off. Pure Python with wheels.
6. **DawDreamer** (GPL-3.0): offline render of VST instruments to WAV, as a local dev tool only. Never shipped.
7. **pedalboard** (GPL-3.0, confirmed): keep as a local-only effects tool, as already decided.
8. **partitura** (Apache-2.0): symbolic MIDI and MusicXML analysis, if we analyse scores later.
9. **sounddevice** (MIT): live preview only, if the dashboard ever needs it. Not needed for offline generation.
10. **pretty_midi** (MIT): note-level QA of generated MIDI. `mido` covers most of it, so add it only if needed.

## Gaps not checked

- beat_this: the training-data licence caveat for individual files (stated by the README, not audited).
- pyo: whether a Windows `pip` install works without Visual C++ build tools (wheels are present; not installed).
- stable-audio-tools: Windows wheel status (not a wheel project).
- Faust: COPYING not located; GitHub licence reads NOASSERTION.
- python-soxr: GitHub NOASSERTION; the PyPI licence is LGPL-2.1-or-later, which should be confirmed against the repo.
- Wheel checks grep only `win_amd64` and `py3-none-any`; no install was attempted.
- Benchmarks: none run. Speed claims for pyo and beat_this are unmeasured.

## Notes

- PyPI licence metadata can disagree with the repo (abjad). The repo LICENSE file wins.
- No candidate here changes the vault's "no paid model, no GPU, R0" stance.
