# -*- coding: utf-8 -*-
"""Tinkle Bell — musicom instrument constants.

Companion to instrument.md. Import in compositions to get MIDI program,
range zones, articulations, and synthesis defaults in one place.

Synthesis note: the primary recommendation is ModalSynth
(sound/synthesis/modal.py) with the stock 'bell' preset. A tinkle bell is a
small handheld struck-metal idiophone — a damped-sinusoid resonator bank is
the exact physical model. The bell rings 0.5-1.5 s with a bright, high
fundamental and minimal lower-partial content, placing it in the high-pitched
bell family alongside glockenspiel and agogo but lighter and shorter. The
'bell' preset (inharmonic metal modes) models this well. Karplus-Strong is
the fallback (short plucked waveguide, loop_gain ~0.9950) for when a struck-
string approximation is needed.

Identity: GM112 = Tinkle Bell — the General MIDI 2 small bell patch. In
FluidR3_GM.sf2 it renders as a bright, short metallic ring, the sparkle
cousin of GM113 Agogo (paired cone bells) and GM10 Music Box (mechanical
tines). Tinkle Bell is a single bell (not paired), higher and brighter than
agogo, with a faster decay. It is NOT a sleigh bell rattle — it is a single
pitched bell tone per note, usable for melodic accent, ornament, and
high-register colour.
"""

MIDI_PROGRAM = 112
GM_NAME = "Tinkle Bell"
# RenderPipeline stem label: GM_PROGRAMS[112] = "Tinkle Bell" -> stem file
# trackXX_Tinkle_Bell.wav (matches exactly, no quirk; FluidR3 preset 112 =
# "Tinker Bell" — SF2 spells it "Tinker" vs GM "Tinkle", cosmetic only,
# no routing impact — labels match pipeline GM_PROGRAMS exactly)
STEM_LABEL = "Tinkle_Bell"

# MIDI ranges (sounding pitch; the GM tinkle bell patch is pitched — every
# note plays a bell tone, usable melodically in the high register)
RANGE_MIN = 55      # G3 — low-end floor; below G3 the patch loses pitch centre
RANGE_MAX = 96      # C7 — high ceiling; the GM patch plays higher but the
                    #   bell thins to a faint tick above C7
SOLO_RANGE = (72, 84)   # C5–C6 — the bell's clearest ring, brightest tone
SWEET_SPOT = (74, 82)   # D5–A5 — fullest sparkle: high bell fundamental
                        #   with the richest upper partial shimmer

# Register zones
ZONES = {
    "low": (55, 69),     # G3–A4 — large-ish bell in the lower patch: rounder,
                         #   slower decay, less sparkle
    "mid": (70, 79),     # A#4–G5 — the core melodic bell: bright, full ring,
                         #   the idiomatic register for ornaments
    "high": (80, 96),    # G#5–C7 — tiny high bell: thin bright tick, fast
                         #   decay, the sparkle register (glockenspiel territory)
}

# Articulation defaults (velocity, duration_factor). Tinkle Bell is a single
# struck bell — one note at a time; no roll possible (no two bells to
# alternate), only single strokes.
ARTICULATIONS = {
    "open": (88, 0.8),        # full free ring — the bell's natural sustain,
                              #   use for melodic notes, accents
    "damped": (60, 0.15),     # hand-muted — quick choked ring, dry click,
                              #   use for staccato ornaments
    "accent": (104, 0.7),     # hard strike — brightest sparkle, cuts through
                              #   a mix, use for downbeat hits
    "ghost": (40, 0.10),      # barely-there tick — ghost note, fills space
                              #   without ringing
    "rim": (84, 0.08),        # edge strike — thin metallic ping, sharpest
                              #   attack, no body
}

# Synthesis engine recommendation
SYNTHESIS = "modal"       # sound/synthesis/modal.py ModalSynth
MODAL_PRESET = "bell"     # stock inharmonic metal-bar preset — closest
                          #   physical approximation for a struck bell

# Karplus-Strong fallback (plucked waveguide)
KARPLUS_DEFAULTS = {
    "loop_gain": 0.9950,    # moderate-high damping — short bell ring ~0.5-1.5s;
                            #   between kalimba 0.9940 (metal tine) and banjo
                            #   0.9960 (head snap); shorter than sitar 0.9975
    "width": 0.30,          # narrow stereo spread — intimate sparkle
    "role": "accent",
}

# Production defaults
REVERB_TAIL = 1.4       # seconds, small room — short ring, keep the bell
                        #   attack dry and present
EQ_BODY = (600, -1.5)   # peaking cut Hz, dB — tame mid-body resonance; the
                        #   bell has almost no body, but the SF2 patch may
                        #   add a padded low-mid
EQ_PRESENCE = (4000, 2.0)  # peaking boost Hz, dB — brighten the bell's
                           #   metallic ring, bring out the sparkle
EQ_AIR = (9000, 1.5)    # highshelf Hz, dB — subtle air; high bells already
                        #   bright, a gentle lift keeps them clear
PAN = 0.0               # centre for solo; +0.10-0.25 for stereo sparkle
                        #   spread in an ornament layer


def midi_to_freq(midi: int) -> float:
    """Standard MIDI to Hz conversion."""
    return 440.0 * 2.0 ** ((midi - 69) / 12.0)