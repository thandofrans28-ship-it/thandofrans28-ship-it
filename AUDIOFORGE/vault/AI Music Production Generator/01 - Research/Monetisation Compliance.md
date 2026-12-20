# Monetisation Compliance (YouTube, Spotify)

Research date: 2026-12-04. Date last checked: 2026-12-04 (primary pages re-read on this date; supersedes the earlier cloud session that could not reach the hosts).

STATUS: MOSTLY VERIFIED against primary pages. Remaining gaps: see "Still UNVERIFIED" at the end. Quotes are limited to short phrases; everything else is paraphrase. Page text was read through a summarising fetch tool, so before a release decision re-read the live page yourself.

## Source 1: YouTube Partner Program monetisation policies
- URL: https://support.google.com/youtube/answer/1311392
- Checked: 2026-12-04. The page shows no overall "last updated" date; its newest dated entry is 2025-07-15.
- "Inauthentic content" (formerly "repetitious content"): VERIFIED (URL above, checked 2026-12-04). The 2025-07-15 change renamed the policy; mass-produced or repetitive content was already ineligible. Content that "looks like it's made with a template" or turns repetitive across videos is in scope. Also listed as ineligible: AI-generated content made with generic or unoriginal templates.
- "Reused content": VERIFIED (same URL, 2026-12-04). Channels that repurpose existing material without meaningful added value are ineligible, even with the original creator's permission. Songs altered only in pitch or speed are listed as not original.
- Automation: VERIFIED (same URL). Templates and automation are allowed, but the final video must show creative input and add value.
- Implication (inference, not policy text): a channel of near-identical procedurally generated tracks from one template is exactly the pattern this policy targets. Vary content and add human curation.
- CORRECTED: the earlier note said the page might carry a synthetic-content disclosure rule. The monetisation page does not use "altered" or "synthetic"; that rule is a separate page (Source 1b).

## Source 1b: YouTube altered or synthetic content disclosure
- URL: https://support.google.com/youtube/answer/14328491
- Checked: 2026-12-04. VERIFIED.
- Creators must disclose realistic altered or synthetic content. Fully AI-generated music that is the main focus of a video is listed as a disclosure case. Clearly unrealistic content and minor aesthetic edits are exempt.
- Implication: AUDIOFORGE music uploaded as the main content of a video should carry the YouTube "altered or synthetic content" disclosure. The release manifest already requires a disclosure text and synthetic sound labels.

## Source 2: Spotify newsroom, AI protections (2025-09-25)
- URL: https://newsroom.spotify.com/2025-09-25/spotify-strengthens-ai-protections/
- Publication date: 2025-09-25. Checked: 2026-12-04. VERIFIED (page opened this time).
- Impersonation: AI voice clones and vocal impersonation are allowed only with the artist's authorisation.
- Spam filter: targets mass uploads, duplicates, SEO manipulation and artificially short tracks; flagged uploaders are tagged and no longer recommended. The page gives NO numeric thresholds.
- AI disclosure: Spotify supports AI credits through the DDEX standard, supplied by labels or distributors. Disclosure is voluntary and, per the page, is not about punishing responsible AI use. Spotify does not ban AI music.

## Source 3: Spotify AI credits
- URL: https://support.spotify.com/us/artists/article/ai-credits/
- Checked: 2026-12-04. VERIFIED. Credits label individual roles (lyrics, vocals, instruments, production), are supplied through the distributor, are optional, and were described as beta, shown on mobile only. Only some distributors support them.

## Source 4: Spotify artificial streaming
- URLs: https://artists.spotify.com/artificial-streaming and https://support.spotify.com/us/artists/article/third-party-services-that-guarantee-streams/
- Checked: 2026-12-04. VERIFIED.
- Artificial streams earn no royalties and do not count toward public counts or charts. Further penalties scale with severity (playlist removal, distributor warnings or fees, removal of music). Since 2024-04-01 Spotify charges labels and distributors per track for flagrant artificial streaming.
- Paid services that sell streams or guarantee playlist placement violate Spotify's terms and can get music removed.

## Source 5: Spotify 1,000-stream threshold
- URL: https://support.spotify.com/us/artists/article/track-monetization-eligibility/
- Checked: 2026-12-04. VERIFIED. A track needs at least 1,000 streams worldwide in the previous 12 months, plus an unpublished minimum number of unique listeners, to be included in recording royalty calculations. Eligibility is reassessed monthly.
- Implication: low-volume procedural tracks may earn nothing from Spotify; do not model income on them.

## Source 6: Freesound API terms
- URL: https://freesound.org/docs/api/terms_of_use.html
- Checked: 2026-12-04. VERIFIED (read directly). The API is free only for non-commercial use; commercial API use requires contacting Freesound to discuss licensing. Individual sounds also carry their own licences and credit requirements.
- Implication: no Freesound-derived material in released output unless registered APPROVED in `config/asset-registry.json` with its licence. This is the API terms only; per-sound licences are a separate check.

## Release readiness checklist
See [[Release Checklist]] for the concrete items.

## Still UNVERIFIED
- YouTube's own loudness normalisation reference: no official page found (see [[Distribution Research]]).
- Distributor AI rules for TuneCore, CD Baby and DistroKid: official help pages returned HTTP 403 to automated fetch; see [[Distribution Research]].
- Spotify's unique-listener minimum (Spotify does not publish it).
