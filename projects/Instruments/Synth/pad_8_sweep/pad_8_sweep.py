# -*- coding: utf-8 -*-
"""Pad 8 (sweep) — musicom instrument constants.

Companion to instrument.md. Import in compositions to get MIDI program,
range zones, articulations, and synthesis defaults in one place.

Identity: GM95 "Pad 8 (sweep)" is the classic FILTER-SWEEP SYNTH PAD — a
saw/triangle oscillator stack with an envelope-controlled low-pass filter
that opens (or closes) over time, creating a characteristic "sweeping"
motion. The sound of the Roland Jupiter-8/Juno-60 "pad with filter env"
presets, the Oberheim OB-X "Sweep Pad", and the Prophet-5 filter-sweep
patches that defined 80s cinematic pads (Blade Runner, Terminator).

It is the SWEEP/MOVEMENT sibling of the pad family: where pad_1 new-age is
digital glass, pad_2 warm is round analog, pad_3 polysynth is brassy,
pad_4 choir is vocal wash, pad_5 bowed is glassy shimmer, pad_6 metallic
is cold clangour, pad_7 halo is bright ethereal shimmer — pad_8 sweep is
the FILTER-MOTION pad: a static waveform set in motion by the filter ADSR.

FluidR3 preset 95 = "Sweep Pad" (FluidR3 renames it; stem label follows
GM_PROGRAMS, not SF2 names).

Synthesis note: the primary engine is Polysynth (polyBLEP subtractive — the
EXACT architecture for a filter-sweep pad: saw/triangle osc stack + 24dB
low-pass VCF with envelope modulation + ADSR). The filter env IS the
instrument's identity.

Enum note: `MidiInstrument` exposes only 10 instruments; 95 is NOT one of
them. Use the raw GM number. The registry is the full KB.
"""

MIDI_PROGRAM = 95
GM_NAME = "Pad 8 (sweep)"
# RenderPipeline stem label: GM_PROGRAMS[95] = "Pad 8 (sweep)" -> sanitized
# stem file trackXX_Pad_8_sweep.wav (parens stripped, spaces -> underscores).
# FluidR3 preset 95 = "Sweep Pad" (cosmetic rename only — no routing impact).
STEM_LABEL = "Pad_8_sweep"

# MIDI ranges (sounding pitch; the GM pad patch plays the full keyboard;
# idiomatic writing band is C2-C7 — the sweep character is most
# pronounced in the mid register where the filter sweep is most audible;
# below C2 it's muddy sub, above C7 it's thin noise)
RANGE_MIN = 36      # C2 — sub bottom (sweep pad is mud below C2)
RANGE_MAX = 96      # C7 — top (above C7 the patch thins to noise)
SOLO_RANGE = (55, 84)   # G3-C6 — solo-pad focus: the sweep band
SWEET_SPOT = (60, 79)   # C4-G5 — fullest sweep character: filter
                        #   envelope motion is most audible here

# Register zones
ZONES = {
    "low": (36, 55),      # C2-G3, sub/low pad — dark sweep bottom,
                          #   filter closed = warm sub rumble
    "mid_low": (56, 67),  # G3-G4, lower body — sweep starts closed
                          #   and opens through the mid body
    "mid_high": (68, 79), # G4-G5, upper body — the classic sweep
                          #   register: filter opens to full brightness
    "high": (80, 96),     # G5-C7, shimmer top — thin sparkle, noise
                          #   edge when filter is fully open
}

# Articulation defaults (velocity, duration_factor)
# The signature gesture is the SWEEP: the filter envelope is retriggered
# with each note-on, so longer notes = longer sweep arc.
ARTICULATIONS = {
    "sweep": (74, 1.0),       # THE signature — slow filter open over
                              #   the note duration; the default gesture
    "sustain": (72, 1.0),     # held chord with moderate filter envelope
                              #   — the pad bed with gentle motion
    "legato": (70, 1.0),      # seamless voice crossfade — chord changes,
                              #   filter retriggers per voice
    "swell": (82, 1.2),       # long crescendo with deep filter sweep
                              #   — cinematic whole-bar bloom
    "staccato": (64, 0.25),   # short gate — filter barely opens,
                              #   percussive muted stab
    "marcato": (85, 0.85),    # accented entrance — filter snaps open
                              #   fast, then closes
    "drone": (60, 1.0),       # static held harmony — minimal filter
                              #   motion, ambient bed
    "accent": (88, 0.8),      # hard entrance — filter opens fast and
                              #   stays open
    "rise": (76, 1.3),        # extra-long slow filter open — the
                              #   cinematic tension rise (the blade
                              #   runner / terminator sweep)
}

