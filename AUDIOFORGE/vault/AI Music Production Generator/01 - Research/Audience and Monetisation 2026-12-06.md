---
tags: [audioforge, research]
date: 2026-12-06
source: Claude Haiku research subagent, reviewed by the main session
---

> Provenance: written by a Haiku research subagent on 2026-12-06 under a fixed brief and fetch budget, then reviewed by the main Claude session. Correction by the main session: one line claimed Spotify says the 1,000-stream rule protects human artists against AI content. The Spotify page does not say this, so the line was removed. Spotify's functional-music page was later read directly: noise recordings are valued at a fraction of music streams. Claims marked UNVERIFIED must not drive a decision. Back to [[AudioForge Index]].

# Audience-building research: WhatsApp, YouTube, Spotify

Research date: 2026-12-06. Read-only, primary sources where possible. Budget: 18 of 20 fetches/searches used. Nothing was signed up for, submitted or published.

Legend: CONFIRMED = read on an official page (or official excerpt). UNVERIFIED = not confirmed on an official page, or not looked at.

---

## 1. WhatsApp

### 1a. What each product is

| Product | What it is | Who it reaches | Source |
|---|---|---|---|
| Channels | One-to-many broadcast feed. Followers subscribe; admins post updates. | Followers who choose to follow; not a contact list. | faq.whatsapp.com/265055289421317 (excerpt only, scrape failed); faq.whatsapp.com/809740894165112 (excerpt) |
| Broadcast lists (personal app) | Send one message to up to 256 saved contacts. Recipients see it as a normal 1:1 chat. | Your saved contacts. | faq.whatsapp.com/861663048350950 (excerpt, no date) |
| Business app broadcast ("Business Broadcast") | Same idea as broadcast lists, inside the WhatsApp Business app. | Contacts you choose. | faq.whatsapp.com/653415899610349 (excerpt, no date) |
| Communities | Groups of linked groups. An announcement group lets admins message all members. Up to 2,000 members in a community's announcement group. | Members who join. | faq.whatsapp.com/582420703681043 (excerpt, no date) |
| WhatsApp Business Platform (Cloud API) | Paid API for businesses to message customers at scale, with templates and an opt-in rule. | Customers who have opted in. | developers.facebook.com/documentation/business-messaging/whatsapp/pricing (scraped; no date visible) |

### 1b. Free vs paid

- **Channels, broadcast lists, Communities**: consumer and Business app features. The pages read did not state a fee, but I did not check a "free" statement explicitly. **Treat as free: UNVERIFIED.**
- **Business Platform (API)**: set-up is not the cost. Messages are billed per message, with a free tier:
  - Each business phone number gets **1,000 free service messages per month**. The allowance resets monthly and does not roll over. (CONFIRMED, pricing page.)
  - Utility, authentication and service messages are charged at fixed published rates per market. Marketing messages vary by market and category. (CONFIRMED, pricing page.)
  - Free-form messages are allowed only inside the 24-hour customer-service window. Outside it, only approved **template messages** can be sent. (CONFIRMED, pricing page.)
  - Messages may only go to users who **opted in** to hear from you. (CONFIRMED, pricing page.)
  - Current per-message rates: **not stated here**; the rate cards are on the pricing page and vary by country. Not quoted, per the rules.

### 1c. Messaging many people: limits and rules

- Broadcast lists: **256 contacts per list** (CONFIRMED by excerpt, faq.whatsapp.com/861663048350950).
- Communities announcement group: **2,000 members** (CONFIRMED by excerpt, faq.whatsapp.com/582420703681043).
- Channels: follower-based; I did not find a follower cap in the excerpts. **UNVERIFIED.**
- API: opt-in required; templates outside the 24-hour window; per-message billing (above).
- Channels rule: admins are responsible for keeping content safe and age-appropriate for followers. (CONFIRMED by excerpt, faq.whatsapp.com/1318001139066835 and whatsapp.com/legal/channels-guidelines.)

### 1d. Minimum age

- WhatsApp: the EEA Channels privacy page says the minimum age in the EEA was lowered from 16 to 13. The BBC (secondary source) reports 13 in the UK. The parent-managed accounts FAQ says children under 13, "or older, as required by your country or region", can use WhatsApp with a parent-managed account. (CONFIRMED that 13 is the floor in the EEA and UK; the global floor is set by country.)
- **South Africa minimum age: UNVERIFIED.** Not found on an official page in this session.
- **Minimum age to create a Channel: UNVERIFIED** as a separate figure. The Channel creation FAQ was not readable (scrape failed).

