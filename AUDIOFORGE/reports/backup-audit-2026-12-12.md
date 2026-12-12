# Backup audit — 12 Dec 2026 (mission 12.1)

**No backup was made.** This is an inventory with checksums. Where the backup goes is owner decision B3.

Run: `.venv\Scripts\python.exe scripts\backup_manifest.py` — 135 s, 1,480 files hashed (SHA-256).
Output (git-ignored, local only): `logs/backup/manifest-2026-12-12.csv`, `logs/backup/summary-2026-12-12.json`.
Scope: `releases/`, `benchmarks/runs/`, `production/`, `voice-data/`. Code and docs are in git and pushed, so they are not listed.

## Classes

The mission asked for six classes but did not define them. Definitions are mine (in the script header).

| Class | Meaning | Files | Size | Re-creatable? |
|---|---|---:|---:|---|
| A owner | listening sheet + answer key, approved releases | 2 | <0.01 GB | **No** |
| B master | release WAV masters + manifest/metadata/QA/rights JSON | 374 | 9.69 GB | Yes, from seed + code, but slowly (hours) and only at the same code version |
| C derived | MP3, MP4, PNG, MIDI, stems | 437 | 5.06 GB | Yes, minutes per release from B |
| D evidence | benchmark and experiment runs | 504 | 10.53 GB | Only by re-running hours of experiments |
| E scratch | production candidates, cancelled partial renders | 163 | 2.46 GB | Yes |
| F private | `voice-data/` | 0 | 0 | n/a (folder holds only the empty `tts-tests/`) |
| **Total** | | 1,480 | 27.74 GB | |

- No release is marked `approved_by_human`, so class A holds only the listening pack's sheet and key.
- Duplicates: 80 groups, 0.96 GB extra. Most are `releases/_superseded-padbug-2026-12-05/` copies of the demo stems and identical `rights.json` files. Nothing was deleted (rule: no deletion).
- Disk: 54.2 GB free of 459.2 GB.

## Recommendation (owner decides, B3)

1. **Must keep: A + B = ~9.7 GB.** Fits a 16 GB USB stick or any external drive. Copy with checksums, then verify against the manifest CSV.
2. **Worth keeping: D = 10.5 GB.** The evidence behind every benchmark number in the reports.
3. **Skip: C and E.** Re-made from B in minutes.
4. F: if voice data is ever recorded, it goes only to a local drive the owner controls. Never a cloud folder, never a free model.

To verify a copy later: hash the copied files and compare to the `sha256` column. Same hash means the same bytes.

## Gaps

- Masters are re-creatable only at the code version that made them. A backup of B is the only guarantee the exact audio survives a code change.
- The manifest is a snapshot. Re-run the script before each backup.
