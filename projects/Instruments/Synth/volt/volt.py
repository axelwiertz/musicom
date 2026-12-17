# -*- coding: utf-8 -*-
"""Volt — singing Tesla coil / plasma arc instrument.

A physical-electronic hybrid: models the sound of a high-voltage Tesla coil
arc through air. The ionized plasma channel creates a piercing, glassy tone
with chaotic amplitude modulation and harmonic-rich overtones. Through-zero
FM (TZFM) captures the phase-reversal chaos of the electrical arc.

GM stand-in: program 100 (FX 1 [rain]) — a GM FX slot, never used as a real
instrument. The actual audio always comes from the TZFM synthesis engine,
never FluidSynth.
"""

from sound.synthesis.tzfm import TZFMParams

MIDI_PROGRAM = 100          # GM stand-in: FX 1 (rain) — free FX slot
GM_NAME = "Volt Arc"        # Human-readable name
STEM_LABEL = "Volt_Arc"     # Stem-file label for RenderPipeline

# Range: C3 (48) to C7 (96) — the plasma arc sounds across 4 octaves
RANGE_MIN = 48
RANGE_MAX = 96

# Solo range: where the arc cuts through a mix best
SOLO_RANGE = (60, 84)       # C4–C6

# Sweet spot: the brightest, most articulate zone
SWEET_SPOT = (64, 79)       # E4–G5

ZONES = {
    "low":   (48, 60),      # C3–C4: thick, grumbly arc
    "mid":   (60, 79),      # C4–G5: sweet spot, bright and articulate
    "high":  (79, 96),      # G5–C7: piercing, glassy top
}

# Articulations: TZFM parameter presets
# (wave_a, wave_b, shape, tzfm, depth, ratio, ringmod, bitcrush)
ARTICULATIONS = {
    "arc":      dict(wave_a=1, wave_b=0, shape=0.3, tzfm="A->B",
                     depth=2.5, ratio=2.5, ringmod=0.15, bitcrush=0.05,
                     attack=0.002, release=0.10,
                     desc="Bright sustained arc — the default plasma tone"),
    "spark":    dict(wave_a=0, wave_b=4, shape=0.5, tzfm="A->B",
                     depth=3.5, ratio=3.0, ringmod=0.30, bitcrush=0.15,
                     attack=0.001, release=0.05,
                     desc="Short crackling spark — fast attack, high ringmod"),
    "glow":     dict(wave_a=5, wave_b=1, shape=0.2, tzfm="B->A",
                     depth=1.5, ratio=1.0, ringmod=0.05, bitcrush=0.02,
                     attack=0.010, release=0.20,
                     desc="Warm glow discharge — lower depth, more sine"),
    "scream":   dict(wave_a=3, wave_b=2, shape=0.7, tzfm="A->B",
                     depth=5.0, ratio=4.0, ringmod=0.40, bitcrush=0.20,
                     attack=0.001, release=0.30,
                     desc="Piercing high-voltage scream — extreme depth + ratio"),
    "pulse":    dict(wave_a=2, wave_b=0, shape=0.4, tzfm="B->A",
                     depth=1.8, ratio=0.5, ringmod=0.10, bitcrush=0.08,
                     attack=0.003, release=0.04,
                     desc="Pulsed discharge — sub-harmonic ratio for pulsing feel"),
}

# Synthesis engine
SYNTHESIS = "tzfm"            # sound/synthesis/tzfm.py TZFMVoice

# TZFM defaults for the Volt instrument
TZFM_DEFAULTS = {
    "wave_a": 1,              # saw up — edgy plasma
    "wave_b": 0,              # sine — clean carrier
    "shape": 0.3,             # mostly A with slight B blend
    "tzfm": "A->B",           # saw modulates sine (through-zero)
    "depth": 2.5,             # strong modulation → chaotic phase reversals
    "ratio": 2.5,             # inharmonic ratio → arc-like inharmonicity
    "ringmod": 0.15,          # subtle metallic edge
    "bitcrush": 0.05,         # slight digital sizzle
    "crush_bits": 8,
}

# Synthesis defaults dict used by instrument_registry
SYNTHESIS_DEFAULTS = {
    "instrument": "volt",
    "sample_rate": 44100,
    "amp": 0.8,
    "attack": 0.002,
    "release": 0.10,
}

# Production defaults
REVERB_TAIL = 1.8             # medium tail — arc ambience
EQ_BODY = (300, -1.5)        # cut Hz, dB — reduce mud in the low arc
EQ_PRESENCE = (3200, 2.5)    # boost Hz, dB — bring out the glassy arc ring
EQ_AIR = (7500, 3.0)         # highshelf Hz, dB — the sizzling top end
PAN = 0.0                    # centre

# GM stand-in info (for MIDI export only)
GM_PROGRAM = 100
GM_PROGRAM_NAME = "FX 1 (rain)"


def midi_to_freq(midi: int) -> float:
    """Standard MIDI to Hz conversion (A4 = 440 Hz)."""
    return 440.0 * 2.0 ** ((midi - 69) / 12.0)