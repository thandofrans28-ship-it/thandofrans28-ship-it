# Architecture map — 12 Dec 2026 (mission Part 2)

The mission's 21 modules, mapped to the code that exists. Interface = the function other modules call.
No rewrite was done: the modules already communicate through these functions and plain JSON manifests.

| # | Module | Code | Interface | State |
|---:|---|---|---|---|
| 1 | Creative direction / planning | `app/core/pipeline.py` `plan()`; `app/core/batch.py` `plan_album()` | brief dict → plan dict | exists |
| 2 | Composition | `app/composers/theory.py` `compose()` | style, seed, duration → `Composition` (notes, sections, motif) | exists |
| 3 | Genre-specific generation | `theory.PRESETS`, `DRUM_KITS`, `GENRE_BASS`; `app/composers/genres.py` (catalogue + matrix) | preset key | 7 groove-tested genres; 28 of the mission's 48 not started (`reports/genre-matrix-2026-12-12.md`) |
| 4 | Instruments / sound | `app/composers/synth.py` (synthesised voices, drums); `app/integrations/soundfont.py` (GM samples, new) | `synth.render(comp, …)`; `rendition(release)` | exists |
| 5 | Arrangement | sections in `theory.compose`; long-form section planner in `app/core/longform.py` | inside `Composition.sections` | basic: no builds/drops engine |
| 6 | Audio processing | `app/core/dsp.py` | Butterworth filters, ADSR, pan, synthetic-IR reverb, crossfade, fades | exists; no compressor or EQ module beyond filters and the master limiter |
| 7 | Mixing | fixed per-track gain, pan and reverb send (`synth.MIX`), summed in `synth.render` | — | no separate mix stage |
| 8 | Mastering | `app/mastering/master.py` `master()`, `quality_gate()`; `config/mastering-profiles.json` | wav in → wav out + report | exists, per-profile |
| 9 | Noise / ambience | `app/engines/ambient.py`, `app/engines/presets.py` | `render_soundscape(layers, …)` | exists |
| 10 | Long-form | `app/core/longform.py` `produce_longform()` | mode, minutes, seed | exists (8 h verified) |
| 11 | QA | `app/audio/analysis.py` `analyse()`; `app/audio/audio_audit.py` | wav → report dict | exists |
| 12 | Batch | `app/core/batch.py` `create/tick/cancel/export` | briefs → batch JSON in `logs/batches/` | exists |
| 13 | Album | `batch.plan_album()` + export (`playlist.m3u8`, `tracks.csv`, `metadata.json`) | — | exists |
| 14 | Metadata | `app/core/metadata.py` `build()/write()` | manifest → metadata JSON + tags | exists |
| 15 | Artwork / visuals | `app/visualisation/visuals.py` (artwork, spectrogram, thumbnail, audio-reactive MP4) | — | exists |
| 16 | Export | `app/export/export.py` (MIDI, MP3, WAV tags) | — | exists |
| 17 | Project / release management | `releases/<job>/manifest.json`, `app/core/library.py` `scan()` | manifest schema | exists; releases stop at AWAITING_HUMAN_APPROVAL |
| 18 | Backup / recovery | `scripts/backup_manifest.py`, `scripts/backup.py` (new), `scripts/reproduce.py` (new) | CLI | tooling verified; no second drive |
| 19 | Agent orchestration | `app/integrations/free_agent.py` | fail-closed free routes | exists |
| 20 | Dashboard | `app/dashboard/server.py` + `index.html` | local HTTP API on 127.0.0.1:8765 | exists |
| 21 | Commercial readiness | `app/core/rights.py` (rights audit per release); research in `reports/` and the vault | — | rights audit exists; research partial |

Jobs and processes: `app/core/jobs.py` (registry in `logs/jobs/`, cancel flags, memory-headroom guard).

## Gaps worth fixing next (not done this session)

- A separate **mix stage** (per-stem EQ/compression) between `synth.render` and `master`. Today mixing is fixed per voice.
- An **arrangement engine** for builds, drops and breakdowns per genre (module 5). Needed before techno, trance, DnB and dubstep can sound right.
