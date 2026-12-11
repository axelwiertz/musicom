# -*- coding: utf-8 -*-
"""Pad 7 (halo) — musicom instrument constants.

Companion to instrument.md. Import in compositions to get MIDI program,
range zones, articulations, and synthesis defaults in one place.

Identity: GM94 "Pad 7 (halo)" is the classic BRIGHT ETHEREAL SYNTH PAD — a
detuned harmonic stack with wide chorus and a characteristic shimmer/glow
(the Roland D-50 "Halo" preset lineage). It is the BRIGHT/SHIMMER sibling of
the pad family: where pad_1 new-age is digital glass, pad_2 warm is round
analog, pad_4 choir is vocal wash, pad_5 bowed is glassy shimmer, pad_6
metallic is cold clangour, pad_7 halo is bright ethereal shimmer.

Instantly recognised from 80s/90s ambient and new-age (Enya watermark pads),
cinematic sci-fi (Vangelis cosmic pads), and ambient/electronic textures.
FluidR3 preset 94 = "Halo Pad" (FluidR3 renames it; stem label follows
GM_PROGRAMS, not SF2 names).

Synthesis note: the primary engine is Additive (bright detuned harmonic stack
with wider detune than any other pad — the chorus IS the halo shimmer).
PhaseModSynth is the secondary FM alt (saw carrier + moderate depth for the
warm ethereal character). Polysynth is the tertiary subtractive alt.

Enum note: `MidiInstrument` exposes only 10 instruments; 94 is NOT one of
them. Use the raw GM number. The registry is the full KB.
"""

MIDI_PROGRAM = 94
GM_NAME = "Pad 7 (halo)"
# RenderPipeline stem label: GM_PROGRAMS[94] = "Pad 7 (halo)" -> sanitized
# stem file trackXX_Pad_7_halo.wav (parens stripped, spaces -> underscores).
# FluidR3 preset 94 = "Halo Pad" (cosmetic rename only — no routing impact).
STEM_LABEL = "Pad_7_halo"

# MIDI ranges (sounding pitch; the GM pad patch plays the full keyboard;
# idiomatic writing band is C2-C7 — the halo character is most
# pronounced in the mid-upper register; below C2 it's muddy sub, above
# C7 it's noise shimmer)
RANGE_MIN = 36      # C2 — sub bottom (halo shimmer is mud below C2)
RANGE_MAX = 96      # C7 — top (above C7 the patch thins to noise)
SOLO_RANGE = (60, 88)   # C4-E6 — solo-pad focus: the bright halo band
SWEET_SPOT = (65, 84)   # D4-C6 — fullest halo shimmer, clearest ethereal bloom

# Register zones
ZONES = {
    "low": (36, 55),      # C2-G3, sub/low pad — dark halo drone bottom
    "mid_low": (56, 67),  # G3-G4, lower body — warm halo shimmer
    "mid_high": (68, 79), # G4-G5, upper body — the classic halo register, brightest shimmer
    "high": (80, 96),     # G5-C7, shimmer top — celestial sparkle, glassy air
}

# Articulation defaults (velocity, duration_factor)
ARTICULATIONS = {
    "sustain": (72, 1.0),    # slow-swelling ethereal pad — the default gesture
    "legato": (68, 1.0),     # seamless voice crossfade — chord changes, halo glow
    "swell": (82, 1.0),      # crescendo swell — whole-bar celestial bloom
    "staccato": (64, 0.25),  # short halo "blip" — rhythmic shimmer stab
    "marcato": (85, 0.85),   # attack override — bell-like onset, then halo bloom
    "drone": (60, 1.0),      # static sustained ethereal harmony — ambient celestial bed
    "accent": (88, 0.9),     # hard entrance — downbeat halo hit, then shimmer
    "halo": (78, 1.15),      # extra-long swell with slow pitch drift — the signature halo gesture
}

# Synthesis engine recommendation
SYNTHESIS = "additive"   # sound/synthesis/additive.py SoundWave — the halo
                         #   IS a bright detuned harmonic stack with the
                         #   widest chorus of any pad (the detune IS the
                         #   shimmer)

