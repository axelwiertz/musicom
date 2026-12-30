# -*- coding: utf-8 -*-
"""Svaram — physically-modeled Tibetan singing bowl (musicom instrument constants).

Companion to instrument.md. Import in compositions to get MIDI program,
range zones, articulations, and synthesis defaults in one place.

Identity: A thick-walled bronze standing bell idiophone, played by striking
the rim with a padded mallet or circling the rim with a wood wand (rim
rubbing). The bowl's timbre is defined by its strongly inharmonic partial
structure (free-free bar ratios 1:2.76:5.40:8.93:...), a very long
sustained ring (8–20+ seconds), beating from near-degenerate mode pairs,
and a "shimmering" upper partial cloud that slowly evolves over the decay.

GM has NO dedicated singing-bowl patch. The stand-in program 96 (GM FX
"Glass Harmonica") is used ONLY for MIDI export identification; the actual
audio always comes from the StruckBar synthesis engine, never the soundfont.

Synthesis engine: StruckBar (sound/synthesis/struck_bar.py) with
material='metal', very low decay (0.08 → effective rates 0.4–1.28 for
10+ second ring), high detune (25 cents → natural beating from
near-degenerate mode pairs), and full 12-mode spectrum for rich shimmer.
"""

import numpy as np

MIDI_PROGRAM = 96           # GM stand-in: Glass Harmonica (FX slot; real audio = StruckBar)
GM_NAME = "Svaram"
# RenderPipeline stem label — overwritten for engine routing.
# No FluidR3 preset at 96 relevant here — audio comes from synthesis.
STEM_LABEL = "Svaram"

# MIDI ranges (sounding pitch; singing bowls span bass to mid-treble)
RANGE_MIN = 36       # C2 — sub-bottom (below C2 the bowl mode density is too sparse)
RANGE_MAX = 96       # C7 — top (above C7 the bowl is too small to sustain)
SOLO_RANGE = (48, 84)    # C3–C6 — solo focus: the clearest bowl ring
SWEET_SPOT = (55, 79)    # G3–G5 — fullest bowl shimmer, richest partials

# Register zones
ZONES = {
    "low":      (36, 47),   # C2–B2, bass register — dark bowl thrum, sub-aqueous bloom
    "mid_low":  (48, 59),   # C3–B3, lower middle — warm bowl hum, rich fundamental
    "mid_high": (60, 79),   # C4–G5, upper middle — the classic singing bowl register
    "high":     (80, 96),   # G#5–C7, shimmer top — bowl sparkle, bell-like chime
}

# Articulation defaults (velocity, duration_factor)
# Singing bowl articulations model mallet-on-bowl and rim-rubbing gestures:
# padded mallet, wood wand, edge strike, rim circle.
ARTICULATIONS = {
    "legato":       (72, 1.0),    # medium mallet, full ring — the default
    "strike":       (85, 0.95),   # firm mallet attack — brighter onset, focused tone
    "muted":        (48, 0.30),   # damped bowl (hand on rim) — thuddy, dark attack
    "accent":       (92, 0.90),   # strong downbeat entrance — bright bowl percussion
    "swell":        (60, 1.40),   # soft mallet, let ring — bloom from quiet to full
    "rim_circle":   (68, 1.60),   # continuous rim rubbing — sustained singing tone
    "edge":         (78, 0.50),   # strike near rim edge — emphasises upper partials
    "dead_stroke":  (44, 0.15),   # bowl pressed into resonance bed — dry woody thump
    "roll":         (66, 0.06),   # rapid alternating mallet — tremolo shimmer
}

# Synthesis engine: StruckBar — free-free bar physical model.
# The 'metal' material gives the characteristic inharmonic ratios with
# bronze's low internal damping, creating long, clean, evolving decays.
# High detune creates near-degenerate mode pairs → beating/pulsing.
SYNTHESIS = "struck_bar"

