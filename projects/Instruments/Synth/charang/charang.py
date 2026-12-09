# -*- coding: utf-8 -*-
"""Lead 5 (charang wave, GM84) — musicom instrument constants.

GM84 = "Lead 5 (charang)" — the bright, buzzy, fuzz-like synth lead. The
most aggressive and cutting lead in the GM Lead series. A sawtooth core run
through a waveshaping clipper / fuzz stage that folds the waveform, creating
a dense, bright, buzzy spectrum — the "angry bee" lead.

Named after the *charango* (small Andean string instrument) but realised as
a heavily processed sawtooth lead: the waveshaping foldover generates
additional partials above the normal sawtooth series, giving the charang its
distinctive fuzz/buzz character. The fuzz is present from note-on — no
envelope delay on the waveshaper.

Compare the Lead series siblings:
- GM80 Lead 1 (square): odd-harmonic, hollow, aggressive — the 8-bit monosynth
- GM81 Lead 2 (sawtooth): all-harmonic, warm, buzzy — the singing polysynth
- GM82 Lead 3 (calliope): near-sine, mellow, pipe-like — the carnival steamer
- GM83 Lead 4 (chiff): sine+noise attack, breathy, pipe-with-wind — the chiff lead
- GM84 Lead 5 (charang): saw+fuzz, bright, buzzy, cutting — the fuzz lead

Enum note: `structures/instrument.py` `MidiInstrument` exposes only 10
instruments and has NO charang-lead constant. Use the raw GM number 84; the
registry is the full KB.

Synthesis note: primary is PhaseModSynth (saw carrier, high mod ratio 3.0,
high mod depth 4.5 — the PM foldover IS the fuzz). Secondary is Polysynth
(saw + waveshaping saturation).
"""

MIDI_PROGRAM = 84
GM_NAME = "Lead 5 (charang)"
# RenderPipeline stem label: GM_PROGRAMS[84] = "Lead 5 (charang)" ->
# sanitized (spaces -> _, parens stripped) = Lead_5_charang. FluidR3
# preset 84 = "Charang" (internal SF2 name differs cosmetically, no
# routing impact — stems are labelled from GM_PROGRAMS, not the SF2).
STEM_LABEL = "Lead_5_charang"

# MIDI ranges (sounding pitch; the GM charang patch plays the full
# keyboard — empirical FluidR3 sweep 24–108 all audible, no gaps — the band
# below is the idiomatic WRITING register: the charang fuzz cuts best in
# the mid-high treble zone)
RANGE_MIN = 48       # C3 — bottom (below C3 the fuzz thickens into a buzzy
                     #   drone with reduced pitch definition)
RANGE_MAX = 96       # C7 — top (above C7 the waveshaping foldover creates
                     #   inharmonic squeal rather than pitched fuzz)
SOLO_RANGE = (60, 84)   # C4–C6 — solo lead zone: the fuzz lead's heart
SWEET_SPOT = (67, 84)   # G4–C6 — the classic charang lead register:
                        #   maximum fuzz cut-through, the "angry bee" zone

# Register zones
ZONES = {
    "low": (48, 59),      # C3–B3 — buzzy floor: fuzz drone, rhythm comp,
                         #   dark aggressive pad texture
    "mid": (60, 71),      # C4–B4 — PRIMARY lead register: charang melody,
                         #   aggressive riffs, fuzz lead lines
    "high": (72, 84),     # C5–C6 — bright fuzz top: piercing lead,
                         #   "angry bee" zone, maximum cut-through
    "top_extension": (85, 96),  # C6–C7 — thin squeal: fuzz foldover
                              #   creates inharmonic top; risers, squeals
}

# Articulation defaults (velocity, duration_factor)
# The charang lead articulations map to classic aggressive synth gestures:
# "lead" is the signature (sustained fuzz line), "fuzz" for extra drive,
# "squeal" for the extreme top.
ARTICULATIONS = {
    "lead": (82, 1.0),       # sustained fuzz note — THE signature:
                             #   the charang lead (gate held through the
                             #   phrase, cutting through a dense mix)
    "fuzz": (88, 0.90),      # emphasised fuzz — extra waveshaping drive,
                             #   buzzier, more aggressive
    "staccato": (72, 0.25),  # short fuzz blip — aggressive, cutting stab,
                             #   the "angry bee" blip
    "accent": (96, 0.70),    # hard fuzz attack — the "buzzy" downbeat
                             #   entrance, emphasis
    "squeal": (100, 0.35),   # pinch-squeal — high fuzz foldover, extreme
                             #   brightness, piercing transient
    "trill": (78, 0.18),     # rapid fuzz notes — each note fires with full
                             #   fuzz attack; fast repetition
    "marcato": (90, 0.85),   # accented entrance — marcato charang lead note
    "sfz": (98, 0.30),       # sforzando fuzz hit — hard transient, then
                             #   fast cut (the fuzz stab alone)
}

