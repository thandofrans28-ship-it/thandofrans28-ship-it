# Sleep Audio Research

Research date: 2026-12-04. Date last checked: 2026-12-04.
Related: [[Procedural Audio Research]], [[Open Source Repositories]]

Important: the primary hosts (publications.aap.org, pubmed.ncbi.nlm.nih.gov, who.int, itu.int) did not resolve from this session. Every figure below came from a web-search summary, not the primary page, so all are UNVERIFIED until read on the primary source.

## 1. Hugh et al., "Infant Sleep Machines and Hazardous Sound Pressure Levels", Pediatrics 2014
- Title: Infant Sleep Machines and Hazardous Sound Pressure Levels. Pediatrics 133(4), pp. 677-681 (search summary says vol. 133, pp. 677-681; DOI 10.1542/peds.2013-3617). Published March 2014 (MPR News story dated 2014-03-03).
- Primary URL (not fetched): https://publications.aap.org/pediatrics/article/133/5/e1319/32643/Infant-Sleep-Machines-and-Hazardous-Sound-Pressure (this URL may be wrong; the volume/issue/page figures need checking). PubMed: https://www.pubmed.gov/24590753/ (appeared in search results, not fetched).
- Findings (search summary, UNVERIFIED): 14 machines tested at maximum volume at 30, 100 and 200 cm. All exceeded 50 dBA at 30 cm ("recommended noise ceiling for hospital nurseries"). Three exceeded 85 dBA at 30 cm. Mean maximum about 79 dBA at 30 cm, 71 dBA at 100 cm, 63 dBA at 200 cm. Advice: place the machine far from the crib, not on the rail, lowest workable volume, run briefly.
- Technical implications: AUDIOFORGE sleep presets should default to a conservative level, and should state a dBA target at a stated distance. A WAV file has no absolute SPL, so the app can only provide relative loudness (LUFS/RMS) and guidance.
- Licence implications: none (we cite figures, not text).
- Reliability: peer-reviewed; the figures here are second-hand.
- Outstanding: read abstract on PubMed/AAP; confirm the 50 dBA, 85 dBA, 8 hour wording and the mean values.

## 2. WHO-ITU H.870, "Safe listening devices and systems: a WHO-ITU standard"
- URL: https://who.int/publications/i/item/9789241515276 and https://itu.int/en/ITU-D/Digital-Inclusion/Documents/Safe_listening_standard.pdf (neither fetched). Search summary suggests 2019 publication; date UNVERIFIED.
- Findings (search summary, UNVERIFIED): Mode 1 adults "80 dB for 40 hours per week"; Mode 2 children "75 dB for 40 hours per week". Later documents use dBA. Voluntary standard. The search summary says an 80 dBA/75 dBA reference dose is used in ITU-T H.872 (gaming): https://www.itu.int/dms_pub/itu-t/opb/joint/T-JOINT-WHO-2025-1-PDF-E.pdf (not fetched).
- Technical implications: this is for personal audio devices (headphones), not bedside speakers. Equal-energy rule: 80 dBA for 40 h per week is about 85 dBA for 12.6 h per week; at 8 h sleep x 7 nights = 56 h per week, the allowance implies a lower level (about 78 dBA by a 3 dB exchange rate). That calculation is mine, not from a source, and the exchange rate is UNVERIFIED.
- Reliability: authoritative, but figures here are second-hand.
- Outstanding: read the standard text for the dose definition, exchange rate and unit.

## Recommendations for AUDIOFORGE (design, not sourced)
- Default sleep renders at a low normalised level with headroom; no level claims in the UI beyond "keep volume low, speaker away from the sleeper".
- Do not market for infants without the AAP guidance being confirmed first.
- Note that no source read this session gives a safe level for adult sleep noise specifically.
