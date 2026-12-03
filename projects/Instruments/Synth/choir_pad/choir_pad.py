# -*- coding: utf-8 -*-
"""Choir Pad (Pad 4, choir) — musicom instrument constants.

GM91 = "Pad 4 (choir)" (GM1 spec; Roland GS "St. Choir", Yamaha XG "Choir").
A synthetic vocal pad: identical to Synth Voice (GM54) but with a longer
decay, slower attack, and smoother upper partials — the "aaah" choir that
sustains through chord changes (Vangelis *Blade Runner* "Memories of Green",
Tangerine Dream *Phaedra*, Jean-Michel Jarre *Zoolook* choir-pad layers).

Per the GM spec: "identical to synth voice with longer decay." It is a
SYNTH pad, not a sampled choir (contrast GM52 Choir Aahs — sampled real
singers). The tone is oscillators + formant filter with an extended sustain
tail that fills the reverb.

Distinct from Synth Voice (GM54): the choir pad has a slower attack
(0.35 s vs 0.25 s), broader mod depth (2.2 vs 2.6 — smoother), longer
release (0.50 vs 0.35), and a wider stereo spread (±0.4 vs ±0.3). It is
the "fuller, more ambient" sibling — the sustained pad layer under synth
voice leads.

Companion to instrument.md. Import in compositions to get MIDI program,
range zones, articulations, and synthesis defaults in one place.
"""

MIDI_PROGRAM = 91
GM_NAME = "Pad 4 (choir)"
# RenderPipeline stem label: GM_PROGRAMS[91] = "Pad 4 (choir)" -> sanitized
# trackXX_Pad_4_choir.wav (parens stripped, spaces -> underscores).
# FluidR3 preset 91 = "Space Voice" (FluidR3's fantasy name — cosmetic only;
# stems follow the GM_PROGRAMS label, not the SF2 name).
STEM_LABEL = "Pad_4_choir"

# MIDI ranges (sounding pitch; the GM synth-choir patch plays the full
# keyboard — empirical FluidR3 sweep confirms all notes 24-108 audible,
# no gaps — the band below is the idiomatic WRITING register: C2–C7)
RANGE_MIN = 36       # C2 — sub bottom (below C2 the choir formants are mud)
RANGE_MAX = 96       # C7 — top (above C7 the patch thins to shimmer)
SOLO_RANGE = (60, 84)   # C4–C6 — solo pad zone: the "choir" singing band
SWEET_SPOT = (55, 79)   # G3–G5 — choral register heart: pad + chord body

# Register zones
ZONES = {
    "low": (36, 55),      # C2–G3 — dark pad bottom: chord roots, drone beds
    "mid_low": (56, 67),  # G3–G4 — lower choral body: alto/tenor pad zone
    "mid_high": (68, 79), # G4–G5 — upper choral body: soprano pad zone
    "high": (80, 96),     # G5–C7 — shimmer top: air, sparkle, ambient top
}

# Articulation defaults (velocity, duration_factor)
# Choir-pad articulations mirror synth voice but lean longer/softer — the
# "sustained choral bed" is the default gesture, not the "singing lead".
ARTICULATIONS = {
    "sustain": (70, 1.0),       # held choral pad — THE default gesture
    "ah": (72, 1.0),            # sustained open-vowel pad (synth-voice legacy)
    "legato": (68, 1.0),        # seamless chord change crossfade
    "swell": (60, 1.2),         # crescendo on a held chord — filter opens,
                                #   the choral bed blooms in (Jarre Zoolook)
    "marcato": (82, 0.85),      # harder onset — accented entrance
    "staccato": (72, 0.30),     # short gated blip — rhythmic choral stab
    "accent": (86, 0.9),        # downbeat hit, then bloom — "ah!" entrance
    "drone": (58, 1.0),         # static sustained harmony — ambient choral bed
    "decay_fade": (55, 1.0),    # phrase-end taper — recedes into reverb
}

