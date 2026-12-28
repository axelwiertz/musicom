# -*- coding: utf-8 -*-
"""Nova Glint — golden-ratio through-zero FM shimmer lead/pad.

Identity: An electronic timbre based on through-zero FM (TZFM) with an
*irrational* carrier:modulator ratio (1:φ ≈ 1:1.618 — the golden ratio),
producing an inharmonic bell-like spectrum that is part stellar flash,
part glowing ember.  The fundamental is always present and strong, but the
sidebands cluster around inharmonic positions (folded at φ−1 = 0.618,
2.236 = √5, 3.854, 5.473, …), giving a timbre that is pitched but never
settles into a pure harmonic series.

The "Nova" name evokes a stellar explosion — a sudden bright flash followed
by a long, glowing decay.  The Glint is the metallic shimmer of the
inharmonic sidebands.

Engine: TZFMVoice (sound/synthesis/tzfm.py) — through-zero FM with dual
wavetable banks, ringmod, and bitcrush.
"""

import numpy as np

MIDI_PROGRAM = 127          # GM stand-in: only free SFX slot (127; real audio = TZFM)
GM_NAME = "Nova Glint"
STEM_LABEL = "Nova_Glint"

# Range: C3 (48) to C7 (96) — wide tessitura for lead/pad
RANGE_MIN = 48
RANGE_MAX = 96

# Solo range: where the golden-ratio shimmer is clearest
SOLO_RANGE = (60, 88)       # C4–E6

# Sweet spot: the richest, most articulate inharmonic shimmer
SWEET_SPOT = (64, 84)       # E4–C6

ZONES = {
    "low":      (48, 59),   # C3–B3: dark glimmer, warm body, sub-aqueous
    "mid_low":  (60, 71),   # C4–C5: fundamental rich, sidebands present
    "mid_high": (72, 84),   # C5–C6: sweet spot — clearest shimmer, bell-like
    "high":     (85, 96),   # C#6–C7: glassy sparkle, fast-decay top
}

# Articulations: (wave_a, wave_b, depth, ringmod, ratio, attack, release)
ARTICULATIONS = {
    "glint":    dict(wave_a=0, wave_b=6, depth=1.5, ringmod=0.10, ratio=1.618,
                     attack=0.008, release=0.35,
                     desc="Default — golden-ratio shimmer, bright flash, glowing decay"),
    "shimmer":  dict(wave_a=0, wave_b=14, depth=2.0, ringmod=0.15, ratio=1.732,
                     attack=0.015, release=0.50,
                     desc="√3 shimmer — wider sideband spread, more ethereal"),
    "bright":   dict(wave_a=0, wave_b=1, depth=2.5, ringmod=0.20, ratio=2.414,
                     attack=0.005, release=0.30,
                     desc="Bright crystalline — 1+√2 ratio, aggressive sidebands"),
    "dark":     dict(wave_a=0, wave_b=6, depth=0.8, ringmod=0.05, ratio=1.000,
                     attack=0.020, release=0.50,
                     desc="Dark warm — harmonic ratio, low depth, gentle bloom"),
    "pulse":    dict(wave_a=0, wave_b=20, depth=3.0, ringmod=0.30, ratio=2.000,
                     attack=0.002, release=0.15,
                     desc="Pulsing bell — octave ratio, high depth, fast percussive"),
    "drone":    dict(wave_a=0, wave_b=6, depth=0.5, ringmod=0.0, ratio=1.618,
                     attack=0.050, release=0.80,
                     desc="Steady drone — low depth, minimal shimmer, pure tone"),
    "edge":     dict(wave_a=0, wave_b=1, depth=4.0, ringmod=0.35, ratio=1.618,
                     attack=0.003, release=0.20,
                     desc="Edge — high depth + ringmod, aggressive metallic buzz"),
}

# Synthesis engine
SYNTHESIS = "tzfm"           # sound/synthesis/tzfm.py TZFMVoice

