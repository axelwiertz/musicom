# -*- coding: utf-8 -*-
"""Lead 1 (square wave, GM80) — musicom instrument constants.

GM80 = "Lead 1 (square)" — the classic analog monosynth square wave lead.
The defining waveform of 80s synth-pop, video-game chiptune, Kraftwerk's
"The Robots", Giorgio Moroder's square bass/leads, and every 8-bit console
soundtrack. A pure square wave (odd-harmonic-rich, hollow, aggressive) with
minimal filtering — the raw oscillator tone before the filter or envelope
shapes it.

Distinct from GM82 Lead 3 (calliope — pipe/sine lead): GM80 is raw square,
aggressive and hollow, the archetypal monosynth lead. GM81 Lead 2 (sawtooth)
is the brassier saw sibling. GM82 is the mellow pipe cousin.

Enum note: `structures/instrument.py` `MidiInstrument` exposes only 10
instruments and has NO square-lead constant. Use the raw GM number 80; the
registry is the full KB.

Synthesis note: primary is Polysynth (polyBLEP subtractive, the exact
analog-synth architecture: a single square-wave oscillator, no detune needed
— the square is the whole identity; a 24dB low-pass filter shapes the edge;
fast ADSR for punchy monosynth leads).
"""

MIDI_PROGRAM = 80
GM_NAME = "Lead 1 (square)"
# RenderPipeline stem label: GM_PROGRAMS[80] = "Lead 1 (square)" ->
# sanitized (spaces -> _, parens stripped) = Lead_1_square. FluidR3
# preset 80 = "Square Wave" (internal SF2 name differs cosmetically, no
# routing impact — stems are labelled from GM_PROGRAMS, not the SF2).
STEM_LABEL = "Lead_1_square"

# MIDI ranges (sounding pitch; the GM square-lead patch plays the full
# keyboard — empirical FluidR3 sweep 24–108 all audible, no gaps — the band
# below is the idiomatic WRITING register: the classic analog monosynth
# lead sits in the upper treble, cutting through a mix)
RANGE_MIN = 36       # C2 — bottom (below C2 the square wave is sub-bass mud)
RANGE_MAX = 96       # C7 — top (above C7 the patch thins to a squeak)
SOLO_RANGE = (60, 84)   # C4–C6 — solo lead zone: the square-wave heart
SWEET_SPOT = (67, 84)   # G4–C6 — the classic monosynth lead register:
                        #   cutting, hollow, instantly recognisable

# Register zones
ZONES = {
    "low": (36, 59),      # C2–B3 — sub/square floor: drone, bass line,
                         #   pad root (mud below C2)
    "mid": (60, 71),      # C4–B4 — PRIMARY lead register: square melody,
                         #   arpeggios, riff lines
    "high": (72, 84),     # C5–C6 — bright lead top: cutting synth solo,
                         #   chiptune melody, octave-doubled lines
    "top_extension": (85, 96),  # C6–C7 — thin sparkle: risers, squeaks
}

# Articulation defaults (velocity, duration_factor)
# The square wave lead articulations map to classic monosynth gestures:
# the "lead" is the signature (sustained cutting line), "staccato" for
# 8-bit blips, "portamento" for the classic glide between notes.
ARTICULATIONS = {
    "lead": (80, 1.0),       # sustained square note — THE signature:
                             #   the monosynth lead (gate held through the
                             #   phrase, like Kraftwerk / Vangelis)
    "staccato": (68, 0.25),  # short blip — 8-bit game, arpeggiated riff
                             #   (the classic square wave "blip" sound)
    "accent": (96, 0.70),    # hard attack — downbeat punch, lead entrance
    "portamento": (72, 1.2), # glide note — the monosynth legato slide
                             #   (requires pitch-bend in MIDI; a chromatic
                             #   run is the SF2-compatible approximation)
    "pulse": (75, 0.6),      # pulse-width rhythmic gate — square gated
                             #   by the envelope for rhythmic riffs
    "trill": (76, 0.18),     # rapid octave/key trill — the signature
                             #   monosynth ornament (fast repeated note)
    "marcato": (90, 0.85),   # accented entrance — marcato lead note
    "sfz": (100, 0.35),      # sforzando hit — hard accent, then fast cut
}