### 1e. Can a Channel post links to Spotify or YouTube?

- The Channels privacy page (EEA) says admins can create links to a Channel or Channel Updates that users can share. That is about links *to* the Channel, not links *out* of it.
- **Whether external links to Spotify or YouTube are allowed in Channel posts: UNVERIFIED.** The Channels guidelines excerpts cover content safety and age-appropriateness, not link rules. Read the full Channels guidelines and Terms before posting external links.

---

## 2. YouTube Partner Program (YPP)

### 2a. Eligibility today (confirmed, page cached 2026-12-06)

Source: support.google.com/youtube/answer/72851?hl=en (scraped). Also support.google.com/youtube/answer/72857?hl=en (excerpt).

You need **all** of the following:

1. Meet one threshold:
   - **1,000 subscribers + 4,000 qualified public long-form watch hours in the last 12 months**, or
   - **1,000 subscribers + 10 million qualified Shorts views in the last 90 days.**
2. Live in a country where YPP is available. **South Africa is on the list** (support.google.com/youtube/answer/7101720, excerpt).
3. No active Community Guidelines strikes.
4. 2-Step Verification on the Google Account.
5. One active AdSense for YouTube account linked to the channel.
6. Accept the YPP terms, then pass a channel review (the page says a decision typically takes about 1 month). Appeals within 21 days; re-application after 30 days (first rejection).

Qualified watch hours exclude Shorts, unlisted, private, deleted videos and ad campaigns. Qualified Shorts views exclude Shorts that are private, unlisted or deleted, plus ad campaigns, and "Image Posts" in the Shorts Feed.

Monetisation can be switched off for channels with no upload or Posts-tab activity for 6 months or more (CONFIRMED, page).

### 2b. Upcoming change (confirmed, official blog)

Source: blog.youtube/news-and-events/youtube-partner-program-updates-2027-new-opportunities-earn/ — **published 10 Aug 2026**.

- From **1 Feb 2027**, new applicants need **8,000 qualified long-form watch hours (last 365 days)** or **20 million qualified Shorts views (last 90 days)**. The blog does not restate the subscriber count in that sentence; the current support page still lists 1,000 subscribers as the entry requirement, so treat the subscriber figure for 2027 as UNVERIFIED.
- Existing members must review and accept the updated terms in YouTube Studio **by 31 Jan 2027** to keep full monetisation (support.google.com/youtube/answer/72851, scraped).
- Shorts revenue sharing will require **10 million qualified Shorts views per 90 days** from 1 Feb 2027 (blog).

For a new channel, this means the threshold is rising, not falling, as of this date. Plan around the 2027 numbers.

### 2c. Minimum age, guardians, AdSense in South Africa

- Ad revenue (YPP): creator must be **18 or older**, **or** have a legal guardian over 18 who handles payments through AdSense for YouTube (support.google.com/youtube/answer/72857, excerpt).
- AdSense itself: applicants must be **18 or older**. A parent or guardian may sign up with their own account, and payments go to that adult (support.google.com/adsense/answer/9724, excerpt).
- AdSense in South Africa: no separate SA rule found beyond YPP availability (South Africa is listed, see 2a). **UNVERIFIED** whether any SA-specific payout or tax step applies. Not researched.

### 2d. Policies for long sleep/ambient videos

**Repetitious / "inauthentic" content** (support.google.com/youtube/answer/1311392, scraped).
- The policy was updated **15 July 2025** (page text). It was renamed from "repetitious content" to **"inauthentic content"**. It covers content that is repetitive or mass-produced, and generic or unoriginal templates with no original insight.
- The page lists as ineligible for monetisation: **image slideshows, templated storylines, and scrolling text with little or no narrative, commentary or educational value**, and AI-generated content made with generic or unoriginal templates.
- Practical reading (my inference, not a rule): a long video that is one looping still or one generated track with no added original content is the case this policy describes. Whether a specific sleep/ambient video is affected depends on the review, which is channel-wide.

