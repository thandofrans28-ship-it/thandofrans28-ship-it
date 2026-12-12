# Live cancel tests, 12 Dec 2026 (mission item 4.2)

Script: `scripts/cancel_live.py`, run against the dashboard on port 8765 (one render at a time).
Raw result: `logs/cancel-live-2026-12-12.json` (git-ignored).

| Case | What was cancelled | Stage when it stopped | Time to stop | New library entries | Pass |
|---|---|---|---|---|---|
| queued | noise job waiting behind a music render | — | 0.04 s | none | yes |
| running | 90 s ambient music render, 5 s in | rendering | 0.35 s | none | yes |
| longform | 5 min work long-form, 15 s into movement 1 | rendering | 0.33 s | none | yes |
| late | 30 s pink-noise job, cancel sent once it reached mastering or later | qa | 1.73 s | none | yes |
| recovery | a fresh 5 s noise job after the four cancels | finished normally | — | its own release | yes |

## Fault found and fixed

Before this run, the library listed **five cancelled long-form renders** (`longform-study-10min-s32` … `-s35`,
`longform-work-5min-s36`) as playable tracks. Their manifests said `CANCELLED`, but `library.scan()` listed
every manifest. Now `scan()` leaves CANCELLED releases out (files stay on disk, nothing is deleted), the API
reports `cancelled_hidden`, and the Library header says how many are hidden. Pinned by
`tests/test_library_knowledge.py::test_cancelled_render_stays_out_of_the_library`. Live check after a restart:
52 releases listed, 5 hidden, none of them CANCELLED.

## Not covered

- A cancel landing exactly in the **encoding** stage: the short noise jobs passed through encoding too fast
  to hit it. The pipeline checks the flag before packaging, so a cancel during encoding still writes no
  manifest (covered by `test_cancelled_produce_writes_no_release` for the check itself, not for timing).
- The long-form cancel leaves a partial FLAC and a CANCELLED manifest by design (R4: never delete); it is now
  hidden from the library.
