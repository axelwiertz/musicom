# -*- coding: utf-8 -*-
"""Synth Drum — musicom instrument constants.

GM118 "Synth Drum" is the pitched synthetic drum patch — an electronic
percussion voice (808/909-style synth tom/kick) playable across a melodic range,
NOT a GM drum-kit note. Pitched-instrument quirk: must use a melodic channel
(0-9) with program 118 — channel 9 would trigger the drum-kit map. FluidR3
preset 118 renders clean.
"""

MIDI_PROGRAM = 118
GM_NAME = "Synth Drum"
STEM_LABEL = "Synth_Drum"

RANGE_MIN = 36      # C2 — synth-drum sub
RANGE_MAX = 72      # C5 — top of the tunable synth-drum band
SOLO_RANGE = (36, 60)   # C2-C4 — the tunable drum band
SWEET_SPOT = (40, 60)   # E2-C4 — punchiest synth-drum zone

ZONES = {
    "sub": (36, 43),       # C2-G2 — sub thump
    "low": (44, 51),       # G#2-Eb3 — body
    "mid": (52, 60),       # E3-C4 — punchy tom zone
    "high": (61, 72),      # C#4-C5 — tight top
}

ARTICULATIONS = {
    "hit": (95, 0.8),      # the strike — punchy
    "accent": (100, 0.7),  # hard accent
    "ghost": (55, 0.3),    # ghost note
}

SYNTHESIS = "drum606"     # DrumSynth606 — synthetic drum voice

DRUM606_DEFAULTS = {
    "tone": 0.5,           # balanced pitch/body
    "decay": 0.6,          # short-ish punch
    "pitch": 1.0,
    "snap": 0.4,
}
SYNTHESIS_DEFAULTS = {"instrument": "synth_drum", **DRUM606_DEFAULTS}

REVERB_TAIL = 1.0
EQ_BODY = (200, -1.0)
EQ_PRESENCE = (4000, 2.0)
EQ_AIR = (9000, 0.5)
PAN = 0.0


def midi_to_freq(midi: int) -> float:
    return 440.0 * 2.0 ** ((midi - 69) / 12.0)
