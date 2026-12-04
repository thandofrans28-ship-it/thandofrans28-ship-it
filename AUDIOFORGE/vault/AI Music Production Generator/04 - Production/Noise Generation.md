# Noise Generation
White (Gaussian), pink (Smith IIR, -3 dB/oct), brown (leaky integrator + 20 Hz DC-block, -6 dB/oct), custom band-limited noise.
Spectral slopes are test-pinned (±1 dB/oct between 100 Hz and 1.6 kHz). Profile: noise (-26 LUFS, -3 dBTP).
Long durations: chunked streaming, so memory is independent of length.
