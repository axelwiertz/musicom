# -*- coding: utf-8 -*-
"""Lead 8 (bass + lead) — musicom instrument constants.

GM87 "Lead 8 (bass + lead)" is the layered bass+lead patch — a single patch
that stacks a synth-lead range with a bass foundation, so one voice covers the
whole register. Used for monophonic synth lines that drop into the bass octave.
FluidR3 preset 87 renders clean.
"""

MIDI_PROGRAM = 87
GM_NAME = "Lead 8 (bass + lead)"
STEM_LABEL = "Lead_8_bass_+_lead"   # QUIRK: '+' survives sanitization (only
                                    # space/_parens/slash are mapped)

RANGE_MIN = 24      # C1 — bass + lead spans the full register
RANGE_MAX = 96      # C7
SOLO_RANGE = (36, 84)   # C2-C6 — the combined bass+lead band
SWEET_SPOT = (48, 72)   # C3-C5 — where the two layers balance

ZONES = {
    "bass": (24, 47),       # C1-B2 — the bass layer foundation
    "low_mid": (48, 59),    # C3-B3 — transition
    "lead": (60, 84),       # C4-C6 — the lead layer
    "top": (85, 96),        # C6-C7 — shrill top
}

ARTICULATIONS = {
    "lead": (88, 1.0),
    "bass": (90, 0.9),      # bass foundation
    "staccato": (72, 0.3),
    "legato": (82, 1.0),
    "accent": (92, 0.85),
}

SYNTHESIS = "polysynth"   # Polysynth — layered bass + lead osc stack

POLYSYNTH_DEFAULTS = {
    "osc1_waveform": "saw",       # lead layer
    "osc2_waveform": "square",    # bass layer (sub)
    "osc2_detune_cents": -1200.0, # -1 octave = the BASS layer
    "osc2_level": 0.6,
    "filter_cutoff": 2400.0,
    "filter_resonance": 0.3,
    "env_attack": 0.01,
    "env_decay": 0.15,
    "env_sustain": 0.85,
    "env_release": 0.25,
    "unison_voices": 1,
    "filter_env_amount": 0.15,
}
SYNTHESIS_DEFAULTS = {"instrument": "lead_8_bass_lead", **POLYSYNTH_DEFAULTS}

REVERB_TAIL = 1.6
EQ_BODY = (250, -2.0)
EQ_PRESENCE = (3000, 2.0)
EQ_AIR = (8000, 1.0)
PAN = 0.0


def midi_to_freq(midi: int) -> float:
    return 440.0 * 2.0 ** ((midi - 69) / 12.0)
