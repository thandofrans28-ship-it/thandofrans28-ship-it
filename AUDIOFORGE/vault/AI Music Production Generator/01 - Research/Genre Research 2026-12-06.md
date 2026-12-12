---
tags: [audioforge, research, genres]
updated: 2026-12-06
---

# Genre Research 2026-12-06

Collected by a Sonnet research agent on 2026-12-06, labelled claim by claim (VERIFIED = read on the cited page; UNVERIFIED = snippet or weak source). The main session corrected one URL (UK garage: native-instruments.com/blogs/blog/uk-garage-music) and copied the tempo of every engine preset from here into `app/composers/genres.py` with its status. No profile imitates a named song or artist.

See [[Genre Taxonomy]] for what the engine does with this, and [[Genre Library]] for the older notes.


Date of research: 2026-12-06. Budget used: 24 of 28 web searches and fetches.

Method note: every quote marked as a fetched page was extracted by a small model from the fetched page (WebFetch). Quotes were not checked by eye against raw HTML. Search-only claims come from result snippets, not from opening the page. Status labels follow this rule: VERIFIED means I read it on the page (via fetch, see method note) and the page is dated for this cycle or is undated and generic. LIKELY means a primary page exists but the date is old or the claim is not confirmed on it. UNVERIFIED means only a snippet or a secondary source says it.

No tempo was invented. Where a range is missing, the section says so.

---

## 1. House family

### 1a. Chicago house
- Tempo: "general house sources put the tempo at roughly 120 to 130 BPM" (Attack/MasterClass/search snippets). Status: UNVERIFIED. Sources: https://www.masterclass.com/articles/chicago-house-guide (snippet only). A single analytics site gives median 124.0 BPM (SD 4.4) on Spotify tracks: https://kapiko.pages.dev/genres/chicago-house/ . Non-academic, method unclear. Status: UNVERIFIED.
- Drums: 909 kit with punchy kick, crisp hats, metallic clap. Source: Roland TR-909 story https://www.roland.com/us/promos/roland_tr-909/ (snippet). Status: UNVERIFIED.
- Four-on-the-floor kick is the norm. Source: https://www.attackmagazine.com/technique/beat-dissected/80s-style-chicago-house/ (snippet only). Status: UNVERIFIED.
- Gap: no primary tempo source. Attack's Chicago tutorials were not opened.

### 1b. Deep house and soulful house
- Tempo: "118 and 126 BPM ... 120 BPM the common sweet spot" from https://beatkey.pages.dev/how-to-make-deep-house-music (low-authority commercial site). Status: UNVERIFIED.
- Chords: "Attack Magazine calls adding a few 7 chords into your progressions one of the simplest ways to get a deep house feel." Source: https://www.attackmagazine.com/technique/passing-notes/passing-notes-deep-house-chords/ (snippet). Status: UNVERIFIED. Min9 and minor 7th as core chords: https://modeaudio.com/magazine/turn-any-synth-into-a-deep-house-chord (snippet). Status: UNVERIFIED.
- Soulful house: no source opened. No tempo, harmony or arrangement data found.
- Gap: soulful house is not covered.

### 1c. Tech house
- Tempo: "123-126 BPM" and swing "55-65%" and "The pattern is a simple four-to-the-floor." Source: https://www.attackmagazine.com/technique/beat-dissected/naughty-tech-house/ dated "10th May, 2017". Status: VERIFIED (dated 2017, so LIKELY for current-cycle tempo; the musical practice is long-standing).
- Hats: "The final sound we add to our beat is another closed hi-hat, playing 16th notes to emphasise the swing." Same URL and date. Status: VERIFIED (2017).
- Other Attack tutorials: "dirty tech house" 122-127 BPM and "bumpin house" 122-127 BPM (snippets). Status: UNVERIFIED. https://www.attackmagazine.com/technique/beat-dissected/dirty-tech-house/
- One NI tutorial at "a speedy 130 BPM" dated "October 3, 2024": https://www.native-instruments.com/blogs/blog/tech-house . Status: VERIFIED for that tutorial, but it is one example, not a genre range. Its bass is a single-note pattern, not a chord.
- Conflict on kick length: Attack says "a long bassy tail" (Catuca, snippet), MusicRadar says "a punchy kick drum with a short tail to leave space for bass" (snippet). Sources: https://musicradar.com/how-to/tech-house-groove (snippet). Status: UNVERIFIED both.

