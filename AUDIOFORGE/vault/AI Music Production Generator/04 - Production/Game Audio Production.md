# Game Audio Production
Assets: ui_click, ui_hover, button_confirm, success, failure, pickup, impact, whoosh, transition_riser, stinger.
Mastered peak-normalised to -1.5 dBTP, 48 kHz, 16-bit WAV, named `sfx_<asset>.wav`, with an `assets.json` sidecar (seed, duration, sample rate, bit depth, true peak, SHA-256).
Background loops: use the ambient or music engine with `loop: true` and profile `game_loop`.
