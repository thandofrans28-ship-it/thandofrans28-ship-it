# Playback acceptance, 12 Dec 2026 (mission item 4.1, watchdog re-test)

Replaces the lost run 4 (7 Dec). Method, so it can be repeated:

- Dashboard started with `AUDIOFORGE_MEDIA_LOG=1` (server log: `logs/media-requests.log`, git-ignored).
- In the app's built-in browser, a script on the Library page plays 16 tracks one after another, **muted**:
  the four long-form previews (8 h, 60 min ×2, 30 min) plus 12 others (short previews, game WAV assets).
- For each track it times `playAt()` to the `playing` event, then how long until `currentTime` has moved 0.3 s;
  then it seeks to 60 % of the length and times the time until playback has moved 0.3 s past the target.
  The 0.3 s of real playback is included in the "advance" numbers, so about 350 ms is the floor.
- `console.info` is wrapped to count watchdog kicks (`[player] stall N`).

## Run 5 (07:00 UTC; app reported the Browser pane as hidden, but `document.hidden` was false on every row)

| Track | Source | Start to `playing` | Start, playback moving | Seek, playback moving | Kicks |
|---|---|---|---|---|---|
| Sleep · 480 min | MP3 659 MB | 291 ms | 370 ms | 404 ms | 0 |
| Dining · 60 min | MP3 82 MB | 105 ms | 354 ms | 369 ms | 0 |
| Work · 60 min | MP3 82 MB | 44 ms | 353 ms | 392 ms | 0 |
| Study · 30 min | MP3 41 MB | 67 ms | 356 ms | 381 ms | 0 |
| noise soft_pink s2 | MP3 3.7 MB | 53 ms | 367 ms | 360 ms | 0 |
| noise pink s2 | MP3 3.7 MB | 53 ms | 357 ms | 356 ms | 0 |
| genre demo ukg_2step s3 | MP3 1.9 MB | 2353 ms | 357 ms | 366 ms | 0 |
| genre demo gqom s2 | MP3 2.0 MB | 1979 ms | 358 ms | 367 ms | 0 |
| genre demo tech_house s1 | MP3 2.0 MB | 40 ms | 358 ms | 358 ms | 0 |
| genre demo afro_house s3 | MP3 2.0 MB | 53 ms | 356 ms | 356 ms | 0 |
| genre demo house s2 | MP3 2.0 MB | 31 ms | 354 ms | 357 ms | 0 |
| Cobalt Harbour | MP3 3.7 MB | 35 ms | 358 ms | 359 ms | 0 |
| Glass Window | MP3 2.4 MB | 46 ms | 370 ms | 394 ms | 0 |
| Custom Field 102001 | MP3 3.7 MB | 67 ms | 357 ms | 360 ms | 0 |
| Game pack s105 · sfx_ui_hover.wav | WAV asset | 49 ms | 949 ms | 359 ms | 0 |
| Game pack s105 · sfx_pickup.wav | WAV asset | 39 ms | 712 ms | 357 ms | 0 |

16 of 16 started and seeked; no errors; no watchdog kick was needed. The two ~2 s starts were the browser
reading a whole 2 MB file in one Range request (server log: `genre-demo-gqom-s2.mp3 ... sent=2113426 secs=1.97
complete`): the server sent it continuously, so this is fetch time, not a stall. The longer "start, moving" for
the two WAVs is because those files are under 1 s long.

## Run 6 (07:02 UTC, Browser pane shown, page reloaded) and run 7 (07:03 UTC, another tab in front)

Same 16 tracks, same method.

| Run | Start to `playing` | Seek, playback moving | Kicks | Errors |
|---|---|---|---|---|
| 6, pane shown | 59–237 ms (median ~100 ms) | 354–406 ms | 0 | 0 |
| 7, page in a background tab | 37–83 ms | 355–408 ms | 0 | 0 |

In run 7 one WAV took 2.5 s to show 0.3 s of progress; it is a sub-second SFX file, and its `playing`
event came after 37 ms.

## Verdict and honest limits

- **48 of 48 starts and 48 of 48 seeks worked across three runs, the 8 h preview included; the watchdog
  never had to fire.** Seeks into the 8 h, 659 MB MP3 resumed in about 0.4 s.
- **The 7 Dec slow starts (6–27 s) were not reproduced.** In every row today the page reported
  `document.hidden = false`, even with the pane hidden and with another tab in front. The built-in browser
  apparently no longer treats these pages as hidden, so the background-throttling hypothesis could not be
  re-tested here. The watchdog is still untested against a real stall. A real test needs a normal browser
  with the dashboard in a minimised window (owner, 2 minutes: open http://127.0.0.1:8765, play the 8 h
  track, minimise, restore after 1 min, seek).
- Not measured: browser memory over a long session, and playback over hours. Acceptance item 4.1
  "no excess browser memory" is therefore still open.
- Muted runs prove fetching and decoding, not how anything sounds.
