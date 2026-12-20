# Procedural Audio Research
Research date 2026-12-04 · Reliability: implementation-tested. Textbook sources re-checked 2026-12-04 (hosts now reachable): pink slope VERIFIED (https://www.firstpr.com.au/dsp/pink-noise/: about -3.01 dB/oct); J.O. Smith filter order CORRECTED (see table); brown, rain, wind, ocean, fire, thunder recipes are AUDIOFORGE design choices checked by test, not by a cited source.
| Sound | Technique used in AUDIOFORGE | Checked by |
|---|---|---|
| Pink noise | J.O. Smith IIR on white noise. CORRECTED: "4-pole" → third-order IIR (4 numerator and 4 denominator coefficients = 3 poles) per https://ccrma.stanford.edu/~jos/sasp/Example_Synthesis_1_F_Noise.html (checked 2026-12-04, via summariser; the page targets about 3 dB/oct and discards the first nT60 samples). AUDIOFORGE's `app/core/dsp.py` uses exactly Smith's 4 b and 4 a coefficients, so it is the same third-order filter (checked in code 2026-12-05) | slope test −3±1 dB/oct |
| Brown noise | leaky integrator (pole 0.997) + 20 Hz high-pass | slope test −6±1 dB/oct |
| Rain | band-passed pink bed + Poisson droplets (4–20 ms chirped sine + click) | listening + QA |
| Wind | three band-passes with independent smooth-random gains + gust envelope | QA |
| Ocean | per-wave asymmetric envelopes (sin² rise, exp decay), brown low band + foam band ∝ env³ | QA |
| Fire | brown rumble + hiss + 1–6 ms high-passed crackles | QA (clicks intended) |
| Thunder | low-passed brown burst, variable attack, rumble modulation, reverb | QA |
| Whale-like | additive harmonics, slow glides, vibrato, long reverb; **synthetic** | label test |
Related: [[Ambient Audio Research]], [[Open Source Repositories]].
