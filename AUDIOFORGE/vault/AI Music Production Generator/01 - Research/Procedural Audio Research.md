# Procedural Audio Research
Research date 2026-12-04 · Reliability: implementation-tested; textbook sources UNVERIFIED (hosts blocked)
| Sound | Technique used in AUDIOFORGE | Checked by |
|---|---|---|
| Pink noise | J.O. Smith 4-pole IIR on white noise | slope test −3±1 dB/oct |
| Brown noise | leaky integrator (pole 0.997) + 20 Hz high-pass | slope test −6±1 dB/oct |
| Rain | band-passed pink bed + Poisson droplets (4–20 ms chirped sine + click) | listening + QA |
| Wind | three band-passes with independent smooth-random gains + gust envelope | QA |
| Ocean | per-wave asymmetric envelopes (sin² rise, exp decay), brown low band + foam band ∝ env³ | QA |
| Fire | brown rumble + hiss + 1–6 ms high-passed crackles | QA (clicks intended) |
| Thunder | low-passed brown burst, variable attack, rumble modulation, reverb | QA |
| Whale-like | additive harmonics, slow glides, vibrato, long reverb; **synthetic** | label test |
Related: [[Ambient Audio Research]], [[Open Source Repositories]].
