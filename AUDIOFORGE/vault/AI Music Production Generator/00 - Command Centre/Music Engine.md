---
tags: [audioforge, engine]
updated: 2026-12-06
---

# Music Engine

How a music track is made, in code order. Each step names the file that does it.

1. **Brief.** CLI flags, a JSON brief, or the dashboard: engine, style, duration, seed, variations.
   Code: `app/core/pipeline.py`.
2. **Composition.** `theory.compose(style, seed, …)` in `app/composers/theory.py`. It picks:
   - tempo, scale and key from the preset;
   - a functional-harmony progression;
   - form: intro, A, B, break, A2, B2, outro, in chord cycles;
   - motifs, developed by repeat, transpose, invert, rhythm and cadence;
   - bass patterns per genre (`GENRE_BASS`);
   - drum kits per genre (`DRUM_KITS`).
3. **Render.** `synth.render` places the notes with swing and slight humanised timing. It synthesises each
   note ([[Instrument Library]]), mixes the stems, adds reverb, and applies a 25 Hz high-pass.
4. **Candidates.** `variations` seeds are rendered. Each one is analysed (`app/audio/analysis.py`), and the
   best is selected.
5. **Master.** The mastering profile (`config/mastering-profiles.json`) sets loudness and true-peak
   targets. Then the quality gate runs.
6. **Rights.** Dependency and asset registers are checked; the result is a per-release rights audit.
7. **Package.** The release folder gets:
   - the master (FLAC or WAV) and an MP3 preview;
   - MIDI, artwork, optional video;
   - `manifest.json`, with status `AWAITING_HUMAN_APPROVAL` at best.

**Cancel.** A job can be cancelled before any candidate, inside a long-form render (polled before every
note), and before packaging. A cancelled job never writes a ready release.

**Long-form.** See [[Long-form]].

**Genres.** See [[Genre Taxonomy]].

**Noise and ambient.** These come from a separate engine: [[Noise Generation]], [[Ambient Production]].

## Quality evaluation framework (what exists, what does not)

| Layer | Exists | Tool |
|---|---|---|
| Technical gates | Yes | `analysis.py` + `master.quality_gate`: LUFS, true peak, LRA, clicks, DC, loop seams. |
| Deep audit | Yes | `app/audio/audio_audit.py`: band energy, centroid, roll-off, mono fold-down, repetition. |
| Long-form continuity | Yes | `scripts/transition_probe.py`, `variety_probe.py`, `width_probe.py`. |
| Groove correctness | Yes (2026-12-06) | `tests/test_genres.py` (symbolic). |
| Musical value | **No automatic measure.** | Blind listening packs (`scripts/listening_pack.py`) and Thando's ears. |

Related: [[System Map]] · [[Audio Pipeline]] · [[Technical Decisions]] · [[Quality Metrics]]
