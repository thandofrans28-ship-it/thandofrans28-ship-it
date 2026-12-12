# Future features ranking — 12 Dec 2026 (mission 16.1)

**Basis:** the code as it stands today and the machine (7.7 GB RAM, no GPU). This is engineering judgment, not market research:
no buyer or listener data was gathered. Licence notes come from `config/dependency-register.json` and the 12 Dec voice verification.

Already built (not ranked): MIDI export (`export.export_midi`), stems (`releases/*/stems/*.wav`), seamless loops, game SFX (`engines/game.py`),
static-art MP4 (`visuals.render_video`), batch and album runs with export (`core/batch.py`), user presets with versions (`core/user_presets.py`).

Scores 1 (poor) to 5 (good). Hardware = fits this laptop. Licence = no third-party model or non-commercial terms needed.
Maintenance = little new code to keep alive. Quality risk is inverted: 5 = low risk of making the output worse.

| Rank | Feature | Value | Feasible | Hardware | Licence | Maintenance | Quality risk | Note |
|---:|---|---:|---:|---:|---:|---:|---:|---|
| 1 | Listening-led album consistency (variable scale/tempo arc) | 5 | 4 | 5 | 5 | 4 | 3 | Only after owner listens to "Test Album 1212"; the OmniRoute critique (one scale, linear tempo) is a hypothesis until then |
| 2 | Reproducible projects (one file: brief + seed + code commit → re-render) | 4 | 5 | 5 | 5 | 5 | 5 | Manifest already stores seed and `git` commit; missing piece is a `re-render <manifest>` command and a check that output matches |
| 3 | Transitions between album tracks (crossfade / gapless export) | 4 | 4 | 5 | 5 | 4 | 4 | Export step only; no engine change |
| 4 | Batch mastering to a target (e.g. −14 LUFS streaming set) | 4 | 4 | 5 | 5 | 4 | 3 | `master.py` changes need a pinning test |
| 5 | Tagging / auto-classification (mood, energy, BPM from analysis) | 3 | 4 | 5 | 5 | 4 | 5 | `analysis.py` already measures most inputs; read-only, cannot hurt audio |
| 6 | Arrangement alternatives (2–3 variants per brief, pick by ear) | 3 | 4 | 4 | 5 | 4 | 4 | `variations` exists for genre demos; renders cost time, one at a time |
| 7 | Adaptive game music (layered stems that fade by intensity) | 3 | 3 | 5 | 5 | 3 | 4 | Stems exist; needs a loop-aligned stem export and a manifest of layers |
| 8 | Preset sharing (export/import a preset JSON) | 2 | 5 | 5 | 5 | 5 | 5 | Cheap; low value until there are users |
| 9 | DAW export (multitrack project file) | 3 | 2 | 5 | 4 | 2 | 5 | Stems + MIDI already import into any DAW by hand; a project file format is a moving target |
| 10 | Video soundtracks (score to a video's cuts) | 3 | 2 | 3 | 5 | 2 | 3 | Needs cut detection; large scope |
| 11 | Track extension (continue a finished track) | 2 | 3 | 4 | 5 | 3 | 3 | Longform engine covers most cases already |
| 12 | Audio restoration (denoise/declip user files) | 2 | 2 | 3 | 3 | 2 | 2 | Different product; good tools exist |
| — | Mashup studio | — | — | — | — | — | — | Separate item by the mission's terms; rights risk on source material; not ranked |
| — | AI voice / TTS in releases | — | — | — | **1** | — | — | OmniVoice weights are CC-BY-NC: no commercial use. Test only |

## Recommendation

Do 2 (reproducible projects) next: smallest, safest, and it protects everything else (a code change can no longer silently lose a track).
Hold 1 until the owner has listened. Everything from rank 7 down waits for a real need.