ADDITIVE_HARMONICS = {
    # Halo stack: bright upper partials, wider detune, shimmer top
    # Stronger high partials than warm_pad — the halo IS the brightness
    # Weights are RELATIVE; normalize to sum 1.0 before apply_overtones()
    "pad_halo": [1.0, 0.72, 0.55, 0.42, 0.30, 0.20, 0.12, 0.07],
}
SYNTHESIS_DEFAULTS = {
    "instrument": "pad_7_halo",
    "attack": 0.40,      # between synth_pad 0.55 and warm_pad 0.45 —
                         #   halo blooms a touch faster than new-age but
                         #   still a slow swell
    "detune": 0.015,     # ±1.5% per voice — WIDEST of all pads (synth_pad
                         #   uses ±0.012, warm_pad ±0.015): the wide chorus
                         #   IS the halo shimmer
    "stack": 4,          # 4 detuned voices per note — the classic halo blur
    "release": 0.6,      # slow fade — halo tails into the reverb
    "sustain_level": 0.9,
    "decay_S": 1e-4,     # per-grid-step decay (additive quirk: apply_overtones
                         #   leaves frequency at top partial, so use decay_S
                         #   ~1e-4 to hold a long chord)
}

# PhaseModSynth secondary: FM alt for warm ethereal shimmer
FM_DEFAULTS = {
    "carrier_shape": "saw",
    "mod_shape": "sine",
    "mod_freq_ratio": 1.0,
    "mod_depth": 2.2,          # between warm_pad 1.5 and bowed_pad 2.0 —
                               #   moderate depth for the ethereal shimmer
    "attack": 0.4,
    "release": 0.6,
    "sustain_level": 0.85,
}

# Polysynth tertiary: subtractive alt for bright halo shimmer
POLYSYNTH_DEFAULTS = {
    "osc1_waveform": "saw",         # the bright core
    "osc2_waveform": "saw",         # second layer, slightly detuned
    "osc2_detune_cents": 6.0,
    "osc3_waveform": "triangle",    # third layer, warmer roundness
    "osc3_detune_cents": -6.0,
    "osc3_level": 0.6,
    "filter_cutoff": 2000.0,        # between warm_pad 1400 and bowed_pad 2000:
                                   #   bright enough for shimmer, not cold
                                   #   like metallic pad's 2400
    "filter_resonance": 0.6,        # gentle peak — shimmer, not squelch
    "env_attack": 0.40,             # halo bloom (faster than metallic 0.50)
    "env_decay": 0.3,
    "env_sustain": 0.8,
    "env_release": 0.6,
    "unison_voices": 3,             # 3 detuned voices = the halo chorus
}

# Production defaults
REVERB_TAIL = 3.2       # seconds — between synth_pad 3.2 and warm_pad 3.0:
                        #   the halo pad blooms in a hall but keeps its
                        #   bright shimmer; needs space to unfold
EQ_BODY = (350, -2.5)   # peaking cut Hz, dB — the halo partials pile
                        #   the low-mid; cut a touch below synth_pad's 300
EQ_PRESENCE = (3500, 2.5)  # peaking boost Hz, dB — the SHIMMER peak band
                           #   (between warm_pad 2400 and pad_6 metallic 3200:
                           #   the halo is brighter than warm but not as
                           #   clangorous as metallic)
EQ_AIR = (9000, 2.0)    # highshelf Hz, dB — shimmer air for the celestial top
                        #   (between synth_pad 9.5k +2.0 and bowed_pad 8k +1.5)
PAN = 0.0               # center for the composed stem; ±0.4 L/R spread on
                        #   wide halo swells (same as synth_pad — the halo's
                        #   stereo chorus creates its own width)


def midi_to_freq(midi: int) -> float:
    """Standard MIDI to Hz conversion."""
    return 440.0 * 2.0 ** ((midi - 69) / 12.0)