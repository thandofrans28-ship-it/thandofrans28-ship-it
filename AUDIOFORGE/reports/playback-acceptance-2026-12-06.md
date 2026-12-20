# Playback acceptance — 2026-12-06

Dashboard `http://127.0.0.1:8765`, new server and studio page. The tests ran in the Claude desktop
browser pane (Chromium). They used the page's own `<audio id="player">` element, its buttons, the seek
bar and the library list.

## The fault, as reproduced before the fix

| # | Cause | Evidence |
|---|---|---|
| 1 | `refresh()` replaced the release list's `innerHTML` every 2.5 s. The `<audio>` element lived inside that list, so every refresh destroyed it. | Browser test on the old page: `playing` at 489 ms, `pause` at 1520 ms, `currentTime` 0.99, element no longer in the DOM. Playback always stopped at about 1 s. |
| 2 | `/files/` used `read_bytes()` and had no Range support. | `Range: bytes=0-1` returned 200 with the whole body and no `Accept-Ranges` header. The 8 h MP3 (691 MB) was read into memory on every request. FLAC had no MIME type. |

## The fix

- One persistent `<audio>` element in the footer transport. The element is outside every region
  that re-renders.
- The library re-renders only when the server's library `version` changes.
- `_send_file` streams 256 KB chunks with single-range support: 200, 206, or 416.
- `_send_file` also sends `Accept-Ranges`, `ETag`, `Last-Modified` and `Cache-Control: no-cache`.
- The server runs HTTP/1.1 keep-alive.
- A client that drops the connection (normal on seek) is not logged as an error.

## Results (browser, after the fix)

| Acceptance test | Result | Measured |
|---|---|---|
| Short track to completion | PASS | 20 s preview: `playing` at 24.7 s, `ended` at 45.1 s (20.4 s real time, `currentTime` reached 20.0). |
| Consecutive tracks (auto-next) | PASS | `ended`, then the next library track started 0.3 s later. |
| Pause and resume | PASS | Paused at 15.52 s; time unchanged over 2 s; resumed and advanced. |
| Tab changes do not stop playback | PASS | Clicked all 9 sections in 6.3 s while playing. Playback advanced 6.44 s. The element stayed connected. |
| Seek with the seek bar (real UI events) | PASS | Golden Signal, started by a real mouse click. Seek bar set to 90: `currentTime` 91.95 after 2 s. Display showed "1:31 / 2:08". |
| 30 min track, seek | PASS | Start 107 ms. Seek to 25:00 in 90 ms. Playing at 1502 s. |
| 60 min track, seek | PASS | Start 183 ms. Seek to 40:00 in 63 ms. |
| 60 min lossless master (FLAC 24-bit, 523 MB), seek | PASS | Start 618 ms. Seek to 50:00 in 785 ms. Played on to 3001.95 s. |
| 8 h long-form starts without a full load | PASS, one open observation | Metadata on a fresh element: 64 ms. Player start: 403 ms and 308 ms. Seek to 5 h, 6 h and 7 h: 61–86 ms. Server Range answers: under 0.1 s at any offset (curl). |
| Visible errors | PASS | Missing file: "Playback failed: file not found on disk (404)". Non-audio file: "Playback failed: format not supported or file not found". |
| Every request for media is a Range request answered 206 | PASS | Browser network log: 206 Partial Content. Aborted requests on seek are normal. |

**Open observation, not explained:**

- Two of six starts of the 8 h track took 9.2 s and 10.9 s. The delay was in the browser, before the
  media element's `loadstart` event; a `stalled` event fired at 7.8 s.
- Four later attempts started in 0.3–0.4 s, under the same and other orders of track changes.
- The server answered every Range request in under 0.1 s.
- Hypothesis, unconfirmed: the browser's per-host connection pool was full of media connections from
  the 15 seeks just before. If it happens again, open DevTools → Network and look for requests that are
  queued or stalled.

## Automated tests

- `tests/test_dashboard_media.py`:
  - Range: 200, 206 for `0-1`, `1000-`, `-24` and an end past EOF, 416 past the end;
  - HEAD;
  - MIME types for MP3 and FLAC;
  - 404 for a missing file and for path traversal;
  - `/api/genres` and `/api/experiments`;
  - duplicate job refused;
  - queue cap;
  - cancel while queued;
  - a cancelled `produce` writes no manifest.
- `tests/test_library_knowledge.py`: library scan and vault link graph.
- `tests/test_audioforge.py::test_dashboard_endpoints_and_stop`: the older checks.

## Manual test (repeat after any dashboard change)

1. Start the dashboard: `.\run.ps1 -Mode dashboard`, or `.venv\Scripts\python.exe -m app.cli dashboard`.
2. Open `http://127.0.0.1:8765/#library`.
3. Play a track of 1 minute or less. Let it finish. The next track must start on its own.
4. Press Space. Playback pauses. Press Space again. Playback resumes from the same time.
5. While a track plays, click every section in the left menu. Playback must not stop.
6. Play `demo-long-sleep-480min`. It must start within about a second. Drag the seek bar to about 7 h.
   Playback must continue from there within about a second.
7. Tick "play masters (FLAC/WAV)". Play a 60 min release, then seek. The footer must say `master · FLAC`.
8. The volume slider changes the level. Reload the page: the volume is kept.
9. Rename a preview MP3 in its release folder and play that release. A red "file not found on disk
   (404)" message must appear. Rename the file back.