# Default synthesis parameters for Nova Glint
TZFM_DEFAULTS = {
    "wave_a": 0,             # Sine carrier — clean, lets sidebands define timbre
    "wave_b": 6,             # Odd-harmonic stack — rich modulator
    "shape": 0.25,           # Mostly A, touch of B for body
    "tzfm": "A->B",          # A modulated by B
    "depth": 1.5,            # Moderate TZFM depth — complex but musical
    "ringmod": 0.1,          # Subtle ring mod for metallic shimmer
    "bitcrush": 0.0,         # Clean — no bitcrush
    "ratio": 1.618,          # φ — golden ratio → inharmonic spectrum
    "amp": 0.8,              # Output level
    "attack": 0.008,         # Fast attack — the "glint" flash
    "release": 0.35,         # Medium release — glowing decay
}

SYNTHESIS_DEFAULTS = {
    "instrument": "nova_glint",
    "sample_rate": 44100,
}

# Production defaults — the Nova Glint blooms in a medium-large space
REVERB_TAIL = 2.8           # seconds — hall for shimmer to develop
EQ_BODY = (400, -2.0)      # cut Hz, dB — reduce low-mid mud
EQ_PRESENCE = (3200, 2.5)  # boost Hz, dB — the inharmonic shimmer band
EQ_AIR = (8000, 2.0)       # highshelf Hz, dB — sparkle
PAN = 0.0                  # centre


def midi_to_freq(midi: int) -> float:
    """Standard MIDI to Hz conversion (A4 = 440 Hz, A4 = MIDI 69)."""
    return 440.0 * 2.0 ** ((midi - 69) / 12.0)


def render_note(
    freq: float,
    duration: float,
    wave_a: int = 0,
    wave_b: int = 6,
    shape: float = 0.25,
    tzfm: str = "A->B",
    depth: float = 1.5,
    ringmod: float = 0.1,
    bitcrush: float = 0.0,
    ratio: float = 1.618,
    amp: float = 0.8,
    attack: float = 0.008,
    release: float = 0.35,
    sample_rate: int = 44100,
) -> np.ndarray:
    """Render a Nova Glint note using through-zero FM synthesis.

    Uses the golden-ratio carrier:modulator ratio (1:φ ≈ 1:1.618) to create
    an inharmonic bell-like shimmer spectrum with a strong fundamental.

    Args:
        freq: Fundamental frequency in Hz.
        duration: Note duration in seconds.
        wave_a: Carrier wavetable index (0 = sine).
        wave_b: Modulator wavetable index (6 = odd-harmonic stack).
        shape: A/B blend (0 = A only, 1 = B only).
        tzfm: TZFM routing ("A->B", "B->A", or "off").
        depth: TZFM depth in carrier cycles.
        ringmod: Ringmod blend (0–1).
        bitcrush: Bitcrush amount (0–1).
        ratio: Modulator:carrier frequency ratio.
        amp: Output amplitude (0–1).
        attack: Amplitude envelope attack (seconds).
        release: Amplitude envelope release (seconds).
        sample_rate: Audio sample rate.

    Returns:
        Mono audio array, float32, DC-removed, peak-normalized.
    """
    from sound.synthesis.tzfm import TZFMVoice, TZFMParams

    voice = TZFMVoice(sample_rate=int(sample_rate))

    params = TZFMParams(
        wave_a=wave_a,
        wave_b=wave_b,
        shape=shape,
        tzfm=tzfm,
        depth=depth,
        ringmod=ringmod,
        bitcrush=bitcrush,
        ratio=ratio,
    )

    audio = voice.render(freq, duration, params=params, amp=amp,
                         attack=attack, release=release)

    # DC removal
    audio = audio - np.mean(audio)

    # Peak normalize to 0.95
    peak = np.max(np.abs(audio))
    if peak > 0.0:
        audio = audio / peak * 0.95

    return audio.astype(np.float32)
