# -*- coding: utf-8 -*-
"""Lead 4 (chiff wave, GM83) — musicom instrument constants.

GM83 = "Lead 4 (chiff)" — the breathy, chiff-attack synth lead. The "chiff"
is the brief transient burst of wind noise that occurs when an organ pipe first
speaks before settling into its steady tone. As a GM synth lead, this patch
mimics that quality: an initial burst of chiff/breath noise that decays into a
near-sine sustained tone — rich, breathy, organic, with a pipe-like body.

The chiff-lead sits between the hollow square (GM80), the warm saw (GM81), and
the mellow calliope pipe (GM82) in the lead family. Its defining character is
the *attack transient*: the chiff is the event, not the sustain. Unlike the
square (aggressive raw tone) and saw (full buzzy spectrum), the chiff lead is
gentler and more atmospheric — a "windy" synth lead useful for ambient leads,
breathy melodies, and textural pad lines.

Compare the Lead series siblings:
- GM80 Lead 1 (square): odd-harmonic, hollow, aggressive — the 8-bit monosynth
- GM81 Lead 2 (sawtooth): all-harmonic, warm, buzzy — the singing polysynth
- GM82 Lead 3 (calliope): near-sine, mellow, pipe-like — the carnival steamer
- GM83 Lead 4 (chiff): sine+noise attack, breathy, pipe-with-wind — the chiff lead

Enum note: `structures/instrument.py` `MidiInstrument` exposes only 10
instruments and has NO chiff-lead constant. Use the raw GM number 83; the
registry is the full KB.

Synthesis notes:
Primary: PhaseModSynth (sine carrier + gentle modulation + noise envelope
in the attack = the chiff transient + pipe body). The chiff is modelled by
a short noise burst (~60 ms) gated into the attack of a sine-based pipe tone.
Polysynth (saw + filtered noise blend with fast envelope on the noise) is
the fallback.
"""

MIDI_PROGRAM = 83
GM_NAME = "Lead 4 (chiff)"
# RenderPipeline stem label: GM_PROGRAMS[83] = "Lead 4 (chiff)" ->
# sanitized (spaces -> _, parens stripped) = Lead_4_chiff. FluidR3
# preset 83 = "Chiff Lead" (presumed — internal SF2 name may differ
# cosmetically, no routing impact — stems are labelled from GM_PROGRAMS).
STEM_LABEL = "Lead_4_chiff"

# MIDI ranges (sounding pitch; the GM chiff-lead patch plays the full
# keyboard — empirical FluidR3 sweep 24–108 all audible, no gaps — the band
# below is the idiomatic WRITING register: the chiff lead's breathy attack
# is most perceptible in the mid-high treble zone)
RANGE_MIN = 48       # C3 — bottom (below C3 the chiff transient thins to a
                     #   short breath rattle with no defined pitch)
RANGE_MAX = 96       # C7 — top (above C7 the chiff attacks lose their body
                     #   and the patch becomes a thin whistle-squeak)
SOLO_RANGE = (60, 84)   # C4–C6 — solo lead zone: the chiff-lead's heart
SWEET_SPOT = (67, 84)   # G4–C6 — the chiff transient is most perceptible
                        #   here: the breath noise has room to speak before
                        #   the pipe body settles

# Register zones
ZONES = {
    "low": (48, 59),      # C3–B3 — breathy floor: dark, atmospheric drone,
                         #   pad texture (chiff still audible as a puff)
    "mid": (60, 71),      # C4–B4 — PRIMARY lead register: chiff melody,
                         #   breathy lead lines, atmospheric phrases
    "high": (72, 84),     # C5–C6 — bright chiff top: the transient is
                         #   shortest here, pipe dominates; cutting solo,
                         #   ethereal melody
    "top_extension": (85, 96),  # C6–C7 — thin sparkle: chiff is mostly
                              #   gone, pipe shimmer remains; risers, air
}

# Articulation defaults (velocity, duration_factor)
# The chiff lead articulations emphasise the breathy attack transient:
# "chiff" is the signature (note with full chiff transient), "breath" for
# pure chiff-no-attack stabs, "pipe" for smooth no-chiff sustained notes.
ARTICULATIONS = {
    "chiff": (78, 1.0),      # full chiff note — THE signature: the breath
                             #   pfft attack settles into the pipe tone
    "breath": (68, 0.30),    # chiff-only stab — the transient without the
                             #   body: a breath puff (the chiff is the note)
    "pipe": (72, 0.95),      # smooth sustained — minimised chiff, pure
                             #   pipe body (like Lead 3 calliope)
    "accent": (90, 0.70),    # hard chiff attack — emphasises the transient:
                             #   the "whoosh-pfft" entrance
    "staccato": (70, 0.25),  # short chiff blip — quick breath puff with a
                             #   touch of pipe body
    "trill": (76, 0.20),     # rapid chiff notes — the transient speaks each
                             #   time, creating a percussive pitter-patter
    "marcato": (86, 0.85),   # accented entrance — marcato chiff lead note
    "sfz": (95, 0.35),       # sforzando chiff hit — hard transient, quick
                             #   decay into silence (the chiff alone)
}