**Reused content** (same page).
- Reused content means repurposing material already online without significant original commentary, substantive modification, or educational value.
- Reviewers look at the channel as a whole: videos, channel description, titles and descriptions.
- Reused content is allowed where viewers can tell there is a meaningful difference from the original.

**AI / synthetic-content disclosure** (support.google.com/youtube/answer/14328491, scraped; no date on page).
- Creators must disclose GenAI content that appears realistic, including music that is the main focus of a video. The page lists "AI generated music" as a disclosure example.
- Non-realistic AI content (e.g. animated, abstract, fantastical) does not need disclosure. This is a judgement call for abstract ambient visuals: **UNVERIFIED** how a generated abstract visual is classified.
- Disclosure is done in YouTube Studio under "AI use" in the Attributes section.
- The page says **disclosing AI content alone does not limit a video's audience or affect YPP eligibility**.
- Consistent non-disclosure can lead to manual labels, removal, or suspension from YPP.
- YouTube can auto-label content it detects as AI, or that carries C2PA metadata.
- Music-specific disclosure guidance is in a separate article (support.google.com/youtube/answer/17124251). **Not read.**

### 2e. Free vs paid on YouTube

- Joining YPP is free. Eligibility is by thresholds, not a fee (per the support page; no fee found).
- Channel memberships, Super Chat and Super Thanks have their own thresholds and an 18+ requirement (support.google.com/youtube/answer/72857, excerpt).

---

## 3. Spotify monetisation for artists

### 3a. How royalties flow

- Spotify pays royalties through a distributor, label, or aggregator. The artificial-streaming page says the **royalty report from your label or distributor is the most accurate source** for royalties generated from Spotify streams (artists.spotify.com/artificial-streaming, scraped).
- Spotify says payouts do not follow a fixed per-stream rate (support.spotify.com/us/artists/article/understanding-spotify-royalties/, search excerpt).
- Detailed mechanics of the royalty pool calculation: **UNVERIFIED** (not read in full).

### 3b. Minimum stream threshold per track

- Since **April 2024**, a track earns recorded-music royalties only if it has at least **1,000 streams in the previous 12 months** globally, and it also meets a minimum unique-listener threshold (support.spotify.com/us/artists/article/track-monetization-eligibility/, search excerpt; artists.spotify.com/royalties-guide, excerpt).
- The unique-listener figure: **not read** in the excerpt. **UNVERIFIED value.**

### 3c. Noise, functional and ambient tracks

- **Rules on noise / functional tracks (sleep, white noise, study ambience): UNVERIFIED.** Not researched within the budget. This is a gap that matters for this project. Check Spotify's content and distributor rules directly before publishing.

### 3d. Artificial streaming penalties (confirmed)

Source: artists.spotify.com/artificial-streaming (scraped; the page references the April 2024 charge change).

- Artificial streams earn **no royalties**, do **not** count toward public stream numbers or charts, and do **not** feed recommendations.
- Extra penalties can include removal from playlists, and distributor action (warnings, penalty fees, account suspension, or removal of the music). In flagrant cases, the track can be removed from Spotify.
- From **1 April 2024**, Spotify charges labels and distributors per track when flagrant artificial streaming is detected on their content.
- Spotify explicitly says paid services that promise streams or playlist placement breach its terms. It also says fans looping or automating streams is something artists should discourage.
- Policy gap for this project: a sleep/ambient track on loop is not itself artificial streaming, but **looping by bots or scripts is**. The page does not address repeat-play listening directly. **UNVERIFIED** how loop-heavy listening is classified.

---

## 4. Organic discovery on Spotify

### 4a. Spotify for Artists pitching

- Pitch fee, pitch window and eligibility: **UNVERIFIED.** I did not open the pitching pages. Check the "Unreleased music in Spotify for Artists" and "Promoting music on Spotify" articles (support.spotify.com, linked from the promotion pages) before relying on any claim here.

### 4b. Discovery Mode

Source: support.spotify.com/us/artists/article/using-discovery-mode-in-spotify-for-artists/ (scraped; no date visible in the page text).

- **Not a flat fee. It is a commission.** There is **no upfront budget**. Spotify takes a **30% commission** on recording royalties from streams of selected songs (and their related track URIs) that occur in Discovery Mode contexts. All other streams stay commission-free.
- Beta. Only some artist teams are eligible.
- Eligibility, as listed on that page:
  - at least **3 eligible songs**;
  - at least **25,000 monthly listeners** (the page text is cut off after this point; the rest of the criteria were not read);
  - a song released on Spotify for at least **30 days**;
  - at least **20 streams in Discovery Mode contexts in the last 28 days**;
  - the song met Spotify's monetisation eligibility criteria last month;
  - the distributor must be on the supported list.
