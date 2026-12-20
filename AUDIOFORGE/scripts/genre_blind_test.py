"""Render one short clip per genre and a page where the listener names each one without being told.

    python -m scripts.genre_blind_test OUT_DIR [--seed 7] [--seconds 40]

Writes clip-01.mp3 ... in a shuffled order, plus index.html. Answers stay hidden until every clip has a guess.
All clips are levelled to the same loudness, so a genre cannot be picked by volume.
"""
import argparse
import html
import json
import random
import time
from pathlib import Path

import numpy as np

from app.composers.synth import render
from app.composers.theory import PRESETS, compose
from app.core.io import write_wav
from app.core.longform import loudness_lufs
from app.export.export import export_mp3

SR = 44100
GENRES = {"house": "House", "deep_house": "Deep house", "tech_house": "Tech house", "afro_house": "Afro house",
          "amapiano": "Amapiano", "gqom": "Gqom", "ukg_2step": "UK garage", "techno": "Techno",
          "dnb": "Drum and bass", "lofi": "Lo-fi"}

PAGE = """<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width">
<title>Name the genre</title><style>
body{font:17px/1.5 system-ui,sans-serif;max-width:44rem;margin:0 auto;padding:2rem 1rem 5rem;background:#fff;color:#16181d}
h1{font-size:2rem;line-height:1.15;margin:0 0 .5rem}li{padding:1rem 0;border-top:1px solid #d5d8de}
ol{padding-left:1.6rem}audio{width:100%;height:44px;display:block;margin-bottom:.6rem}
select,button{font:inherit;min-height:44px;padding:.4rem .7rem;border:1px solid #6b7280;border-radius:4px;background:#fff;color:inherit}
button{background:#16181d;color:#fff;border-color:#16181d;padding:.4rem 1.2rem}button:disabled{background:#6b7280}
.ok{color:#0a6b3d}.no{color:#a3210f}output{display:block;font-weight:600;margin-top:1rem}</style>
<h1>Name the genre</h1><p>__INTRO__</p><ol id="list"></ol>
<button id="check" disabled>Show the answers</button><output id="score" aria-live="polite"></output>
<script>const clips=__CLIPS__,names=__NAMES__;const list=document.getElementById('list'),btn=document.getElementById('check');
clips.forEach((c,i)=>{const li=document.createElement('li');li.innerHTML=`<audio controls preload="none" src="${c.file}"></audio>
<label>This sounds like <select><option value="">choose one</option>${names.map(n=>`<option>${n}</option>`).join('')}<option>none of these</option></select></label> <span></span>`;list.append(li)});
const picks=[...document.querySelectorAll('select')];
picks.forEach(s=>s.onchange=()=>btn.disabled=picks.some(p=>!p.value));
btn.onclick=()=>{let r=0;picks.forEach((s,i)=>{const good=s.value===clips[i].name;r+=good;s.disabled=true;const o=s.parentNode.nextElementSibling;
o.className=good?'ok':'no';o.textContent=good?'Right':'It was meant to be '+clips[i].name});btn.hidden=true;
document.getElementById('score').textContent=`${r} of ${clips.length} right. Tell Claude which ones were wrong or sounded bad.`};
</script></html>"""


def clip(style: str, seed: int, seconds: float) -> np.ndarray:
    """The busiest stretch of a full piece: from just before the first main section."""
    c = compose(style, seed, 90)
    spb, at = 60 / c.tempo, 0.0
    for name, bars in c.sections:
        if name in ("A", "drop"):
            break
        at += bars * c.beats_per_bar * spb
    lead = 4 * spb  # one bar of run-up
    a, b = max(0.0, at - lead), max(0.0, at - lead) + seconds
    # Only render what will be heard. Notes that started earlier are dropped, so start one bar early.
    c.notes = [n for n in c.notes if a / spb <= n.start < b / spb]
    x = render(c, SR, seed, PRESETS[style]["reverb"], bool(PRESETS[style].get("lofi")), keep_stems=False)["mix"]
    x = x[int(a * SR):int(b * SR)].astype(np.float64)
    fade = np.linspace(0, 1, SR // 2)[:, None]
    x[:len(fade)] *= fade
    x[-len(fade):] *= fade[::-1]
    return x


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("out", type=Path)
    p.add_argument("--seed", type=int, default=7)
    p.add_argument("--seconds", type=float, default=40)
    a = p.parse_args()
    a.out.mkdir(parents=True, exist_ok=True)
    order = list(GENRES)
    random.Random(a.seed).shuffle(order)
    clips = []
    for i, style in enumerate(order, 1):
        t = time.time()
        x = clip(style, a.seed, a.seconds)
        x *= 10 ** ((-16 - loudness_lufs(x, SR)) / 20)
        peak = float(np.abs(x).max())
        if peak > 0.94:  # soft-clip the few peaks above -0.5 dBFS instead of turning one genre down
            x = np.tanh(x / 0.94) * 0.94
        wav = write_wav(a.out / f"clip-{i:02d}.wav", x, SR, 16)
        assert export_mp3(wav, a.out / f"clip-{i:02d}.mp3", "192k"), "ffmpeg failed"
        wav.unlink()
        clips.append({"file": f"clip-{i:02d}.mp3", "name": GENRES[style]})
        print(f"clip {i}: {len(x) / SR:.1f} s, {loudness_lufs(x, SR):.1f} LUFS, peak before {peak:.2f}, "
              f"took {time.time() - t:.0f} s", flush=True)
    intro = html.escape(f"{len(clips)} clips, {a.seconds:.0f} seconds each. Pick a genre for every clip, then check.")
    (a.out / "index.html").write_text(PAGE.replace("__INTRO__", intro).replace("__CLIPS__", json.dumps(clips))
                                      .replace("__NAMES__", json.dumps(sorted(GENRES.values()))), encoding="utf-8")


if __name__ == "__main__":
    main()
