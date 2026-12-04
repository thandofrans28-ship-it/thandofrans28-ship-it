# Data Flow
- Input: brief JSON (`engine`, `preset|style|layers`, `duration`, `seed`, `variations`, `loop`, `assets`, `title`).
- Settings: `config/stable.json`, the only file the improvement loop may change.
- Working files: `production/<engine>/<job>/cand-<seed>.wav` (mastered candidates kept for comparison; raw renders deleted).
- Output: `releases/<job>/` → master WAV (+ RIFF tags), MP3, MIDI + stems (music), artwork.png, thumbnail.png, spectrogram.png, video.mp4, qa.json, rights.json, provenance.json, manifest.json.
- Variation memory: `production/index.json` holds spectral fingerprints of past releases; novelty is scored against them, which discourages near-duplicates.
- Logs: `logs/production.jsonl` (one line per event).
- Seeds: candidate seed = brief seed × 1000 + attempt × 100 + index. The same brief and settings give byte-identical output (tested).

Related: [[System Architecture]], [[Asset Provenance]].
