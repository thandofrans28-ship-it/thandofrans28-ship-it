---
tags: [audioforge, integrations, backup, tracker]
updated: 2026-12-12
---

# Integrations and Completion 2026-12-12

Afternoon session on the "complete ecosystem" mission. The master tracker is `COMPLETION_TRACKER.md` in the repository: every item has an ID, a status (VERIFIED, IN-PROGRESS, BLOCKED, OUTSTANDING) and its evidence.

## Built and verified
- **Backup tool** `scripts/backup.py`: incremental, hashes every copy, keeps old versions, never deletes at the destination, restores without overwriting different files, optional `git bundle`. Drill on one release: copied, re-run copied nothing, verify OK, restore byte-identical. A real backup still needs a second drive (Thando, B3).
- **Reproduction** `scripts/reproduce.py`: Test Album track 1 re-rendered from its manifest, maximum sample difference 0.0. New manifests record `settings_used`.
- **FluidSynth 2.6.3 + GeneralUser GS** SoundFont: any release's MIDI can be rendered with sampled General MIDI instruments, mastered and QA-checked (`app/integrations/soundfont.py`). Output stays in `production/soundfont/`. Using it in a release is Thando's call: the SoundFont's author cannot vouch for every sample's origin.
- **Security**: loopback-only, no shell execution, dependencies clean; request bodies over 256 KB now refused.

## Reports
`reports/integrations-registry.md`, `reports/genre-matrix-2026-12-12.md` (20 of the mission's 48 genres started, 7 multi-seed tested, none human-approved), `reports/architecture-map-2026-12-12.md`, `reports/security-audit-2026-12-12.md`.

## Troubleshooting
- Large Hugging Face downloads failed twice on this connection (xet and plain HTTP). Retry on a stable connection.
- OmniRoute takes about 45 s to accept requests after start.
- With Roblox Studio open, render headroom can drop below the 3 GB guard; the dashboard then refuses heavy jobs on purpose.

Related: [[Engineering Audit 2026-12-12]], [[Batch and Album Production]], [[Licensing Register]], [[Genre Taxonomy]].
