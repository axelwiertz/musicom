# -*- coding: utf-8 -*-
"""Glass Harmonica (Armonica) — musicom instrument constants.

Companion to instrument.md. Import in compositions to get MIDI program,
range zones, articulations, and synthesis defaults in one place.

Identity: Benjamin Franklin's 1761 glass harmonica (armonica) — a set of
nested glass bowls mounted on a horizontal spindle, rotated by a treadle
and played with moistened fingers. The friction of the finger on the glass
rim produces a pure, ethereal singing tone — the closest thing to a
"voice of the angels" ever devised by human hands. Mozart, Beethoven,
Donizetti, and Saint-Saëns all wrote for it. GM has NO dedicated patch;
this is a synthesised timbre, not a soundfont lookup.

The tone is characterised by:
- Near-sine purity (glass bowls ring with almost no upper harmonics)
- Slow onset (the finger must build friction before the bowl "speaks")
- Ethereal, floating sustain (the bowl keeps singing as long as the finger
  traverses its rim)
- A subtle chiff/friction noise at the attack from the moistened finger
- Slight beating between paired contra-rotating bowls
"""

MIDI_PROGRAM = 96
GM_NAME = "Glass Harmonica"
# RenderPipeline stem label: GM_PROGRAMS[96] = "Glass Harmonica" ->
# sanitised stem file trackXX_Glass_Harmonica.wav (space -> underscore).
# No FluidR3 preset at 96 (it's an FX slot) — audio comes from synthesis.
STEM_LABEL = "Glass_Harmonica"

# MIDI ranges (sounding pitch; the real 37-bowl set spans C3–C7 ~48–96;
# extended synthesis range for compositional flexibility)
RANGE_MIN = 36       # C2 — sub-bottom (below C3 the bowl pitch is muddy)
RANGE_MAX = 96       # C7 — top (above C7 the glass disc resonance thins)
SOLO_RANGE = (60, 88)    # C4–E6 — solo focus: the ethereal glass singing band
SWEET_SPOT = (65, 84)    # F4–C6 — fullest glassy/ethereal ring, clearest partials

# Register zones
ZONES = {
    "low": (36, 53),      # C2–F3, sub-bass — dark bowl thrum, sub-aqueous
    "mid_low": (54, 66),  # F#3–F#4, lower body — warm glass hum, cello-like
    "mid_high": (67, 79), # G4–G5, upper body — the classic armonica singing register
    "high": (80, 96),     # Ab5–C7, shimmer top — glass resonance, angelic sparkle
}

# Articulation defaults (velocity, duration_factor)
# Glass harmonica articulations model the finger-on-glass gestures:
# light touch, firm press, portamento slide, tremulant flutter.
ARTICULATIONS = {
    "legato":     (68, 1.0),    # seamless finger slide between bowls — the default
    "sustain":    (72, 1.0),    # sustained finger press — held glass ring
    "swell":      (62, 1.35),   # crescendo bloom — finger pressure builds from light
    "marcato":    (85, 0.85),   # firm finger attack — brighter onset, focused tone
    "staccato":   (60, 0.25),   # quick finger touch — short glass chirp, almost breath
    "accent":     (90, 0.88),   # downbeat entrance — bright finger press, then sustain
    "tremulant":  (64, 1.0),    # gentle finger pressure oscillation — ethereal flutter
    "glissando":  (70, 1.2),    # finger sliding across adjacent bowls — liquid glass slide
    "decay_fade": (50, 1.0),    # phrase-end taper — glass resonance receding into verb
}

# Synthesis engine: PhaseModSynth — the near-sine glass tone with shallow
# PM gives just enough spectral shimmer to read as "glass bowl", not "pure
# oscillator". ModalSynth is the fallback (impulse-excited glass plate modes).
SYNTHESIS = "phase_mod"

FM_DEFAULTS = {
    "carrier_shape": "sine",      # pure sine = the glass bowl fundamental
    "mod_shape": "sine",          # sine-on-sine PM for ethereal shimmer
    "mod_freq_ratio": 1.0,        # at fundamental — sidebands cluster near f0
    "mod_depth": 0.5,             # SHALLOW (0.3–0.8 range) — just enough PM for
                                  # the ethereal glass shiver; >1.0 sounds brassy
    "attack": 0.18,               # slow finger-on-glass pressure building
    "decay": 0.12,                # gentle settling after attack peak
    "sustain_level": 0.88,        # high sustain — the bowl rings continuously
    "release": 0.90,              # long glass resonance tail after finger lifts
    "volume": 0.75,               # headroom for the ethereal shimmer
}

# ModalSynth fallback: impulse-excited glass bowl modes
# Glass bowl modes: fundamental dominant, very weak 2nd mode at ~2.76×,
# higher modes essentially absent — glass is the purest solid resonator.
MODAL_PRESET = None  # custom modes via render_custom
GLASS_BOWL_MODES = [
    (1.00, 1.0, 1.2),    # f0 — dominant, slow decay
    (2.76, 0.08, 2.5),   # first overtone — very weak (glass mode suppression)
    (5.40, 0.03, 4.0),  # second overtone — barely audible
]

SYNTHESIS_DEFAULTS = {
    "instrument": "glass_harmonica",
    "sample_rate": 44100,
}

# Production defaults
REVERB_TAIL = 2.8        # seconds — hall ambiance: the glass harmonica needs
                         # a resonant space to bloom; between bowed_pad 3.0
                         # and warm_pad 3.0; less than harp 3.5
EQ_BODY = (400, -1.8)    # peaking cut Hz, dB — reduce low-mid buildup from
                         # the glass bowl's lower register; glass accumulates
                         # warmth at 300–500 Hz
EQ_PRESENCE = (3200, 3.0)  # peaking boost Hz, dB — the "glass shimmer" band:
                           # the ethereal partial glow that makes glass cut
                           # through a mix without harshness
EQ_AIR = (8500, 2.0)     # highshelf Hz, dB — glass sparkle air; less than
                          # bowed_pad 9000 Hz — the armonica is warmer/rounder
                          # than metallic bowed glass
PAN = 0.0                 # centre for the composed stem; the armonica sits
                          # centred in the stereo field, a disembodied voice


def midi_to_freq(midi: int) -> float:
    """Standard MIDI to Hz conversion (A4 = 440 Hz, A4 = MIDI 69)."""
    return 440.0 * 2.0 ** ((midi - 69) / 12.0)