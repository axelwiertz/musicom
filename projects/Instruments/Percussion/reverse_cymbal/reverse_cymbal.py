# -*- coding: utf-8 -*-
"""Reverse Cymbal — musicom instrument constants.

GM119 "Reverse Cymbal" is the reversed-cymbal swell patch — a cymbal crash
played BACKWARDS so the amplitude ramps UP into a climax (the classic riser
transition effect). NOT a pitched melodic voice — it's a one-shot swell used
for build-ups. FluidR3 preset 119 renders the reversed swell. Pitched quirk:
use a melodic channel (0-9) with program 119; the reverse envelope is baked
into the patch.
"""

MIDI_PROGRAM = 119
GM_NAME = "Reverse Cymbal"
STEM_LABEL = "Reverse_Cymbal"

RANGE_MIN = 36      # C2
RANGE_MAX = 84      # C6 — cymbal swell band
SOLO_RANGE = (48, 72)   # C3-C5 — the idiomatic riser band
SWEET_SPOT = (55, 72)   # G3-C5

ZONES = {
    "low": (36, 47),       # C2-B2 — dark swell bottom
    "mid": (48, 60),       # C3-C4 — the riser core
    "high": (61, 84),      # C#4-C6 — bright swell top
}

ARTICULATIONS = {
    "swell": (85, 1.0),    # THE reverse ramp — climax build
    "hit": (90, 1.2),      # longer swell
    "long": (80, 1.6),     # extra-long riser (whole-bar build)
}

SYNTHESIS = "modal"       # ModalSynth metallic bank — cymbal-like partials
MODAL_PRESET = "bell"     # closest stock metallic bank (reverse env is a
                          # production/articulation concern, patch handles it)

REVERB_TAIL = 2.5
EQ_BODY = (300, -3.0)
EQ_PRESENCE = (6000, 2.5)
EQ_AIR = (10000, 2.0)
PAN = 0.0


def midi_to_freq(midi: int) -> float:
    return 440.0 * 2.0 ** ((midi - 69) / 12.0)
