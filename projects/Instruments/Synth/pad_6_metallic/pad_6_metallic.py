# -*- coding: utf-8 -*-
"""Pad 6 (metallic) — musicom instrument constants.

Companion to instrument.md. Import in compositions to get MIDI program,
range zones, articulations, and synthesis defaults in one place.

Identity: GM93 "Pad 6 (metallic)" is the classic METALLIC SYNTH PAD — a
sustained pad with inharmonic, clangorous overtones evoking struck metal,
cold glass, or ringing steel. It is the METALLIC/GLASS sibling of the pad
family: where pad_1 new-age is digital air, pad_2 warm is round analog,
pad_4 choir is vocal wash, pad_5 bowed is glassy shimmer, pad_6 metallic
is cold, ringing, inharmonic metal.

Instantly recognised from trance music (the "metallic gate" pad in 90s
trance/techno), cinematic sci-fi ambience (Blade Runner cold pads), and
dark ambient / industrial textures. FluidR3 preset 93 = "Metal Pad"
(FluidR3 renames it; stem label follows GM_PROGRAMS, not SF2 names).

Synthesis note: the primary engine is Polysynth (subtractive architecture:
saw wave through a resonant bandpass filter at ~2400 Hz with Q ~2.0 creates
the metallic ringing character — the resonance peak IS the metallic partial).
Additive with a custom inharmonic stretched stack (1:2.01:3.02:4.04 ratios
for the cold clangorous overtone spectrum) is the secondary model.
PhaseModSynth is the tertiary FM alt (higher mod_depth ~3.5 for metallic
sidebands).

Enum note: `MidiInstrument` exposes only 10 instruments; 93 is NOT one of
them. Use the raw GM number. The registry is the full KB.
"""

MIDI_PROGRAM = 93
GM_NAME = "Pad 6 (metallic)"
# RenderPipeline stem label: GM_PROGRAMS[93] = "Pad 6 (metallic)" -> sanitized
# stem file trackXX_Pad_6_metallic.wav (parens stripped, spaces -> underscores).
# FluidR3 preset 93 = "Metal Pad" (cosmetic rename only — no routing impact).
STEM_LABEL = "Pad_6_metallic"

# MIDI ranges (sounding pitch; the GM pad patch plays the full keyboard;
# idiomatic writing band is C2–C7 — the metallic character is most
# pronounced in the mid-upper register; below C2 it's muddy sub, above
# C7 it's noise shimmer)
RANGE_MIN = 36      # C2 — sub bottom (metallic partials are mud below C2)
RANGE_MAX = 96      # C7 — top (above C7 the patch thins to noise)
SOLO_RANGE = (60, 88)   # C4–E6 — solo-pad focus: the cold metallic band
SWEET_SPOT = (65, 84)   # D4–C6 — fullest metallic ringing body, clearest inharmonic partials

# Register zones
ZONES = {
    "low": (36, 55),      # C2–G3, sub/low pad — dark metallic drone bottom
    "mid_low": (56, 67),  # G3–G4, lower body — warmer metallic, bell-like
    "mid_high": (68, 79), # G4–G5, upper body — the classic cold metallic register
    "high": (80, 96),     # G5–C7, shimmer top — icy ringing, steel sparkle
}

# Articulation defaults (velocity, duration_factor)
ARTICULATIONS = {
    "sustain": (72, 1.0),    # slow-swelling metallic pad — the default gesture
    "legato": (68, 1.0),     # seamless voice crossfade — chord changes
    "swell": (82, 1.0),      # crescendo swell — whole-bar metallic bloom
    "staccato": (64, 0.25),  # short pad "clang" — rhythmic metallic stab
    "marcato": (85, 0.85),   # attack override — bell-like onset
    "drone": (60, 1.0),      # static sustained metallic harmony — cold ambient bed
    "accent": (88, 0.9),     # hard entrance — downbeat metallic hit, then ring
    "clang": (90, 0.15),     # short metallic stab — percussive, gong-like
}

