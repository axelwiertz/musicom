# -*- coding: utf-8 -*-
"""Ferroflux — West Coast wavefolded bass/pad voice.

Identity: A continuously evolving electronic timbre based on West Coast
synthesis (complex oscillator → wavefolder → lowpass gate). The saw-core
waveform is folded by a Serge-style wavefolder at moderate depth, producing
a spectrum where the 2nd and 3rd harmonics dominate over the fundamental —
a timbre that reads as simultaneously warm (strong low-mid body) and bright
(dense folded harmonics). The vactrol-style lowpass gate gives natural
exponential decay dynamics, like a Buchla Music Easel.

The name "Ferroflux" evokes the continuous, morphing energy field of a
ferromagnetic flux — a flowing, organic sound that never sits still.

Engine: WestCoastVoice (sound/synthesis/west_coast.py).
"""

import numpy as np

MIDI_PROGRAM = 19           # GM stand-in: Church Organ (real audio = West Coast engine)
GM_NAME = "Ferroflux"
STEM_LABEL = "Ferroflux"

# Range: C2 (36) to C7 (96) — bass/pad/lead tessitura
RANGE_MIN = 36
RANGE_MAX = 96

# Solo range: where the wavefolded character is most articulate
SOLO_RANGE = (48, 84)       # C3–C6

# Sweet spot: richest folded-harmonic content, clearest pitch
SWEET_SPOT = (52, 79)       # E3–G5

ZONES = {
    "low":      (36, 47),   # C2–B2: deep sub-bass, wavefolded rumble
    "mid_low":  (48, 59),   # C3–B3: bass body, h2/h3 fold dominance
    "mid":      (60, 79),   # C4–G5: primary voice — clearest folded harmonics
    "high":     (80, 96),   # G5–C7: bright wavefolded top, glassy
}

# Articulations: (velocity, duration_factor) — mapped to West Coast params
ARTICULATIONS = {
    "sustain":  (72, 1.0),  # default sustained pad — continuous wavefold
    "bloom":    (68, 1.2),  # slow swell — LPG opens gradually
    "stab":     (90, 0.3),  # short percussive stab — fast LPG decay
    "bass":     (78, 0.8),  # bass note — tight LPG, low cutoff
    "drone":    (60, 1.0),  # held drone — minimal fold, steady tone
    "accent":   (95, 0.6),  # hard accent — aggressive fold + fast attack
    "ghost":    (45, 0.2),  # ghost note — low vel, short, muted
}

# Synthesis engine
SYNTHESIS = "west_coast"    # sound/synthesis/west_coast.py WestCoastVoice

# Default synthesis parameters for Ferroflux
WEST_COAST_DEFAULTS = {
    "wavefolder_amount": 1.5,   # moderate fold — h2/h3 dominate over f0
    "cutoff": 3500.0,           # LPG initial cutoff — bright but round
    "decay": 0.45,              # LPG decay — medium vactrol release
    "waveform": "saw",          # saw core — rich harmonic seed for folding
    "volume": 0.75,             # output level — headroom for fold peaks
}

SYNTHESIS_DEFAULTS = {
    "instrument": "ferroflux",
    "sample_rate": 44100,
}

# Production defaults — the Ferroflux blooms in a medium hall
REVERB_TAIL = 2.6           # seconds — hall for folded shimmer to develop
EQ_BODY = (250, -2.5)      # cut Hz, dB — reduce low-mid mud (saw + fold)
EQ_PRESENCE = (2800, 2.5)  # boost Hz, dB — the folded-harmonic presence band
EQ_AIR = (7000, 1.5)       # highshelf Hz, dB — air for the folded top
PAN = 0.0                  # centre


def midi_to_freq(midi: int) -> float:
    """Standard MIDI to Hz conversion (A4 = 440 Hz, A4 = MIDI 69)."""
    return 440.0 * 2.0 ** ((midi - 69) / 12.0)


def render_note(
    freq: float,
    duration: float,
    wavefolder_amount: float = 1.5,
    cutoff: float = 3500.0,
    decay: float = 0.45,
    waveform: str = "saw",
    volume: float = 0.75,
    sample_rate: int = 44100,
) -> np.ndarray:
    """Render a Ferroflux note using West Coast synthesis.

    The saw core is folded by a Serge-style wavefolder at moderate depth,
    creating a spectrum where h2/h3 dominate. The vactrol-style LPG shapes
    the note's natural dynamics.

    Args:
        freq: Fundamental frequency in Hz.
        duration: Note duration in seconds.
        wavefolder_amount: Wavefolder depth (0 = no fold, higher = more fold).
        cutoff: LPG initial cutoff frequency (Hz).
        decay: LPG decay rate (0-1, higher = faster decay to low cutoff).
        waveform: Core waveform ("saw", "sine", "square").
        volume: Output amplitude (0-1).
        sample_rate: Audio sample rate.

    Returns:
        Mono audio array, float32, DC-removed, peak-normalized.
    """
    from sound.synthesis.west_coast import WestCoastVoice

    voice = WestCoastVoice(sample_rate=int(sample_rate))
    audio = voice.render_note(
        freq=freq,
        duration=duration,
        wavefolder_amount=wavefolder_amount,
        cutoff=cutoff,
        decay=decay,
        waveform=waveform,
        volume=volume,
    )

    # DC removal
    audio = audio - np.mean(audio)

    # Peak normalize to 0.95
    peak = np.max(np.abs(audio))
    if peak > 0.0:
        audio = audio / peak * 0.95

    return audio.astype(np.float32)