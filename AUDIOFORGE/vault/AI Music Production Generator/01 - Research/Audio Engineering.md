# Audio Engineering Research

Research date: 2026-12-04. Date last checked: 2026-12-04. All GitHub pages undated unless stated. Network limits: ffmpeg.org, blender.org not reachable from this session (not in allowed domains); pypi.org, numpy docs, gyan.dev, audacityteam.org not tried.

## Libraries (primary: GitHub repos)
| Library | Licence | URL | Status |
|---|---|---|---|
| numpy | BSD 3-Clause terms, "Copyright (c) 2005-2025, NumPy Developers". PyPI 2.5.5 lists licence expression "BSD-3-Clause AND 0BSD AND MIT AND Zlib AND CC0-1.0" (bundled parts) | https://numpy.org/doc/stable/license.html ; https://pypi.org/pypi/numpy/json | VERIFIED (checked 2026-12-04; the licence page does not print the words "BSD 3-Clause", the terms match) |
| scipy | "BSD-3-Clause license" | https://github.com/scipy/scipy | VERIFIED |
| soundfile | "BSD licensed (BSD 3-Clause License)" | https://github.com/bastibe/python-soundfile | VERIFIED |
| libsndfile | "LGPL-2.1 license" (README: "free, cross-platform, open-source (LGPL) library") | https://github.com/libsndfile/libsndfile | VERIFIED |
| librosa | "ISC license" | https://github.com/librosa/librosa | VERIFIED |
| pyloudnorm | "MIT license"; "Implementation of ITU-R BS.1770-4" | https://github.com/csteinmetz1/pyloudnorm | VERIFIED |
| mido | "Mido is released under the terms of the MIT license." | https://github.com/mido/mido | VERIFIED |
| LMMS | "GPL-2.0 license" | https://github.com/LMMS/lmms | VERIFIED |
| Audacity | "Audacity is open source software licensed GPLv3." | https://github.com/audacity/audacity | VERIFIED |

- soundfile Windows: "on Windows (64/32/ARM64), pip also installs a current version of libsndfile" (README paraphrase from fetch; wheel bundles it, packaged copy tried before system copy since 0.12.0). Implication: LGPL library is dynamically bundled; fine for private/commercial use, redistribution of an app bundle needs LGPL notices.
- Windows wheels: VERIFIED from the PyPI JSON API on 2026-12-04 (https://pypi.org/pypi/<name>/json, latest release): numpy 2.5.5 has 6 win_amd64 wheels (incl. cp312, cp313; requires Python >=3.12); scipy 1.18.1 has 6; soundfile 0.14.0 has 1 win_amd64 wheel plus a py3-none-any wheel; librosa 1.0.1, pyloudnorm 0.2.0 and mido 1.3.3 ship py3-none-any wheels (pure Python, install on Windows). Note numpy 2.5.5 needs Python 3.12+: AUDIOFORGE's "3.11-3.13" range in CLAUDE.md would resolve to an older numpy on 3.11 (not checked). 8 GB RAM: no data gathered, still UNVERIFIED.
- Licence implications: permissive (BSD/ISC/MIT) libs allow commercial use. Output of GPL tools: VERIFIED (https://www.gnu.org/licenses/gpl-faq.html#WhatCaseIsOutputGPL, checked 2026-12-04): "The output of a program is not, in general, covered by the copyright on the code of the program"; exception when the program displays a full screen of text/art that comes from the program; separately licensed audio or art keeps its own terms. So rendered audio is not a GPL derivative merely by rendering. Bundled LMMS/Audacity sample or plugin licences still vary: UNVERIFIED per asset (register each in config/asset-registry.json).

## FFmpeg
- Source: https://github.com/BtbN/FFmpeg-Builds (undated). Quotes: gpl = "Includes all dependencies, even those that require full GPL instead of just LGPL."; lgpl = "Lacking libraries that are GPL-only. Most prominently libx264 and libx265." Variants gpl, lgpl, nonfree, each with `-shared`. Daily auto-builds cover 64-bit Windows and Windows ARM64 only: "There are no win32/x86 auto-builds".
- https://ffmpeg.org/legal.html, read 2026-12-04: VERIFIED. FFmpeg is LGPL 2.1 or later but "incorporates several optional parts and optimizations that are covered by the GNU General Public License"; if those are used the GPL applies to all of FFmpeg. For LGPL compliance compile without `--enable-gpl` and `--enable-nonfree`, link dynamically (DLLs on Windows), ship matching source and the configure line, add the attribution notice. The page treats LAME as an LGPL library (so libmp3lame may sit in an LGPL build). It does not discuss running ffmpeg as a separate executable. The download.html page naming Windows builders was not read.
- gyan.dev (https://www.gyan.dev/ffmpeg/builds/, read 2026-12-04, via summariser): VERIFIED: variants essentials and full; the main builds are static and "licensed as GPLv3" (not LGPL); the essentials build includes libmp3lame. BtbN (above) is the LGPL source.
- Implication: for audio-only work (WAV/FLAC/MP3 via libmp3lame, AAC native) an LGPL build suffices and avoids GPL obligations when redistributing; the gyan.dev builds are GPLv3 and so need GPL compliance if redistributed. Using ffmpeg as a separate process (subprocess) rather than linking is the project's design choice, not a legal finding. Whether BtbN's lgpl variant actually bundles libmp3lame: still UNVERIFIED (its README lists variants but not libraries; the dependency scripts were not read).

## Blender
- GPL; output ownership: NOT VERIFIED for Blender specifically (https://www.blender.org/about/license/ and https://docs.blender.org/manual/en/latest/copyright.html both returned HTTP 403 on 2026-12-04). The general GPL rule (output not covered by the program's licence) is VERIFIED at https://www.gnu.org/licenses/gpl-faq.html#WhatCaseIsOutputGPL, but do not assert Blender's own statement. AUDIOFORGE does not use Blender for audio.

## Windows automation (PowerShell, http.server + PID file)
- Cmdlet facts VERIFIED against Microsoft Learn on 2026-12-04 (Windows PowerShell 5.1 pages): https://learn.microsoft.com/en-us/powershell/module/microsoft.powershell.management/start-process?view=powershell-5.1 (has -ArgumentList, -WorkingDirectory, -WindowStyle Normal/Hidden/Minimized/Maximized, -PassThru returns a Process object; -ArgumentList string arrays are joined with spaces and arguments with spaces need escaped double quotes) and https://learn.microsoft.com/en-us/powershell/module/microsoft.powershell.management/stop-process?view=powershell-5.1 (has -Id; -ErrorAction is a common parameter; Stop-Process is asynchronous). The scripts below were NOT run by me: still UNVERIFIED as a working pattern until tested on Windows:
  - Start: `$p = Start-Process python -ArgumentList '-m','http.server','8000','--bind','127.0.0.1' -WorkingDirectory $dir -WindowStyle Hidden -PassThru; $p.Id | Set-Content dashboard.pid`
  - Stop: `$id = [int](Get-Content dashboard.pid); Stop-Process -Id $id -ErrorAction SilentlyContinue; Remove-Item dashboard.pid`
  - Guard against stale PID by checking `Get-Process -Id $id` and process name before killing. Microsoft Learn URLs to cite: Start-Process, Stop-Process docs (not opened).

## Outstanding
Remaining after 2026-12-04: ffmpeg.org/download.html; BtbN lgpl library list (libmp3lame); Blender's own statement on output (403); 8 GB RAM behaviour; a Windows run of the PID-file scripts; per-asset licences for LMMS/Audacity content.