# Synthesis engine recommendation
SYNTHESIS = "polysynth"  # sound/synthesis/polysynth.py PolySynth — the
                          #   subtractive architecture IS the metallic-pad
                          #   model: saw wave + resonant bandpass filter at
                          #   ~2400 Hz creates the metallic ringing character
                          #   (filter Q ~2.0 = the resonance peak IS the
                          #   metallic partial)
POLYSYNTH_DEFAULTS = {
    "osc1_waveform": "saw",         # the rich harmonic source for resonance
    "osc2_waveform": "saw",         # second layer, slightly detuned for chorus
    "osc2_detune_cents": 5.0,
    "osc3_waveform": "saw",         # third layer
    "osc3_detune_cents": -5.0,
    "osc3_level": 0.6,
    "filter_cutoff": 2400.0,        # bandpass center — the metallic peak IS
                                    #   the filter resonance; higher than
                                    #   warm_pad 1400, between bowed_pad 2000
                                    #   and brassy 2800
    "filter_resonance": 2.0,        # HIGH Q — the ringing resonance IS the
                                    #   metallic character (contrast warm_pad
                                    #   0.35 and bowed_pad 1.2)
    "env_attack": 0.50,             # slow swell (metallic pad onset)
    "env_decay": 0.3,
    "env_sustain": 0.75,
    "env_release": 0.5,
    "unison_voices": 2,             # 2 detuned voices — chorus for width
}

# Additive secondary: inharmonic stretched partials for cold metallic clang
# Ratios are slightly stretched above harmonic: 1:2.01:3.02:4.04
# The stretching creates the cold, slightly inharmonic metallic character
# (beating between near-harmonics = the clangorous ring)
ADDITIVE_HARMONICS = {
    "pad_metallic": [
        1.0,    # f0 — strong fundamental
        0.45,   # 2.01× — stretched octave, creates beating with f0
        0.28,   # 3.02× — stretched twelfth, cold upper partial
        0.15,   # 4.04× — stretched double octave, metallic shimmer
        0.08,   # 5.05× — fifth harmonic, icy edge
    ],
}
SYNTHESIS_DEFAULTS = {
    "instrument": "pad_6_metallic",
    "attack": 0.50,     # slow metallic swell
    "detune": 0.010,    # ±1.0% per voice — moderate chorus
    "stack": 2,         # 2 detuned voices
    "release": 0.5,
    "sustain_level": 0.85,
}

# PhaseModSynth tertiary: FM with higher mod depth for metallic sidebands
FM_DEFAULTS = {
    "carrier_shape": "saw",
    "mod_shape": "sine",
    "mod_freq_ratio": 1.5,     # non-integer ratio = inharmonic sidebands
    "mod_depth": 3.5,          # HIGH depth — metallic sideband generation
                                #   (bowed_pad uses 2.0, warm_pad 1.5;
                                #   metallic needs more to create the
                                #   clangorous ring)
    "attack": 0.5,
    "release": 0.5,
    "sustain_level": 0.8,
}

# Production defaults
REVERB_TAIL = 3.0       # seconds — between warm_pad 3.0 and synth_pad 3.2:
                        #   the metallic pad blooms in a hall but keeps its
                        #   cold body; the metallic partials need space to
                        #   ring without washing out
EQ_BODY = (350, -2.5)   # peaking cut Hz, dB — the metallic partials pile
                        #   the low-mid; cut a touch below bowed_pad's 400
EQ_PRESENCE = (3200, 3.0)  # peaking boost Hz, dB — the METALLIC peak band
                           #   (the filter resonance sits ~2400; this boost
                           #   pushes the metallic character forward in the
                           #   mix)
EQ_AIR = (8500, 2.0)    # highshelf Hz, dB — shimmer air for the icy top
                        #   (between bowed_pad 8k +1.5 and synth_pad 9.5k +2.0)
PAN = 0.0               # center for the composed stem; ±0.5 L/R spread on
                        #   wide metallic swells (wider than the other pads
                        #   — the metallic pad's cold width is part of its
                        #   identity)


def midi_to_freq(midi: int) -> float:
    """Standard MIDI to Hz conversion."""
    return 440.0 * 2.0 ** ((midi - 69) / 12.0)