# StruckBar defaults for the Svaram singing bowl voice.
STRUCK_BAR_DEFAULTS = {
    "material": "metal",
    "decay": 0.08,          # VERY LOW overall decay multiplier — the singing bowl
                            # rings for 10+ seconds. With metal decay_profile
                            # base 5–16, effective rates are 0.4–1.28.
    "detune": 25.0,         # HIGH random detune per mode — creates near-degenerate
                            # mode pairs that beat/pulse (the bowl's "shimmer")
    "num_modes": 12,        # use all 12 inharmonic partials for rich spectrum
}

SYNTHESIS_DEFAULTS = {
    "instrument": "svaram",
    "sample_rate": 44100,
    **STRUCK_BAR_DEFAULTS,
}

# Production defaults — the singing bowl needs a resonant space
REVERB_TAIL = 3.6        # seconds — long hall: the bowl's 10+ second ring
                         # needs the longest tail in the percussion set;
                         # longer than timpani 2.2, vibraphone 2.6,
                         # crystal marimba 2.4
EQ_BODY = (280, -2.5)   # peaking cut Hz, dB — reduce low-mid buildup from
                         # the bowl's dense lower-mode cluster; bronze bowls
                         # accumulate warmth at 200–400 Hz
EQ_PRESENCE = (3200, 3.0)  # peaking boost Hz, dB — the "bowl shimmer" band:
                           # the bright partial glow that makes the singing
                           # bowl cut through a mix without harshness
EQ_AIR = (8000, 2.5)    # highshelf Hz, dB — bowl sparkle air; the upper
                        # partials that create the evolving shimmer
PAN = 0.0                 # centre — the bowl sits centred in the stereo field


def midi_to_freq(midi: int) -> float:
    """Standard MIDI to Hz conversion (A4 = 440 Hz, A4 = MIDI 69)."""
    return 440.0 * 2.0 ** ((midi - 69) / 12.0)


def render_note(
    freq: float,
    duration: float,
    material: str = "metal",
    decay: float = 0.08,
    detune: float = 25.0,
    num_modes: int = 12,
    sample_rate: int = 44100,
) -> np.ndarray:
    """Render a Svaram (singing bowl) note using StruckBar synthesis.

    The StruckBar engine models a free-free metal bar with inharmonic
    partials at ratios 1:2.76:5.40:8.93:13.34:... — closely matching a
    struck bronze bowl's inharmonic spectrum.  Very low decay gives the
    characteristic 10+ second ring.  High detune creates near-degenerate
    mode pairs that beat/pulse, the bowl's namesake "shimmer".

    Args:
        freq: Fundamental frequency in Hz.
        duration: Note duration in seconds (recommend 4–8 s for full ring).
        material: Bar material ('metal', 'wood', 'glass', 'synthetic').
        decay: Overall decay multiplier (lower = longer ring; 0.08 → ~10+ s).
        detune: Random detune spread per mode in cents (higher = more beating).
        num_modes: Number of inharmonic partials to use (max 12).
        sample_rate: Audio sample rate.

    Returns:
        Mono audio array, float32, DC-removed, peak-normalized to 0.95.
    """
    from sound.synthesis.struck_bar import StruckBar

    voice = StruckBar(sample_rate=int(sample_rate))
    audio = voice.render(
        frequency=freq,
        duration=duration,
        material=material,
        decay=decay,
        detune=detune,
        velocity=0.95,
        num_modes=num_modes,
    )

    # DC removal
    audio = audio - np.mean(audio)

    # Gentle fade-out on last 10% to prevent click
    n = len(audio)
    fade_len = int(n * 0.10)
    if fade_len > 0:
        fade = np.linspace(1.0, 0.001, fade_len) ** 0.5
        audio[-fade_len:] *= fade

    # Peak normalize to 0.95
    peak = np.max(np.abs(audio))
    if peak > 0.0:
        audio = audio / peak * 0.95

    return audio.astype(np.float32)