# Synthesis engine recommendation
SYNTHESIS = "phase_mod"  # sound/synthesis/phase_mod.py PhaseModSynth — the
                         # saw carrier + high-ratio/high-depth phase
                         # modulation creates the signature fuzz/buzz via
                         # PM foldover. The HIGHEST mod depth and ratio in
                         # the synth lead set (contrast square 1.5, saw 2.2,
                         # calliope 1.8, chiff 1.5).
FM_DEFAULTS = {
    "carrier_shape": "saw",      # the fuzz core — saw has all harmonics
                                 #   which the PM foldover further enriches
    "mod_shape": "sine",
    "mod_freq_ratio": 3.0,       # HIGH ratio — the PM sidebands spread
                                 #   across the spectrum, creating the dense
                                 #   fuzz/buzz character (contrast: saw
                                 #   2.0, calliope 1.0, chiff 1.0)
    "mod_depth": 4.5,            # HIGHEST depth in the Lead series — the
                                 #   heavy modulation folds the waveform
                                 #   into the signature fuzz/buzz tone
                                 #   (contrast: saw 2.2, square 1.5,
                                 #   calliope 1.8, chiff 1.5)
    "attack": 0.005,             # instant fuzz gate — the waveshaper fires
                                 #   immediately with no delay; the fuzz is
                                 #   present from note-on
    "release": 0.15,             # fast release — the fuzz cuts off cleanly;
                                 #   long release smears the aggressive edge
    "sustain_level": 0.85,       # held while the gate is open
}
SYNTHESIS_DEFAULTS = {
    "instrument": "charang",
    **FM_DEFAULTS,
}

# Polysynth alternative — subtractive saw + waveshaping saturation
POLYSYNTH_DEFAULTS = {
    "osc1_waveform": "saw",          # the fuzz core
    "osc2_waveform": "saw",
    "osc2_detune_cents": 3.0,        # narrow detune — tight focused fuzz,
                                     #   NOT a wide pad (contrast synth_pad
                                     #   12c, warm_pad 15c)
    "osc3_waveform": None,
    "osc3_level": 0.0,
    "filter_cutoff": 8000.0,         # high cutoff — let the fuzz through;
                                     #   the waveshaping foldover IS the
                                     #   tone, filtering it would dull it
    "filter_resonance": 0.20,        # moderate resonance — a touch of
                                     #   emphasis for the fuzz edge
    "filter_env_amount": 0.15,       # per-note filter open — the fuzz
                                     #   envelope opens the filter slightly
                                     #   for attack punch
    "env_attack": 0.005,             # instant fuzz gate
    "env_decay": 0.12,               # quick settle into sustain
    "env_sustain": 0.85,
    "env_release": 0.15,             # fast release
    "unison_voices": 1,              # 1 voice = pure fuzz lead (2+ would
                                     #   thicken into a fuzz pad)
    "saturation": 0.70,              # soft-clip waveshaping — the fuzz
                                     #   character; folds the saw waveform
                                     #   into the buzzy charang tone
}

# Additive fallback — dense all-harmonic stack with strong upper partials
ADDITIVE_DEFAULTS = {
    "harmonic_count": 10,
    "harmonic_weights": [1.0, 0.85, 0.72, 0.60, 0.50, 0.40, 0.30, 0.22, 0.15, 0.10],
    # A SAW-like stack with SLOWER rolloff than a natural saw (the fuzz
    # keeps upper partials stronger — the waveshaping foldover adds energy
    # to the high harmonics)
    "attack": 0.005,
    "release": 0.15,
}

# Production defaults
REVERB_TAIL = 1.6        # seconds — room/plate: the SHORTEST in the Lead
                         #   series (square 1.8, saw 2.0, calliope 2.0,
                         #   chiff 2.2). The fuzz character is inherently
                         #   wide and aggressive; long reverb smears the
                         #   cutting attack into a muddy wash. Keep it tight
                         #   — the fuzz IS the ambience.
EQ_BODY = (350, -2.0)    # peaking cut Hz, dB — clear low-mid mud from the
                         #   fuzz waveshaping (the foldover piles energy
                         #   into the low-mid; less cut would leave a boxy
                         #   fuzz drone)
EQ_PRESENCE = (3500, 3.5)  # peaking boost Hz, dB — THE charang EQ move:
                           #   the fuzz/buzz band lives in the 3–4 kHz
                           #   region where the foldover creates maximum
                           #   cutting presence; the HIGHEST presence boost
                           #   in the Lead series
EQ_AIR = (9000, 1.5)     # highshelf Hz, dB — subtle top extension; the
                         #   fuzz foldover already creates significant
                         #   energy in the 6–10 kHz band; a gentle shelf
                         #   lifts the air without adding harsh sibilance
PAN = 0.0                # center for the lead voice; ±0.25 L/R spread on
                         #   unison doubles (the charang is aggressive
                         #   enough for moderate stereo widening)


def midi_to_freq(midi: int) -> float:
    """Standard MIDI to Hz conversion."""
    return 440.0 * 2.0 ** ((midi - 69) / 12.0)