- Campaign set-up is tied to a monthly window (the page text on the exact days is cut off). **UNVERIFIED** exact dates.
- Being in Discovery Mode means you give up 30% of those royalties. This is a cost, not a payment. The page does not say how much that adds up to; I do not estimate revenue.

### 4c. Marquee and Showcase

- **Marquee is paid.** It is a display campaign bought through Spotify for Artists, priced **per click**. Budgets start at **USD 100**. Campaigns run until the budget is spent or 10 days after start, whichever comes first (artists.spotify.com/blog/getting-started-with-marquee, search excerpt; no date visible).
- **Showcase** is presented alongside Marquee as part of Spotify's paid **Campaign Kit** display campaigns (artists.spotify.com/display-campaigns, search excerpt). **Showcase's price model and minimum budget: UNVERIFIED.**
- The brief says no paid advertising is planned. Marquee and Showcase are paid, so they fall outside the plan.

---

## Free vs paid

| Item | Free? | Cost or limit | Status |
|---|---|---|---|
| WhatsApp Channels (create, post) | Treated as free | No fee found; link rules UNVERIFIED | Fee: UNVERIFIED |
| WhatsApp Business app broadcast list | Treated as free | Up to 256 contacts per list | Free: UNVERIFIED; 256: CONFIRMED (excerpt) |
| WhatsApp Communities | Treated as free | Announcement group up to 2,000 members | Free: UNVERIFIED; 2,000: CONFIRMED (excerpt) |
| WhatsApp Business Platform (API) | Set-up free; messages billed | 1,000 free service messages / month per number; then per-message rates | CONFIRMED (pricing page); rates not quoted |
| YouTube Partner Program | Joining free | 1,000 subs + 4,000 hrs / 10M Shorts; 8,000 hrs / 20M from 1 Feb 2027 | CONFIRMED |
| YouTube AdSense / ads | Revenue share, not a fee | 18+ or adult guardian; SA listed as YPP country | CONFIRMED (excerpts) |
| Spotify royalties via distributor | Distributor fees: UNVERIFIED | 1,000 streams / 12 months per track to earn | Threshold: CONFIRMED |
| Spotify Discovery Mode | Not free | 30% commission on eligible Discovery Mode stream royalties; no upfront fee | CONFIRMED (support page) |
| Spotify Marquee | Paid | Per-click; budget from USD 100 | CONFIRMED (blog excerpt) |
| Spotify Showcase | Paid (inferred from Campaign Kit) | Price: UNVERIFIED | UNVERIFIED |
| Spotify for Artists pitching | Expected free | Rules and window: UNVERIFIED | UNVERIFIED |

---

## Sources