# Synthesis engine recommendation
SYNTHESIS = "polysynth"  # sound/synthesis/polysynth.py PolyVoice — the
                         #   polyBLEP subtractive architecture IS the
                         #   exact analog-pad model: saw/triangle osc
                         #   stack + 24dB low-pass VCF with envelope
                         #   modulation + ADSR. The filter env IS the
                         #   instrument's identity.

POLYSYNTH_DEFAULTS = {
    "osc1_waveform": "saw",         # the warm core
    "osc2_waveform": "saw",         # second layer, slightly detuned
    "osc2_detune_cents": 4.0,       # narrow detune for pad blend
    "osc3_waveform": "triangle",    # third layer, round body
    "osc3_level": 0.35,
    "filter_cutoff": 1800.0,        # starting cutoff — the filter SWEEPS
                                   #   from ~200 Hz (closed) up to this
                                   #   open value via the envelope
    "filter_resonance": 0.55,       # moderate resonance — the filter peak
                                   #   creates the characteristic "sweep"
                                   #   whoosh as it crosses partials
    "filter_env_amount": 0.70,      # HIGH filter env modulation — the
                                   #   filter sweep depth IS the identity
    "filter_env_attack": 0.30,      # sweep attack: filter opens over
                                   #   0.3 s for the characteristic rise
    "filter_env_decay": 0.80,       # slow decay — filter stays open,
                                   #   then gradually closes
    "filter_env_sustain": 0.45,     # sustain level — filter settles at
                                   #   a partially open position
    "filter_env_release": 0.60,     # release — filter closes on note-off
    "env_attack": 0.015,            # fast VCA attack — the filter sweep
                                   #   is the motion, not the amp envelope
    "env_decay": 0.20,
    "env_sustain": 0.90,
    "env_release": 0.50,
    "unison_voices": 2,             # 2 detuned voices for analog width
}
SYNTHESIS_DEFAULTS = {
    "instrument": "pad_8_sweep",
    **POLYSYNTH_DEFAULTS,
}

# PhaseModSynth secondary: FM alt for sweep pad with PM filter motion
FM_DEFAULTS = {
    "carrier_shape": "saw",
    "mod_shape": "sine",
    "mod_freq_ratio": 1.0,
    "mod_depth": 2.8,          # between synth_brass_2 2.5 and bowed_pad
                              #   2.0 — moderate PM depth for sweep
    "attack": 0.015,
    "release": 0.50,
    "sustain_level": 0.85,
}

# Additive fallback: harmonic stack with sweep-like partial rolloff
ADDITIVE_DEFAULTS = {
    "harmonic_count": 8,
    "harmonic_weights": [1.0, 0.75, 0.55, 0.38, 0.25, 0.15, 0.08, 0.04],
    "attack": 0.015,
    "release": 0.50,
}

# Production defaults
REVERB_TAIL = 3.0       # seconds — hall: between synth_pad 3.2 and
                        #   halo 3.2: the sweep pad blooms in a hall
                        #   but needs the filter motion to be clear
EQ_BODY = (300, -2.5)   # peaking cut Hz, dB — the saw stack piles the
                        #   low-mid; cut to keep the sweep articulate
EQ_PRESENCE = (3200, 2.5)  # peaking boost Hz, dB — the SWEEP peak band:
                           #   the filter resonance peak at ~3.2 kHz
                           #   creates the characteristic "sweep whoosh"
                           #   as it crosses the upper partials
EQ_AIR = (8500, 1.5)    # highshelf Hz, dB — top air for when the filter
                        #   is fully open; less than halo's 9k +2.0
                        #   because sweep pad is warmer
PAN = 0.0               # center for the composed stem; ±0.35 L/R spread
                        #   on wide sweep doubles


def midi_to_freq(midi: int) -> float:
    """Standard MIDI to Hz conversion."""
    return 440.0 * 2.0 ** ((midi - 69) / 12.0)
