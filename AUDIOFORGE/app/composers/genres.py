"""Genre taxonomy: genre -> subgenre -> characteristics -> instrumentation -> arrangement -> production profile
-> evaluation, with the engine preset that renders it (if any) and an honest support status.

Every tempo carries its source and verification status, copied from the research note
(vault: 01 - Research/Genre Research 2026-12-06.md). UNVERIFIED means one weak or snippet-only source.
No genre profile imitates a named song or artist; profiles describe shared conventions only.

Status (computed, never set by hand):
- Experimental: no engine preset, or a preset with no rendered demo.
- Partial: a preset and at least one demo, but fewer than 3 seeds or not every demo passed QA.
- Tested: a preset, >= 3 seeds rendered, every demo passed the QA gates, and a test pins its groove.
- Production-ready: Tested, and a human approved at least one demo after listening.
QA gates measure technical cleanliness, not whether a track sounds like the genre. Only a listener decides that.
"""
from __future__ import annotations

from app.composers import sketches, theory

NI = "https://www.native-instruments.com/blogs/blog/"
GENRES = [
    # --- house family (priority 1) ---
    dict(name="House", key="house", family="House", parent=None, bpm=(120, 130), bpm_status="UNVERIFIED",
         bpm_source="https://www.masterclass.com/articles/chicago-house-guide (snippet)",
         characteristics="four-on-the-floor kick, clap on 2 and 4, off-beat open hat, 16th closed hats",
         instrumentation="909-style kick/clap/hats, FM keys stabs, plucked lead, off-beat bass",
         arrangement="intro, A, B, break, A2, B2, outro in 4- or 8-bar chord cycles",
         production="mastering profile 'music'; bass mono; drums dry, keys with short reverb",
         evaluation="QA gates + groove test (kick on every beat, clap on 2/4); listener judges feel"),
    dict(name="Deep house", key="deep_house", family="House", parent="House", bpm=(118, 126), bpm_status="UNVERIFIED",
         bpm_source="https://beatkey.pages.dev/how-to-make-deep-house-music (low authority)",
         characteristics="seventh and ninth chords, softer drums, shaker 16ths, long sub notes",
         instrumentation="FM electric-piano chords, sub bass, shaker, rim",
         arrangement="2 bars per chord, long intro and outro", production="'music' profile, more reverb than house",
         evaluation="QA gates + groove test; chord extensions checked symbolically (sevenths=True)"),
    dict(name="Tech house", key="tech_house", family="House", parent="House", bpm=(123, 126), bpm_status="VERIFIED",
         bpm_source="https://www.attackmagazine.com/technique/beat-dissected/naughty-tech-house/ (2017)",
         characteristics="four-on-the-floor, 16th swing 55-65 % (same source), one-note rolling bass",
         instrumentation="kick, clap, 16th hats, rim, single-note bass, sparse pad",
         arrangement="2 bars per chord, sparse melody", production="'music' profile, little reverb",
         evaluation="QA gates + groove test (swing16 inside the 55-65 % range)"),
    dict(name="Melodic house / techno", key=None, family="House", parent="House", bpm=(120, 130), bpm_status="VERIFIED",
         bpm_source=NI + "melodic-techno (2024)", characteristics="arpeggiated leads, long builds",
         instrumentation="", arrangement="16-bar blocks (UNVERIFIED)", production="", evaluation="no preset yet"),
    dict(name="Afro house", key="afro_house", family="Afro / South African", parent="House", bpm=(110, 125),
         bpm_status="VERIFIED", bpm_source=NI + "afro-house-production-101 (2026; 118-122 preferred)",
         characteristics="four-on-the-floor kick (NI; one weaker source disagrees), layered syncopated percussion",
         instrumentation="kick, clap, shaker 16ths, rim/wood timeline, high and low conga, bell lead, pluck arp",
         arrangement="2 bars per chord, percussion carries the intro", production="'music' profile",
         evaluation="QA gates + groove test (congas present, kick on every beat)"),
    dict(name="Amapiano", key="amapiano", family="Afro / South African", parent="House", bpm=(110, 115),
         bpm_status="VERIFIED", bpm_source=NI + "amapiano-music (2025: 'in the 110 BPMs', tutorial at 114)",
         characteristics="log-drum bass on off-beats, minor 7th chords, shaker 16ths",
         instrumentation="keys, pluck, log drum (synthetic; no primary source for its envelope)",
         arrangement="1 bar per chord", production="'music' profile",
         evaluation="QA gates + groove test (log-drum bass mostly off the beat); log-drum envelope unverified"),
    dict(name="Gqom", key="gqom", family="Afro / South African", parent=None, bpm=(120, 128), bpm_status="UNVERIFIED",
         bpm_source="https://orphiq.com/resources/what-is-gqom (snippet); Mixmag 2016 verified 'broken beats'",
         characteristics="broken kick pattern (no four-on-the-floor), heavy toms, dark minor harmony",
         instrumentation="kick, low tom, clap, rim, shaker, sub, strings, lead",
         arrangement="2 bars per chord, sparse melody", production="'music' profile",
         evaluation="QA gates + groove test (kick NOT on all four beats)"),
    dict(name="Bacardi", key=None, family="Afro / South African", parent=None, bpm=(112, 122), bpm_status="VERIFIED",
         bpm_source="https://www.okayafrica.com/bacardi-house-tinged-amapiano-is-setting-the-streets-ablaze/108929 "
                    "(2022 practitioner quote: old 120/122, new 113/112)",
         characteristics="", instrumentation="", arrangement="", production="", evaluation="no preset yet"),
    dict(name="3-step", key=None, family="Afro / South African", parent=None, bpm=None, bpm_status="UNVERIFIED",
         bpm_source="no primary source found", characteristics="", instrumentation="", arrangement="",
         production="", evaluation="no preset yet"),
    dict(name="Kwaito", key=None, family="Afro / South African", parent="House", bpm=None, bpm_status="VERIFIED",
         bpm_source="https://en.wikipedia.org/wiki/Kwaito ('slower than other house'; no BPM given)",
         characteristics="", instrumentation="", arrangement="", production="", evaluation="no preset yet"),
    dict(name="SA deep / soulful house", key=None, family="Afro / South African", parent="Deep house", bpm=None,
         bpm_status="UNVERIFIED", bpm_source="not researched yet", characteristics="", instrumentation="",
         arrangement="", production="", evaluation="no preset yet; deep_house is the nearest"),
    dict(name="Afrobeats", key=None, family="Afro / South African", parent=None, bpm=(95, 119), bpm_status="UNVERIFIED",
         bpm_source="https://en.wikipedia.org/wiki/Afrobeats (average 119 in 2015, 114 in 2025; data source unnamed)",
         characteristics="", instrumentation="", arrangement="", production="", evaluation="no preset yet"),
    dict(name="Afropop", key=None, family="Afro / South African", parent=None, bpm=None, bpm_status="UNVERIFIED",
         bpm_source="not researched yet", characteristics="", instrumentation="", arrangement="", production="",
         evaluation="no preset yet"),
    dict(name="Highlife", key=None, family="Afro / South African", parent=None, bpm=None, bpm_status="UNVERIFIED",
         bpm_source="no primary source; meter disputed (4/4 vs 12/8)", characteristics="", instrumentation="",
         arrangement="", production="", evaluation="no preset yet"),
    dict(name="Afro-fusion", key=None, family="Afro / South African", parent=None, bpm=None, bpm_status="UNVERIFIED",
         bpm_source="not researched yet", characteristics="", instrumentation="", arrangement="", production="",
         evaluation="no preset yet"),
    # --- builds-and-drops presets (2026-12-12; form: app/composers/arrangement.py) ---
    dict(name="Techno", key="techno", family="Techno", parent=None, bpm=(125, 140), bpm_status="VERIFIED",
         bpm_source=NI + "how-to-make-techno (read 2026-12-12: 'typically has tempos ranging from 125 to 140 bpm')",
         characteristics="four-on-the-floor kick, hat on every off-beat, clap on 2 and 4, extra snares and a "
                         "syncopated hat (same source)",
         instrumentation="kick, clap, open and closed hats, rim, rolling 16th bass (design choice), pad, pluck",
         arrangement="intro (kick held back), build, drop, 16-bar breakdown without kick or open hat in which "
                     "the pads enter (source), build, drop, outro; builds and riser are design choices",
         production="'music' profile, little reverb",
         evaluation="QA gates + tests/test_arrangement.py (form, kick placement, build mechanics, drop louder "
                    "than intro and breakdown)"),
    dict(name="Drum and bass", key="dnb", family="Drum and bass", parent=None, bpm=(160, 174), bpm_status="VERIFIED",
         bpm_source=NI + "drum-and-bass (read 2026-12-12: 'typically ranging between 160 and 170 BPMs'; the "
                         "tutorial itself is set to 174). Preset uses 170-174.",
         characteristics="kicks on the 1st and 6th 8th notes, snares on beats 2 and 4, 8th-note shuffles, an extra "
                         "snare on the final 8th of each 4-bar phrase (same source)",
         instrumentation="synthetic one-shot drums (no breakbeat samples), bass, strings pad, lead, pluck arp",
         arrangement="16-bar sections; breakdown, then the beats and bass drop; bassless outro (source)",
         production="'music' profile", evaluation="QA gates + tests/test_arrangement.py (groove and form)"),
    # --- garage ---
    dict(name="UK garage (2-step)", key="ukg_2step", family="Garage", parent=None, bpm=(128, 132), bpm_status="VERIFIED",
         bpm_source=NI + "uk-garage-music (2023: 'around 130')",
         characteristics="2-step kick (no kick on beats 2 and 4; Wikipedia snippet, UNVERIFIED), swung 16ths",
         instrumentation="kick, snare, 16th hats, rim, keys, pluck, bass", arrangement="1 bar per chord",
         production="'music' profile", evaluation="QA gates + groove test (kick on 1 and the and-of-3 only)"),
    *[dict(name=s.name, key=k, family=s.family, parent=None, bpm=s.tempo, bpm_status="ENGINE",
           bpm_source="Experimental composition range selected for this instrumental study",
           characteristics=s.description,
           instrumentation=", ".join(sorted(set(theory.PRESETS[k]["roles"].values()))),
           arrangement="Original instrumental sketch. Synthetic voices only.",
           production="Listening trial", evaluation="Requires reference and human listening review")
      for k, s in sketches.SKETCHES.items()],
    # --- existing engine moods (not dance genres) ---
    *[dict(name=k.replace("_", " ").capitalize(), key=k, family="Mood / functional", parent=None,
           bpm=tuple(theory.PRESETS[k]["tempo"]), bpm_status="ENGINE", bpm_source="engine preset (design choice)",
           characteristics="", instrumentation=", ".join(sorted(set(theory.PRESETS[k]["roles"].values()))),
           arrangement=f"{theory.PRESETS[k]['bars_per_chord']} bar(s) per chord", production="'music' profile",
           evaluation="QA gates")
      for k in ("ambient", "cinematic", "electronic", "chill", "lofi", "atmospheric", "focus", "background", "game")],
]

