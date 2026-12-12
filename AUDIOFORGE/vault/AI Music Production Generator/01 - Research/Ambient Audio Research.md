# Ambient Audio Research

Research date: 2026-12-04. Date last checked: 2026-12-04 (all sources below).
Related: [[Procedural Audio Research]], [[Open Source Repositories]]

Status key: VERIFIED = read on the primary page this session. UNVERIFIED = secondary source, or recalled textbook knowledge not re-read this session.

## 1. ORourkeJM/ambient-forge
- URL: https://github.com/ORourkeJM/ambient-forge (TypeScript, Web Audio API)
- Publication date: n/a. Latest commit group on https://github.com/ORourkeJM/ambient-forge/commits: "Commits on Mar 16, 2026". VERIFIED.
- Licence: README says only "MIT". No LICENSE file found: https://raw.githubusercontent.com/ORourkeJM/ambient-forge/HEAD/LICENSE returned 404. The GitHub API (403) and licence endpoint could not be read. Exact LICENSE text: NOT AVAILABLE. No copyright holder or year seen.
- Findings (source `src/audio/engines/*.ts`; I read OceanEngine, FireEngine, SpaceDroneEngine):
  - Ocean: looped 4 s white noise -> lowpass 1200 Hz (Q 0.6); second wave lowpass 800 Hz; foam highpass 3000 Hz; undertow sine 35 Hz. Wave LFO 0.06-0.25 Hz sine; second wave at 0.7x rate, undertow at 0.5x rate (phase drift between layers). Foam gain follows the wave LFO.
  - Fire: noise lowpass 150-600 Hz (Q 1.5) as roar, with 0.3-0.5 Hz gain LFO (depth 0.08). Crackles are 2-10 ms decaying noise bursts, highpassed 1-6 kHz plus +6 dB peaking EQ (Q 4). Gaps 10-120 ms base, x1.0-1.8 random. Pops every 500-2500 ms, 15 ms burst, bandpass 200-1500 Hz.
  - Space drone: 6 voices (saw/sine/triangle), base 30-200 Hz, detune spread (i-3)*drift*100 cents, per-voice drift LFO 0.02-0.08 Hz, lowpass 200-4000 Hz (Q 1.5) with filter LFO 0.01-0.15 Hz, highpass 2 kHz shimmer, sub-sine at f/2.
  - README table: rain "Filtered noise with randomized droplet bursts"; wind "Layered bandpass noise with gusting dynamics"; thunder "Deep rumble with random lightning cracks". Rain, wind, thunder source NOT read.
- Technical implications: LFOs with unrelated rates give long non-repeating combined cycles. Reviewer observation: the ocean/fire notes say gains with base 0 and bipolar sine LFO go negative (phase inversion). Use a unipolar envelope in Python.
- Licence implications: README-only MIT claim, no LICENSE file. Treat as technique notes only. Do not copy code.
- Reliability: medium (small repo, 5 commits, single author). Primary source for its own behaviour.
- Outstanding: does a LICENSE exist on another branch or under another name? Read Rain/Wind/Thunder engines.