# Synthesis engine recommendation
SYNTHESIS = "polysynth"  # sound/synthesis/polysynth.py PolyVoice — the
                         # polyBLEP subtractive architecture: a square-wave
                         # oscillator through a 24dB multimode filter +
                         # ADSR envelope is the EXACT model of the classic
                         # analog monosynth (Minimoog, ARP Odyssey, SH-101
                         # square wave lead). POLYPHONIC so leads and
                         # octave-doubled lines work.
POLYSYNTH_DEFAULTS = {
    "osc1_waveform": "square",      # the raw square wave — THE identity
                                   #   (odd-harmonic-rich, hollow, aggressive)
    "osc2_waveform": "square",
    "osc2_detune_cents": 0.0,       # NO detune — the square lead is a pure
                                   #   single-oscillator voice; detuning
                                   #   would read as a pad, not a lead
    "osc3_waveform": None,          # no third osc — monosq purity
    "osc3_level": 0.0,
    "filter_cutoff": 12000.0,       # high cutoff — let the square's natural
                                   #   edge through (the square IS the tone;
                                   #   a low cutoff would turn it into a
                                   #   dark pulse, losing the character)
    "filter_resonance": 0.15,       # slight peak — a touch of filter
                                   #   emphasis around the cutoff for a
                                   #   subtle "honk" on the lead notes
    "filter_env_amount": 0.10,      # subtle per-note filter open — the
                                   #   attack transient opens slightly for
                                   #   punch, then settles
    "env_attack": 0.005,            # fast analog gate (5 ms monosynth
                                   #   attack — the square bites instantly)
    "env_decay": 0.15,              # quick settle into sustain
    "env_sustain": 0.85,            # held while the gate is open — the
                                   #   classic monosynth sustain
    "env_release": 0.20,            # medium release — notes tail cleanly
    "unison_voices": 1,             # 1 voice = pure monosynth lead (2+
                                   #   would thicken into a pad/synth-brass)
}
SYNTHESIS_DEFAULTS = {
    "instrument": "lead_1_square",
    **POLYSYNTH_DEFAULTS,
}

# PhaseModSynth alternative — square-wave via phase modulation (FM square)
FM_DEFAULTS = {
    "carrier_shape": "square",
    "mod_shape": "sine",
    "mod_freq_ratio": 2.0,     # doubling modulation — fattens the square
                               #   into a more complex, PWM-like tone
    "mod_depth": 1.5,           # gentle modulation — keeps the square
                               #   character while adding subtle movement
    "attack": 0.005,            # fast analog gate
    "release": 0.20,
    "sustain_level": 0.85,
}

# Additive fallback (odd-harmonic square-wave stack)
ADDITIVE_DEFAULTS = {
    "harmonic_count": 9,
    "harmonic_weights": [1.0, 0.0, 0.33, 0.0, 0.20, 0.0, 0.14, 0.0, 0.11],
    # Square wave: only odd harmonics (1f, 3f, 5f, 7f, 9f) at 1/n amplitude
    "attack": 0.005,
    "release": 0.20,
}

# Production defaults
REVERB_TAIL = 1.8        # seconds — hall/plate: shorter than the brass
                         #   pads (2.2–2.6 s); the monosynth lead wants a
                         #   tighter space so the square wave cuts cleanly;
                         #   too much room bloom washes out the hollow edge
EQ_BODY = (350, -2.0)    # peaking cut Hz, dB — clear low-mid mud from the
                         #   square's bass frequencies
EQ_PRESENCE = (3500, 3.0)  # peaking boost Hz, dB — the square-wave bite
                           #   band (the odd-harmonic cluster around 3–4 kHz
                           #   gives the square its cutting lead character)
EQ_AIR = (9000, 1.0)     # highshelf Hz, dB — subtle top extension; the
                         #   square's own harmonic rolloff provides enough
                         #   edge without extra treble boost
PAN = 0.0                # center for the lead voice; ±0.15 L/R spread on
                         #   unison doubles (the square is aggressive enough
                         #   without wide panning)


def midi_to_freq(midi: int) -> float:
    """Standard MIDI to Hz conversion."""
    return 440.0 * 2.0 ** ((midi - 69) / 12.0)