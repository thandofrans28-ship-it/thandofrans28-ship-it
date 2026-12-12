# Test results

## 2026-12-06 21:26, Thando's laptop (Windows 11, i5-1135G7, 7.7 GB RAM)

`python -m pytest`: **231 passed, 0 failed** (was 202 earlier the same day). `pytest.ini` sets `-q`, and the
run adds `-q`, so the log has no summary line; the count is the number of dots in `logs/pytest-full.log`.

- The first run of this suite had 1 failure: `test_failed_candidate_does_not_kill_the_job`. Its mock of
  `pipeline._render_candidate` did not accept the new `should_stop` argument. The mock was fixed, not the
  product code. The second run passed.
- New tests: `tests/test_genres.py` (11), `tests/test_dashboard_media.py` (jobs, Range streaming, genre and
  experiment endpoints, cancel inside a music render), `tests/test_library_knowledge.py`, and two cancel
  tests in `tests/test_longform.py`.
- Live and browser acceptance results: `reports/playback-acceptance-2026-12-06.md` and
  `AUDIOFORGE_SYSTEM_STATUS.md` section 0. Older results below are from the Linux cloud container.

Date: 2026-12-04 · Machine: Linux cloud container (4 cores, 15 GiB RAM, no GPU). **Not** the Windows laptop.

## Automated tests
`python -m pytest`: **62 passed, 0 failed**, run on stable-2 settings after the promotion. The root repository suite (the `life` CLI) passes **131**. CI (`pytest` check) is green on PR #6.

## Acceptance demo (`python -m app.cli demo`)
Exit 0 · wall time **340.5 s** · peak RSS of the child process **1405 MB**.

| Output | File(s) | Length | LUFS | True peak | LRA | Clicks | Clipped | Gate | Rights | Status |
|---|---|---|---|---|---|---|---|---|---|---|
| Instrumental composition: "Distant Horizon" (cinematic) | `releases/accept-music-cinematic/` WAV 24-bit, MP3, MP4, MIDI, stems | 71.9 s | −14.0 | −1.30 dBTP | 4.3 LU | 0 | 0 | pass | pass | AWAITING_HUMAN_APPROVAL |
| Ambient soundscape: Deep Underwater 102000 | `releases/accept-ambient-ocean/` | 120 s | −23.0 | −6.18 | 7.96 | 0 | 0 | pass | pass | AWAITING_HUMAN_APPROVAL |
| Sleep track: Brown Rain Night 103001 | `releases/accept-sleep-rain/` | 180 s | −30.0 | −14.79 | 0.73 | 0 | 0 | pass | pass | AWAITING_HUMAN_APPROVAL |
| Noise: Brown Noise 104000 (loop) | `releases/accept-noise-brown/` | 60 s | −26.0 | −12.12 | 0.35 | 0 | 0 | pass (join ratio 0.279, level step 1.45 dB) | pass | AWAITING_HUMAN_APPROVAL |
| Game asset pack (10 SFX) | `releases/accept-game-pack/` 16-bit 48 kHz WAV | 0.09–0.82 s each | — | −1.5 dBTP each | — | — | — | 10/10 pass | pass | AWAITING_HUMAN_APPROVAL |

Every candidate rendered in the demo passed on attempt 1 (music 3/3, ambient 3/3, sleep 2/2, noise 2/2).

## Dashboard
- `./run.sh dashboard` started it; `/api/health` → `{"ok": true}`; `/` → 200; `/api/status` reports R0.
- Path traversal `/files/../config/stable.json` → 404.
- A job submitted with `POST /api/jobs` (forest_morning, 45 s, 2 variations) finished in 29 s → AWAITING_HUMAN_APPROVAL.
- `./stop.sh` stopped it (HTTP stop, then pkill); health check afterwards failed as expected; no `app.cli` process left.

## Not tested
- `run.ps1` / `stop.ps1` (no PowerShell in this container).
- Anything on the Windows laptop, including its time and memory.
- Listening quality: no human has listened to these files yet.

## Known failure
The 90 s `bench-thunderstorm` benchmark brief fails QA on all 6 candidates (loudness −26 to −34 LUFS against −23 ±1; some abrupt rises). See `reports/self-improvement-dashboard.md`.
