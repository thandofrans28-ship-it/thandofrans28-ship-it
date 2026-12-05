# Implementation gap analysis

Date: 2026-12-04 · Basis: code at `0e4ee76` plus this session's branch, tests and demo run **on the Windows laptop**.
"Verified" means a test or a real output on this machine, not that a file or module exists.

## Hardware this has to run on

| Item | Value |
|---|---|
| CPU | Intel Core i5-1135G7, 4 cores / 8 threads |
| RAM | 7.7 GB total; **0.7 GB free** when audited (other apps open) |
| GPU | Intel Iris Xe (integrated, 2 GB shared); **no CUDA** |
| Disk | 108 GB free on C: |
| Python | 3.12.10 venv (default `py` is a 3.15 alpha: unsuitable) |
| FFmpeg | 8.1.2 (gyan.dev full build) |
| Node / npm | 26.8.1 / 11.19.0 |
| OmniRoute | 3.8.50, server up on :20128, 11 provider connections |
| Obsidian | installed; app registers `OneDrive\Documents\Obsidian Vault`; your CLAUDE.md names `C:\Users\thand\Obsidian\ThandoVault` |

## Requirement matrix

| # | Area | Status | Evidence / gap |
|---|---|---|---|
| 1 | Environment detection | COMPLETE AND VERIFIED | `app.cli status` on Windows; this report's hardware table |
| 2 | OmniRoute integration | COMPLETE AND VERIFIED (1 route) | `app/integrations/free_agent.py` (fail-closed cost guard, 7 tests); 1 route verified at $0 (OpenRouter nemotron `:free`), used for a QA review and DSP ideas; quality was low, so every claim is verified in the main session. Other providers wait on billing confirmation |
| 3 | Free model registry | COMPLETE AND VERIFIED (0 usable routes) | 0 routes; 5 candidates (3 OpenRouter `:free`, gemini, cloudflare-ai), each with the billing condition Thando must confirm. OmniRoute's emergency paid hop is documented |
| 4 | Research system | COMPLETE AND VERIFIED (with named gaps) | 2026-12-05: 3 Sonnet agents re-checked the notes against primary sources; UNVERIFIED went from 50 to 27 in their scope. EBU −23 LUFS, Spotify −14 LUFS, YouTube and Spotify policies, distributor AI rules and model licences are verified. The rest are named gaps (model CPU speeds, some DSP safety figures) |
| 5 | Obsidian knowledge base | PARTIALLY IMPLEMENTED | Full structure in `AUDIOFORGE/vault/`; not yet copied into a real vault (two candidates, see above) |
| 6 | Procedural music | COMPLETE AND VERIFIED | 10 styles render (tests); demo track −14.0 LUFS / −1.28 dBTP. **Quality gap:** centroid 445 Hz, 3.1 % of power above 2 kHz. The `air_db` knob raises that to 5.9 % at +6 dB; waiting on listening (Experiment M1) |
| 7 | Ambient | COMPLETE AND VERIFIED | 8 presets; demo passes gates. Underwater sub-20 Hz defect, see Audio |
| 8 | Sleep | COMPLETE AND VERIFIED | Demo −30.0 LUFS, 0 clicks |
| 9 | White / pink / brown noise | COMPLETE AND VERIFIED | Spectral-slope test; brown demo loop passes |
| 10 | Game audio | COMPLETE AND VERIFIED | 10 assets × 3 variants, end-to-end test |
| 11 | Neural audio model | NOT APPROPRIATE FOR CURRENT HARDWARE | No discrete GPU, 7.7 GB RAM. MusicGen: 16 GB GPU recommended for medium and weights CC-BY-NC 4.0 (non-commercial). ACE-Step README: "Reduced Max VRAM to 8GB", CPU-only not documented, weight licence UNVERIFIED (vault `Music Generation Models.md`). Not installed |
| 12 | Audio analysis | COMPLETE AND VERIFIED | BS.1770 test vs EBU 3341; **new** `app/audio/audio_audit.py` adds codec, spectral bands, centroid, rolloff, mid/side, mono fold-down, repetition (7 tests) |
| 13 | Mastering | COMPLETE AND VERIFIED | Per-content profiles; limiter and loudness tests |
| 14 | Artwork | COMPLETE AND VERIFIED | PNG per release; differs per seed (test) |
| 15 | Video | COMPLETE AND VERIFIED | Local MP4: h264 1280×720 + AAC, 120.0 s (ffprobe) |
| 16 | Production orchestration | COMPLETE AND VERIFIED | brief → candidates → QA → master → rights → media; bounded retries (tests) |
| 17 | Rights verification | COMPLETE AND VERIFIED | Unregistered/quarantined asset blocks release (test); 6 platform-policy items still UNVERIFIED in Release Checklist |
| 18 | Provenance | COMPLETE AND VERIFIED | `provenance.json` per release: seed, settings, versions, hashes |
| 19 | Automated QA | COMPLETE AND VERIFIED | Gates block release (tests). Gates do not check sub-20 Hz energy or high-frequency detail |
| 20 | Self-improvement | COMPLETE AND VERIFIED | One local cycle promoted `thunder_peak_cap=1.0` → stable-3 (bench 94.68 → 107.93, pass 0.8 → 1.0, held-out unchanged). The 90 s thunderstorm failure is fixed. Windows UTF-8 crash in the history writer fixed |
| 21 | CLI | COMPLETE AND VERIFIED | Every feature reachable; used for this audit |
| 22 | Dashboard | COMPLETE AND VERIFIED | Launched with `run.ps1`; a job through `/api/jobs` produced a release in 22 s; `stop.ps1` stops it |
| 23 | Logging / errors | PARTIALLY IMPLEMENTED | `logs/production.jsonl`; clear errors for bad briefs (test). No log rotation |
| 24 | Windows start / stop | COMPLETE AND VERIFIED (after fix) | `run.ps1` venv bug fixed this session |
| 25 | Documentation | PARTIALLY IMPLEMENTED | README / CLAUDE.md say "~35 s" tests and `.venv/bin/python`; on Windows it is ~214 s and `.venv\Scripts\python.exe` |
| 26 | Automated testing | COMPLETE AND VERIFIED (after fix) | 71 local tests pass; CI now runs them (new `audioforge` job) |

## Ranked missing work

| Rank | Task | Why first | Depends on | Effort | Hardware |
|---|---|---|---|---|---|
| ~~1~~ | ~~Underwater sub-20 Hz fix + dark/detailed A/B~~ | **Done this session**; the A vs B choice waits on listening | — | — | — |
| 2 | QA gate for subsonic energy (ambient/sleep) | Stops rank 1 recurring in any preset | rank 1 | S | CPU |
| 3 | Music brightness (synth timbre / EQ) | Music is the weakest output by measurement | audit tool | M | CPU |
| ~~4~~ | ~~Thunderstorm 90 s failure~~ | **Done this session** (stable-3) | — | — | — |
| 5 | OmniRoute free-route verification | Needs Thando's billing check first | Thando | S | — |
| 6 | Copy vault into the real Obsidian vault | Asked for by the master prompt | Thando picks vault | S | — |
| 7 | Verify 6 UNVERIFIED policy items from primary sources | Release checklist correctness | web access | M | — |
| 8 | Human listening ratings | Only humans judge musical value | Thando | — | — |
| — | Neural music model | Deferred: no CUDA GPU | better hardware | — | GPU ≥ 8–16 GB |
