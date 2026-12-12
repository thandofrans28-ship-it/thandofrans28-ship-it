## Join continuity (fair percentile; 50 = no more abrupt than elsewhere)

### dining

| variant | seeds | gates pass | LRA LU | join combined (15 s) | join chroma (15 s) | join width (15 s) | join combined (3 s) |
|---|---|---|---|---|---|---|---|
| base | 2 | 2/2 | 2.1 to 2.11 | 0.2 | 98.1 | 95.95 | 27.55 |
| carry | 2 | 2/2 | 2.09 to 2.16 | 1.5 | 59.25 | 95.9 | 22.95 |
| carryhold | 2 | 2/2 | 2.11 to 2.18 | 0.9 | 20.45 | 95.9 | 19.5 |
| hold_bsection | 2 | 2/2 | 2.08 to 2.12 | 1.25 | 7.45 | 95.65 | 21.55 |
| hold_bsection_width | 2 | 2/2 | 2.07 to 2.13 | 1.25 | 7.45 | 54.25 | 21.55 |

### sleep

| variant | seeds | gates pass | LRA LU | join combined (15 s) | join chroma (15 s) | join width (15 s) | join combined (3 s) |
|---|---|---|---|---|---|---|---|
| base | 2 | 2/2 | 5.02 to 5.59 | 47.55 | 40.0 | 68.9 | 37.9 |
| carry | 2 | 2/2 | 4.39 to 4.52 | 50.95 | 31.05 | 61.45 | 49.1 |
| carryhold | 2 | 2/2 | 4.4 to 4.46 | 49.65 | 25.1 | 68.2 | 33.5 |

### study

| variant | seeds | gates pass | LRA LU | join combined (15 s) | join chroma (15 s) | join width (15 s) | join combined (3 s) |
|---|---|---|---|---|---|---|---|
| base | 2 | 2/2 | 1.82 to 1.94 | 66.7 | 76.75 | 82.8 | 50.35 |
| carry | 2 | 2/2 | 1.85 to 2.74 | 28.25 | 70.7 | 85.45 | 49.15 |
| carryhold | 2 | 2/2 | 1.9 to 2.78 | 27.85 | 61.75 | 85.45 | 50.45 |
| hold_bsection | 2 | 2/2 | 1.9 to 2.72 | 28.5 | 37.9 | 85.45 | 45.05 |

### work

| variant | seeds | gates pass | LRA LU | join combined (15 s) | join chroma (15 s) | join width (15 s) | join combined (3 s) |
|---|---|---|---|---|---|---|---|
| carry70 | 3 | 3/3 | 1.98 to 2.59 | 1.0 | 82.1 | 95.9 | 18.5 |
| base | 3 | 3/3 | 1.95 to 2.12 | 9.4 | 98.1 | 95.9 | 23.8 |
| carry | 3 | 3/3 | 1.94 to 2.59 | 1.2 | 95.8 | 95.9 | 18.5 |
| carryhold | 3 | 3/3 | 1.89 to 2.6 | 1.0 | 50.2 | 95.9 | 18.9 |
| hold_voicing | 3 | 3/3 | 1.87 to 2.55 | 1.2 | 54.6 | 94.1 | 15.0 |
| hold_develop | 3 | 3/3 | 1.99 to 2.55 | 16.0 | 55.3 | 79.7 | 40.0 |
| hold_modulate | 3 | 3/3 | 1.91 to 2.62 | 1.0 | 32.7 | 95.9 | 20.5 |
| hold_bsection | 3 | 3/3 | 1.9 to 2.5 | 1.8 | 20.2 | 95.9 | 22.3 |
| width | 3 | 3/3 | 1.95 to 2.16 | 9.4 | 98.1 | 83.7 | 23.8 |
| carryhold_width | 3 | 3/3 | 1.88 to 2.56 | 1.1 | 50.2 | 76.9 | 18.9 |
| hold_develop_inner | 3 | 3/3 | 2.59 to 4.13 | 12.4 | 54.2 | 69.4 | 13.4 |
| hold_bsection_width | 3 | 3/3 | 1.9 to 2.49 | 1.8 | 20.2 | 75.5 | 22.3 |

## Musical variety (medians over seeds)

### dining

| metric | base (n=2) | carry (n=2) | carryhold (n=2) | hold_bsection (n=2) | hold_bsection_width (n=2) |
|---|---|---|---|---|---|
| distinct chords | 14.5 | 12.0 | 8.0 | 11.5 | 11.5 |
| chord-transition diversity | 0.102 | 0.073 | 0.055 | 0.084 | 0.084 |
| new melody 4-grams/min, last third | 33.5 | 30.0 | 31.0 | 34.5 | 34.5 |
| instrumentation changes / 10 min | 3.0 | 3.0 | 3.0 | 3.0 | 3.0 |
| bar repetition share | 0.289 | 0.295 | 0.317 | 0.269 | 0.269 |
| dynamics std dB (30 s) | 0.565 | 0.55 | 0.53 | 0.52 | 0.52 |
| texture centroid std (oct) | 0.281 | 0.289 | 0.272 | 0.276 | 0.276 |
| harmony repeat share (vs >= 2 min earlier) | 0.152 | 0.611 | 0.805 | 0.583 | 0.583 |

