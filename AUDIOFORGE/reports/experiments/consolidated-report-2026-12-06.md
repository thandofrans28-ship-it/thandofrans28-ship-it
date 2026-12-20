# Harmonic continuity vs musical variety: consolidated report

Date: 2026-12-06. Branch `claude/audioforge-local-recovery`. Every number comes from
`reports/experiments/harmony-variety-tables.md`; `scripts/experiment_report.py` regenerates that
file from the saved data. No setting has been promoted: v1, `fresh` harmony and no width glide stay the
defaults until Thando has listened.

## Question

Long-form pieces are built from movements of 2-4 minutes joined by crossfades. Do the joins
sound like a new track starting? Can they be smoothed without making the music repetitive?

## Method

- 20-minute renders per mode and variant. Seeds 11, 22, 33 for work; 11, 22 for sleep, study and dining.
- **Join continuity** uses the fair percentile. Each ±20 s join window is ranked against windows at
  least 60 s from any join, at 3 s and 15 s scales, over level, spectral centroid, low band, width and
  chroma. 50 means the join is no more abrupt than the rest of the piece. Lower means smoother.
- **Variety** has two parts:
  - symbolic metrics rebuilt from the manifests: distinct chords, transition diversity, new melody 4-grams,
    instrumentation changes, bar repetition;
  - acoustic metrics: dynamics, texture, and the "harmony repeat share" (chroma frames that match
    something at least 2 minutes earlier).
- **Stereo width** measures side/mid dB per second, L/R correlation, mono loss, and the width step at each join.
- Every render passed its quality gates: 60 of 60 renders in the experiment set, 12 of 12 in this last batch.

## Variants

| Code | Name | What changes at a join |
|---|---|---|
| — | `base` (v1, `fresh`) | each movement draws new key, progression and material |
| A | `carry` / `carry70` | next movement starts on the previous movement's last chord |
| B | `carryhold` | carry, plus the same key and progression family |
| C | `hold_voicing` | same progression, new voicing |
| D | `hold_develop` | same progression, layers thinned and developed |
| D2 | `hold_develop_inner` | D, but the thinning applies only to inner sections, so joins keep full texture |
| E | `hold_modulate` | same material, modulates to a related key |
| F | `hold_bsection` | alternates an A section and a contrasting B section in the same key |
| +w | `*_width` | width glide: start each movement at the previous width and glide over the crossfade plus 60 s (clamped ±6 dB) |

## Results (medians over seeds; join columns at the 15 s scale)

| Mode | Variant | Join combined | Join chroma | Distinct chords | Harmony repeat share | New melody 4-grams/min, last third |
|---|---|---|---|---|---|---|
| work | base | 9.4 | 98.1 | 14 | 0.25 | 39 |
| work | B carryhold | 1.0 | 50.2 | 8 | 0.94 | 35 |
| work | E hold_modulate | 1.0 | 32.7 | 13 | 0.81 | 33 |
| work | F hold_bsection | 1.8 | 20.2 | 12 | 0.67 | 34 |
| work | D hold_develop | 16.0 | 55.3 | 8 | 0.78 | 35 |
| work | D2 hold_develop_inner | 12.4 | 54.2 | 8 | 0.78 | 35 |
| dining | base | 0.2 | 98.1 | 14.5 | 0.15 | 33.5 |
| dining | B carryhold | 0.9 | 20.5 | 8 | 0.81 | 31 |
| dining | F hold_bsection | 1.25 | 7.45 | 11.5 | 0.58 | 34.5 |
| study | base | 66.7 | 76.8 | 14 | 0.19 | 14 |
| study | B carryhold | 27.9 | 61.8 | 9.5 | 0.53 | 21 |
| study | F hold_bsection | 28.5 | 37.9 | 13 | 0.36 | 21 |
| sleep | base | 47.5 | 40.0 | 12.5 | 0.15 | 0 |
| sleep | A carry | 51.0 | 31.1 | 10 | 0.20 | 3 |
| sleep | B carryhold | 49.7 | 25.1 | 7 | 0.46 | 3 |

### Stereo width: glide on vs off

| Mode | Variant | Join width step, median dB | Join width step, max dB | Median width dB |
|---|---|---|---|---|
| work | base | 1.7 to 2.9 | 5.0 to 10.5 | -16.5 to -13.0 |
| work | F | 1.9 to 2.5 | 2.6 to 7.9 | -17.0 to -13.0 |
| work | F + width | 0.9 to 1.3 | 2.2 | -17.0 to -13.7 |
| dining | F | 1.6 to 2.2 | 3.1 to 3.3 | -17.0 to -15.7 |
| dining | F + width | 0.6 to 1.3 | 1.2 to 2.8 | -16.9 to -15.7 |

- The width glide changes no notes: its variety numbers equal those of the same variant without it.
- It halves the width step at joins and does not narrow the mix. The median width moves by at most 0.8 dB.
- L/R correlation stays at 0.91 to 0.96, and mono loss at -0.1 to -0.2 dB.

## Findings

1. **The `base` joins are a harmonic event, not a level event.** In work and dining, chroma ranks at
   the 98th percentile while combined ranks low: the crossfade already hides level and texture, but a
   new key and progression arrive within 15 s.
