---
tags: [audioforge, genres, engine]
updated: 2026-12-06
---

# Genre Taxonomy

The taxonomy lives in code (`app/composers/genres.py`). It runs genre → subgenre → characteristics →
instrumentation → arrangement → production profile → evaluation.

The dashboard's **Genres** tab shows the live support matrix. Every status there is computed from the
real release library. None is typed in by hand.

## Status rules

| Status | Meaning |
|---|---|
| Experimental | No engine preset, or a preset with no rendered demo. |
| Partial | A preset and at least one demo, but fewer than 3 seeds, or not every demo passed QA. |
| Tested | A preset, 3 or more seeds, every demo passed the QA gates, and a groove test pins the pattern (`tests/test_genres.py`). |
| Production-ready | Tested, and Thando approved at least one demo after listening. |

QA gates measure technical cleanliness (loudness, peaks, clicks). They do not judge whether a track
sounds like its genre. Only a listener can judge that.

## Engine presets added 2026-12-06 (house and Afro-house first)

| Preset | Tempo (source status) | Groove pinned by a test |
|---|---|---|
| `house` | 120–126 (UNVERIFIED) | Kick on every beat, clap on 2 and 4, off-beat open hat, 16th closed hats, light swing (52 %). |
| `deep_house` | 118–124 (UNVERIFIED) | Four-on-the-floor, shaker 16ths, seventh chords, 2 bars per chord, sub bass. |
| `tech_house` | 123–126 (**VERIFIED**, Attack 2017) | Four-on-the-floor; 16th swing 58 %, inside the sourced 55–65 %; one-note rolling bass. |
| `afro_house` | 118–122 (**VERIFIED**, NI 2026; "118–122 often preferred") | Four-on-the-floor; shaker 16ths; rim timeline; high and low congas; bell lead; pluck arp. |
| `gqom` | 120–126 (UNVERIFIED) | **Broken** kick (Mixmag 2016, verified: "broken beats"); low toms; no kick on beats 2 and 4. |
| `ukg_2step` | 128–132 (**VERIFIED**, NI 2023, "around 130") | Kick on beat 1 and the "and" of beat 3 only; swung 16ths. |
| `amapiano` (older) | 110–114 (**VERIFIED**, NI 2025) | Log-drum bass on off-beats. No primary source for the log-drum envelope. |

### Demo results (2026-12-06, 20:32–21:07)

Six presets × seeds 1–3, 60 s, 2 candidates each: **18 of 18 release-ready, every QA gate passed.**
The matrix (`/api/genres`) computes all six as **Tested**. Nobody has listened yet, so none is
Production-ready. Amapiano has no demo yet. Log: `logs/genre-demos.log`.

## New instruments for these presets

- Congas (GM 63 and 64) and a low tom (GM 47).
- 16th-note swing (`swing16`).

See [[Instrument Library]].

## Genres in the matrix without a preset (Experimental)

Melodic house and techno, Bacardi, 3-step, kwaito, SA deep and soulful house, Afrobeats, Afropop,
highlife, Afro-fusion.

Each has a tempo source and status in [[Genre Research 2026-12-06]], or a stated gap.

## Not yet researched

Hip-hop, R&B, trap, drill, pop, rock, jazz, classical, reggae, dancehall, Latin, drum and bass,
dubstep, trance, techno, ambient-electronic subgenres.

None has a preset. Add each one to `genres.py` with a source before giving it a preset.

## Rules

- No profile imitates a named song or artist. Profiles describe shared conventions only.
- A tempo or groove claim needs a source and a status, as in [[Genre Research 2026-12-06]].

Related: [[Music Engine]] · [[Genre Library]] · [[Audio Engineering]] · [[AudioForge Index]]
