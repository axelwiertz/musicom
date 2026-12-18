# -*- coding: utf-8 -*-
"""Aeolian — noise-excited resonator wind harp instrument.

Physical model: wind (noise source) passes over tuned resonators (strings),
producing a shifting, breathy, ethereal tone. Based on the aeolian harp
principle — a stringed instrument played by the wind, where the wind itself
provides the excitation and the strings colour the pitch.

The noise_resonator engine (Noisy-style) provides the physical model:
  noise source (metallic/wind) -> 2 parallel resonators (VA string + harmonic
  body) -> filter -> soft clipper.

GM stand-in: program 101 (FX 1 [rain]) — a free GM FX slot, never used as a
real instrument. The actual audio always comes from the noise_resonator engine,
never FluidSynth.
"""

import numpy as np

MIDI_PROGRAM = 101          # GM stand-in: free FX slot
GM_NAME = "Aeolian"         # Human-readable name
STEM_LABEL = "Aeolian"      # Stem-file label for RenderPipeline

# Range: C3 (48) to C7 (96)
RANGE_MIN = 48
RANGE_MAX = 96

# Solo range: where the wind-harp voice cuts through
SOLO_RANGE = (60, 84)       # C4-C6

# Sweet spot: the most ethereal, singing zone
SWEET_SPOT = (60, 84)

ZONES = {
    "low":   (48, 60),      # C3-C4: dark, breathy, windy
    "mid":   (60, 79),      # C4-G5: sweet spot, singing ethereal tone
    "high":  (79, 96),      # G5-C7: thin, airy, shimmering top
}

# Articulations: noise+resonator parameter presets
ARTICULATIONS = {
    "wind":     dict(noise_kind="white",   res0_param=0.2, res1_param=0.4,
                     cutoff=1200.0, q=0.8, drive=0.20,
                     desc="Smooth breathy wind — default aeolian tone"),
    "gust":     dict(noise_kind="metallic", res0_param=0.3, res1_param=0.6,
                     cutoff=2500.0, q=1.5, drive=0.35,
                     desc="Metallic gust — wind through metal strings"),
    "hollow":   dict(noise_kind="brown",   res0_param=0.2, res1_param=0.3,
                     cutoff=800.0, q=0.6, drive=0.20,
                     desc="Dark hollow wind — low, rumbling"),
    "bright":   dict(noise_kind="blue",    res0_param=0.3, res1_param=0.5,
                     cutoff=4000.0, q=1.0, drive=0.30,
                     desc="Bright shimmering wind — high ethereal"),
    "pulse":    dict(noise_kind="frying",  res0_param=0.3, res1_param=0.5,
                     cutoff=2000.0, q=1.2, drive=0.30,
                     desc="Pulsing wind — AM-burst noise through strings"),
}

# Synthesis engine
SYNTHESIS = "noise_resonator"

# Default synthesis parameters for the aeolian wind-harp
AEOLIAN_DEFAULTS = {
    "noise_kind": "metallic",
    "res0_mode": "va",
    "res0_param": 0.2,        # more sine-like (lower param = less detune, cleaner)
    "res0_offset": 0.0,
    "res1_mode": "harmonic",
    "res1_param": 0.4,        # fewer partials (6), gentler rolloff
    "res1_offset": 0.0,
    "filter_mode": "lp",      # lowpass lets fundamental through strongest
    "cutoff": 1800.0,         # lower cutoff to favour fundamental
    "q": 0.8,                 # gentle resonance
    "drive": 0.25,            # lighter drive for cleaner tone
    "expression": 0.9,
}

SYNTHESIS_DEFAULTS = {
    "instrument": "aeolian",
    "sample_rate": 44100,
    **AEOLIAN_DEFAULTS,
}

# Production defaults
REVERB_TAIL = 2.8             # long tail — the wind harp blooms in space
EQ_BODY = (350, -2.0)        # cut Hz, dB — reduce low-mid wind rumble
EQ_PRESENCE = (2800, 2.5)    # boost Hz, dB — bring out the ethereal resonance
EQ_AIR = (8000, 2.0)         # highshelf Hz, dB — airy wind shimmer
PAN = 0.0                    # centre


def midi_to_freq(midi: int) -> float:
    """Standard MIDI to Hz conversion (A4 = 440 Hz)."""
    return 440.0 * 2.0 ** ((midi - 69) / 12.0)


def render_aeolian_note(freq: float, duration: float,
                        noise_kind: str = "metallic",
                        res0_mode: str = "va",
                        res0_param: float = 0.2,
                        res0_offset: float = 0.0,
                        res1_mode: str = "harmonic",
                        res1_param: float = 0.4,
                        res1_offset: float = 0.0,
                        filter_mode: str = "lp",
                        cutoff: float = 1800.0,
                        q: float = 0.8,
                        drive: float = 0.25,
                        expression: float = 0.9,
                        sample_rate: int = 44100) -> np.ndarray:
    """Render an Aeolian wind-harp note using the noise-resonator engine.

    Wind (noise source) passes over two tuned resonators (VA string +
    harmonic body), coloured by a filter and soft clipper.

    Args:
        freq: Fundamental frequency in Hz.
        duration: Note duration in seconds.
        noise_kind: Noise source type (white, pink, brown, blue, metallic,
                    frying, rainforest, grain).
        res0_mode: Resonator 0 mode (va, fm, harmonic, wavemap, acoustic).
        res0_param: Resonator 0 parameter (0-1, mode-specific).
        res0_offset: Resonator 0 pitch offset in semitones.
        res1_mode: Resonator 1 mode.
        res1_param: Resonator 1 parameter.
        res1_offset: Resonator 1 pitch offset in semitones.
        filter_mode: Filter mode (lp, bp, hp).
        cutoff: Filter cutoff frequency in Hz.
        q: Filter resonance/Q.
        drive: Soft-clipper drive (0-1).
        expression: Note expression/amplitude (0-1).
        sample_rate: Audio sample rate.

    Returns:
        Mono audio array.
    """
    from sound.synthesis.noise_resonator import NoiseResonatorVoice, Resonator

    voice = NoiseResonatorVoice(
        noise_kind=noise_kind,
        n_resonators=2,
        filter_mode=filter_mode,
        filter_slope=12,
        cutoff=cutoff,
        q=q,
        drive=drive,
        seed=0,
    )

    voice.resonators[0] = Resonator(
        mode=res0_mode, param=res0_param,
        pitch_offset_semi=res0_offset,
    )
    voice.resonators[1] = Resonator(
        mode=res1_mode, param=res1_param,
        pitch_offset_semi=res1_offset,
    )

    audio = voice.render_note(freq, duration, expression=expression, sr=sample_rate)

    # DC block
    audio = audio - np.mean(audio)

    # Normalize peak to 0.95 to avoid hard clipping
    peak = np.max(np.abs(audio))
    if peak > 0.0:
        audio = audio / peak * 0.95

    return audio.astype(np.float32)


def render_note(freq: float, duration: float, **kwargs) -> np.ndarray:
    """Public entry point matching the synthesis pipeline interface.

    Accepts SYNTHESIS_DEFAULTS as kwargs.
    """
    return render_aeolian_note(freq, duration, **kwargs)
