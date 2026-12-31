# -*- coding: utf-8 -*-
"""Anemophone — wind-driven aeolian pipe instrument.

Identity: A set of aeolian pipes — open flue pipes excited by fluctuating wind
pressure rather than human breath. The defining characteristic is the shimmering,
breathing quality produced by natural wind pressure variation: the pitch remains
stable but the timbre shifts continuously as the "wind" gusts and fades. The
result is a warm, singing, slightly unsteady tone that sits between a flute
(clear pitch, breathy) and an aeolian harp (wind-driven, evolving).

The name derives from Greek *anemos* (wind) + *phone* (sound/voice).

Engine: AirPipe (sound/synthesis/air_pipe.py).
"""

import numpy as np

MIDI_PROGRAM = 73          # GM stand-in: free SFX slot (100 = "FX 5 (Brightness)";
                            # real audio = AirPipe engine, never FluidSynth)
GM_NAME = "Anemophone"
STEM_LABEL = "Anemophone"

# Range: C4 (60) to C7 (84) — alto/soprano register for a wind-driven lead
RANGE_MIN = 60
RANGE_MAX = 84

# Solo range: where the wind shimmer is most musical
SOLO_RANGE = (67, 79)       # G4–G5

# Sweet spot: the richest, most singing tone
SWEET_SPOT = (69, 76)       # A4–E5

ZONES = {
    "low":      (60, 66),   # C4–F#4: warm, breathy lower register
    "mid":      (67, 76),   # G4–E5: primary voice — clearest singing tone
    "high":     (77, 84),   # F5–C7: bright, shimmering upper register
}

# Articulations: (pressure, stopped, air_mod_rate_hz, air_mod_depth, length_scale)
ARTICULATIONS = {
    "legato":   dict(pressure=0.50, stopped=False, air_mod_rate=0.0,
                     air_mod_depth=0.0, length_scale=1.0,
                     desc="Pure, steady tone — minimal wind fluctuation"),
    "shimmer":  dict(pressure=0.55, stopped=False, air_mod_rate=0.5,
                     air_mod_depth=0.20, length_scale=1.0,
                     desc="Default — gentle wind shimmer, warm singing tone"),
    "windy":    dict(pressure=0.60, stopped=False, air_mod_rate=1.2,
                     air_mod_depth=0.35, length_scale=1.0,
                     desc="Gusty, breathing tone — strong wind fluctuation"),
    "dark":     dict(pressure=0.50, stopped=True,  air_mod_rate=0.3,
                     air_mod_depth=0.15, length_scale=1.2,
                     desc="Stopped pipe — dark, odd-harmonic timbre, muffled"),
    "bright":   dict(pressure=0.70, stopped=False, air_mod_rate=0.4,
                     air_mod_depth=0.15, length_scale=0.9,
                     desc="Bright, clear — higher pressure, shorter pipe"),
    "overblow": dict(pressure=0.85, stopped=False, air_mod_rate=0.6,
                     air_mod_depth=0.10, length_scale=1.0,
                     desc="Overblown — 2nd harmonic dominates, intense"),
    "swell":    dict(pressure=0.45, stopped=False, air_mod_rate=0.0,
                     air_mod_depth=0.0, length_scale=1.0,
                     desc="Slow swell — low pressure building up (use with long notes)"),
}

# Synthesis engine
SYNTHESIS = "air_pipe"      # sound/synthesis/air_pipe.py AirPipe

# Default synthesis parameters for the Anemophone
PIPE_DEFAULTS = {
    "pressure": 0.55,           # Moderate pressure — clear tone with some breathiness
    "stopped": False,           # Open pipe — full harmonic series
    "length_scale": 1.0,        # Standard pipe length
    "air_mod_rate": 0.5,        # Wind fluctuation rate (Hz)
    "air_mod_depth": 0.2,       # Wind fluctuation depth (fraction of pressure)
    "seed": 0,                  # Noise seed for turbulence
}

SYNTHESIS_DEFAULTS = {
    "instrument": "anemophone",
    "sample_rate": 44100,
}

# Production defaults — the Anemophone breathes in a medium hall
REVERB_TAIL = 2.8           # seconds — hall for the wind shimmer to develop
EQ_BODY = (400, -1.5)      # cut Hz, dB — reduce boxiness in the low-mid
EQ_PRESENCE = (3000, 2.5)  # boost Hz, dB — the breathy presence band
EQ_AIR = (7000, 2.0)       # highshelf Hz, dB — air for the wind shimmer
PAN = 0.0                  # centre


def midi_to_freq(midi: int) -> float:
    """Standard MIDI to Hz conversion (A4 = 440 Hz, A4 = MIDI 69)."""
    return 440.0 * 2.0 ** ((midi - 69) / 12.0)


