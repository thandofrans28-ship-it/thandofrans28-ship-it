---
tags: [audioforge, production, batch, album]
updated: 2026-12-12
---

# Batch and album production

Added 12 Dec 2026. Code: `app/core/batch.py`, `app/core/user_presets.py`. Tests: `tests/test_batch_presets.py`.
Dashboard tab: **Batch & album**.

## How a batch runs
- A batch is a list of ordinary produce briefs, stored in `logs/batches/<id>.json`. Every brief is validated
  when the batch is created; one bad brief refuses the whole batch.
- A feeder in the dashboard submits items while the queue has room (5 jobs). Renders still run one at a time.
- Two items that would render the same audio are refused (title and album fields do not count).
- **Resume:** if the dashboard stops, items whose jobs died go back to pending and are submitted again.
- **Cancel:** one item, or all unfinished items. A cancelled render never enters the library.
- **Export:** `logs/batches/<id>/playlist.m3u8`, `tracks.csv`, `metadata.json`. They point at the release
  folders; no audio is copied.

## Album planner
- One style and one scale for the whole album.
- An energy arc rises to a climax at about 70 % of the running order and falls to the ending.
- Tempo follows the energy inside the style's own BPM range.
- Keys move up to two steps round the circle of fifths with the energy and return to the home key at the end.
- Each track has its own seed. Album, track number, track count and mood go into `metadata.json`.
- Limit: the arc only uses tempo and key, the two knobs the engine exposes. Density and instrumentation do not
  follow it yet.

## Presets
- `config/user-presets/<name>/v<N>.json` (git-ignored). Each save is a new version; nothing is overwritten.
- Restore makes an old version current by saving it again. Compare lists the keys that differ.
- Built-in names (music styles, ambient/sleep/noise presets) are read-only.
- "Save as preset" in Studio stores the current form; "Batch of 3 seeds" renders a preset three times.

## Verified live (12 Dec)
A 3-track ambient album (seed 12, 20 s target) rendered end to end through the feeder: tempos 62.4 / 76 / 62.4
BPM, keys E → F♯ → E major, all QA passed, export written. The music engine rounds to whole phrases, so the
tracks came out 27–33 s, not 20 s. Nobody has listened to them.

See [[Music Production]], [[Production Manual]], [[Long-form]].
