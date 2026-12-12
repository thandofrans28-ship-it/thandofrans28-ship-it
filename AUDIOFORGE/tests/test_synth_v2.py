"""Timbre v2 (challenger voices) and seamless music loops."""
import numpy as np
import pytest

from app.audio import audio_audit
from app.audio.analysis import loop_continuity
from app.composers import synth, theory

SR = 44100


@pytest.fixture(scope="module")
def comp():
    return theory.compose("cinematic", 101, 12.0)


def test_fast_additive_matches_the_sin_sum():
    """2026-12-07: _additive moved from one sin() per harmonic to complex rotation (~2x faster). It must stay
    the same signal: same RNG draws, difference far below the 24-bit LSB (1.2e-7)."""
    from app.core import dsp
    n = 3 * SR
    t = np.arange(n) / SR
    for f in (55.0, 440.0, 5000.0):
        rng = np.random.default_rng(3)
        kmax = int(min(14, (SR / 2 - 200) // f))
        ref = sum(np.sin(dsp.TWO_PI * f * k * t + rng.uniform(0, dsp.TWO_PI)) / k ** 1.25 for k in range(1, kmax + 1))
        fast = synth._additive(f, n, SR, 14, 1.25, np.random.default_rng(3))
        assert np.max(np.abs(fast - ref)) < 1e-9


def test_v1_is_the_default_and_unchanged(comp):
    base = synth.render(comp, SR, 101, 0.3)["mix"]
    assert np.array_equal(base, synth.render(comp, SR, 101, 0.3, timbre="v1")["mix"])


def test_v2_renders_clean_audio_with_more_upper_spectrum(comp):
    v1 = synth.render(comp, SR, 101, 0.3)["mix"]
    v2 = synth.render(comp, SR, 101, 0.3, timbre="v2")["mix"]
    assert np.all(np.isfinite(v2)) and not np.array_equal(v1, v2)
    hi = lambda x: sum(v for k, v in audio_audit.spectral(x, SR)["band_energy_pct"].items()
                       if k in ("2000-6000Hz", "6000-22050Hz"))
    assert hi(v2) > hi(v1)
    assert audio_audit.stereo(v2)["mono_folddown_loss_db"] < 3.0  # chorus width must survive mono


@pytest.mark.parametrize("name", ["pad", "strings", "lead", "bass", "pluck", "bell", "keys", "sub"])
def test_every_v2_voice_is_finite_and_bounded(name):
    rng = np.random.default_rng(1)
    for f in (55.0, 220.0, 880.0):
        x = synth.voice_v2(name, f, 0.5, 0.8, SR, rng)
        assert np.all(np.isfinite(x)) and np.abs(x).max() < 2.0


@pytest.mark.parametrize("name", ["pad", "strings", "lead", "bass", "pluck", "bell", "keys", "sub"])
def test_every_v2_voice_is_audible_tone_not_dc(name):
    # Regression: the v2 pad was a DC constant (np.cumsum of a scalar), inaudible after the mix high-pass.
    from scipy import signal
    from app.core import dsp
    x = synth.voice_v2(name, 220.0, 1.0, 0.8, SR, np.random.default_rng(1))
    ac = signal.sosfilt(dsp.butter("highpass", 25, SR, 2), x)
    rms = lambda v: np.sqrt((v ** 2).mean())
    assert rms(ac) > 0.5 * rms(x)  # most energy is tone, not DC (Karplus-Strong pluck carries ~12 % DC)


@pytest.mark.parametrize("f,odd", [(55.0, False), (440.0, False), (1760.0, True)])
def test_wavetable_saw_matches_the_direct_sine_sum(f, odd):
    from app.core import dsp
    ph = dsp.TWO_PI * np.cumsum(np.full(SR, f * 1.003)) / SR
    k_lim = int(max(1, min(24, (SR / 2 - 200) // f)))
    rng = np.random.default_rng(5)
    direct = sum(np.sin(k * ph + rng.uniform(0, dsp.TWO_PI)) / k for k in range(1, k_lim + 1, 2 if odd else 1))
    table = synth._saw_bank(ph, f, SR, 24, np.random.default_rng(5), odd_only=odd)
    assert np.abs(direct - table).max() < 10 ** (-80 / 20) * np.abs(direct).max()


def test_v2_pad_alone_is_audible_in_the_mix():
    c = theory.compose("ambient", 3, 12.0)
    c.notes = [n for n in c.notes if n.track == "pad"]
    mix = synth.render(c, SR, 3, 0.3, timbre="v2")["mix"]
    assert 20 * np.log10(np.sqrt((mix[SR:3 * SR] ** 2).mean()) + 1e-12) > -40


def test_unknown_timbre_is_refused(comp):
    with pytest.raises(ValueError):
        synth.render(comp, SR, 1, 0.3, timbre="v3")


def test_loop_composition_has_no_intro_or_outro():
    c = theory.compose("game", 7, 30.0, loop=True)
    assert not {"intro", "outro"} & {s for s, _ in c.sections}


@pytest.mark.parametrize("timbre", ["v1", "v2"])
def test_music_loop_is_exact_length_and_seamless(timbre):
    c = theory.compose("game", 7, 20.0, loop=True)
    mix = synth.render(c, SR, 7, 0.3, timbre=timbre, loop=True)["mix"]
    assert len(mix) == int(round(c.seconds * SR))
    w = int(0.05 * SR)
    join = loop_continuity(mix[-w:], mix[:w])
    assert join["join_jump_ratio"] < 1.5  # no sample-level discontinuity at the wrap
    # A downbeat is naturally louder than the moment before it, so compare the wrap with an ordinary
    # downbeat inside the loop (4 bars in) rather than with zero.
    k = int(round(4 * 4 * 60.0 / c.tempo * SR))
    inner = loop_continuity(mix[k - w:k], mix[k:k + w])
    assert join["level_step_db"] <= inner["level_step_db"] + 6.0
    # the start is rotated to a steady point, so the wrap meets the game_loop profile's 3 dB limit
    assert join["level_step_db"] <= 3.0
    # no fade-in: the opening is as loud as the body (a faded start would break the loop)
    db = lambda v: 20 * np.log10(np.sqrt((v ** 2).mean()) + 1e-12)
    assert db(mix[: SR // 2]) > db(mix) - 10
