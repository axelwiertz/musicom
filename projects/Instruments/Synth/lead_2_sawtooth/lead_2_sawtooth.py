# -*- coding: utf-8 -*-
"""Lead 2 (sawtooth wave, GM81) — musicom instrument constants.

GM81 = "Lead 2 (sawtooth)" — the classic analog monosynth sawtooth wave lead.
The brassier, fuller sibling of the square wave (GM80): saw = all harmonics
(even+odd) at 1/n amplitude, producing a warm, buzzy, singing tone. The
defining waveform of 80s synth-pop leads, prog-rock solos (Rush, Yes),
house/techno saw leads, and every analog polysynth pad-stack voice
(Prophet-5, Jupiter-8, Oberheim OB-X).

Distinct from GM80 Lead 1 (square — hollow, odd-harmonics only, aggressive)
and GM82 Lead 3 (calliope — mellow pipe/sine lead). GM81 saw is the FULLEST,
WARMEST lead waveform: a sawtooth oscillator with mild low-pass filtering
to round the edge, producing the classic "singing saw" polysynth lead.

Enum note: `structures/instrument.py` `MidiInstrument` exposes only 10
instruments and has NO saw-lead constant. Use the raw GM number 81; the
registry is the full KB.

Synthesis note: primary is Polysynth (polyBLEP subtractive, the exact
analog-synth architecture: a sawtooth oscillator, mild 24dB low-pass filter,
ADSR envelope — the saw is the whole identity). PhaseModSynth (FM saw) and
Additive (saw harmonic stack) are the fallbacks.
"""

MIDI_PROGRAM = 81
GM_NAME = "Lead 2 (sawtooth)"
# RenderPipeline stem label: GM_PROGRAMS[81] = "Lead 2 (sawtooth)" ->
# sanitized (spaces -> _, parens stripped) = Lead_2_sawtooth. FluidR3
# preset 81 = "Sawtooth Wave" (internal SF2 name differs cosmetically, no
# routing impact — stems are labelled from GM_PROGRAMS, not the SF2).
STEM_LABEL = "Lead_2_sawtooth"

# MIDI ranges (sounding pitch; the GM saw-lead patch plays the full
# keyboard — empirical FluidR3 sweep 24–108 all audible, no gaps — the band
# below is the idiomatic WRITING register: the classic analog polysynth
# saw lead sits in the upper treble, cutting through a mix)
RANGE_MIN = 36       # C2 — bottom (below C2 the saw wave is sub-bass rumble)
RANGE_MAX = 96       # C7 — top (above C7 the patch thins to a buzzy squeak)
SOLO_RANGE = (60, 84)   # C4–C6 — solo lead zone: the sawtooth heart
SWEET_SPOT = (64, 79)   # E4–G5 — the classic polysynth saw lead register:
                        #   warm, singing, cutting through any mix

# Register zones
ZONES = {
    "low": (36, 59),      # C2–B3 — saw floor: drone, bass line, pad root
                         #   (saw bass is usable but synth_bass_1/2 are
                         #   more idiomatic for bass lines)
    "mid": (60, 71),      # C4–B4 — PRIMARY lead register: saw melody,
                         #   arpeggios, riff lines (the "singing" zone)
    "high": (72, 84),     # C5–C6 — bright lead top: cutting synth solo,
                         #   octave-doubled lines, layered pads
    "top_extension": (85, 96),  # C6–C7 — thin sparkle: risers, squeaks
}

# Articulation defaults (velocity, duration_factor)
# The sawtooth wave lead articulations map to classic analog synth gestures:
# the "lead" is the signature (warm sustained line), "legato" for the
# classic monosynth/sequencer glide, "staccato" for rhythmic saw blips.
ARTICULATIONS = {
    "lead": (78, 1.0),       # sustained saw note — THE signature:
                             #   the polysynth lead (gate held through the
                             #   phrase, like Prophet-5 / Jupiter-8 pads)
    "legato": (72, 0.95),    # legato transition — smooth note-to-note
                             #   (the envelope doesn't retrigger, classic
                             #   monosynth legato)
    "staccato": (68, 0.25),  # short blip — rhythmic saw stab, arpeggiated
                             #   riff (the classic saw "stab" sound)
    "accent": (96, 0.70),    # hard attack — downbeat punch, lead entrance
    "portamento": (70, 1.2), # glide note — the polysynth legato slide
                             #   (requires pitch-bend in MIDI; a chromatic
                             #   run is the SF2-compatible approximation)
    "pulse": (75, 0.6),      # pulse-width rhythmic gate — saw gated by the
                             #   envelope for rhythmic riffs
    "trill": (76, 0.18),     # rapid octave/key trill — the classic
                             #   polysynth ornament (fast repeated note)
    "marcato": (90, 0.85),   # accented entrance — marcato lead note
    "sfz": (100, 0.35),      # sforzando hit — hard accent, then fast cut
}