# Synthesis engine recommendation
SYNTHESIS = "phase_mod"  # sound/synthesis/phase_mod.py PhaseModSynth —
                         #   sine carrier + gentle modulation = the pipe
                         #   body; the chiff comes from a noise burst in
                         #   the attack envelope.
                         #
                         # The chiff-transient recipe:
                         #   phase_mod sine carrier (pipe body) + additive
                         #   noise gate in attack = the full chiff-lead.
                         #   The modulation is shallow — just enough to
                         #   fatten the sine into a pipe stack (mod_depth
                         #   1.5, between flute 1.5 and calliope 1.8).
                         #   The attack is fast (0.01 s) so the chiff
                         #   transient speaks immediately before the pipe
                         #   body settles.
                         #
                         # Contrast the saw-carrier leads (GM81 saw,
                         #   synth brass) — the chiff is a SINE+NOISE
                         #   voice, not a saw voice.
FM_DEFAULTS = {
    "carrier_shape": "sine",    # the pipe fundamental (NOT saw — chiff
                               #   is a wind instrument, not a buzzer)
    "mod_shape": "sine",
    "mod_freq_ratio": 1.0,      # fundamental modulation — fattens the sine
                               #   into a pipe-like stack with subtle warmth
    "mod_depth": 1.5,           # between flute 1.5 and calliope 1.8 — the
                               #   chiff lead is brighter than a flute but
                               #   gentler than a calliope pipe; the chiff
                               #   does the work, not the modulation
    "attack": 0.01,             # fast gate — the chiff transient needs to
                               #   speak immediately (< 30 ms) before the
                               #   pipe body settles into its steady tone;
                               #   a slow attack would smear the transient
    "release": 0.15,            # medium release — the pipe body tails off
                               #   gently, like air draining from a wind
                               #   chest
    "sustain_level": 0.85,      # held while the gate is open
}
SYNTHESIS_DEFAULTS = {
    "instrument": "lead_4_chiff",
    **FM_DEFAULTS,
}

# Polysynth alternative — saw + filtered noise blend
POLYSYNTH_DEFAULTS = {
    "osc1_waveform": "sine",          # the pipe body
    "osc2_waveform": "noise",         # chiff transient (white noise gated
                                     #   in the attack, then decays)
    "osc2_level": 0.35,              # noise blended at 35% — the chiff is
                                     #   a transient, not a constant hiss
    "osc3_waveform": None,
    "osc3_level": 0.0,
    "filter_cutoff": 6000.0,         # moderate cutoff — let the chiff
                                     #   through but round the pipe body
    "filter_resonance": 0.10,        # slight peak — a touch of presence
    "filter_env_amount": 0.20,       # per-note filter open — the chiff
                                     #   opens the filter, then settles
    "env_attack": 0.008,             # fast gate for the chiff
    "env_decay": 0.15,               # settle into the pipe body
    "env_sustain": 0.80,
    "env_release": 0.20,
    "unison_voices": 1,
}

# Additive alternative — pipe-like harmonic stack with chiff noise partial
ADDITIVE_DEFAULTS = {
    "harmonic_count": 6,
    "harmonic_weights": [1.0, 0.45, 0.25, 0.15, 0.08, 0.04],
    # A pipe-like rolloff: strong fundamental, gentle taper (gentler than
    # the calliope 0.55/0.30/0.18 — the chiff lead has less upper body;
    # the chiff transient carries the brightness instead)
    "attack": 0.008,
    "release": 0.15,
}

# AirPipe physical model (tertiary) — sound/synthesis/air_pipe.py: a
# pressure-driven flue pipe IS the chiff-physics (the initial air puff
# IS the chiff transient, same as real organ pipe speech)
AIRPIPE_DEFAULTS = {
    "stopped": False,       # open pipe (full harmonic series)
    "pressure": 0.5,        # moderate — below the 0.75 overblow threshold;
                            #   the chiff transient comes from the initial
                            #   pressure surge in the pipe mouth physics
    "length_scale": 1.0,
}

# Production defaults
REVERB_TAIL = 2.2        # seconds — hall/plate: slightly longer than the
                         #   square/saw leads (1.8–2.0 s); the chiff lead's
                         #   breathy character benefits from a hall bloom
                         #   that extends the chiff transient's airy tail;
                         #   too much (>2.6 s) washes the chiff into a
                         #   shapeless whoosh
EQ_BODY = (350, -1.5)    # peaking cut Hz, dB — reduce low-mid boxiness
                         #   from the pipe body (less cut than the square's
                         #   -2.0 dB — the chiff is airier and needs more
                         #   warmth retained)
EQ_PRESENCE = (3500, 2.5)  # peaking boost Hz, dB — the chiff-presence band:
                           #   the breath transient's spectral peak sits
                           #   around 3–4 kHz; a moderate boost helps the
                           #   chiff cut through without being harsh
EQ_AIR = (9500, 2.0)     # highshelf Hz, dB — chiff-air top extension: the
                         #   breath noise has significant energy in the
                         #   8–12 kHz band (wind hiss); a gentle shelf
                         #   brings out the chiff's airy character
PAN = 0.0                # center for the lead voice; ±0.2 L/R spread on
                         #   unison doubles (the chiff is atmospheric
                         #   enough for subtle stereo widening)


def midi_to_freq(midi: int) -> float:
    """Standard MIDI to Hz conversion."""
    return 440.0 * 2.0 ** ((midi - 69) / 12.0)