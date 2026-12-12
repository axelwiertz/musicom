# -*- coding: utf-8 -*-
"""Lead 7 (fifths) — musicom instrument constants.

GM86 "Lead 7 (fifths)" is the parallel-fifth lead patch — a monophonic lead
that plays the note PLUS a parallel fifth above (medieval organum / power-chord
lead). Distinct from the other synth leads: the fifths stacking is the whole
identity. FluidR3 preset 86 renders clean.
"""

MIDI_PROGRAM = 86
GM_NAME = "Lead 7 (fifths)"
STEM_LABEL = "Lead_7_fifths"

RANGE_MIN = 36      # C2
RANGE_MAX = 96      # C7 (power-chord lead thins above C6)
SOLO_RANGE = (48, 79)   # C3-G5 — the stacked-fifth solo band
SWEET_SPOT = (55, 79)   # G3-G5 — fullest fifths character

ZONES = {
    "low": (36, 55),       # C2-G3 — dark power-fifth
    "mid_low": (56, 67),   # G3-G4 — body
    "mid_high": (68, 79),  # G4-G5 — classic fifth-stack lead
    "high": (80, 96),      # G5-C7 — shrill top
}

ARTICULATIONS = {
    "lead": (88, 1.0),     # held fifth stack
    "staccato": (72, 0.3),
    "legato": (82, 1.0),
    "accent": (92, 0.85),  # power-chord stab
}

SYNTHESIS = "polysynth"   # Polysynth — fifth = osc2 detuned +7 semitones

POLYSYNTH_DEFAULTS = {
    "osc1_waveform": "saw",
    "osc2_waveform": "saw",
    "osc2_detune_cents": 700.0,   # +7 semitones = the parallel FIFTH
    "osc2_level": 0.8,
    "filter_cutoff": 3200.0,
    "filter_resonance": 0.2,
    "env_attack": 0.01,
    "env_decay": 0.15,
    "env_sustain": 0.85,
    "env_release": 0.25,
    "unison_voices": 1,
    "filter_env_amount": 0.1,
}
SYNTHESIS_DEFAULTS = {"instrument": "lead_7_fifths", **POLYSYNTH_DEFAULTS}

REVERB_TAIL = 1.5
EQ_BODY = (250, -2.0)
EQ_PRESENCE = (2800, 2.5)
EQ_AIR = (7500, 1.0)
PAN = 0.0


def midi_to_freq(midi: int) -> float:
    return 440.0 * 2.0 ** ((midi - 69) / 12.0)
