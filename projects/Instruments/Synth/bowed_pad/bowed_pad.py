# -*- coding: utf-8 -*-
"""Pad 5 (bowed) — musicom instrument constants.

Companion to instrument.md. Import in compositions to get MIDI program,
range zones, articulations, and synthesis defaults in one place.

Identity: GM92 "Pad 5 (bowed)" is the classic synthetic BOWED-GLASS pad — a
detuned oscillator stack with a metallic/glassy attack and long ringing
sustain. The characteristic sound evokes bowed glass, a glass harmonium, or
a bowed vibraphone with infinite sustain. It is the GLASSY/COLD sibling of
the pad family: where pad_1 new-age is digital air, pad_2 warm is round
analog, pad_4 choir is vocal wash, pad_5 bowed is metallic shimmer.

Immediately recognised from Enya's "Watermark" / *The Lord of the Rings*
soundtrack (glass harmonium beds) and Jean-Michel Jarre's "Oxygène" pad
layers. FluidR3 preset 92 = "Glass" (FluidR3 renames it; stem label follows
GM_PROGRAMS, not SF2 names).

Synthesis note: the primary engine is Additive (asymmetric harmonic stack
with emphasised 4th–6th partials — the bowed-glass overtone spectrum is
brighter than warm pad but colder than new-age). The Polysynth subtractive
model (triangle-bell core with moving-formant resonance) is the secondary
physical model. PhaseModSynth is the tertiary FM alt (icy/glassy carrier).

Enum note: `MidiInstrument` exposes only 10 instruments; 92 is NOT one of
them. Use the raw GM number. The registry is the full KB.
"""

MIDI_PROGRAM = 92
GM_NAME = "Pad 5 (bowed)"
# RenderPipeline stem label: GM_PROGRAMS[92] = "Pad 5 (bowed)" -> sanitized
# stem file trackXX_Pad_5_bowed.wav (parens stripped, spaces -> underscores).
# FluidR3 preset 92 = "Glass" (cosmetic rename only — no routing impact).
STEM_LABEL = "Pad_5_bowed"

# MIDI ranges (sounding pitch; the GM pad patch plays the full keyboard;
# idiomatic writing band is C2–C7 — see instrument.md empirical sweep)
RANGE_MIN = 36      # C2 — sub bottom (below C2 the metallic partials are mud)
RANGE_MAX = 96      # C7 — top (above C7 the patch thins to noise shimmer)
SOLO_RANGE = (60, 88)   # C4–E6 — solo-pad focus: the bowed-glass ethereal band
SWEET_SPOT = (65, 84)   # D4–C6 — fullest glassy/ringing body, clearest partials

# Register zones
ZONES = {
    "low": (36, 55),     # C2–G3, sub/low pad — drone bottom, ambient roots
    "mid_low": (56, 67), # G3–G4, lower body — warmer glass, cello-like
    "mid_high": (68, 79),# G4–G5, upper body — the classic bowed-glass singing register
    "high": (80, 96),    # G5–C7, shimmer top — icy ringing, glass harmonium sparkle
}

# Articulation defaults (velocity, duration_factor)
ARTICULATIONS = {
    "sustain": (70, 1.0),   # sustained glassy pad — the default gesture
    "legato": (68, 1.0),    # seamless voice crossfade — chord changes
    "swell": (62, 1.3),     # crescendo bloom — the bowed glass emerges from silence
    "marcato": (80, 0.85),  # harder attack onset — bowed accent
    "staccato": (64, 0.25), # short gated bow stab — rhythmic glass-chord hit
    "accent": (86, 0.9),    # downbeat entrance — glass impact, then bloom
    "drone": (58, 1.0),     # static sustained harmony — ambient glass bed
    "bow_press": (88, 1.1), # heavy bow pressure — creaking/grinding edge (sub-bass)
    "decay_fade": (52, 1.0),# phrase-end taper — glass resonance receding into verb
}

# Synthesis engine recommendation
SYNTHESIS = "additive"   # sound/synthesis/additive.py SoundWave — the pad
                         # IS a detuned harmonic stack with GLASSY partials
