# Python audit — 12 Dec 2026 (mission 14.1)

Scope: `app/`, `scripts/`, `tests/` (8,938 lines). Python 3.12.10 venv; `pip check`: no broken requirements.
Runtime dependencies: numpy, scipy, soundfile (+ ffmpeg on PATH). No new dependency added.

Tools: `uvx ruff check --select F,E9,B,PLW,S110,S112,BLE` (ruff run from uvx, not installed in the project) and a stdlib AST scan
for swallowed exceptions, hardcoded absolute paths, long functions and repeated scans.

## Findings and what was done

| Finding | Count | Action |
|---|---:|---|
| `/api/library` scanned the releases twice per poll (my own change earlier today) | 1 | **Fixed**: one scan, filter in memory. Regression check added to `test_dashboard_endpoints_and_stop` (listed + hidden = all, no CANCELLED listed) |
| `ffprobe` call in `audio_audit.py` had no timeout (could block forever on a bad file) | 1 | **Fixed**: `timeout=60` |
| Unused imports (`improve.py`, `longform.py`, `status.py`, `variety_probe.py`, a test) | 5 | **Fixed** (`ruff --fix`, F401 only) |
| `subprocess.run` without `check=` | 10 | No change: every call reads `returncode` itself. False positive |
| `zip()` without `strict=` | 13 | No change: lengths match by construction; adding `strict=True` everywhere is churn without a known bug |
| Loop variable re-bound (`batch.py` copies `brief = dict(brief)`, 2 probe scripts) | 3 | No change: deliberate copy |
| `global` statement (`server.SERVER`, one probe) | 2 | No change: single dashboard process by design |
| `np.sqrt` in a default argument (`analysis.py`) | 1 | No change: a constant; `analysis.py` changes need a pinning test and this is not worth one |
| Swallowed broad exceptions (`except Exception: pass`) | 0 | — |
| Hardcoded absolute paths | 0 | — |
| Functions over 80 lines | 5 | No change: `analysis.analyse`, `synth.render`, `longform.produce_longform`, `pipeline._produce_track`, `server.do_POST`. Each is one linear pipeline; splitting them adds indirection without a measured benefit |

## Performance (measured, from earlier today)

- Whole-movement render (study seed 33, 216 s): 102.0 s before, 62.2 s after, 1.64×; output identical to 1.56e-12 (`logs/bench-movement-2026-12-12.json`).
- Library scan is cached by manifest mtime; first scan pays one `ffprobe` per MP3 at dashboard start (`warm()`).

## Not done

- No memory profile (RAM per render). 7.7 GB machine; renders run one at a time, which has held so far.
- No type checker run (no mypy in the venv; adding it is a dependency for no reported bug).
