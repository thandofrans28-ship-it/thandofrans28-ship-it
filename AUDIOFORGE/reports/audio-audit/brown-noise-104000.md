# Audio audit: brown-noise-104000.mp3

| Measure | Value |
|---|---|
| Codec / bitrate | mp3 / 256 kbps |
| Duration | 60.0 s |
| Sample rate / channels | 44100 / 2 |
| Peak / true peak | -12.09 dBFS / -12.08 dBTP |
| RMS (L, R) | [-25.73, -25.76] dBFS |
| Integrated loudness | -26.0 LUFS |
| Loudness range (proxy) | 0.34 LU |
| Samples ≥ 0 dBFS | 0 |
| DC offset | [1e-06, 2e-06] |
| Click events | 0 |
| Silence fraction | 0.0 |
| Max rise per 100 ms | 2.91 dB |
| L/R correlation | 0.214 |
| Mid/side ratio | 1.89 dB |
| Mono fold-down loss | 2.17 dB |
| Spectral centroid / bandwidth | 214.8 / 861.8 Hz |
| 85 % rolloff | 214.0 Hz |
| Loop join (jump ratio, level step) | {'join_jump_ratio': 0.294, 'level_step_db': 1.46} |
| Fades (head, tail vs body) | {'head_vs_body_db': np.float64(-0.2), 'tail_vs_body_db': np.float64(0.2)} |
| Repetition | {'blocks': 30, 'max_spectral_similarity': 1.0, 'at_s': [np.float64(34.0), np.float64(56.0)], 'max_block_corr': 0.005, 'spectral_flux': 1.046} |

## Energy by band (% of mono-sum power)

| Band | % |
|---|---|
| 0-20Hz | 4.3017 |
| 20-60Hz | 44.9265 |
| 60-250Hz | 37.9091 |
| 250-500Hz | 6.4201 |
| 500-2000Hz | 4.8679 |
| 2000-6000Hz | 1.1102 |
| 6000-22050Hz | 0.4644 |

Integrated loudness uses this project's BS.1770 implementation; true peak is 4x oversampled.
These numbers measure technical properties only, not musical value.
