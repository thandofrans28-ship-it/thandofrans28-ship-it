# Limitations and next measurable targets

## Update 2026-12-06 evening (overrides the older list where they disagree)

- Items 1–3 below are out of date: the suite runs on the laptop (231 pass), OmniRoute has 2 verified-free
  routes, and the vault is synced into the real Obsidian vault (`AUDIOFORGE_OBSIDIAN_AUDIT.md`).
- Item 7: long-form audio renders in chunks (up to 8 h verified).
- **Genre support is technical, not musical.** Six dance presets are "Tested": 3 seeds, QA passed, groove
  pinned by a test. No one has listened. The synthesised congas, toms and log drum are simple models.
- **Render speed:** a 200 s study movement takes 136 s, 102 s of it in additive pad synthesis.
- **8 h start delay:** 2 of 6 browser starts of the 8 h file took 9–11 s. Not reproduced or explained.
- **No vocals.** Voice cloning is researched only; the audited local repository's default weights are
  non-commercial.
- **No off-laptop backup** of about 27 GB of generated audio.
- **No album or batch automation** in the dashboard yet.

## Limitations (honest list)
1. **Built and tested on Linux, not on your Windows laptop.** `run.ps1` and `stop.ps1` were written but never executed (no PowerShell here). Their first real run is on the laptop.
2. **OmniRoute not tested.** The laptop was unreachable, so the free-model registry is empty and no free OmniRoute agent was used. Research and review fell back to Claude Code subagents inside your existing plan.
3. **Obsidian vault not integrated.** A local Obsidian-ready vault was created at `vault/`. It must be copied or linked into your real vault.
4. **Several policy and safety figures are UNVERIFIED.** YouTube Help, Spotify Support, Freesound, EBU, AAP/WHO and Hugging Face were blocked by this session's network. Loudness targets and the release checklist say so where it applies.
5. **Musical quality is not measured.** QA covers loudness, peaks, clicks, silence, balance, loops and repetition. It cannot say whether a track is good. The synth voices are simple (additive, FM, Karplus-Strong), and there are no vocals.
6. **The ambient "whale" and "birds" are stylised synthesis**, labelled as synthetic. They are not convincing imitations of animals, and are not meant to be.
7. **Music renders in memory.** Fine up to about 15 minutes; longer pieces would need chunked rendering, like the ambient engine has.
8. **The video is a static artwork plus an FFmpeg visualiser.** No Blender scenes. Video for audio over 10 minutes is rendered as a 60 s preview by default (`config/stable.json` → `video`), to protect an 8 GB laptop.
9. **The improvement loop tunes four settings only**, and only by technical metrics. It cannot invent new synthesis methods.
10. **The click detector** uses a fixed 25× local-RMS threshold. It is tested on inserted clicks and clean noise, but not tuned on a large corpus.
12. **Long thunderstorms fail QA.** The 90 s `bench-thunderstorm` brief fails on all 6 candidates: loudness lands at −26 to −34 LUFS against −23 ±1. Thunder peaks hit the −1 dBTP ceiling, and the ambient profile has no limiter. This needs a generator fix, not a looser gate.
11. **Neural generation (Engine E)** is not installed: no candidate is verified as free, commercially licensed and runnable on the laptop's hardware.

## Next measurable improvement targets
| Target | Metric | Now | Goal |
|---|---|---|---|
| Thunderstorm 90 s benchmark | pass rate | 0/1 (benchmark pass rate 0.8) | pass → benchmark 1.0 |
| Laptop validation | `run.ps1 -Mode test` passes on Windows | not run | 62/62 pass |
| Demo time on laptop | `run.ps1 -Mode demo` wall time | 340 s / 1.4 GB peak in the cloud container; laptop unknown | < 10 min, peak RAM < 2 GB |
| Thunderstorm first-try pass rate | share of candidates passing QA on attempt 1 | 0 of 6 on the 90 s brief (stable-2) | ≥ 80 % |
| Music variety | mean pairwise fingerprint distance across 10 same-style seeds | not yet benchmarked | track and raise |
| Human ratings | 1–5 listening score per approved release, stored in the manifest | none | ≥ 4 average before any publishing |
| OmniRoute | verified free routes in the registry | 0 | ≥ 1, logged with its test |
| Policy verification | UNVERIFIED items in the release checklist | 6 | 0 |