# Synthesis engine recommendation
SYNTHESIS = "phase_mod"  # sound/synthesis/phase_mod.py PhaseModSynth —
                         #   the synth voice/choral pad IS a formant-filtered
                         #   saw stack; longer attack+release than synth voice
                         #   creates the "choral wash" identity

FM_DEFAULTS = {
    "carrier_shape": "saw",       # the oscillator-choir core
    "mod_shape": "sine",
    "mod_freq_ratio": 1.0,        # fundamental modulation — fattens saw into
                                  #   a vowel-like stack (same as synth voice)
    "mod_depth": 2.2,             # between synth_pad 2.0 and synth_voice 2.6 —
                                  #   smoother/less edgy than the lead voice;
                                  #   the choir pad blends, the synth voice cuts
    "attack": 0.35,               # slower pad onset (synth voice: 0.25) — the
                                  #   "choral breath" is gradual: the choir
                                  #   emerges from the reverb, not from silence
    "release": 0.50,              # longer tail than synth voice (0.35) — the
                                  #   Wikipedia "longer decay" is the point;
                                  #   the choral wash overlaps chord changes
    "sustain_level": 0.88,        # slightly higher than synth voice (0.85) —
                                  #   the pad holds fuller while the voice
                                  #   breathes
}
SYNTHESIS_DEFAULTS = {
    "instrument": "choir_pad",
    **FM_DEFAULTS,
}

# Additive alternative — formant-weighted harmonic stacks with slower decay
# and more prominent low-mid body than synth voice (the choir pad is fuller)
ADDITIVE_DEFAULTS = {
    "harmonic_count": 8,
    # "ah" vowel formants (F1 730 / F2 1090 / F3 2440 Hz) with a rounder
    # weight profile: more low-mid body, less piercing top than synth voice
    "harmonic_weights": [1.0, 0.82, 0.68, 0.60, 0.48, 0.35, 0.22, 0.12],
    "attack": 0.35,
    "release": 0.50,
}

# Polysynth fallback — subtractive choir pad: the analog choral bed
POLYSYNTH_DEFAULTS = {
    "osc1_waveform": "saw",
    "osc2_waveform": "saw",
    "osc2_detune_cents": 8.0,      # wider than synth voice (6.0) — the choral
                                   #   section is broader than a solo voice
    "osc3_waveform": "saw",
    "osc3_level": 0.25,            # more body layers than synth voice square
    "filter_cutoff": 3000.0,       # slightly lower than synth voice (3200) —
                                   #   warmer, less piercing
    "filter_resonance": 0.55,      # slightly less peaky — smoother blend
    "filter_env_amount": 0.35,     # gentler filter sweep — the pad blooms
    "env_attack": 0.35,
    "env_decay": 0.4,
    "env_sustain": 0.88,
    "env_release": 0.50,
    "unison_voices": 4,            # one more voice than synth voice (3) —
                                   #   a fuller section width
}

# Production defaults
REVERB_TAIL = 3.2        # seconds — hall/plate: between synth_pad 3.2 and
                         #   synth_voice 2.8; the choral wash needs space but
                         #   the voice needs presence. The choir pad matches
                         #   synth_pad's reverb — both are ambient textures
EQ_BODY = (350, -2.8)    # peaking cut Hz, dB — wider cut than synth voice
                         #   (-2.5) — the choir stack piles up faster with
                         #   4 voices
EQ_PRESENCE = (2600, 1.8) # peaking boost Hz, dB — the vowel presence band
                          #   (F3 2440 Hz), slightly wider Q than synth voice
                          #   2.0dB — the choir blend is softer than a lead
EQ_AIR = (8500, 1.2)     # highshelf Hz, dB — gentle air; the choral pad is
                         #   warm and ambient (synth_voice 1.5 keeps more
                         #   intelligibility; the pad gets less sizzle)
PAN = 0.0                # center for the composed stem; ±0.4 L/R spread on
                         #   wide stereo swells (matches synth_pad width —
                         #   pads go wider than leads at ±0.3)


def midi_to_freq(midi: int) -> float:
    """Standard MIDI to Hz conversion."""
    return 440.0 * 2.0 ** ((midi - 69) / 12.0)