1. https://developers.facebook.com/documentation/business-messaging/whatsapp/pricing — WhatsApp Business Platform pricing (scraped; no date on page). Also reached via developers.facebook.com/docs/whatsapp/pricing (redirect).
2. https://faq.whatsapp.com/861663048350950 — How to use broadcast lists (excerpt; no date).
3. https://faq.whatsapp.com/653415899610349 — Broadcast lists on WhatsApp Business app (excerpt; no date).
4. https://faq.whatsapp.com/582420703681043 — About community announcements (excerpt; no date).
5. https://faq.whatsapp.com/265055289421317 — About creating a WhatsApp Channel (excerpt; scrape failed, site unsupported).
6. https://faq.whatsapp.com/1318001139066835 — About safety and privacy on channels (excerpt; no date).
7. https://faq.whatsapp.com/809740894165112 — About channels on the WhatsApp Business app (excerpt; no date).
8. https://www.whatsapp.com/legal/channels-privacy-policy-eea/preview — Channels privacy policy, EEA (excerpt; no date).
9. https://www.whatsapp.com/legal/channels-guidelines — Channels guidelines (excerpt; no date).
10. https://www.whatsapp.com/legal/channels-terms-of-service — Supplemental Terms for Channels (excerpt; not opened).
11. https://www.bbc.com/news/articles/cm986x65we88o — WhatsApp parental controls (secondary; minimum age 13 in the UK).
12. https://support.google.com/youtube/answer/72851?hl=en — YPP overview and eligibility (scraped; cached 2026-12-06; states 2027 change).
13. https://blog.youtube/news-and-events/youtube-partner-program-updates-2027-new-opportunities-earn/ — YPP changes (published 10 Aug 2026; scraped).
14. https://support.google.com/youtube/answer/72857?hl=en — How to earn money on YouTube (excerpt; age and thresholds table).
15. https://support.google.com/youtube/answer/7101720?hl=en — YPP availability list, includes South Africa (excerpt; no date).
16. https://support.google.com/youtube/answer/1311392 — YouTube channel monetization policies (scraped; update dated 15 July 2025 on page).
17. https://support.google.com/youtube/answer/14328491 — Disclosing use of GenAI content (scraped; no date on page).
18. https://support.google.com/adsense/answer/9724?hl=en — AdSense eligibility, 18+ (excerpt; no date).
19. https://artists.spotify.com/artificial-streaming — Artificial streaming (scraped; references April 2024 charge change).
20. https://support.spotify.com/us/artists/article/track-monetization-eligibility/ — Track monetisation eligibility, 1,000 streams (excerpt; "starting April 2024").
21. https://artists.spotify.com/royalties-guide — Royalties guide (excerpt; no date).
22. https://support.spotify.com/us/artists/article/understanding-spotify-royalties/ — Understanding Spotify royalties (excerpt; no date).
23. https://support.spotify.com/us/artists/article/using-discovery-mode-in-spotify-for-artists/ — Discovery Mode (scraped; no date on page).
24. https://artists.spotify.com/blog/getting-started-with-marquee — Marquee (excerpt; no date).
25. https://artists.spotify.com/display-campaigns — Display campaigns, Marquee and Showcase (excerpt; no date).

Not opened in full: items 10, 21, 22, 24, 25 (excerpts only).

Note: the Discovery Mode page's own URL on the artists site (artists.spotify.com/discovery-mode) and the support URL I first guessed (support.spotify.com/us/artists/article/discovery-mode/) returned a 404 page. The URL in item 23 is the one that worked.

---

## Unverified / gaps

1. WhatsApp minimum age in South Africa. UNVERIFIED.
2. WhatsApp minimum age to create a Channel. UNVERIFIED as a separate rule.
3. Whether a Channel may post external links, including Spotify and YouTube links. UNVERIFIED.
4. Whether Channels, broadcast lists and Communities are free in every case. Treated as free, not explicitly confirmed.
5. Channels follower cap, if any. UNVERIFIED.
6. WhatsApp per-message rates for South Africa. Not quoted (per rules); rate cards not read.
7. YPP: age and guardian rule confirmed only via the "How to earn money" excerpt. The full page was not opened.
8. YPP: SA-specific AdSense payout or tax steps. UNVERIFIED.
9. YouTube: how a generated abstract ambient visual is classified under the disclosure rules. UNVERIFIED.
10. YouTube music-specific disclosure article (support.google.com/youtube/answer/17124251). Not read.
11. YouTube: whether a static-image long video is ineligible by itself. The policy page lists image slideshows and minimal-narrative content as ineligible for monetisation. How this applies in practice to a sleep/ambient track: UNVERIFIED (reviewer judgement).
12. Spotify: detailed royalty pool calculation. UNVERIFIED.
13. Spotify: the unique-listener threshold figure. UNVERIFIED value.
14. Spotify: rules for noise, functional and sleep/ambient tracks. UNVERIFIED. Not researched. Important gap.
15. Spotify: whether loop-heavy listening counts as artificial streaming. UNVERIFIED.
16. Spotify: Discovery Mode campaign window dates and the 25,000-listener criterion's exact wording (page text cut off). Partially verified.
17. Spotify for Artists pitching: eligibility, window and whether it is free. UNVERIFIED.
18. Spotify Showcase: price and minimum budget. UNVERIFIED.
19. Page dates: most pages show no date. Dates shown: YouTube blog 10 Aug 2026; YouTube policy update 15 July 2025; Spotify April 2024 changes; Spotify royalty threshold "starting April 2024". Other pages: "no date".
20. Distributor fees and which distributors support Discovery Mode: not researched.
