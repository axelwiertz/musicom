# -*- coding: utf-8 -*-
"""Crystal Marimba — struck glass-bar idiophone (musicom instrument constants).

Companion to instrument.md. Import in compositions to get MIDI program,
range zones, articulations, and synthesis defaults in one place.

Identity: A struck idiophone whose bars are made of glass rather than
rosewood or metal. Suspended at nodal points like a marimba, the bars are
struck with soft or medium mallets, producing a bright, crystalline,
bell-like tone with fast attack and long, shimmering glassy sustain. The
timbre is dominated by the inharmonic free-free bar partial ratios
(1 : 2.76 : 5.40 : 8.93 : 13.35 : ...) — the same physics as a
glockenspiel bar or a chime — but the extremely low internal damping of
glass gives each partial an unusually long and clean decay, creating a
luminous, slowly-evolving spectral glow.

GM has NO dedicated glass-bar percussion patch. The stand-in program 125
(GM SFX "Bird Tweet") is used ONLY for MIDI export identification; the
actual audio always comes from the StruckBar synthesis engine, never the
soundfont.

Synthesis engine: StruckBar (sound/synthesis/struck_bar.py) with
material='glass', decay=4.0 (moderate — glass rings longer than wood but
shorter than a large bell), detune=3.0 cents (natural warmth from
non-identical bar geometries).
"""

MIDI_PROGRAM = 125
GM_NAME = "Crystal Marimba"
# RenderPipeline stem label: GM_PROGRAMS[125] = "Bird Tweet" (GM2 SFX) —
# the real label is overwritten by this constant for stem naming.
# No FluidR3 preset at 125 (it's an SFX slot) — audio comes from synthesis.
STEM_LABEL = "Crystal_Marimba"

# MIDI ranges (sounding pitch; extended for compositional flexibility)
RANGE_MIN = 48       # C3 — bottom (below C3 the glass bar is too long/fragile)
RANGE_MAX = 96       # C7 — top (above C7 the bar is too small to resonate)
SOLO_RANGE = (60, 88)    # C4–E6 — solo focus: the clearest glassy ring
SWEET_SPOT = (65, 84)    # F4–C6 — fullest crystalline shimmer, richest partials

# Register zones
ZONES = {
    "low": (48, 59),      # C3–B3, bass register — dark glass thrum, sub-aqueous bloom
    "mid_low": (60, 71),  # C4–B4, lower middle — warm glass hum, rich fundamental
    "mid_high": (72, 83), # C5–B5, upper middle — the classic crystal singing register
    "high": (84, 96),     # C6–C7, shimmer top — glass sparkle, bell-like chime
}

# Articulation defaults (velocity, duration_factor)
# Crystal marimba articulations model mallet-on-glass gestures:
# soft yarn mallet, hard plastic mallet, roll, damped.
ARTICULATIONS = {
    "legato":     (72, 1.0),    # medium mallet, full ring — the default
    "strike":     (82, 0.95),   # firm mallet attack — brighter onset, focused tone
    "staccato":   (60, 0.20),   # quick strike with immediate damp — short glass chirp
    "accent":     (92, 0.85),   # strong downbeat entrance — bright glass percussion
    "roll":       (68, 0.08),   # rapid alternating mallet — tremolo shimmer
    "muted":      (48, 0.30),   # damped bar (hand on glass) — thuddy, dark attack
    "swell":      (58, 1.25),   # soft mallet, let ring — bloom from quiet to full
    "harmonics":  (76, 1.0),    # edge strike at nodal point — emphasises upper partials
    "dead_stroke": (44, 0.12),  # bar pressed into resonance bed — dry woody thump
}

# Synthesis engine: StruckBar — free-free bar physical model.
# The 'glass' material gives the characteristic inharmonic ratios with
# glass's low internal damping, creating long, clean, evolving decays.
SYNTHESIS = "struck_bar"

# StruckBar defaults for the crystal marimba voice.
# material='glass' uses the glass amp_profile (bright, high-mode energy)
# and decay_profile (slow decays for all modes).
STRUCK_BAR_DEFAULTS = {
    "material": "glass",
    "decay": 4.0,           # moderate overall decay multiplier
                            # (glass decay_profile base: 6–17, so
                            # effective rates: 24–68 — fast enough for
                            # a struck bar to not ring forever)
    "detune": 3.0,          # cents of random detune per mode — natural warmth
    "num_modes": 10,        # use 10 inharmonic partials for rich spectrum
}

SYNTHESIS_DEFAULTS = {
    "instrument": "crystal_marimba",
    "sample_rate": 44100,
    **STRUCK_BAR_DEFAULTS,
}

# Production defaults
REVERB_TAIL = 2.4        # seconds — medium hall: the glass bars need some
                         # space to bloom, but not as much as vibraphone (2.6)
                         # or glass harmonica (2.8); the bar's own ring is
                         # already long
EQ_BODY = (450, -2.0)    # peaking cut Hz, dB — reduce low-mid boxiness from
                         # the glass bar's lower modes; glass accumulates
                         # warmth at 350–550 Hz
EQ_PRESENCE = (3600, 3.5)  # peaking boost Hz, dB — the "crystal shimmer"
                           # band: the bright partial glow that makes glass
                           # percussion cut through a mix
EQ_AIR = (9000, 2.5)     # highshelf Hz, dB — glass sparkle air; more than
                          # glass harmonica (8500 Hz) because struck glass
                          # has more high-frequency energy than rubbed glass
PAN = 0.0                 # centre — the crystal marimba sits centred in the
                          # stereo field, a clear percussive voice


def midi_to_freq(midi: int) -> float:
    """Standard MIDI to Hz conversion (A4 = 440 Hz, A4 = MIDI 69)."""
    return 440.0 * 2.0 ** ((midi - 69) / 12.0)
