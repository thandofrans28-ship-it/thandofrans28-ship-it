---
tags: [audioforge, engine, instruments]
updated: 2026-12-06
---

# Instrument Library

Every instrument is synthesised in code (`app/composers/synth.py`). There are no samples. Every sound is
original and synthetic, and is labelled synthetic.

## Pitched voices

The v1 voices are the stable baseline. v2 has challenger variants of pad, strings, lead and bass.

| Voice | Method | Used for |
|---|---|---|
| `pad`, `strings` | Additive (14 partials, 3 detuned copies), slow ADSR | Chords. |
| `keys`, `keys_hi` | FM, electric-piano-like | Chords and melody (house, deep house, lofi). |
| `pluck` | Karplus-Strong (single IIR) | Melody, arpeggio. |
| `bell` | FM bell | Melody (ambient, Afro house). |
| `lead` | Filtered saw-like lead | Melody (cinematic, gqom). |
| `bass`, `sub` | Bass with harmonics; pure sub | Basslines. |
| `logdrum` | Pitch-dropping percussive bass | Amapiano. The envelope is an assumption; no source. |

## Drums (GM note numbers)

| Note | Sound | Added |
|---|---|---|
| 36 | Kick (pitch sweep) | earlier |
| 38 | Snare | earlier |
| 39 | Clap (three noise bursts) | earlier |
| 42 | Closed hat | earlier |
| 46 | Open hat | earlier |
| 70 | Shaker | earlier |
| 37 | Rim / wood | earlier |
| 63, 64 | High and low conga: pitched skin plus a noise slap | **2026-12-06** |
| 47 | Low tom | **2026-12-06** |

## Groove

- `swing`: delays the off-beat 8ths.
- `swing16` (2026-12-06): moves the off-beat 16th to a fraction of its 8th, so 0.58 means 58 % swing.
  Existing presets keep 0.5 (straight), so v1 output is unchanged.

## Known limits

- Synthesis is costly. A 200 s study movement takes 136 s to render on the laptop: 102 s of it is
  additive synthesis of pad notes (profile, 2026-12-06).
- Caching identical pad notes, or using fewer partials, would make renders faster. Any such change must
  pass the A/B and QA rules first.
- No sampled instruments: no piano, guitar or real drums. Surge XT and GeneralUser GS are options in
  [[Open Source Research 2026-12-06]]. Neither is approved.

Related: [[Music Engine]] · [[Genre Taxonomy]] · [[Audio Engineering]]