### 1d. Progressive house
- Not searched. No data.

### 1e. Melodic house and techno
- Tempo: "typically written with tempos of 120 – 130 BPM." Source: https://www.native-instruments.com/blogs/blog/melodic-techno dated "January 3, 2024". Status: VERIFIED (2024).
- Harmony: "chord progressions often change once every two bars." Same URL and date. Status: VERIFIED (2024).
- Percussion: "The percussion in melodic techno tends to be minimal, stripped down beats." Same URL and date. Status: VERIFIED (2024).
- Arrangement: "a gradually progressing track structure." Same URL and date. Status: VERIFIED (2024). No bar counts from this page.
- Conflict on tempo: melodic house "Beatportal ... 122–125" (snippet, https://www.beatportal.com/articles/899368-step-by-step-guide-to-creating-a-melodic-house-techno-track-anyma-miss-monique-artbat-stephan-bodzin, UNVERIFIED); EDMProd melodic techno "between 122 and 130 BPM" (snippet, https://www.edmprod.com/how-to-make-melodic-techno/, UNVERIFIED). NI's 120-130 is the wider range.
- EDMProd melodic house template (16-bar blocks, 16-bar intro, 32-bar breakdown and melody): https://www.edmprod.com/how-to-make-melodic-house/ (snippet). Status: UNVERIFIED.

### 1f. UK garage (2-step) and 3-step
- Tempo: "Tracks in this style tend to be around 130 BPM." Source: https://www.native-instruments.com/blogs/blog/uk-garage-music dated "August 28, 2023"? The NI page I fetched (https://www.native-instruments.com/blogs/blog/uk-garage-music) gives "August 28, 2023". Status: VERIFIED (2023).
- Kick: "C1 kicks on the first beat, and halfway through the third beat." Snares on beats two and four. Same URL. Status: VERIFIED (2023). This is the 2-step shuffle kick.
- Hats: "add hats slightly after the eighth and tenth 16th notes" (NI, same URL). Status: VERIFIED (2023). No swing percentage on the NI page.
- Swing "50% and 60%" on 16ths, Ableton: https://musicradar.com/how-to/uk-garage-tutorial and https://www.musicradar.com/how-to/how-to-add-swing-to-your-beats-in-logic-pro-and-ableton-live (snippets). Status: UNVERIFIED. Reason tutorial "58% Shuffle" (snippet): https://www.reasonstudios.com/news/post/how-to-make-uk-garage. Status: UNVERIFIED.
- Attack "128 BPM" and "MPC-style swing of 68/69 at 124 to 132 BPM" (snippet): https://attackmagazine.com/?p=93314 . Status: UNVERIFIED.
- Wikipedia on 2-step: "the removal of the 2nd and 4th bass kick from each bar was the biggest change from speed garage to 2-step" (snippet, https://en.wikipedia.org/wiki/UK_garage). Status: UNVERIFIED (snippet, not opened).
- 3-step: "a three-hit kick and snare pattern within the bar, typically running at 130–138 BPM" (melodigging.com, snippet, https://www.melodigging.com/genre/3-step-5 ). Status: UNVERIFIED, single weak source. Origin "late 1990s" same source. UNVERIFIED.
- Gap: no primary 3-step kick grid found. Attack's own tutorials did not mention 3-step by name.

---

## 2. Afro house family

### 2a. Afro house
- Tempo: "Afro house typically ranges between 110 and 125 BPM" and "The range of 118 to 122 BPM is often preferred." Source: https://www.native-instruments.com/blogs/blog/afro-house-production-101 dated "February 12, 2026". Status: VERIFIED (2026).
- Conflict: BeatKey "120 to 130" and "123 to 126" (snippet, https://beatkey.pages.dev/how-to-make-afro-house-music, low authority); Orphiq "115 and 125" (snippet, https://orphiq.com/resources/what-is-afro-house). Status: UNVERIFIED. NI gives the narrowest, dated source.
- Kick: NI: "four-to-the-floor kick drum on C3, and shuffling tops on G3". Same URL. Status: VERIFIED (2026).
- Conflict: Samplesound says "a straight four-on-the-floor kick" is not used, with layered percussion (snippet, https://samplesoundmusic.com/blogs/news/the-ultimate-guide-to-afro-house-production-in-2025-tips-tricks-and-techniques). Status: UNVERIFIED. This contradicts NI. Treat as a real disagreement.
- Percussion: NI: "Afro house often uses percussion rhythms to create a more involved groove." Same URL. Status: VERIFIED (2026).
- Bass: NI: "This simple bass groove is propulsive and makes our song feel danceable." Same URL. Status: VERIFIED (2026). Orphiq: "Afro house bass tends to roll, with syncopated, sustained notes that follow the chord root" (snippet). Status: UNVERIFIED.
- Chords: NI demo: "a single-chord groove with this instrument in G minor". Same URL. Status: VERIFIED (2026). This is a demo, not a rule.

### 2b. Afro-tech and South African deep house
- Not searched. No data.

---

## 3. Amapiano and SA house-derived

### 3a. Amapiano
- Tempo: "features grooving, percussion-heavy beats in the 110 BPMs." Tutorial at "114 BPM." Source: https://www.native-instruments.com/blogs/blog/amapiano-music dated "September 4, 2025". Status: VERIFIED (2025).
- Tempo range (Roland): "tempos ranging between 108-115 BPM" (snippet, https://articles.roland.com/?p=67237). Status: UNVERIFIED. Splice/Kooldrink: "110 – 115 BPM" (snippet, https://splice.com/blog/what-is-amapiano-music/). Status: UNVERIFIED.
- Chords: NI tutorial progression "Fmin7, C#maj7, G#maj7, and Gmin7" and "smooth electric piano, strings, and synth chords." Same NI URL, September 4, 2025. Status: VERIFIED (2025).
- Bass: NI: "full, round, analog-style bass lines." Same URL. Status: VERIFIED (2025).
- Log drum: NI page does not mention the log drum. Roland (snippet): hybrid between kick, 808, synth bass and log drum. Status: UNVERIFIED. Kooldrink: layer with a sub-bass that shares its envelope (snippet, splice). Status: UNVERIFIED.
- Groove: Roland guide: restrained four-on-the-floor base, shakers and congas on top (snippet). Status: UNVERIFIED.
- Gap: no fetched primary article on log drum pitch or pattern. No swing figure.

### 3b. Bacardi (Pretoria)
- Tempo: "The old bacardi used to be around 120/122 bpm, and the new iteration sits at 113/112." Quote from DJ Maphorisa. Source: https://www.okayafrica.com/bacardi-house-tinged-amapiano-is-setting-the-streets-ablaze/108929 dated "July 18, 2022". Status: VERIFIED (2022), and a practitioner quote, not a measured study.
- Drums: "Pretorian producers have merged the two sounds; they're using signature bacardi snares and hi-hats." Same URL and date. Status: VERIFIED (2022). Also "signature wobbly bassline" carried into amapiano, same URL. Status: VERIFIED (2022).
- Origin: "a sound uncontestedly birthed in the city now known as Tshwane," same URL. Status: VERIFIED (2022). Pretoria, 2000s per the article.
- Mail & Guardian: "unpredictable tempo changes" and "hypnotic loops" (snippet, https://mg.co.za/?p=674846). Status: UNVERIFIED.
- Gap: no measured BPM range for Bacardi.

### 3c. Kwaito
- Tempo: "Kwaito songs occur at a slower tempo range than other styles of house music." Source: https://en.wikipedia.org/wiki/Kwaito (undated). Status: VERIFIED. No BPM figure in the article.
- Bass: "The genre is distinguished by its prominent, synthesized bass lines." Same URL. Status: VERIFIED.
- Drums: "The drum patterns in kwaito are influenced by house music however are executed with a more relaxed approach." Same URL. Status: VERIFIED.
- Origin: "between the late 1980s and 1990s," Soweto. Same URL. Status: VERIFIED.
- Caveat: the Wikipedia page carries dates, not a BPM. Use the Okayafrica figure above as the only practitioner number.

### 3d. Gqom and sgubhu
- Tempo: no BPM in Wikipedia (https://en.wikipedia.org/wiki/Gqom, undated). Status: VERIFIED that no BPM is given there. Gqom 2.0: "characterized by a slower tempo, infused with other elements such as amapiano." Same URL. Status: VERIFIED.
- Mid-120s BPM: Orphiq (snippet) https://orphiq.com/resources/what-is-gqom "120 to 128"; another snippet says "mid-120s". Status: UNVERIFIED. No primary source confirmed it.
- Kick: "In sgubhu, the kick follows a consistent 4-beat pattern reminiscent of traditional house music and deep house." Wikipedia (same URL). Status: VERIFIED. Traditional gqom "without the four-on-the-floor rhythm pattern." Same URL. Status: VERIFIED.
- Mixmag: gqom "uses broken beats" and "heavy percussive beats," departs from "the regular beat of house." Source: https://mixmag.net/feature/gqom-is-the-south-african-sound-bursting-into-europe dated "2 November 2016". Status: VERIFIED (2016).
- Bass: "traditional gqom is typified by minimal, raw and repetitive sound with heavy bass" (Wikipedia, same URL). Status: VERIFIED.
- Structure: "It often uses one phrase or a few lines which are repeated numerous times in the song." Wikipedia, same URL. Status: VERIFIED.
- Gap: no broken-kick grid from a primary source. Sgubhu-versus-gqom kick difference is only from Wikipedia.

---

## 4. Afrobeats and highlife

### 4a. Afrobeats
- Tempo: "the average tempo of Afrobeats songs in 2015 was 119 BPM" and "decreased to 114 BPM in 2025." Source: https://en.wikipedia.org/wiki/Afrobeats (undated page, the figure's underlying data source is not named in my extraction). Status: UNVERIFIED on the underlying data, VERIFIED that the page says it.
- Conflict: FL Studio guide "95-115 BPM" (snippet, https://www.audeobox.com/learn/fl-studio/how-to-make-afrobeats-in-fl-studio/). Status: UNVERIFIED.
- Meter: "Usually using the 4/4 time signature common in Western music." Wikipedia, same URL. Status: VERIFIED.
- Clave: "afrobeats commonly features a 3–2 or 2–3 rhythm called a clave." Wikipedia, same URL. Status: VERIFIED.
- Drums: "Afrobeats is most identifiable by its signature driving drum beat rhythms, whether electronic or instrumental." Wikipedia, same URL. Status: VERIFIED.
- Snare: "Coming off the third beat comes from afrobeats." Wikipedia, same URL, in the afroswing context. Status: VERIFIED but weak.
- 3-3-2 / tresillo: general music-theory sources (Puget Sound https://musictheory.pugetsound.edu/mt21c/ThreeTwoClave.html, snippet). The tresillo = 3+3+2 point is theory, not Afrobeats-specific. Status: UNVERIFIED for the Afrobeats link.
- Origin: "initially developed in Nigeria, Ghana, and the UK in the 2000s and 2010s" (Wikipedia, same URL). Status: VERIFIED.
- Gap: no swing figure. No source on the bass pattern. The FL Studio clave hit list does not match the standard 3-2 son clave, as its own snippet notes.

### 4b. Highlife
- Tempo: BeatKey "90–130 BPM range", "110 BPM as a default", "105–118" (https://beatkey.pages.dev/how-to-make-highlife-music). Status: UNVERIFIED, low-authority commercial page. AI-tool pages give 100–140 (lower authority, not used).
- Meter: sources disagree: "4/4 or 12/8" (search snippet) vs "4/4 base with bell or clave timelines". Wikipedia (https://en.wikipedia.org/wiki/Highlife) was not opened for meter. Status: UNVERIFIED. Conflict noted, not resolved.
- Guitar: "The guitar is usually arpeggiated rather than strummed" (BeatKey, snippet). Status: UNVERIFIED.
- Bell timeline: "The bell timeline anchors the groove, and brass and horns carry the melody." BeatKey (snippet). Status: UNVERIFIED.
- Gap: no primary, dated source for highlife BPM or rhythm. Wikipedia, Britannica and MasterClass exist but were not opened.

---

## Unknowns (what I could not settle, and what would)

1. **Progressive house**: not searched. Need a music-theory or production-education source (Attack or NI) for tempo, arrangement and harmony.
2. **Soulful house**: not searched beyond a single deep house snippet. Need a primary source.
3. **Afro-tech and South African deep house**: not searched. Need Attack or NI tutorials, or Mail & Guardian coverage.
4. **Log drum**: no primary source for pitch, pattern or envelope. Need the Roland article (https://articles.roland.com/?p=67237) opened and checked, and an Attack amapiano tutorial.
5. **Gqom tempo**: only snippets give "mid-120s". Need a primary source (Attack or a Mixmag interview) with a BPM.
6. **3-step garage**: no primary source for the kick grid or BPM. Need Attack's UK garage tutorials, or a Wikipedia page on 3-step if one exists.
7. **Swing percentages**: 50–60% (MusicRadar snippet) and 58% (Reason snippet) are not verified on the pages. Need the pages opened.
8. **Arrangement lengths**: only melodic house and melodic techno have structure notes (EDMProd snippet, NI "gradually progressing"). No sourced intro or total-length data for the others.
9. **Chicago house BPM**: the only numeric source is an analytics site. Need Attack's Chicago tutorials or an academic piece.
10. **Highlife meter (4/4 vs 12/8)**: sources disagree. Need Wikipedia's highlife article (opened) and a musicology source.
11. **Afrobeats tempo**: 114–119 (Wikipedia) vs 95–115 (audeobox snippet). The underlying data behind the Wikipedia figure is not named. Need the origin of the figure.
12. **Afro house kick**: NI says four-to-the-floor, Samplesound says it is not straight. Need a third source to settle it.
13. **Bacardi BPM**: one practitioner quote (120/122 old, 113/112 new). Need a second source, ideally Mixmag's Mellow and Sleazy piece (https://mixmag.net/feature/in-session-mellow-sleazy-dj-mix-interview-south-africa-barcadi-house), which was returned in search but not opened.
14. **Dates**: NI pages are dated 2023–2026, Attack tutorial 2017, Okayafrica 2022, Mixmag 2016. Current-cycle claims are only those with a 2025–2026 date.

## Disagreements to keep visible

- Afro house kick: NI (four-to-the-floor) vs Samplesound (not straight four-on-the-floor).
- Melodic house/techno tempo: Beatportal 122–125 vs NI 120–130 vs EDMProd 122–130.
- Afrobeats tempo: Wikipedia-derived 114 (2025) vs audeobox 95–115.
- Highlife meter: 4/4 vs 12/8 (unresolved).
- Gqom tempo: Orphiq 120–128 (snippet) vs no figure on Wikipedia or Mixmag.
- Tech house kick tail: Attack "long bassy tail" vs MusicRadar "short tail".