ADDITIVE_HARMONICS = {
    # Bowed glass stack: asymmetric — emphasises partials 4–6 (the glassy
    # "singing" overtones), with a distinctive rise at partial 4 then smooth
    # rolloff. Much colder than new-age, brighter than warm.
    "bowed_glass": [1.0, 0.72, 0.58, 0.68, 0.62, 0.55, 0.35, 0.20, 0.10],
    # Icier variant: more weight on high partials, less fundamental
    "bowed_glass_icy": [0.6, 0.55, 0.52, 0.75, 0.70, 0.65, 0.50, 0.35, 0.20],
}
SYNTHESIS_DEFAULTS = {
    "instrument": "bowed_pad",
    "attack": 0.25,         # between string ensemble 0.35 and synth voice 0.25;
                            # the bowed pad has a FASTER onset than warm/new-age
                            # pads (0.45–0.55) — the "bow contact" creates a
                            # faster glassy transient than the slow-filter swell
    "detune": 0.010,        # ±1.0% per voice — narrower than synth_pad (0.012):
                            # the bowed glass sound wants clarity of partials,
                            # not the wash of detune chorus
    "stack": 4,             # 4 detuned voices for the glassy ensemble thickness
    "release": 0.65,        # slow glass-ring release — the sustain IS the bowed
                            # identity; tails into the reverb gradually
    "sustain_level": 0.92,
    "decay_S": 5e-5,        # very slow per-step decay — glass resonators ring
}
# Secondary: polysynth subtractive — triangle-bell core with a moving-formant
# resonance simulates the glass/bowed-metal body
POLYSYNTH_DEFAULTS = {
    "osc1_waveform": "triangle",   # the glassy bell core — triangle is the
                                  # roundest, most "glass-like" fundamental
    "osc2_waveform": "saw",        # chorus edge for the bow-scrape texture
    "osc2_detune_cents": 6.0,
    "osc3_waveform": "sine",       # pure tone adds the ethereal ring
    "osc3_detune_cents": -8.0,
    "osc3_level": 0.3,
    "filter_cutoff": 3600.0,      # higher than warm pad (1400) — the bowed pad
                                  # NEEDS the high partials for the glass identity;
                                  # lower than synth_pad new-age (4000+) — keeps
                                  # some warmth underneath the glass
    "filter_resonance": 0.45,     # moderate resonance — emphasise the formant
                                  # bands that give the "bowed glass" character
    "filter_env_amount": 0.30,
    "env_attack": 0.25,           # faster onset than the analog pads
    "env_decay": 0.3,
    "env_sustain": 0.92,
    "env_release": 0.65,
    "unison_voices": 3,           # 3 voices — clarity over chorus width
}
# PhaseModSynth tertiary — icy FM glass (carrier = sine/triangle, very little
# mod depth — excessive mod turns glass into brassy)
FM_DEFAULTS = {
    "carrier_shape": "triangle",
    "mod_shape": "sine",
    "mod_freq_ratio": 1.5,
    "mod_depth": 1.2,         # SHALLOW — the bowed pad IS NOT brassy; just
                              # enough mod for the glassy texture
    "attack": 0.25,
    "release": 0.65,
    "sustain_level": 0.90,
}

# Production defaults
REVERB_TAIL = 3.0       # seconds — hall/plate: the bowed pad blooms in a
                        # cathedral-like space; the glass resonance needs room
                        # to ring. Between warm_pad 3.0 and synth_pad 3.2.
EQ_BODY = (300, -2.5)   # peaking cut Hz, dB — clear low-mid pile-up from the
                        # glass partials; glass resonance builds 250–400 Hz
EQ_PRESENCE = (3000, 2.5)  # peaking boost Hz, dB — the bowed "shimmer" band:
                           # the 4th–6th partial singing overtones; this is the
                           # presence band that makes glass cut through a mix
EQ_AIR = (9000, 1.5)    # highshelf Hz, dB — glass sparkle air; the upper
                        # partials ring here; less than new-age (2.0) to keep
                        # the glass solid — too much air thins the bow texture
PAN = 0.0               # center for the composed stem; ±0.35 L/R spread on
                        # wide stereo swells (standard pad spread)


def midi_to_freq(midi: int) -> float:
    """Standard MIDI to Hz conversion."""
    return 440.0 * 2.0 ** ((midi - 69) / 12.0)