# Synthesis engine recommendation
SYNTHESIS = "polysynth"  # sound/synthesis/polysynth.py PolyVoice — the
                         # polyBLEP subtractive architecture: a sawtooth
                         # oscillator through a 24dB multimode filter +
                         # ADSR envelope is the EXACT model of the classic
                         # analog polysynth (Prophet-5, Jupiter-8, OB-X
                         # saw lead). POLYPHONIC so leads and octave-doubled
                         # lines work.
POLYSYNTH_DEFAULTS = {
    "osc1_waveform": "saw",          # the raw sawtooth wave — THE identity
                                     #   (all harmonics, warm, buzzy, singing)
    "osc2_waveform": "saw",
    "osc2_detune_cents": 3.0,        # SLIGHT detune — unlike the pure monosynth
                                     #   square, the saw lead benefits from a
                                     #   whisper of detune for that classic
                                     #   "thick analog" chorus (3 cents =
                                     #   barely perceptible, no beating)
    "osc3_waveform": None,            # no third osc — two detuned saws are
                                     #   the classic polysynth recipe
    "osc3_level": 0.0,
    "filter_cutoff": 8000.0,          # moderate cutoff — let the saw's natural
                                     #   warmth through but round the edge
                                     #   slightly (the saw is all-harmonic;
                                     #   a 12 kHz cutoff like the square would
                                     #   be too bright/buzzy for a singing lead)
    "filter_resonance": 0.20,         # slight peak — a touch of filter
                                     #   emphasis around the cutoff for a
                                     #   subtle "honk" on the lead notes
    "filter_env_amount": 0.15,        # moderate per-note filter open — the
                                     #   attack transient opens slightly for
                                     #   punch, then settles into the warm
                                     #   saw tone
    "env_attack": 0.008,              # fast analog gate (8 ms polysynth
                                     #   attack — slightly slower than the
                                     #   square's 5 ms; the saw has more
                                     #   harmonic energy to build)
    "env_decay": 0.20,                # quick settle into sustain
    "env_sustain": 0.80,              # held while the gate is open — the
                                     #   classic polysynth sustain
    "env_release": 0.25,              # medium release — notes tail with
                                     #   the filter closing gradually
    "unison_voices": 1,               # 1 voice = pure saw lead (2+ would
                                     #   thicken into a synth-brass/pad)
}
SYNTHESIS_DEFAULTS = {
    "instrument": "lead_2_sawtooth",
    **POLYSYNTH_DEFAULTS,
}

# PhaseModSynth alternative — sawtooth via phase modulation (FM saw)
FM_DEFAULTS = {
    "carrier_shape": "saw",
    "mod_shape": "sine",
    "mod_freq_ratio": 1.5,     # compound modulation — fattens the saw
                               #   into a more complex, PWM-like tone
    "mod_depth": 1.8,           # moderate modulation — keeps the saw
                               #   character while adding subtle movement
    "attack": 0.008,            # fast analog gate
    "release": 0.25,
    "sustain_level": 0.80,
}

# Additive fallback (all-harmonic sawtooth-wave stack)
ADDITIVE_DEFAULTS = {
    "harmonic_count": 10,
    "harmonic_weights": [1.0, 0.5, 0.33, 0.25, 0.20, 0.17, 0.14, 0.12, 0.11, 0.10],
    # Saw wave: all harmonics at 1/n amplitude (1f, 2f, 3f, 4f, 5f, 6f, 7f,
    # 8f, 9f, 10f) — this is the FULLEST, WARMEST harmonic stack in the
    # Synth family
    "attack": 0.008,
    "release": 0.25,
}

# Production defaults
REVERB_TAIL = 2.0        # seconds — hall/plate: slightly longer than the
                         #   square lead (1.8 s); the saw's fuller harmonic
                         #   content benefits from a touch more room bloom;
                         #   too much (>2.4 s) washes out the saw's singing
                         #   clarity
EQ_BODY = (300, -1.5)    # peaking cut Hz, dB — clear low-mid mud from the
                         #   saw's full-spectrum bass frequencies (slightly
                         #   less cut than the square — the saw is warmer
                         #   and wants more body retained)
EQ_PRESENCE = (3500, 2.5)  # peaking boost Hz, dB — the sawtooth bite
                           #   band (the all-harmonic cluster around 3–4 kHz
                           #   gives the saw its singing lead character;
                           #   slightly less boost than the square's 3.0 dB
                           #   — the saw is naturally brighter)
EQ_AIR = (9000, 1.5)     # highshelf Hz, dB — subtle top extension; the saw
                         #   has more natural high-frequency content than
                         #   the square, so the air boost is slightly higher
                         #   (1.5 vs 1.0) to let the shimmer through
PAN = 0.0                # center for the lead voice; ±0.15 L/R spread on
                         #   unison doubles (the saw is warm enough for
                         #   gentle stereo widening)


def midi_to_freq(midi: int) -> float:
    """Standard MIDI to Hz conversion."""
    return 440.0 * 2.0 ** ((midi - 69) / 12.0)