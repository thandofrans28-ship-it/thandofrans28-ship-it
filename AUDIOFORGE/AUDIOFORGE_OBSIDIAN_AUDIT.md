# AudioForge Obsidian audit (2026-12-06)

## Where the vault is

| Item | Value |
|---|---|
| Real vault | `C:\Users\thand\Obsidian\ThandoVault` |
| Registered in Obsidian | Yes. Listed in `%APPDATA%\obsidian\obsidian.json`; the owner opened it on 2026-12-06 at 17:55, and `.obsidian\` now exists. |
| AudioForge folder | `40-Projects\AI Music Production Generator\` |
| Home note | `40-Projects\AI Music Production Generator\00 - Command Centre\AudioForge Index.md` |
| Source copy in the repository | `AUDIOFORGE/vault/AI Music Production Generator/` (synced into the vault by `scripts/vault_check.py --sync`) |

The audit did not change Obsidian's app config.

## How to open it

1. Start Obsidian. Pick **ThandoVault** in the vault switcher (bottom left).
2. Press `Ctrl+O`, type `AudioForge Index`, press Enter.
3. Graph: press `Ctrl+G`. To see only AudioForge, type
   `path:"40-Projects/AI Music Production Generator"` in the graph filter.
4. The dashboard Knowledge tab (`http://127.0.0.1:8765`) shows the same counts from `/api/knowledge`.

## Graph health: AudioForge folder

Measured with `app.core.knowledge.graph()` after the sync.

| Measure | Count |
|---|---|
| Notes | 58 |
| Wiki links | 219 |
| Resolved | 219 |
| Broken | 0 |
| Orphans (no link in or out) | 0 |
| Placeholder notes | 0 |
| Notes with at least one link | 58 |

`scripts/vault_check.py --sync` reports `VAULT OK`. The two mirror notes (System Status, Session
Continuation) match their repository files.

## Graph health: whole vault (for context, not fixed)

Counts only. No note contents from outside AudioForge were read into this report.

| Measure | Count |
|---|---|
| Notes | 832 |
| Wiki links | 2,660 |
| Resolved | 2,384 |
| Broken | 276 |
| Orphans | 268 |
| Placeholders | 1 |

| Top folder | Broken links | Orphans |
|---|---|---|
| 60-Game-Dev-Intelligence | 244 | 3 |
| 90-Raw | 0 | 213 |
| 10-Subjects | 4 | 25 |
| 25-SAGs-2026 | 10 | 0 |
| 20-Prelims-2026 | 0 | 12 |
| 30-Applications-2027 | 7 | 0 |
| 40-Projects (not AudioForge) | 4 | 8 |
| Others | 7 | 7 |

The broken links and orphans outside AudioForge belong to other projects. They were left alone:
the overhaul is scoped to AudioForge, and `90-Raw` orphans are expected for a raw-capture folder.

## Command Centre notes added on 2026-12-06

System Map, Music Engine, Genre Taxonomy, Instrument Library, Long-form, Voice Research,
Licensing Register, Model Register; research notes Genre Research 2026-12-06 and Open Source
Research 2026-12-06; Model Performance filled in. All are linked from AudioForge Index.

## Rules kept

- Large audio masters stay in `releases/` and `benchmarks/runs/` (git-ignored), never in the vault.
- Voice data never goes in the vault.
