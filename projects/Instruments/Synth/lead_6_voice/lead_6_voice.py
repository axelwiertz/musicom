# -*- coding: utf-8 -*-
"""Lead 6 (voice) — musicom instrument constants.

GM85 "Lead 6 (voice)" is the formant/vocal lead patch — a synthetic voice-like
lead with vowel-formant character (aah/ooh/eeh sweep). Cousin of Synth Voice
(GM54), but lead-register + oriented as a monophonic solo voice rather than a
choir/pad. FluidR3 preset 85 renders clean.
"""

MIDI_PROGRAM = 85
GM_NAME = "Lead 6 (voice)"
STEM_LABEL = "Lead_6_voice"   # GM_PROGRAMS[85] -> "Lead 6 (voice)" sanitized

RANGE_MIN = 36      # C2 — sub bottom (formant lead thins below C2)
RANGE_MAX = 96      # C7 — top (above C7 the patch gets shrill)
SOLO_RANGE = (55, 84)   # G3-C6 — the vowel-formant solo band
SWEET_SPOT = (60, 84)   # C4-C6 — fullest formant character

ZONES = {
    "low": (36, 55),       # C2-G3 — dark "ooh" formant
    "mid_low": (56, 67),   # G3-G4 — "ah" body
    "mid_high": (68, 79),  # G4-G5 — the classic formant lead register
    "high": (80, 96),      # G5-C7 — thin "eeh" top
}

ARTICULATIONS = {
    "lead": (88, 1.0),     # solo voice line, vowel held
    "staccato": (70, 0.3), # clipped vowel stab
    "legato": (82, 1.0),   # seamless formant glide
    "accent": (92, 0.85),  # hard entrance
}

SYNTHESIS = "phase_mod"   # PhaseModSynth — FM/PM formant-lead model

FM_DEFAULTS = {
    "carrier_shape": "saw",
    "mod_shape": "sine",
    "mod_freq_ratio": 2.0,
    "mod_depth": 3.0,     # formant-ish PM depth
    "attack": 0.01,
    "release": 0.25,
    "sustain_level": 0.80,
}
SYNTHESIS_DEFAULTS = {"instrument": "lead_6_voice", **FM_DEFAULTS}

REVERB_TAIL = 1.8
EQ_BODY = (300, -2.0)
EQ_PRESENCE = (3000, 2.0)
EQ_AIR = (8000, 1.0)
PAN = 0.0


def midi_to_freq(midi: int) -> float:
    return 440.0 * 2.0 ** ((midi - 69) / 12.0)
