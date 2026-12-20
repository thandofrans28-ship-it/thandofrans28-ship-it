# System Architecture
Updated 2026-12-04 · Status: implemented and tested (v0.1.0)

AUDIOFORGE is a local Python application with five independent engines that share one QA, mastering, rights and packaging pipeline. Each engine can fail without breaking the others, because the pipeline catches errors per candidate.

```
brief (JSON / CLI / dashboard)
  └─ plan()                      app/core/pipeline.py   validate + resolve preset/style
      └─ candidates × N          engines: music | ambient | sleep | noise | game
          └─ master()            app/mastering/master.py  per-profile, 2-pass
              └─ analyse()       app/audio/analysis.py    BS.1770 loudness, true peak, clicks...
                  └─ quality_gate() → score → select best passing (else refine + retry, bounded)
  └─ rights.audit()              app/core/rights.py       registry check, disclosure
  └─ artwork / spectrogram / video   app/visualisation    NumPy PNG + FFmpeg
  └─ export: WAV (tagged), MP3, MIDI, stems, metadata, provenance, hashes
  └─ releases/<job>/  status AWAITING_HUMAN_APPROVAL  →  human approve/reject
```

| Engine | Module | Method |
|---|---|---|
| A Music | `app/composers/theory.py`, `synth.py` | Markov functional harmony, voice leading, motif development, style presets, additive/FM/Karplus-Strong synths |
| B Ambient + sleep | `app/engines/ambient.py` | 10 stateful layers, chunked streaming render, loop mode |
| C Noise | same (NoiseLayer) | white / pink (Smith IIR) / brown (leaky integrator) |
| D Game | `app/engines/game.py` | 10 procedural SFX families |
| E Neural (optional) | not installed | see [[Technical Decisions]] |

See [[Data Flow]], [[Audio Pipeline]], [[Agent Architecture]], [[Technical Decisions]].
