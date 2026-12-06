---
tags: [audioforge, research]
date: 2026-12-06
source: Claude Haiku research subagent, reviewed by the main session
---

> Provenance: written by a Haiku research subagent on 2026-12-06 under a fixed brief and fetch budget, then reviewed by the main Claude session. Spot-checked by the main session on Spotify's own pages: the 1,000-stream threshold (track-monetization-eligibility) and noise valued "at a fraction" of music streams (functional-music). Claims marked UNVERIFIED must not drive a decision. Back to [[AudioForge Index]].

# Distribution research: independent instrumental releases to Spotify

Research date: 2026-12-06. Budget: 20 page fetches or searches (all used). Official pages are Spotify and distributor domains. Pages show no publication date unless noted; the "cached" date is when the scrape was served, not when the page was written.

Legend: **UNVERIFIED** = not confirmed on an official page within this research. Quotes are paraphrased (none quoted).

---

## 1. How an independent artist gets music onto Spotify

- Spotify does not accept uploads directly from artists. Music reaches Spotify through a **distributor** that delivers it and pays royalties. Spotify says most distributors charge a fee or commission, and that artists should compare before choosing. Spotify keeps a list of "preferred and recommended" distributors at artists.spotify.com/providers. **I did not open that list; its contents are UNVERIFIED.**
- Spotify for Artists is free to join with a normal Spotify account.
- **Profile claim:** if you have no access yet, Spotify's get-started page points to artists.spotify.com/en/claim to connect your account to an artist profile or label team. The artist link (starts `spotify.com/artist` or `spotify:artist`) comes from your label or distributor. The article "Creating an artist profile on Spotify" exists but **I did not read it; the step-by-step claim flow is UNVERIFIED.**

Sources: support.spotify.com/us/artists/article/getting-music-on-spotify/ (no date); artists.spotify.com/en/get-started (no date).

---

## 2. Distributor comparison (South African artist)

Only the fee figures below were confirmed from excerpts of the distributor's own pages. Everything marked UNVERIFIED was not checked, because the budget ran out before I opened each distributor's FAQ or terms.