def render_note(
    freq: float,
    duration: float,
    pressure: float = 0.55,
    stopped: bool = False,
    length_scale: float = 1.0,
    air_mod_rate: float = 0.5,
    air_mod_depth: float = 0.2,
    seed: int = 0,
    sample_rate: int = 44100,
) -> np.ndarray:
    """Render an Anemophone note using AirPipe physical modelling.

    Creates an open or stopped flue pipe at the given frequency, excited by
    wind pressure with optional slow fluctuation (the aeolian "shimmer").

    Args:
        freq: Fundamental frequency in Hz.
        duration: Note duration in seconds.
        pressure: Air pressure 0.0–1.0 (0.3 = breathy, 0.7 = full, >0.75 overblow).
        stopped: True = stopped pipe (odd harmonics, darker), False = open.
        length_scale: Pipe length multiplier (affects mode spacing).
        air_mod_rate: Wind fluctuation rate in Hz (0 = steady).
        air_mod_depth: Wind fluctuation depth as fraction of pressure (0–1).
        seed: Random seed for turbulence noise.
        sample_rate: Audio sample rate.

    Returns:
        Stereo audio array, shape (n_samples, 2), float32, peak-normalized.
    """
    from sound.synthesis.air_pipe import AirPipe, midi_to_freq as _ap_midi_to_freq

    # Convert freq to MIDI note number for AirPipe constructor
    midi_note = 69 + 12.0 * np.log2(freq / 440.0)

    pipe = AirPipe(
        midi_note=midi_note,
        pressure=pressure,
        stopped=stopped,
        length_scale=length_scale,
        sample_rate=sample_rate,
        seed=seed,
    )

    # Wind fluctuation LFO
    if air_mod_rate > 0 and air_mod_depth > 0:
        def air_mod(t):
            return air_mod_depth * np.sin(2.0 * np.pi * air_mod_rate * t)
    else:
        air_mod = None

    mono = pipe.render(duration=duration, air_mod=air_mod)

    # DC removal
    mono = mono.astype(np.float64)
    mono -= np.mean(mono)

    # Build stereo with a subtle spread (right channel slightly detuned)
    n = len(mono)
    t = np.arange(n) / sample_rate
    cents = 3.0  # subtle detune for stereo width
    freq_r = freq * (2.0 ** (cents / 1200.0))
    pipe_r = AirPipe(
        midi_note=midi_note + cents / 100.0,
        pressure=pressure,
        stopped=stopped,
        length_scale=length_scale,
        sample_rate=sample_rate,
        seed=seed + 17,
    )
    right = pipe_r.render(duration=duration, air_mod=air_mod)
    right -= np.mean(right)

    # Add subtle random-walk shimmer to the right channel for ethereal width
    rng = np.random.default_rng(seed + 42)
    walk = np.cumsum(rng.standard_normal(n) * 0.001)
    walk = np.clip(walk, -0.05, 0.05)
    right = right * (1.0 + walk)

    stereo = np.column_stack([mono, right]).astype(np.float32)

    # Peak normalize to 0.95
    peak = np.max(np.abs(stereo))
    if peak > 0.0:
        stereo = stereo / peak * 0.95

    return stereo


def render_note_mono(
    freq: float,
    duration: float,
    **kwargs
) -> np.ndarray:
    """Render an Anemophone note in mono (for spectral analysis)."""
    from sound.synthesis.air_pipe import AirPipe, midi_to_freq as _ap_midi_to_freq

    pressure = kwargs.get("pressure", 0.55)
    stopped = kwargs.get("stopped", False)
    length_scale = kwargs.get("length_scale", 1.0)
    air_mod_rate = kwargs.get("air_mod_rate", 0.5)
    air_mod_depth = kwargs.get("air_mod_depth", 0.2)
    seed = kwargs.get("seed", 0)
    sample_rate = kwargs.get("sample_rate", 44100)

    midi_note = 69 + 12.0 * np.log2(freq / 440.0)
    pipe = AirPipe(
        midi_note=midi_note,
        pressure=pressure,
        stopped=stopped,
        length_scale=length_scale,
        sample_rate=sample_rate,
        seed=seed,
    )

    if air_mod_rate > 0 and air_mod_depth > 0:
        def air_mod(t):
            return air_mod_depth * np.sin(2.0 * np.pi * air_mod_rate * t)
    else:
        air_mod = None

    mono = pipe.render(duration=duration, air_mod=air_mod)
    mono = mono.astype(np.float64)
    mono -= np.mean(mono)

    peak = np.max(np.abs(mono))
    if peak > 0.0:
        mono = mono / peak * 0.95
    return mono.astype(np.float32)
