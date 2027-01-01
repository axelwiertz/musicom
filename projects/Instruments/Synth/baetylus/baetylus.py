# -*- coding: utf-8 -*-
"""Baetylus — ritual stopped-stone flue pipes (musicom instrument constants).

Companion to instrument.md. Import in compositions to get MIDI program,
range zones, articulations, and synthesis defaults in one place.

Identity: A set of hollow stopped stone/ceramic flue pipes, inspired by the
ancient Greek baitylos (sacred meteorite/standing stone) — ritual aerophones
whose breath pressure IS the expressive parameter. The stopped-pipe resonator
produces ONLY odd harmonics (1:3:5:7:...), creating a dark, hollow, subterranean
tone — the voice of the earth breathing.

At low pressure (p=0.25-0.40) the tone is breathy, ethereal, wind-through-cavern.
At medium pressure (p=0.45-0.65) the fundamental blooms with warm odd-harmonic
richness — the "oracular" voice.
At high pressure (p>0.75) the pipe overblows: energy shifts from the fundamental
to the 3rd harmonic (an octave+fifth above), producing a dramatic spectral shift
like the oracle's voice rising in intensity.

GM has NO dedicated stone-pipe or stopped-flue patch. Stand-in program 97 (free
FX slot) is used ONLY for MIDI export identification; the actual audio always
comes from the AirPipe synthesis engine, never the soundfont.

Synthesis engine: AirPipe (sound/synthesis/air_pipe.py) with stopped=True,
variable pressure, optional air_mod for breath vibrato.
"""

import numpy as np

MIDI_PROGRAM = 97           # GM stand-in: free FX slot (no FluidR3 preset)
GM_NAME = "Baetylus"
STEM_LABEL = "Baetylus"     # Stem-file label for RenderPipeline

# Range: C3 (48) to C7 (96) — the stopped stone pipes span a wide compass;
# below C3 the pipe becomes impractically long, above C7 the stone walls
# are too thin to resonate
RANGE_MIN = 48
RANGE_MAX = 96

# Solo range: where the odd-harmonic stopped-pipe voice cuts through
SOLO_RANGE = (60, 84)       # C4-C6

# Sweet spot: the richest oracular register — full fundamental with
# warm 3rd and 5th partials
SWEET_SPOT = (60, 79)       # C4-G5

ZONES = {
    "low":      (48, 59),   # C3-B3, dark register — breathy, cavernous, subterranean
    "mid":      (60, 79),   # C4-G5, sweet zone — full oracular voice, richest partials
    "high":     (79, 96),   # G5-C7, thin top — ethereal, reedy, almost flute-like
}

# Articulations: presets for AirPipe parameters
# (pressure, stopped, length_scale, air_mod_rate, air_mod_depth)
ARTICULATIONS = {
    "oracle":   dict(pressure=0.55, stopped=True, length_scale=1.0,
                     air_mod_rate=0.0, air_mod_depth=0.0,
                     desc="Default oracular voice — full fundamental, warm odd harmonics"),
    "breathy":  dict(pressure=0.30, stopped=True, length_scale=1.0,
                     air_mod_rate=1.8, air_mod_depth=0.15,
                     desc="Breathy ethereal whisper — low pressure, slight air flutter"),
    "overblow": dict(pressure=0.85, stopped=True, length_scale=1.0,
                     air_mod_rate=0.0, air_mod_depth=0.0,
                     desc="Overblown oracle — energy shifts to 3rd harmonic (12th above)"),
    "swell":    dict(pressure=0.65, stopped=True, length_scale=1.0,
                     air_mod_rate=3.5, air_mod_depth=0.30,
                     desc="Swelling breath — AM vibrato on the air supply"),
    "deep":     dict(pressure=0.50, stopped=True, length_scale=1.25,
                     air_mod_rate=0.0, air_mod_depth=0.0,
                     desc="Deep ceremonial pipes — scaled longer, darker fundamental"),
    "bright":   dict(pressure=0.70, stopped=True, length_scale=0.85,
                     air_mod_rate=0.0, air_mod_depth=0.0,
                     desc="Bright oracle — shorter pipes, richer upper odd harmonics"),
    "flute":    dict(pressure=0.60, stopped=False, length_scale=1.0,
                     air_mod_rate=0.0, air_mod_depth=0.0,
                     desc="Open pipe mode — full harmonic series, brighter flue tone"),
}

# Synthesis engine: AirPipe — physical aerophone model
SYNTHESIS = "air_pipe"

# AirPipe defaults for the Baetylus stopped-stone pipe voice.
PIPE_DEFAULTS = {
    "pressure": 0.55,       # medium pressure — full fundamental, warm odd harmonics
    "stopped": True,        # stopped pipe — only odd harmonics (1,3,5,7...)
    "length_scale": 1.0,    # standard pipe length scaling
    "air_mod_rate": 0.0,    # no LFO modulation by default
    "air_mod_depth": 0.0,   # no air modulation depth
}