| Distributor | Upfront / annual fee (as read) | Royalty commission | Free tier | South Africa payouts | Payout method | Minimum age / guardian |
|---|---|---|---|---|---|---|
| DistroKid | Musician $24.99/yr (1 artist); Musician Plus $44.99/yr (2 artists); Ultimate $89.99/yr (5+ artists). Pricing page, no date. | Not stated in the excerpt. **UNVERIFIED** | No | UNVERIFIED | UNVERIFIED | UNVERIFIED |
| TuneCore | Unlimited plans from $22.99/yr. Pay-per-release shown as singles $24.99 and albums $44.99; excerpt wording says "per year", **which may be a misreading. Verify.** | UNVERIFIED | No free tier shown in excerpt. **UNVERIFIED** | UNVERIFIED | UNVERIFIED | UNVERIFIED |
| CD Baby | $9.99 per single, $14.99 per album, one-time per release, no annual fee. | 9% of distribution revenue kept by CD Baby (per its pricing page and support article). | No | UNVERIFIED | UNVERIFIED | UNVERIFIED |
| Amuse | "Prices start from $23.99/year" (Amuse's own comparison table). | Subscription terms reference a 15% split commission and a 25% commission on Boost and Pro. **Scope of each plan UNVERIFIED.** Support article says Pro and Boost are no longer offered to new users. | **UNVERIFIED** (not confirmed either way) | UNVERIFIED | UNVERIFIED | UNVERIFIED |
| RouteNote | Free tier: no upfront fee. Premium: one-off fee per release, keep 100% of revenue. | Free tier takes a revenue share: **exact percentage UNVERIFIED** | **Yes**, unlimited distribution to partners (the only genuinely free tier I confirmed) | UNVERIFIED | UNVERIFIED | UNVERIFIED |
| Ditto | Plans billed annually; no pay-per-release. **Conflict:** the official pricing page excerpt shows $19.99/yr; secondary sites (tempodigital.org, onestowatch.com; not official) give $19, $59 and $109 per year. | Official excerpt shows "10% (without subscription)". Meaning **UNVERIFIED**. | No (per secondary sites) | UNVERIFIED | UNVERIFIED | UNVERIFIED |

Notes:
- **Free tiers:** RouteNote Free is the only one I confirmed as genuinely free. UnitedMasters was mentioned in a Ditto blog at $19.99/yr; I did not check its free status.
- **Under-18 accounts:** no distributor's age rule was verified. Do not assume a guardian is or is not needed.
- **Fee comparison is not a recommendation.** The costs differ in kind: a flat yearly fee with no commission (DistroKid, TuneCore unlimited) versus a per-release fee with a commission (CD Baby), versus a free tier with a revenue share (RouteNote Free).

Sources:
- distrokid.com/pricing/ (no date)
- distrokid.com/product/distrokid/plans-and-pricing-2 (no date)
- www.tunecore.com/pricing (no date)
- cdbaby.com/pricing (no date)
- support.cdbaby.com/hc/en-us/articles/213125406-How-much-does-CD-Baby-cost (no date)
- www.amuse.io/en/release/pricing (no date)
- www.amuse.io/en/legal/terms-of-use-subscriptions (no date)
- support.amuse.io/en/articles/337600-what-will-happen-to-my-existing-pro-boost-subscription (no date)
- routenote.com/pricing (no date)
- routenote.com/s/free-or-premium (no date)
- dittomusic.com/en/pricing (no date)

---

## 3. Spotify audio and cover art specs, and metadata

**Audio** (support.spotify.com/us/artists/article/audio-file-formats/, cached 2026-12-05, no visible date):
- Preferred delivery format: FLAC. WAV is accepted if it meets the same requirements.
- Sample rate 44.1 kHz or higher. Bit depth 24-bit if that is the native master; 16-bit only if no 24-bit master exists. Stereo (2 channels).
- Deliver one stereo master per track. Do not send both 16-bit and 24-bit versions. Do not downsample or pre-convert; Spotify does conversion.
- WAV rules: PCM format code 0x0001 (not WAVE_FORMAT_EXTENSIBLE), valid fmt and data chunks, full tracks only (no clips).
- Internally, Spotify reduces anything above 24-bit to a maximum of 44.1 kHz / 24-bit FLAC. Anything below 16-bit or below 44.1 kHz is upconverted to 44.1 kHz / 16-bit and is **not** eligible for lossless playback.

**Cover art** (support.spotify.com/us/artists/article/cover-art-requirements/, cached 2026-12-04, no visible date):
- Format: TIFF, PNG or JPG, lossless encoding.
- Size: 640 px to 10,000 px wide and tall, square (1:1). Deliver the highest resolution available. Do not upscale.
- Colour: sRGB, 24 bits per pixel, colour profile applied directly. No embedded colour profile and no orientation metadata.
- A third-party page (Facebook post) claims 3000 x 3000 px is required. **That claim is not from Spotify and is not used here.** 3000 px is a safe, common delivery size, but Spotify's minimum is 640 px.

**Artist image** (separate from cover art): JPEG, PNG or GIF; avatar at least 750 x 750 px (artist-image-guidelines page, no date).

**Metadata:**
- Each unique recording needs its own ISRC for royalty purposes. Single and album versions of a song can share an ISRC; live and acoustic versions should have their own (track-monetization-eligibility page, cached 2026-12-06).
- AI credits (beta, distributor-dependent) can be submitted with the release; see section 4.
- Metadata formatting guidelines (support.spotify.com/us/artists/article/metadata-formatting-guidelines/) and lyrics rules exist; **I did not read them. Required fields are UNVERIFIED.**

---

## 4. Policies: artificial streaming, AI and algorithmic content, short and functional tracks, royalty thresholds, duplicates

**Artificial streaming** (support.spotify.com/us/artists/article/third-party-services-that-guarantee-streams/ and artists.spotify.com/en/artificial-streaming; no date):
- Spotify detects and removes artificial streams. Those streams earn no royalties. Spotify says it cleans public counts daily.
- From 1 April 2024, Spotify charges labels and distributors per track when flagrant artificial streaming is detected on their content. Spotify shares monthly reports with labels and distributors.
- Spotify may remove tracks from playlists, and may remove manipulated content for repeated or serious abuse.
- Spotify's developer policy (developer.spotify.com/policy, no date) bans using bots, scripts or automated processes to inflate play counts.
- **Relevance:** the policy targets paid stream-guarantee services and bot-style inflation. Ordinary promotion is not covered by these pages.

**AI and algorithmic content:**
- Spotify's newsroom (newsroom.spotify.com/2025-09-25/spotify-strengthens-ai-protections/, dated 25 Sep 2025) announced a music spam filter aimed at mass uploads, duplicates, SEO hacks, artificially short tracks and "slop". It also announced AI disclosures based on industry-standard credits.
- A later Spotify newsroom feed (newsroom.spotify.com/tag/ai/feed/, latest item dated 20 Oct 2026) says editors do not programme content identified as slop or spam, and that Spotify hunts for mass uploads, duplicates, SEO manipulation, spammy playlist networks and artificially short tracks.
- AI credits (support.spotify.com/us/artists/article/ai-credits/, cached 2026-12-05): optional, in beta, only with certain distributors. You mark specific roles (lyrics, vocals, instrumental performance, production) as AI-generated. Visible only to listeners on mobile, in song credits and Now Playing. They do not appear on artist profiles.
- AI Persona badge: an artist whose public identity is AI-generated can self-disclose (support.spotify.com/us/artists/article/ai-personas/, not read in full).
- **Open question:** whether purely procedural, non-neural generation counts as "AI" for credits is **UNVERIFIED** on any Spotify page I read. Ask the distributor in writing before release.

**Short and functional / noise tracks** (support.spotify.com/us/artists/article/functional-music/, cached 2026-12-04):
- Spotify names functional music and noise (sleep sounds, meditation beats, white noise) as a category. Spotify says functional music is a small share of total streams.
- Spotify says it values noise recordings at a fraction of the value of other streams (2024 royalty change). Lower royalty rates for functional music are therefore possible.
- Spotify's spam filter names "artificially short track abuse" (newsroom, Sep 2025). **No minimum track length is stated on any page I read: the minimum is UNVERIFIED.**

**Royalty minimum threshold** (support.spotify.com/us/artists/article/track-monetization-eligibility/, cached 2026-12-06; policy in effect since April 2024):
- A track must have at least 1,000 streams globally in the previous 12 months to be included in the recording royalty pool.
- A second, undisclosed minimum number of unique listeners also applies, to stop repeated streaming by a few people.
- Eligibility is checked monthly. A track can move in and out of eligibility. Once eligible, it earns on all streams in that month, not only streams after the threshold is met.
- The threshold applies per ISRC. Each unique recording qualifies separately.
- Publishing royalties are not affected by this rule.
- Spotify's own figure: tracks under 1,000 annual streams earned about $0.03 per month on average (as stated on the page; the date of that average is not given).

**Duplicate and similar content:**
- Spotify's spam filter targets duplicates and mass uploads (Sep 2025 newsroom). **No numeric rule on how many similar tracks is allowed is stated on any page I read: UNVERIFIED.**
- ISRC rules (section 3) say single and album versions can share an ISRC.
- The page "Re-uploading music" exists; **not read.**

---

## 5. Release lead times for editorial pitching

- Spotify's support page (support.spotify.com/us/artists/article/pitching-music-and-videos-to-playlist-editors/, no date): deliver music at least **7 days before release**. Pitching at least 7 days before release gets the song onto followers' Release Radar playlists. It does not guarantee editorial placement.
- Spotify's Release Radar page (support.spotify.com/us/artists/article/getting-music-on-release-radar/, no date) repeats the 7-day rule.
- Spotify's release-guide blog (artists.spotify.com/blog/release-guide-preparing-for-release-day, no date) advises pitching **at least two weeks** before release to improve editorial chances, and says this also secures Release Radar placement. This is marketing guidance, not a hard rule.
- **Practical reading:** 7 days is the minimum for Release Radar; 14 days is the stated recommendation for editorial consideration. Neither is a guarantee.

---

## Sources

Spotify (official):
1. support.spotify.com/us/artists/article/getting-music-on-spotify/ (no date)
2. artists.spotify.com/en/get-started (no date)
3. support.spotify.com/us/artists/article/audio-file-formats/ (no date; cached 2026-12-05)
4. support.spotify.com/us/artists/article/cover-art-requirements/ (no date; cached 2026-12-04)
5. support.spotify.com/us/artists/article/artist-image-guidelines/ (no date; excerpt only)
6. support.spotify.com/us/artists/article/track-monetization-eligibility/ (no date; cached 2026-12-06; policy in effect April 2024)
7. support.spotify.com/us/artists/article/third-party-services-that-guarantee-streams/ (no date)
8. artists.spotify.com/en/artificial-streaming (no date)
9. developer.spotify.com/policy (no date)
10. newsroom.spotify.com/2025-09-25/spotify-strengthens-ai-protections/ (25 Sep 2025)
11. newsroom.spotify.com/tag/ai/feed/ (latest item 20 Oct 2026)
12. support.spotify.com/us/artists/article/ai-credits/ (no date; cached 2026-12-05)
13. support.spotify.com/us/artists/article/functional-music/ (no date; cached 2026-12-04)
14. support.spotify.com/us/artists/article/pitching-music-and-videos-to-playlist-editors/ (no date)
15. support.spotify.com/us/artists/article/getting-music-on-release-radar/ (no date)
16. artists.spotify.com/blog/release-guide-preparing-for-release-day (no date)

Distributors (official pages, excerpts only):
17. distrokid.com/pricing/ (no date)
18. distrokid.com/product/distrokid/plans-and-pricing-2 (no date)
19. www.tunecore.com/pricing (no date)
20. cdbaby.com/pricing (no date)
21. support.cdbaby.com/hc/en-us/articles/213125406-How-much-does-CD-Baby-cost (no date)
22. www.amuse.io/en/release/pricing (no date)
23. www.amuse.io/en/legal/terms-of-use-subscriptions (no date)
24. support.amuse.io/en/articles/337600-what-will-happen-to-my-existing-pro-boost-subscription (no date)
25. routenote.com/pricing (no date)
26. routenote.com/s/free-or-premium (no date)
27. dittomusic.com/en/pricing (no date)

Not official, used only to flag a conflict: tempodigital.org/compare/ditto-music-alternative; onestowatch.com/live/ditto-music-review-2026-indies/. Not relied on.

Not used: facebook.com/fb-answers/... (third-party cover-art claim).

---

## Unverified / gaps

- **Distributor details (biggest gap):** South Africa payout support, payout methods and minimum withdrawal, and minimum age or guardian rules for all six distributors. Budget ran out before opening their FAQ or terms pages.
- **Commission and free-tier terms:** exact commission for DistroKid, TuneCore (unlimited), and Amuse plan scope; RouteNote Free revenue-share percentage; whether Amuse has a free tier; Ditto's conflicting prices and what its "10%" means.
- **TuneCore pay-per-release wording:** the excerpt says "per year" for singles and albums. Likely a misreading. Verify on the live page.
- **Spotify preferred-distributor list** (artists.spotify.com/providers): not read.
- **Profile claim steps:** the step-by-step claim flow (artists.spotify.com/en/claim) and "Creating an artist profile" not read.
- **Metadata required fields:** metadata-formatting-guidelines page not read.
- **AI credits for algorithmic (non-neural) music:** not addressed by any page read. Must be asked of the distributor.
- **Minimum track length** for functional or short tracks: not stated on any page read.
- **Duplicate or similar-content numeric rule:** not stated on any page read.
- **Date of Spotify's "about $0.03 per month" average figure:** not given.
- **Editorial lead time:** the two-week figure is from a Spotify blog (guidance), not a rule. Editorial placement is never guaranteed.
- **Spotify page dates:** support pages show no publication date; only cache dates are known.
- **Not financial advice.** Fee and commission figures are as published and are not a recommendation to choose any distributor.