2. **F (`hold_bsection`) gives the best trade-off in work, dining and study.**
   - Join chroma falls from 98 to 20 (work), from 98 to 7 (dining) and from 77 to 38 (study).
   - It keeps 12, 11.5 and 13 distinct chords respectively, against 14 to 14.5 for base.
   - Melody novelty in the last third is unchanged in work and dining, and higher in study (21 against 14).
   - The cost: harmony repeats more (0.67 against 0.25 in work). Real, but a third lower than carryhold's 0.94.
3. **B (`carryhold`) smooths joins but makes the piece repetitive.** It has 7-9.5 distinct chords and a
   repeat share up to 0.94. It is not recommended anywhere.
4. **D and D2 make joins worse.** Combined rises to 16 and 12 against 9.4 for base, because thinning
   the texture creates its own audible change. D2 did not fix this. Drop both.
5. **E (`hold_modulate`) is second best in work** (chroma 32.7, 13 chords). Its repeat share (0.81) is
   higher than F's.
6. **Sleep needs no change.** Base joins already sit near 50 (47.5 combined, 40 chroma), so they are
   no more abrupt than the rest of the piece. Every hold variant costs sleep chord variety for no clear gain.
7. **The width glide fixes the remaining width jump without narrowing the mix.** It is safe to pair
   with any harmony setting.

## Recommended settings (candidates, pending human listening)

| Mode | Harmony | Width glide | Why |
|---|---|---|---|
| work | `hold_bsection` (F) | on | largest chroma gain with near-base variety; glide halves the width steps |
| dining | `hold_bsection` (F) | on | chroma 98 to 7; the width percentile at joins drops from 96 to 54 |
| study | `hold_bsection` (F) | on (untested in study; no notes change, so low risk) | chroma 77 to 38, more melodic novelty |
| sleep | `fresh` (base, unchanged) | test before deciding | joins already unremarkable; hold variants cut chord variety |

The defaults have not changed. If Thando approves after the listening test, the change is one
mode-to-setting map in the long-form defaults, plus a pinning test.

## Failures and dead ends

- D and D2 (thinning) worsened joins. Recorded and dropped.
- `carry70` (carry on 70% of joins) behaved like `carry`: chroma 82 to 96 in work. No gain.
- The first job guard used free physical RAM (at least 1.5 GB). That would have blocked every render on this
  laptop, so it was replaced by commit headroom (at least 3 GB). See Technical Decisions #23.

## Confidence and limitations

- **Small samples.** There are 2-3 seeds per cell. Differences under ~10 percentile points are not
  meaningful. The large ones are: chroma 98 to 7-20, and chords 14 to 8.
- **Short renders.** The tests use 20-minute renders, while production pieces run 1-8 hours. Over many
  hours the repetition costs could grow (F alternates only two sections per key).
- **Proxy metrics.** The metrics stand in for listening. A low percentile means "smoother than
  elsewhere in this piece", not "sounds good". Variety metrics do not measure whether a listener gets bored.
- **One machine, one synth (timbre v1).** v2 timbre was not part of this matrix.
- **No human has listened yet.** These are hypotheses for the listening test, not decisions.

## Audio (local only, git-ignored, not backed up)

- Full renders: `benchmarks/runs/transition-ab/releases/tab-<mode>-20-s<seed>-<variant>/`
  (FLAC, manifest, audit).
- **Blind listening pack: `benchmarks/runs/listening-pack-2026-12-06/`.** It holds 28 clips of 40 s, each
  centred on the same join of every variant, and `sheet.md` for scoring. Open `key.json` only after scoring.
  - work, seed 22: base, B, E, F, F+w; joins 1 and 3
  - dining, seed 11: base, B, F+w
  - study, seed 11: base, B, F
  - sleep, seed 11: base, A, B

## Listening instructions

1. Use headphones, at a moderate and constant volume. Do not adjust it between clips.
2. For each join group, play the clips in letter order. The join is at 20 s.
3. Score each clip 1-5 on two questions: *does the join sound like a new track starting?*
   (5 = no, seamless) and *is the music still interesting?* (5 = yes).
4. Write the scores into `sheet.md`. Then open `key.json`.
5. Report back. A variant is promoted for a mode only if it beats `base` on smoothness and does not lose on interest.

## Reproduce

```powershell
.\.venv\Scripts\python.exe scripts\transition_ab.py work 20 hold_bsection,hold_bsection_width 11 22 33
.\.venv\Scripts\python.exe scripts\variety_probe.py <release dirs>   # append to reports\experiments\variety-<mode>.jsonl
.\.venv\Scripts\python.exe scripts\width_probe.py <release dirs>     # append to reports\experiments\width-<mode>.jsonl
.\.venv\Scripts\python.exe scripts\experiment_report.py > reports\experiments\harmony-variety-tables.md
.\.venv\Scripts\python.exe scripts\listening_pack.py <out> work 22 base hold_bsection hold_bsection_width
```
Renders are deterministic per seed. A 20-minute render takes about 2-6 minutes on this laptop
(realtime factor 3-10); run them one at a time.
