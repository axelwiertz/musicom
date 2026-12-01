# -*- coding: utf-8 -*-
"""Synth Brass 2 — musicom instrument constants.

GM63 = "Synth Brass 2" (GM1 spec; Roland GS "Synth Brass 2", Yamaha XG
"SynthBrass2"). The softer/darker analog synth brass sibling of GM62 Synth
Brass 1: a detuned saw stack through a lower-cutoff filter with less resonance
and a slower attack envelope — the mellow/smooth brass voice of 80s ballad pads
and film-score beds (Roland JX-8P / Juno-106 "Brass 2" patch — the "JP8 brass"
sound, Huey Lewis "The Power of Love" brass swell/pad).

Distinct from GM62 Synth Brass 1 (the aggressive stab voice): GM63 is rounder,
warmer, and more blendable — the pad face of the synth-brass pair. Polyphonic:
sustained chords, brass-pad beds and smooth unison leads all idiomatic.

Companion to instrument.md. Import in compositions to get MIDI program,
range zones, articulations, and synthesis defaults in one place.
"""

MIDI_PROGRAM = 63
GM_NAME = "Synth Brass 2"
# RenderPipeline stem label: GM_PROGRAMS[63] = "Synth Brass 2" -> sanitized
# trackXX_Synth_Brass_2.wav (FluidR3 preset 63 = "Synth Brass 2" — match)
STEM_LABEL = "Synth_Brass_2"

# MIDI ranges (sounding pitch, non-transposing; GM synth patch plays the
# full keyboard — empirical FluidR3 sweep 24–108 all audible, no gaps;
# the band below is the idiomatic WRITING register)
RANGE_MIN = 36       # C2 — pad floor (below C2 the saw stack is mud)
RANGE_MAX = 96       # C7 — top (above C7 the patch thins to a squeak)
SOLO_RANGE = (48, 84)   # C3–C6 — solo/lead pad zone: the swell heart
SWEET_SPOT = (55, 79)   # G3–G5 — round zone: smooth brass swells, pad
                        #   chords, warm unison leads

# Register zones
ZONES = {
    "low": (36, 55),      # C2–G3 — pad root zone: sustained chord bottoms,
                         #   warm beds (mud below C2)
    "mid": (56, 71),      # B3–C5 — workhorse band: pad chords, swell
                         #   figures, ensemble body
    "high": (72, 84),     # C5–C6 — lead/swell top: round brass swells,
                         #   smooth top line
    "top_extension": (85, 96),  # C6–C7 — thin sparkle swells, risers
}

# Articulation defaults (velocity, duration_factor)
# The signature articulation is the SWELL: slower gate than GM62, the
# mellow brass voice. Stabs are rounder and less cutting.
ARTICULATIONS = {
    "swell": (72, 1.2),     # THE signature — slower attack crescendo into
                           #   sustain (the ballad/pad voice)
    "sustain": (76, 1.0),  # held chord — warm brass bed, round and smooth
    "stab": (88, 0.35),     # short gate punch — less aggressive than GM62,
                           #   rounder attack
    "legato": (72, 1.0),   # seamless lead crossfade — round synth brass
    "marcato": (85, 0.75), # accented entrance — downbeat swell emphasis
    "staccato": (66, 0.30),# short gated 8ths — rhythmic comp (not cutting)
    "sfz": (96, 0.40),     # sforzando hit — hard accent, then cut
    "rip": (88, 0.25),     # rising gliss swell — film brass rise (fast
                           #   chromatic run in SF2)
}

# Synthesis engine recommendation
SYNTHESIS = "polysynth"  # sound/synthesis/polysynth.py PolyVoice — the
                         #   polyBLEP subtractive architecture (3 osc +
                         #   24dB multimode filter + ADSR): the EXACT model
                         #   of the classic analog brass (saw stack +
                         #   resonant low-pass + ADSR), and POLYPHONIC
                         #   so pads/chords work
POLYSYNTH_DEFAULTS = {
    "osc1_waveform": "saw",       # the brass core: saw stack
    "osc2_waveform": "saw",
    "osc2_detune_cents": 5.0,     # narrower detune than GM62 (7c) —
                                  #   rounder blend for the pad voice
    "osc3_waveform": "square",    # thin sub layer for body
    "osc3_level": 0.20,           # slightly quieter than GM62 (0.25) —
                                  #   keeps the pad from getting muddy
    "filter_cutoff": 2100.0,      # lower cutoff than GM62 (2800) —
                                  #   darker, rounder top
    "filter_resonance": 0.30,     # gentler than GM62 (0.45) — less peak,
                                  #   smoother rolloff
    "filter_env_amount": 0.25,    # gentler per-note re-open than GM62 (0.35)
    "env_attack": 0.040,          # slower gate than GM62 (0.015) — the
                                  #   defining swell character
    "env_decay": 0.25,            # slower settle vs GM62 (0.18) — pad gate
    "env_sustain": 0.80,          # held while the gate is open
    "env_release": 0.40,          # longer release than GM62 (0.25) —
                                  #   pads tail smoothly
    "unison_voices": 2,           # 2 detuned voices per note = analog width
}
SYNTHESIS_DEFAULTS = {
    "instrument": "synth_brass_2",
    **POLYSYNTH_DEFAULTS,
}

# PhaseModSynth alternative — the FM brass, rounder sibling of GM62
FM_DEFAULTS = {
    "carrier_shape": "saw",
    "mod_shape": "sine",
    "mod_freq_ratio": 1.0,   # fundamental modulation — fattens the saw
    "mod_depth": 2.5,         # more gentle than GM62 (3.2) — the rounder
                             #   sibling
    "attack": 0.04,           # slower gate
    "release": 0.40,
    "sustain_level": 0.80,
}

# Additive fallback (harmonic stack with darker brass-like rolloff)
ADDITIVE_DEFAULTS = {
    "harmonic_count": 8,
    "harmonic_weights": [1.0, 0.88, 0.65, 0.42, 0.25, 0.14, 0.08, 0.04],
    "attack": 0.04,
    "release": 0.40,
}

# Production defaults
REVERB_TAIL = 2.6        # seconds — hall/plate: longer than GM62 2.2
                         #   (the pad face wants a bigger room bloom than the
                         #   stab face); close to brass_section 2.5
EQ_BODY = (300, -2.5)    # peaking cut Hz, dB — clear low-mid pile-up
                         #   (the saw stack + square sub crowd 250–400 Hz)
EQ_PRESENCE = (2400, 2.0)  # peaking boost Hz, dB — the round brass band,
                           #   lower than GM62 (2800 Hz)
EQ_AIR = (8000, 1.0)     # highshelf Hz, dB — gentle top air; darker than
                         #   GM62, never harsh
PAN = 0.0                # center for the composed stem; ±0.25 L/R spread
                         #   on wide brass-pad doubles (narrower than GM62)


def midi_to_freq(midi: int) -> float:
    """Standard MIDI to Hz conversion."""
    return 440.0 * 2.0 ** ((midi - 69) / 12.0)