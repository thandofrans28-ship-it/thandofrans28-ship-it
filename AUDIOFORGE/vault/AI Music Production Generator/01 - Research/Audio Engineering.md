# Audio Engineering Research

Research date: 2026-12-04. Date last checked: 2026-12-04. All GitHub pages undated unless stated. Network limits: ffmpeg.org, blender.org not reachable from this session (not in allowed domains); pypi.org, numpy docs, gyan.dev, audacityteam.org not tried.

## Libraries (primary: GitHub repos)
| Library | Licence | URL | Status |
|---|---|---|---|
| numpy | Not shown on repo page (LICENSE.txt exists). Believed BSD-3-Clause | https://github.com/numpy/numpy | UNVERIFIED |
| scipy | "BSD-3-Clause license" | https://github.com/scipy/scipy | VERIFIED |
| soundfile | "BSD licensed (BSD 3-Clause License)" | https://github.com/bastibe/python-soundfile | VERIFIED |
| libsndfile | "LGPL-2.1 license" (README: "free, cross-platform, open-source (LGPL) library") | https://github.com/libsndfile/libsndfile | VERIFIED |
| librosa | "ISC license" | https://github.com/librosa/librosa | VERIFIED |
| pyloudnorm | "MIT license"; "Implementation of ITU-R BS.1770-4" | https://github.com/csteinmetz1/pyloudnorm | VERIFIED |
| mido | "Mido is released under the terms of the MIT license." | https://github.com/mido/mido | VERIFIED |
| LMMS | "GPL-2.0 license" | https://github.com/LMMS/lmms | VERIFIED |
| Audacity | "Audacity is open source software licensed GPLv3." | https://github.com/audacity/audacity | VERIFIED |

- soundfile Windows: "on Windows (64/32/ARM64), pip also installs a current version of libsndfile" (README paraphrase from fetch; wheel bundles it, packaged copy tried before system copy since 0.12.0). Implication: LGPL library is dynamically bundled; fine for private/commercial use, redistribution of an app bundle needs LGPL notices.
- numpy/scipy/librosa/pyloudnorm/mido Windows support: not stated on the pages read. Windows wheels are widely known to exist but UNVERIFIED here. 8 GB RAM: no data gathered.
- Licence implications: permissive (BSD/ISC/MIT) libs allow commercial use. Generated audio is not a derivative of GPL tools (LMMS, Audacity) merely by being rendered, but this was NOT verified from a primary source: UNVERIFIED. Bundled LMMS/Audacity sample or plugin licences vary.

## FFmpeg
- Source: https://github.com/BtbN/FFmpeg-Builds (undated). Quotes: gpl = "Includes all dependencies, even those that require full GPL instead of just LGPL."; lgpl = "Lacking libraries that are GPL-only. Most prominently libx264 and libx265." Variants gpl, lgpl, nonfree, each with `-shared`. Daily auto-builds cover 64-bit Windows and Windows ARM64 only: "There are no win32/x86 auto-builds".
- Official ffmpeg.org/legal.html and download.html (which names the linked Windows builders, believed gyan.dev and BtbN): NOT FETCHED, host blocked. UNVERIFIED. gyan.dev build variants (essentials/full) licence: UNVERIFIED.
- Implication: for audio-only work (WAV/FLAC/MP3 via libmp3lame, AAC native) an LGPL build suffices and avoids GPL obligations when redistributing; invoke as a separate process (subprocess) rather than linking. Whether lame is in the LGPL build: UNVERIFIED.

## Blender
- GPL; output ownership: NOT VERIFIED (blender.org/about/license unreachable). Do not assert.

## Windows automation (PowerShell, http.server + PID file)
- Not researched from a primary source (no Microsoft Learn fetch attempted). Pattern from general knowledge, UNVERIFIED, test on Windows:
  - Start: `$p = Start-Process python -ArgumentList '-m','http.server','8000','--bind','127.0.0.1' -WorkingDirectory $dir -WindowStyle Hidden -PassThru; $p.Id | Set-Content dashboard.pid`
  - Stop: `$id = [int](Get-Content dashboard.pid); Stop-Process -Id $id -ErrorAction SilentlyContinue; Remove-Item dashboard.pid`
  - Guard against stale PID by checking `Get-Process -Id $id` and process name before killing. Microsoft Learn URLs to cite: Start-Process, Stop-Process docs (not opened).

## Outstanding
numpy licence page; ffmpeg.org legal/download; gyan.dev licence; Blender output ownership; Windows wheel support per library; Microsoft Learn cmdlet docs. Settle by allowing ffmpeg.org, blender.org, learn.microsoft.com, pypi.org in session network settings.
