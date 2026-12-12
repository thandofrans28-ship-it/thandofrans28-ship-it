---
tags: [audioforge, research, verification]
updated: 2026-12-12
---

# Source verification, 12 Dec 2026

The 7 Dec research drafts were checked claim by claim at the official page. Full tables in the repository:
`reports/overnight-research-2026-12-07/VERIFICATION-distributors-2026-12-12.md` and
`VERIFICATION-voice-2026-12-12.md`. Only rows marked VERIFIED may feed a decision.

## Distributors (owner decision B5)

Verified at the distributor's own page:
- **RouteNote** accepts some AI content, with extra review. AI content is not sent to Content Recognition
  stores, Korean partner stores or Amazon. Avoid imitating real artists.
- **Amuse**: minimum age 18 (or guardian consent on request); plans USD 23.99 / 39.99 / 59.99 a year;
  commission 15 % on the Artist plan, none on Plus and Pro, 25 % without a plan; at most 10 AI releases a week.
- **TuneCore**: minimum age 13, guardian consent for 13–17.
- **Spotify** AI credits are a beta added through the distributor. **YouTube** requires disclosure of
  AI-generated music.

Contradicted: Ditto's AI article does not define "No / Partially / Entirely AI" categories.

Still unverified: most of DistroKid, CD Baby, TuneCore AI framework, Symphonic, Too Lost, UnitedMasters
(help centres block automated readers), and every claim about South African payouts. Open them in a normal browser
before deciding.

Open question: whether procedural (not model-generated) audio counts as "AI-generated" for these distributors.
No page read defines the term. See [[Eligibility and AI Disclosure 2026-12-06]].

## Voice (owner decision B4)

- VoiceStudio app: AGPL-3.0-only. Default model `k2-fsa/OmniVoice`, about 2.4 GB, downloaded on first use.
- **Model weights: CC-BY-NC. Not for commercial use.** The audio tokenizer has its own community licence.
- Telemetry is PostHog, off by default; `OMNIVOICE_ANALYTICS_DISABLED=1` is the kill switch.
- The draft's claim of Sentry/Amplitude/Plausible in the app was wrong.

See [[Voice Research]], [[Model Register]], [[Distribution and Spotify 2026-12-06]].