SYNTHESIS_DEFAULTS = {
    "instrument": "baetylus",
    "sample_rate": 44100,
    **PIPE_DEFAULTS,
}

# Production defaults — the baetylus needs a resonant stone chamber
REVERB_TAIL = 3.2           # seconds — long stone hall: the pipes' odd-harmonic
                            # warmth blooms in a resonant space; between aeolian
                            # 2.8 and svaram 3.6
EQ_BODY = (280, -2.0)      # peaking cut Hz, dB — reduce low-mid cavernous buildup;
                            # stopped pipes accumulate warmth at 200-400 Hz
EQ_PRESENCE = (2400, 2.5)   # peaking boost Hz, dB — the odd-harmonic "oracular"
                            # presence band: 3rd harmonic (3x f0) and 5th ring
EQ_AIR = (7500, 2.0)        # highshelf Hz, dB — breath air shimmer; less than
                            # aeolian 8000 Hz — the stone pipe is warmer/rounder
PAN = 0.0                   # centre — the oracle voice sits centred


def midi_to_freq(midi: int) -> float:
    """Standard MIDI to Hz conversion (A4 = 440 Hz, A4 = MIDI 69)."""
    return 440.0 * 2.0 ** ((midi - 69) / 12.0)


def render_baetylus_note(
    freq: float,
    duration: float,
    pressure: float = 0.55,
    stopped: bool = True,
    length_scale: float = 1.0,
    air_mod_rate: float = 0.0,
    air_mod_depth: float = 0.0,
    sample_rate: int = 44100,
    **extra,
) -> np.ndarray:
    """Render a Baetylus note using the AirPipe physical aerophone engine.

    Models a stopped stone/ceramic flue pipe: the stopped resonator produces
    only odd harmonics (1:3:5:7:...) — the dark, hollow, oracular character.
    Pressure modulates the timbre from breathy (low) through full (medium) to
    overblown (high, where energy shifts to the 3rd harmonic).

    Args:
        freq: Fundamental frequency in Hz.
        duration: Note duration in seconds.
        pressure: Air supply pressure 0-1 (0.3=breathy, 0.55=full, >0.75=overblow).
        stopped: True=stopped pipe (odd harmonics), False=open pipe.
        length_scale: Pipe length scaling (1.0=standard, >1=longer/darker).
        air_mod_rate: LFO rate for air modulation (Hz, 0=off).
        air_mod_depth: LFO depth for air modulation (0-1).
        sample_rate: Audio sample rate.

    Returns:
        Mono audio array, float32, DC-removed, peak-normalized to 0.95.
    """
    from sound.synthesis.air_pipe import AirPipe

    # Convert freq back to MIDI note for the AirPipe constructor.
    # NOTE: AirPipe's mode_freqs() has a stopped-pipe factor-of-2 bug:
    #   for stopped pipes, mode_freqs returns f0_open * (2k-1) where
    #   f0_open = c/(2L) = 2*desired_f0. So we pass the note one octave
    #   lower (freq/2) so the first mode lands at the correct pitch.
    midi_note = 69 + 12 * np.log2(freq / 440.0)
    if stopped:
        midi_note = midi_note - 12  # compensate for AirPipe stopped-pitch bug

    voice = AirPipe(
        midi_note=float(midi_note),
        pressure=float(pressure),
        stopped=bool(stopped),
        length_scale=float(length_scale),
        sample_rate=int(sample_rate),
        seed=0,
    )

    # Optional air modulation (DAM — Dynamic Aerophone Modelling)
    air_mod = None
    if air_mod_rate > 0 and air_mod_depth > 0:
        def _air_mod(t):
            return air_mod_depth * np.sin(2 * np.pi * air_mod_rate * t)
        air_mod = _air_mod

    audio = voice.render(duration=duration, air_mod=air_mod)

    # DC removal
    audio = audio - np.mean(audio)

    # Gentle fade-out on last 15% to prevent click
    n = len(audio)
    fade_len = int(n * 0.15)
    if fade_len > 0:
        fade = np.linspace(1.0, 0.001, fade_len) ** 1.5
        audio[-fade_len:] *= fade

    # Peak normalize to 0.95
    peak = np.max(np.abs(audio))
    if peak > 0.0:
        audio = audio / peak * 0.95

    return audio.astype(np.float32)


def render_note(freq: float, duration: float, **kwargs) -> np.ndarray:
    """Public entry point matching the synthesis pipeline interface.

    Accepts SYNTHESIS_DEFAULTS as kwargs.
    Returns mono float32 array.
    """
    return render_baetylus_note(freq, duration, **kwargs)