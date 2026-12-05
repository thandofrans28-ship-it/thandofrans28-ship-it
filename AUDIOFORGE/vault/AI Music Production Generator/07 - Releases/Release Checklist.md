# Release Checklist
Nothing is published automatically. Every item must be ticked by a human.
Policy items last checked 2026-12-04; re-read the linked page before each release, because policies change. Research: [[Monetisation Compliance]], [[Distribution Research]].

## Automatic (from the release manifest)
- [ ] status = AWAITING_HUMAN_APPROVAL (QA gate passed, rights audit passed)
- [ ] provenance.json hashes match the files
- [ ] disclosure text present; synthetic sounds labelled

## Human
- [ ] Listened to the whole track on headphones **and** speakers
- [ ] It is meaningfully different from earlier releases (not a re-skin of one template)
- [ ] Title, description and artwork are original and accurate

## YouTube (verified 2026-12-04)
- [ ] Re-read the YPP policy page: https://support.google.com/youtube/answer/1311392
- [ ] "Inauthentic content" (renamed from repetitious, 2025-07-15): the channel is not a run of near-identical, template-made tracks; each upload adds distinct value
- [ ] "Reused content": no pitch- or speed-shifted copies of existing songs; no third-party material without meaningful change
- [ ] Altered or synthetic content: turn the disclosure on, since AI-generated music as the main focus of a video is a listed case: https://support.google.com/youtube/answer/14328491
- [ ] No mass-produced near-identical uploads
- [ ] Do not describe YouTube loudness as an official target (no official page found); master to the profile gates

## Spotify / distributors (Spotify verified 2026-12-04; distributors partly)
- [ ] Spam: no mass uploads, duplicates or artificially short tracks: https://newsroom.spotify.com/2025-09-25/spotify-strengthens-ai-protections/
- [ ] Set AI credits (DDEX) honestly through the distributor: https://support.spotify.com/us/artists/article/ai-credits/
- [ ] No voice cloning or imitation of a real artist
- [ ] Never buy streams or playlist placement; no bots or looping schemes: https://artists.spotify.com/artificial-streaming
- [ ] Do not model income on it: a track needs 1,000 streams in 12 months plus unique listeners to earn: https://support.spotify.com/us/artists/article/track-monetization-eligibility/
- [ ] Loudness check against Spotify's -14 LUFS reference, true peak at or below -1 dBTP (below -2 dBTP if louder than -14 LUFS): https://support.spotify.com/us/artists/article/loudness-normalization/
- [ ] Read the distributor's AI rules in a browser before uploading. Amuse is verified (AI allowed with conditions; excludes YouTube Content ID and Meta): https://support.amuse.io/en/articles/131081-what-content-does-amuse-not-approve . Checked 2026-12-05 on each official help page:
  - **CD Baby: do not use.** It refuses music generated wholly or partly by AI, and also ambient or nature recordings without music, stand-alone sound effects and field recordings, even with a licence: https://support.cdbaby.com/hc/en-us/articles/23638450756237-Understanding-production-sounds and https://support.cdbaby.com/hc/en-us/articles/204498265
  - **TuneCore: risky.** It "will not distribute any works that are 100% AI-generated" (https://support.tunecore.com/hc/en-us/articles/16428915033492). Its GenAI framework requires properly licensed training data (https://support.tunecore.com/hc/en-us/articles/46914166185236). AUDIOFORGE is procedural synthesis, not a trained model, but don't assume TuneCore counts that as human-made: ask TuneCore support in writing first.
  - **DistroKid: accepts music made with AI tools** if you own 100 % of the rights, there's no impersonation, no mass-generated spam and no infringement; fill in AI credits: https://support.distrokid.com/hc/en-us/articles/41182362733715
  - Inference, not a sourced rule: CD Baby already excludes music-less ambient, so pure noise and nature-style tracks are the likeliest to be refused or flagged as spam elsewhere too. Release music-forward tracks first.
- [ ] No Freesound-derived material unless APPROVED in the asset registry (commercial use needs a separate licence): https://freesound.org/docs/api/terms_of_use.html
- [ ] An adult account holder signs distributor and payout agreements where required