## 2. yulcat/noisebox
- URL: https://github.com/yulcat/noisebox (JS, Web Audio, files `js/app.js`, `js/audio.js`)
- Latest commit: "Commits on Feb 10, 2026" (6a312f1, single commit) at https://github.com/yulcat/noisebox/commits. VERIFIED. Repo archived: VERIFIED (https://github.com/yulcat/noisebox, checked 2026-12-04: "This repository was archived by the owner on Mar 20, 2026. It is now read-only.").
- Licence: README "License" section says only "MIT". `LICENSE` at HEAD returned 404; the root listing shows no LICENSE file. Exact text: NOT AVAILABLE.
- Findings (read https://raw.githubusercontent.com/yulcat/noisebox/master/js/audio.js):
  - Buffers 4-8 s stereo, looped. Master gain 0.8 -> compressor (threshold -24, knee 30, ratio 4, attack 0.003, release 0.25).
  - Pink: Paul Kellet filter bank, coefficients 0.99886, 0.99332, 0.96900, 0.86650, 0.55000, -0.7616; input weights 0.0555179, 0.0750759, 0.1538520, 0.3104856, 0.5329522, -0.0168980; output x0.11.
  - Brown: leaky integrator `last = (last + 0.02*w) / 1.02`, output x3.5.
  - Rain: white -> bandpass 5000 Hz Q 0.3 (gain 0.7) + highpass 9000 Hz (gain 0.2) + droplets: sine 2000-6000 Hz, pitch falls to 40% in 0.04 s, decay 0.06 s, one every 20-100 ms.
  - Thunder: brown noise burst 2-5 s, lowpass 150-250 Hz, 0.1 s attack then exponential decay; sine sub-bass 30-50 Hz; one strike every 8-33 s.
  - Ocean: brown noise, gain modulated by 0.08 Hz sine (depth 0.35), plus highpass 3000 Hz foam. Symmetric sine, not asymmetric.
  - Fire: brown lowpass 500 Hz rumble (gain 0.25) + 10-50 ms bandpass 800-3800 Hz crackles every 30-150 ms; 8% chance of a 300-800 Hz pop.
  - Wind: white -> bandpass 800 Hz Q 0.5, LFO 0.04-0.08 Hz depth 500 Hz on cutoff, gust LFO 0.025 Hz.
- Technical implications: the loop of 4-8 s buffers is the repetition weakness. Our renderer should generate the full length or use block-wise streaming.
- Licence implications: README-only MIT. Technique notes only.
- Reliability: medium; one commit; archived. The constants were read from source, but the summary came through a page summariser (paraphrase risk for exact numbers).
- Outstanding: exact numbers should be re-read from the raw file before relying on them.

## 3. 1verah/algonoise
- URL: https://github.com/1verah/algonoise (Go; `internal/generator/generator.go`, `internal/player`)
- Latest commit: "Commits on Mar 10, 2026" (dda7cc6 "fix: update clone URL to actual GitHub repo"; 34d0ce6 "initial commit"). VERIFIED.
- Licence: NONE found. The repo page shows no licence and `LICENSE` at HEAD returned 404. Without a licence all rights are reserved. Do not copy anything.
- Findings (read generator.go via summariser):
  - README claims Voss-McCartney smoothed by Kellet's filter. The code does NOT implement Voss-McCartney. It is a Kellet 7-term bank: b0..b5 as above (0.99886/0.0555179 ... -0.7616/-0.0168980), output = (sum b0..b5 + b6 + white*0.5362)/8, b6 = white*0.115926.
  - Brown: clamped random walk, `state += (rand*2-1)*0.02`, clamp to [-1,1].
  - Output: volume^3 curve, master gain 0.25, int16 little-endian, mono duplicated to stereo, 44100 Hz.
  - No rain, wind, ocean, fire, thunder or drones. Noise colours only.
- Reliability: low-medium. README and code disagree.
- Outstanding: none needed; repo has little to offer.

## 4. DSP technique notes (status tagged per claim; design-intent recipes are not factual claims)
Update 2026-12-04: ccrma.stanford.edu and firstpr.com.au now resolve and were read (see tags below). Sources:
- Julius O. Smith, Spectral Audio Signal Processing, https://ccrma.stanford.edu/~jos/sasp/ (1/f noise section). Date not read.
- Paul Kellet, "Pink noise filter" (musicdsp) and https://www.firstpr.com.au/dsp/pink-noise/ (Robin Whittle's summary of Voss-McCartney and Kellet). Date not read.
- Andy Farnell, Designing Sound (MIT Press, 2010): rain, wind, fire, thunder patches. Not accessed.

Recipes (design intent, to be checked against the sources above):
- Pink, Voss-McCartney: N octave rows of white values, row k refreshed every 2^k samples, sum plus fresh white. Approx -3 dB/oct: VERIFIED (https://www.firstpr.com.au/dsp/pink-noise/, checked 2026-12-04: sources updated at successively lower octave rates, a white value added every sample, exact pink slope -10 dB/decade = about 3.0103 dB/oct; page dated 1999-10-18, updated to 2011). Row k refreshed every 2^k samples is the textbook form; the page describes McCartney's tree variant (one source per sample via trailing-zero count): equivalent, not re-derived.
- Kellet filter accuracy: VERIFIED (same page, checked 2026-12-04): refined ("instrumentation grade") within +-0.05 dB above 9.2 Hz at 44.1 kHz; economy within +-0.5 dB. Pole count ("3- or 7-pole") not re-read: still UNVERIFIED (the page was read through a summariser; the 7-term bank is confirmed only by the noisebox source above).
- Brown: leaky integrator `y[n] = a*y[n-1] + x[n]` with a just below 1 (0.995-0.9995), then high-pass/normalise to stop drift. SciPy `lfilter` can do it block-wise.
- Rain: band-passed noise bed (about 1-8 kHz) + Poisson droplet transients (short decaying sine/noise bursts with falling pitch).
- Wind: band-passed noise with a slow LFO or smoothed random walk on centre frequency and gain; Q 0.5-2.
- Ocean: low-passed noise with a slow asymmetric envelope (fast rise, slow decay, 8-14 s period, jittered) and a foam layer (highpass noise) following the crest.
- Fire: low brown-noise rumble + Poisson impulses 2-30 ms through resonant bandpass; occasional louder pops.
- Thunder: low-passed brown noise with sharp attack then long exponential decay, plus sub-bass sine; a few delayed echoes for roll.
- Whale-like calls: sine with smooth frequency glide (phase accumulated from instantaneous frequency), harmonics, 2-3 formant bandpass filters, slow vibrato. Still UNVERIFIED: this is a synthesis design intent; no primary source for humpback/whale call structure was found in this pass, so keep the output labelled synthetic.

## 5. Looping / long renders
Still UNVERIFIED (checked 2026-12-04): the W3C Web Audio spec has an equal-power formula in section 6.3.1 (https://webaudio.github.io/web-audio-api/#Spatialization-equal-power-panning) but the fetch returned only the table of contents for that part, so the cos/sin formula was not read. Planned approach to confirm:
- Equal-power crossfade: gains cos(pi/2 * t) and sin(pi/2 * t) for uncorrelated material (noise); linear fade only for correlated material.
- For noise beds, render the whole duration directly (no loop). If a loop is required, build tail-head overlap of 1-3 s and check by wrapping the file and listening/spectrum at the seam.
- Avoid audible repetition with incommensurate LFO rates (as in ambient-forge) and Poisson event timing with random parameters.

## Licence summary
| Repo | Licence evidence | LICENSE file | Last commit |
|---|---|---|---|
| ambient-forge | README "MIT" | 404 at HEAD | Mar 16, 2026 |
| noisebox | README "MIT" | 404 at HEAD | Feb 10, 2026 |
| algonoise | none | 404 at HEAD | Mar 10, 2026 |