GROOVE_TESTED = {"house", "deep_house", "tech_house", "afro_house", "amapiano", "gqom", "ukg_2step",  # test_genres.py
                 "techno", "dnb"}  # tests/test_arrangement.py


def matrix(releases: list[dict] | None = None) -> list[dict]:
    """The genre support matrix with statuses computed from the real release library."""
    if releases is None:
        from app.core import library
        releases = library.scan()
    rows = []
    for g in GENRES:
        k = g["key"]
        demos = [r for r in releases if k and r.get("genre") == k and r.get("engine") == "music"]
        seeds = {r["seed"] for r in demos if r.get("seed") is not None}
        passed = [r for r in demos if (r.get("qa") or {}).get("passed")]
        approved = [r for r in demos if r.get("approved")]
        if k in sketches.SKETCHES or not k or k not in theory.PRESETS or not demos:
            status = "Experimental"
        elif len(seeds) >= 3 and len(passed) == len(demos) and k in GROOVE_TESTED:
            status = "Production-ready" if approved else "Tested"
        else:
            status = "Partial"
        rows.append({"name": g["name"], "key": k, "family": g["family"], "parent": g["parent"],
                     "bpm": list(g["bpm"]) if g["bpm"] else None, "bpm_status": g["bpm_status"],
                     "bpm_source": g["bpm_source"], "engine": "music" if k in theory.PRESETS else None,
                     "preset": k if k in theory.PRESETS else None, "arrangement": g["arrangement"],
                     "demos": len(demos), "seeds": len(seeds), "qa_passed": len(passed), "status": status,
                     "summary": g["characteristics"], "instrumentation": g["instrumentation"],
                     "production": g["production"], "evaluation": g["evaluation"]})
    return rows