### sleep

| metric | base (n=2) | carry (n=2) | carryhold (n=2) |
|---|---|---|---|
| distinct chords | 12.5 | 10.0 | 7.0 |
| chord-transition diversity | 0.307 | 0.222 | 0.143 |
| new melody 4-grams/min, last third | 0.0 | 3.0 | 3.0 |
| instrumentation changes / 10 min | 2.5 | 2.5 | 2.5 |
| bar repetition share | 0.362 | 0.35 | 0.371 |
| dynamics std dB (30 s) | 3.095 | 2.99 | 2.965 |
| texture centroid std (oct) | 0.121 | 0.114 | 0.111 |
| harmony repeat share (vs >= 2 min earlier) | 0.152 | 0.195 | 0.459 |

### study

| metric | base (n=2) | carry (n=2) | carryhold (n=2) | hold_bsection (n=2) |
|---|---|---|---|---|
| distinct chords | 14.0 | 12.5 | 9.5 | 13.0 |
| chord-transition diversity | 0.146 | 0.116 | 0.084 | 0.126 |
| new melody 4-grams/min, last third | 14.0 | 14.5 | 21.0 | 21.0 |
| instrumentation changes / 10 min | 3.5 | 3.75 | 3.75 | 3.75 |
| bar repetition share | 0.224 | 0.2 | 0.205 | 0.186 |
| dynamics std dB (30 s) | 0.655 | 0.815 | 0.785 | 0.785 |
| texture centroid std (oct) | 0.286 | 0.286 | 0.257 | 0.26 |
| harmony repeat share (vs >= 2 min earlier) | 0.194 | 0.416 | 0.527 | 0.361 |

### work

| metric | base (n=3) | carry (n=3) | carry70 (n=3) | carryhold (n=3) | hold_bsection (n=3) | hold_develop (n=3) | hold_modulate (n=3) | hold_voicing (n=3) | hold_develop_inner (n=3) | hold_bsection_width (n=3) |
|---|---|---|---|---|---|---|---|---|---|---|
| distinct chords | 14.0 | 13.0 | 14.0 | 8.0 | 12.0 | 8.0 | 13.0 | 8.0 | 8.0 | 12.0 |
| chord-transition diversity | 0.1 | 0.092 | 0.092 | 0.065 | 0.098 | 0.065 | 0.092 | 0.065 | 0.065 | 0.098 |
| new melody 4-grams/min, last third | 39.0 | 37.0 | 36.0 | 35.0 | 34.0 | 35.0 | 33.0 | 35.0 | 35.0 | 34.0 |
| instrumentation changes / 10 min | 2.0 | 2.0 | 2.0 | 2.0 | 2.0 | 4.0 | 2.0 | 2.0 | 5.0 | 2.0 |
| bar repetition share | 0.153 | 0.186 | 0.186 | 0.197 | 0.177 | 0.188 | 0.173 | 0.173 | 0.188 | 0.177 |
| dynamics std dB (30 s) | 0.51 | 0.51 | 0.5 | 0.49 | 0.5 | 0.79 | 0.49 | 0.49 | 1.27 | 0.5 |
| texture centroid std (oct) | 0.195 | 0.183 | 0.186 | 0.178 | 0.179 | 0.328 | 0.185 | 0.199 | 0.337 | 0.179 |
| harmony repeat share (vs >= 2 min earlier) | 0.25 | 0.722 | 0.694 | 0.944 | 0.667 | 0.778 | 0.806 | 0.889 | 0.778 | 0.667 |

## Stereo width

| mode | variant | join width step median dB (range) | join width step max dB (range) | median width dB (range) | L/R corr | mono loss dB |
|---|---|---|---|---|---|---|
| dining | base | 1.3 to 2.03 | 3.97 to 4.49 | -16.6 to -15.82 | 0.95 to 0.958 | -0.11 to -0.09 |
| dining | hold_bsection | 1.6 to 2.22 | 3.08 to 3.29 | -16.96 to -15.67 | 0.948 to 0.961 | -0.12 to -0.09 |
| dining | hold_bsection_width | 0.59 to 1.31 | 1.15 to 2.82 | -16.88 to -15.71 | 0.949 to 0.96 | -0.12 to -0.09 |
| work | base | 1.7 to 2.92 | 4.97 to 10.47 | -16.48 to -13.0 | 0.906 to 0.957 | -0.21 to -0.1 |
| work | carryhold | 1.89 to 2.64 | 2.98 to 8.18 | -16.96 to -12.6 | 0.897 to 0.961 | -0.23 to -0.09 |
| work | width | 0.38 to 1.38 | 2.55 to 4.82 | -16.49 to -13.53 | 0.916 to 0.957 | -0.19 to -0.1 |
| work | carryhold_width | 0.78 to 1.2 | 2.03 to 2.66 | -16.96 to -13.52 | 0.916 to 0.961 | -0.19 to -0.09 |
| work | hold_bsection | 1.88 to 2.54 | 2.61 to 7.88 | -16.98 to -12.96 | 0.906 to 0.961 | -0.21 to -0.09 |
| work | hold_bsection_width | 0.87 to 1.29 | 2.16 to 2.24 | -17.0 to -13.72 | 0.919 to 0.961 | -0.18 to -0.09 |
