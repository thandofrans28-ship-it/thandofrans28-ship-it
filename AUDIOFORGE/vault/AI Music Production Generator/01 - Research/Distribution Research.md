# Distribution Research (loudness, Freesound, distributors, Bandcamp, Tidal, Deezer)

Research date: 2026-12-04. Date last checked: 2026-12-04 (supersedes the earlier cloud session).

STATUS: loudness (EBU, Spotify) and Freesound VERIFIED. YouTube loudness has no official source. Distributor AI rules: Amuse VERIFIED; TuneCore, CD Baby, DistroKid UNVERIFIED (official pages blocked automated fetch). Bandcamp, Tidal, Deezer, AES not researched.

## Freesound API terms
- URL: https://freesound.org/docs/api/terms_of_use.html
- Checked: 2026-12-04. VERIFIED. Commercial use of the API needs a separate arrangement: the page says to contact Freesound to discuss licensing. Free use is non-commercial only.
- Implications: do not ship output containing Freesound-derived material commercially unless the asset is APPROVED in `config/asset-registry.json`.

## Loudness targets
- EBU R 128 programme loudness -23 LUFS: VERIFIED. https://tech.ebu.ch/publications/r128 (page lists version 5.0, November 2023). Checked 2026-12-04.
- EBU max true peak -1 dBTP: VERIFIED from excerpts of tech.ebu.ch documents (R 128 / R 128 s1 / Tech 3343) returned by search. The PDFs themselves were not machine-readable here, so re-read https://tech.ebu.ch/docs/tech/tech3343.pdf if a delivery spec depends on it. Same excerpts note -2 dBTP for some data-reduced codecs. Checked 2026-12-04.
- Spotify normalisation reference -14 LUFS (ITU 1770): VERIFIED. https://support.spotify.com/us/artists/article/loudness-normalization/ , checked 2026-12-04.
- Spotify true peak: CORRECTED/refined. Page advises true peak at or below -1 dB TP, and below -2 dB TP if the master is louder than -14 LUFS integrated. Listener settings: Loud -11, Normal -14, Quiet -19 LUFS (Loud mode applies a limiter).
- YouTube normalisation target: UNVERIFIED. No official YouTube Help page found. Only third parties state -14 LUFS (some say -14 to -16). Do not cite as YouTube policy. Spotify's -14 is a reasonable proxy for streaming, nothing more.
- AES TD1004/TD1008 streaming recommendations: UNVERIFIED (not researched; aes.org not read).

## Distributor AI-content rules
- Amuse: VERIFIED. https://support.amuse.io/en/articles/131081-what-content-does-amuse-not-approve (checked 2026-12-04). AI-generated music is allowed with conditions; Qobuz, Meta and YouTube Content ID are excluded for AI content; imitation of known artists and AI covers are rejected. A search summary (not the page) mentioned a release-volume cap; unverified.
- DistroKid: UNVERIFIED. Help articles exist (https://support.distrokid.com/hc/en-us/articles/50784235803411-What-Are-AI-Credits) but returned HTTP 403 to automated fetch. Search excerpts of DistroKid's own pages say AI music is accepted if you own the rights, with AI credits asked at upload and no impersonation or mass spam. Re-read in a browser.
- TuneCore: UNVERIFIED. https://support.tunecore.com/hc/en-us/articles/46914166185236 returned HTTP 403. Search excerpts say distribution is limited to GenAI tools trained on fully licensed data, which would make output from an unlisted generator (including AUDIOFORGE) potentially ineligible. Treat as a blocker until read in a browser.
- CD Baby: UNVERIFIED. help pages returned HTTP 403. Search excerpts say CD Baby does not distribute AI-generated music, whole or partial. Treat as a blocker until read in a browser.
- Not bypassed: the 403 pages were not worked around (no browser spoofing or automation of bot checks).
- Implication for AUDIOFORGE (inference): fully procedural, code-generated audio is not "AI model" output, but distributors' definitions may still sweep it in. Ask the distributor before paying or uploading. Amuse and DistroKid look most permissive on current evidence; this is not final.

## Bandcamp, Tidal, Deezer AI policies
- Not researched this session. One search summary mentioned a Tidal rejection of wholly AI tracks from 9 December; secondary source only. UNVERIFIED.

## Spotify (cross-reference)
- See [[Monetisation Compliance]]: Sources 2 to 5, all VERIFIED 2026-12-04.
