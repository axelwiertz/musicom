# -*- coding: utf-8 -*-
"""Slap Bass 2 (GM37) — musicom instrument constants.

GM37 = Slap Bass 2, the rounder/warmer funk bass voice: the thumb-slap +
finger-pop technique on the electric bass guitar (the "Pop Bass" patch).
Companion to Slap Bass 1 (GM36) — same instrument, rounder voicing: less
aggressive fretboard clack, warmer fundamental, more prominent pop octave.
FluidR3 preset 37 = "Pop Bass" (nickname for the GM spec "Slap Bass 2").

Same instrument as Electric Bass (finger) GM33 — same body/strings/pickups,
DIFFERENT performance technique (high action + aggressive right hand).
GM36 "Slap Bass 1" is the brighter/aggressive sibling.

Reference range for the standard 4-string (E1–G4, tuned E1 A1 D2 G2):
MIDI 28–67; 5-string adds low B0 (23). The GM patch (FluidR3 preset 37)
plays 21–84 — hard ceiling at C6 (84), silent at 86+.

Companion to instrument.md. Import in compositions to get MIDI program,
range zones, articulations, and synthesis defaults in one place.
"""

MIDI_PROGRAM = 37
GM_NAME = "Slap Bass 2"
# RenderPipeline stem label: GM_PROGRAMS[37] = "Slap Bass 2" -> sanitized
# trackXX_Slap_Bass_2.wav. FluidR3 preset 37 = "Pop Bass" (SF2 uses the
# performance nickname — cosmetic only, no routing impact).
STEM_LABEL = "Slap_Bass_2"

# MIDI ranges (sounding pitch, non-transposing)
RANGE_MIN = 24       # C1 — 5-string low B0 (23) sits one semitone below;
                     #   writing floor (the patch plays 21+ but A0–B0 is
                     #   sub-bass rumble below the real 4-string instrument)
RANGE_MAX = 84       # C6 — HARD patch ceiling (same as Slap Bass 1;
                     #   empirical sweep confirms audible at 84, SILENT at 86+)
SOLO_RANGE = (36, 60)   # C2–C4 — the slap/pop pocket where both the thumb
                        #   thump and the popped harmonics speak cleanly
SWEET_SPOT = (33, 55)   # A1–G3 — the money zone: E/A/D strings where the
                        #   thumb slap lives (funk/disco/r&b groove pocket)

# Register zones
ZONES = {
    "sub": (24, 35),     # C1–E2 — open-string/pedal zone: low thumb thump,
                         #   felt more than heard, single notes only
    "slap_zone": (36, 55),  # C2–G3 — PRIMARY register: thumb slaps on
                            #   E/A/D strings, the funk 16th-note groove
    "pop_zone": (56, 72),   # G3–C5 — popped harmonics on D/G strings:
                            #   bright snap, octave pops, solo fills
    "high": (73, 84),       # C#5–C6 — thin treble, exposed fills only
                            #   (patch ceiling at 84)
}

# Articulation defaults (velocity, duration_factor)
# Slap bass vocabulary: the percussive funk lexicon — slap, pop, ghost.
# Slap Bass 2 is rounder than Slap Bass 1 — pops are more prominent,
# slaps are less aggressive.
ARTICULATIONS = {
    "slap": (88, 0.32),      # thumb slap — rounder thump than Slap Bass 1's
                             #   92: less clack, more pocket
    "pop": (94, 0.28),       # finger pop — THE signature: popped harmonics
                             #   are the primary attack voice of this patch
    "finger": (74, 0.90),    # normal fingerstyle pluck — connecting notes
    "ghost": (38, 0.15),     # dead-note left-hand damp — groove filler
    "hammer_on": (66, 0.60), # left-hand hammer — connected 16th run
    "pull_off": (66, 0.50),  # left-hand pull-off — descending 16th run
    "staccato": (70, 0.25),  # tight damped pluck — dry, cutting
    "accent": (96, 0.38),    # emphatic downbeat slap — the "1" lands hard
}

# Synthesis engine recommendation
SYNTHESIS = "karplus"    # sound/synthesis/karplus_strong.py (SP-011)
                         # A plucked string waveguide IS the physical model:
                         # the loop low-pass IS the pickup/body voicing.
KARPLUS_DEFAULTS = {
    "loop_gain": 0.9965,   # MODERATE ring — between Slap Bass 1's tight
                           #   0.9955 and electric bass's 0.9970: the rounder
                           #   slap voice sustains a bit more than the
                           #   aggressive sibling (0.5–1.5 s)
    "lowpass_hz": 5200.0,  # SLIGHTLY DARKER than Slap Bass 1's 5500: less
                           #   fretboard clack, warmer pop voice
    "width": 0.35,          # moderate spread — DI bass is mono-ish
    "excitation": "slap",  # hard strike excitation — the thumb knuckle
    "noise_component": 0.03,  # less clack than Slap Bass 1's 0.05 — the
                              #   rounder sibling dials back the smack
    "role": "bass",
}

# PhaseModSynth is the secondary (bright plucked-FM approximation).
FM_DEFAULTS = {
    "carrier_shape": "sine",
    "mod_shape": "sine",
    "mod_freq_ratio": 2.0,   # the pop's octave-ish snap partial
    "mod_depth": 2.0,        # shallower than Slap Bass 1's 2.2 — rounder pop
    "attack": 0.005,         # slightly softer pluck than Slap Bass 1's 0.003
    "release": 0.15,
}

# ModalSynth is a weak fallback only (harmonic stack, no string physics)
MODAL_PRESET = "string"

# Production defaults
REVERB_TAIL = 1.3        # seconds, tight room — rounder than Slap Bass 1's
                         #   1.2: the warmer pop voice benefits from a touch
                         #   more ambience (between slap 1.2 and electric 1.4)
EQ_BODY = (250, -2.0)    # peaking cut Hz, dB — less aggressive than Slap
                         #   Bass 1's -2.5: the rounder thump doesn't need
                         #   as much low-mid clearing
EQ_PRESENCE = (2800, 2.5)  # peaking boost Hz, dB — less snap than Slap
                           #   Bass 1's +3.0: the pocket-oriented voice
                           #   doesn't need to cut as hard
EQ_AIR = (8000, 1.0)     # highshelf Hz, dB — less shimmer than Slap Bass 1's
                         #   +1.5: rounder voice, less top-end sizzle
PAN = 0.0                # center — bass is universally mono/centered


def midi_to_freq(midi: int) -> float:
    """Standard MIDI to Hz conversion."""
    return 440.0 * 2.0 ** ((midi - 69) / 12.0)