# Monetisation Compliance (YouTube, Spotify)

Research date: 2026-12-04. Date last checked: 2026-12-04.

STATUS: INCOMPLETE. The session network blocked the primary-source hosts, so NO rule below is quoted from a primary page. Nothing here may drive a release decision until the gaps are closed.

Fetch failures on 2026-12-04 (getaddrinfo ENOTFOUND, host outside the session's allowed domains):
- support.google.com (YouTube Partner Program policies)
- freesound.org (API terms)
- support.spotify.com (loudness normalisation)

Fix: add these hosts to the session's network allow-list, then re-run the research.

## Source 1: YouTube Partner Program monetisation policies
- Title: YouTube channel monetization policies
- URL: https://support.google.com/youtube/answer/1311392
- Publication date: not seen
- Last checked: 2026-12-04 (fetch failed)
- Findings: NONE. The "inauthentic content" (formerly "repetitious content") rule, the "reused content" rule and the altered/synthetic-content disclosure text were not read.
- Implications: unknown. Do not assume procedurally generated audio is exempt from the inauthentic-content rule.
- Reliability: primary source, but not read. Status UNVERIFIED.
- Outstanding: exact quotes and page date for each of the three rules.

## Source 2: Spotify newsroom, "Fighting impersonation, spam, and deception" (AI protections)
- URL: https://newsroom.spotify.com/2025-09-25/spotify-strengthens-ai-protections/
- Publication date: 2025-09-25 (from search-result summary; the page itself was not opened)
- Last checked: 2026-12-04 (page not opened; search summary only)
- Findings, paraphrased from a search summary, NOT quotes: a music spam filter (mass uploads, duplicates, artificially short tracks), AI credit disclosures via the DDEX standard, and an impersonation policy for unauthorised AI voice clones. The summary says disclosure is artist-supplied and that the changes are not meant to penalise responsible AI use.
- Implications: tag AI involvement honestly in DDEX credits. Avoid mass or duplicate uploads and very short tracks.
- Reliability: URL is the official newsroom, but content is second-hand. Status UNVERIFIED.
- Outstanding: exact wording, the spam-filter thresholds (if stated), and the 1,000-stream royalty threshold, which was not located at all.

## Not researched (blocked or not reached)
- Spotify artificial-streaming policy; Spotify loudness page (support.spotify.com blocked); 1,000-stream threshold.
- Freesound API commercial-use restriction (freesound.org blocked).

## Release readiness checklist

No checklist item can be built "only from quoted rules", because no rule was quoted from a primary page.

YouTube
- [ ] Quote and date the inauthentic-content rule, then test AUDIOFORGE output against it.
- [ ] Quote and date the reused-content rule.
- [ ] Quote the altered/synthetic-content disclosure rule and decide whether it applies.

Spotify
- [ ] Quote the AI/spam policy from the official page (the 2025-09-25 newsroom post is the lead).
- [ ] Quote the artificial-streaming policy.
- [ ] Quote the 1,000-stream threshold, if it exists in current official text.
