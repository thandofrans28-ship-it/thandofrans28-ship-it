"""Named soundscape presets (Engines B and C). Each is a layer list for ambient.render_soundscape."""

AMBIENT_PRESETS = {
    "rain_night": [{"type": "rain", "gain_db": -4, "density": 0.55, "brightness": 0.4},
                   {"type": "wind", "gain_db": -16, "movement": 0.3, "brightness": 0.2},
                   {"type": "drone", "gain_db": -26, "movement": 0.2, "brightness": 0.3}],
    "ocean_shore": [{"type": "ocean", "gain_db": -3, "movement": 0.5, "brightness": 0.5},
                    {"type": "wind", "gain_db": -20, "movement": 0.4, "brightness": 0.4}],
    # low_cut_hz: removes inaudible sub-20 Hz brown-noise energy (12 % -> 1.6 % of power at seed 102000,
    # LUFS/true peak/gates unchanged). Evidence: reports/experiments/underwater-ab.json, 2026-12-04.
    "deep_underwater": [{"type": "underwater", "gain_db": -6, "density": 0.4, "low_cut_hz": 25},
                        {"type": "whale", "gain_db": -12, "density": 0.6},
                        {"type": "drone", "gain_db": -22, "brightness": 0.15, "movement": 0.1}],
    "forest_morning": [{"type": "forest", "gain_db": -6, "density": 0.5, "intensity": 0.4},
                       {"type": "wind", "gain_db": -18, "movement": 0.5, "brightness": 0.5}],
    "fireside": [{"type": "fire", "gain_db": -6, "density": 0.45, "brightness": 0.4},
                 {"type": "wind", "gain_db": -24, "movement": 0.2, "brightness": 0.1}],
    "thunderstorm": [{"type": "rain", "gain_db": -4, "density": 0.85, "brightness": 0.55},
                     {"type": "thunder", "gain_db": -6, "density": 0.6, "intensity": 0.6},
                     {"type": "wind", "gain_db": -12, "movement": 0.7, "intensity": 0.7}],
    "space_drift": [{"type": "drone", "gain_db": -6, "movement": 0.15, "brightness": 0.35, "width": 1.0},
                    {"type": "noise", "color": "brown", "gain_db": -24, "brightness": 0.1}],
    "wind_plateau": [{"type": "wind", "gain_db": -4, "movement": 0.6, "intensity": 0.6, "brightness": 0.45}],
}

SLEEP_PRESETS = {  # restrained: no sudden events (no thunder, sparse transients)
    "sleep_brown_rain": [{"type": "noise", "color": "brown", "gain_db": -6, "modulation": 0.15},
                         {"type": "rain", "gain_db": -14, "density": 0.3, "brightness": 0.25}],
    "sleep_ocean_drone": [{"type": "ocean", "gain_db": -6, "movement": 0.25, "brightness": 0.3, "intensity": 0.3},
                          {"type": "drone", "gain_db": -24, "movement": 0.05, "brightness": 0.2}],
    "sleep_soft_wind": [{"type": "wind", "gain_db": -6, "movement": 0.2, "intensity": 0.2, "brightness": 0.25},
                        {"type": "noise", "color": "pink", "gain_db": -20, "brightness": 0.2, "modulation": 0.1}],
}

NOISE_PRESETS = {
    "white": [{"type": "noise", "color": "white", "gain_db": -6, "modulation": 0.0, "high_hz": 20000}],
    "pink": [{"type": "noise", "color": "pink", "gain_db": -6, "modulation": 0.0, "high_hz": 20000}],
    "brown": [{"type": "noise", "color": "brown", "gain_db": -6, "modulation": 0.0, "high_hz": 20000}],
    "soft_pink": [{"type": "noise", "color": "pink", "gain_db": -6, "modulation": 0.1, "high_hz": 6000}],
}

INTENTIONAL_TRANSIENT_LAYERS = {"fire", "rain", "thunder", "forest_synthetic"}
