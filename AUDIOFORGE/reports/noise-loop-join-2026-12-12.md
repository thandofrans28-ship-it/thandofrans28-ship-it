# Brown-noise loop join (seed 1, ratio 1.00), 12 Dec 2026 (mission item 7.1, part)

Question: the 6 Dec noise acceptance loop `noise acceptance brown s1` scored a join ratio of 1.001 (gate 1.5).
Is the loop boundary defective?

## Findings

1. **The join is sample-continuous by construction.** `ambient.render_soundscape` writes
   `y[xf:total]` then an equal-power crossfade from `y[total:total+xf]` into `y[0:xf]`. The crossfade's last
   weight on the head is exactly 1 (`linspace(0, 1)`), so the last sample is `y[xf-1]` and the first is `y[xf]`:
   two consecutive samples of the same noise process.
2. **Mastering cannot add a step.** The `noise` profile has `allow_limiter: false`; mastering is a constant gain
   and DC removal. The raw candidate (`cand-1000.wav`) has the same 1.001 ratio and 0.51 dB level step.
3. **The noise is stationary from the first sample.** Mean RMS of brown, pink and white noise over 8 seeds stays
   within ±0.3 dB of its settled value in every 0.5 s block from 0 s (scratch measurement), so the loop head is
   not a settling transient.
4. **Null test** (`scripts/loop_join_null.py`): the same ratio computed at 400–500 random interior cut points of
   each file.

| File | Join ratio | Interior median | Interior p95 | Interior max | Share of interior cuts ≥ join |
|---|---|---|---|---|---|
| brown s1 | 1.001 | 0.424 | 0.835 | 1.416 | 0.02 |
| brown s2 | 0.411 | 0.387 | 0.882 | — | 0.475 |
| pink s1 | 0.777 | 0.416 | 0.883 | — | 0.09 |
| pink s2 | 0.589 | 0.381 | 0.836 | — | 0.203 |
| white s1 | 0.561 | 0.385 | 0.861 | — | 0.255 |
| white s2 | 0.534 | 0.396 | 0.852 | — | 0.285 |
| soft pink s1 | 0.548 | 0.401 | 0.805 | — | 0.268 |
| soft pink s2 | 0.444 | 0.425 | 0.865 | — | 0.472 |

## Conclusion

- No defect found, nothing changed, gate unchanged. Brown s1's join is a real, ordinary sample step that happens
  to sit at the 98th percentile of its own interior steps; interior cuts reach 1.42 in the same file without any
  join.
- **Unexplained:** all 8 joins score above their file's interior median (chance ≈ 0.4 %). Each join is a natural
  step, so this should not happen; the cause is not found. It is small (every join is under 1.01, gate 1.5).
- Not done: listening to the join. A ratio says nothing about whether a click is audible.
