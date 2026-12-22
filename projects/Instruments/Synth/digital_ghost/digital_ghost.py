# -*- coding: utf-8 -*-
"""Digital Ghost — LFSR-based pitched-noise lead instrument.

Identity: A ghostly, unstable digital entity — an LFSR (linear-feedback shift
register) oscillator clocked at audio rate, producing a hollow, buzzing,
retro-digital timbre. Unlike any analog oscillator (which produces a periodic
waveform) or FM (deterministic sidebands), the LFSR generates a pseudo-random
bit stream whose *statistics* define the pitch — a fundamentally different
sound: a pitched noise with a hollow, arcade-machine character.

Physical model: An 8-bit maximal-length Galois LFSR is clocked at a rate
C = f0 * (2^8 - 1) = f0 * 255. The output bit stream is decoded through a
2-level staircase (R-2R DAC emulation) and post-filtered with a gentle
lowpass. The result is a tunable, hollow buzz — like a haunted TIA chip
(Atari 2600) being played by a ghost.

GM stand-in: program 121 (SFX) — a free GM SFX slot, never used as a real
instrument. The actual audio always comes from the LFSR engine, never
FluidSynth.
"""

import numpy as np

MIDI_PROGRAM = 121           # GM stand-in: free SFX slot
GM_NAME = "Digital Ghost"   # Human-readable name
STEM_LABEL = "Digital_Ghost"  # Stem-file label for RenderPipeline

# Range: C3 (48) to C7 (96) — the LFSR is tunable across 4 octaves
# 8-bit LFSR: period=255, max tunable note at os=8 → ~F5 (MIDI 77, 622.6 Hz)
# Above F5: unstable noise character (the "ghost wail" effect)
RANGE_MIN = 48
RANGE_MAX = 96

# Solo range: where the ghostly buzz cuts through best
SOLO_RANGE = (60, 84)       # C4-C6

# Sweet spot: the most articulate, hollow zone
SWEET_SPOT = (64, 79)       # E4-G5

ZONES = {
    "low":   (48, 60),      # C3-C4: dark, grumbly, unstable noise
    "mid":   (60, 79),      # C4-G5: sweet spot, hollow and articulate
    "high":  (79, 96),      # G5-C7: thin, piercing digital shriek
}

# Articulations: (bits, staircase, tone_hz, attack_s, release_s, amp)
# bits=8 → bright hollow buzz, bits=10 → default ghost, bits=16 → noise character
ARTICULATIONS = {
    "ghost":    dict(bits=8, staircase=2, tone=1500.0, attack=0.008, release=0.15, amp=0.75,
                     desc="Default ghost — 8-bit LFSR, stepped DAC, gentle LP"),
    "hollow":   dict(bits=8,  staircase=1, tone=2500.0, attack=0.005, release=0.10, amp=0.80,
                     desc="Bright hollow buzz — 8-bit pure 2-level, less LP"),
    "dark":     dict(bits=10, staircase=2, tone=800.0,  attack=0.020, release=0.30, amp=0.65,
                     desc="Dark noise — 10-bit LFSR, unstable, darker LP"),
    "scream":   dict(bits=8, staircase=1, tone=4000.0, attack=0.002, release=0.08, amp=0.85,
                     desc="Piercing digital scream — pure 2-level, high LP"),
    "pulse":    dict(bits=8, staircase=3, tone=1200.0, attack=0.004, release=0.06, amp=0.70,
                     desc="Pulsed stepped DAC — 3-level weighted, fast release"),
    "wail":     dict(bits=10, staircase=2, tone=1800.0, attack=0.030, release=0.40, amp=0.70,
                     desc="Slow wailing ghost — slow attack/release, medium LP"),
}

# Synthesis engine
SYNTHESIS = "lfsr_voice"    # sound/synthesis/lfsr_voice.py LFSRVoice

# Default synthesis parameters for the Digital Ghost
DIGITAL_GHOST_DEFAULTS = {
    "bits": 8,
    "staircase": 2,
    "tone": 1500.0,
    "amp": 0.75,
    "attack": 0.008,
    "release": 0.15,
    "os": 8,
    "seed": 0xACE1,
}

SYNTHESIS_DEFAULTS = {
    "instrument": "digital_ghost",
    "sample_rate": 44100,
    **DIGITAL_GHOST_DEFAULTS,
}

# Production defaults — the ghost needs a medium room to bloom
REVERB_TAIL = 2.2           # seconds — medium hall for ghostly ambience
EQ_BODY = (400, -2.0)      # cut Hz, dB — reduce low-mid mud in the buzz
EQ_PRESENCE = (3000, 2.5)  # boost Hz, dB — bring out the hollow LFSR character
EQ_AIR = (8000, 1.5)       # highshelf Hz, dB — digital shimmer
PAN = 0.0                  # centre


def midi_to_freq(midi: int) -> float:
    """Standard MIDI to Hz conversion (A4 = 440 Hz)."""
    return 440.0 * 2.0 ** ((midi - 69) / 12.0)


def render_digital_ghost_note(
    freq: float,
    duration: float,
    bits: int = 8,
    staircase: int = 2,
    tone: float = 1500.0,
    amp: float = 0.75,
    attack: float = 0.008,
    release: float = 0.15,
    os: int = 8,
    seed: int = 0xACE1,
    sample_rate: int = 44100,
) -> np.ndarray:
    """Render a Digital Ghost note using the LFSR voice engine.

    An LFSR oscillator clocked at audio rate produces a hollow, buzzing,
    retro-digital timbre — a pitched noise with a distinctive spectral
    signature. With 8-bit register (period=255), the instrument tunes
    up to ~F5 (MIDI 77, 622.6 Hz) at os=8. Above F5, the LFSR falls into
    noise character — the "ghost wail" — where pitch becomes statistical
    rather than deterministic.

    Args:
        freq: Fundamental frequency in Hz.
        duration: Note duration in seconds.
        bits: LFSR register width (8/10/16/17/19/23).
        staircase: Bits combined as weighted word (1=2-level, 2+=R-2R DAC).
        tone: One-pole lowpass cutoff in Hz (0=bypass).
        amp: Output amplitude (0-1).
        attack: Amplitude attack time in seconds.
        release: Amplitude release time in seconds.
        os: Internal oversampling factor.
        seed: LFSR register seed.
        sample_rate: Audio sample rate.

    Returns:
        Mono audio array, float32, peak-normalized.
    """
    from sound.synthesis.lfsr_voice import LFSRVoice

    voice = LFSRVoice(
        sample_rate=sample_rate,
        bits=bits,
        staircase=staircase,
        tone=tone,
        os=os,
        seed=seed,
    )

    # Convert Hz to MIDI note (approximate for render_note)
    midi_note = 69.0 + 12.0 * np.log2(freq / 440.0)

    audio = voice.render_note(
        midi_note=midi_note,
        duration=duration,
        bits=bits,
        amp=amp,
        attack=attack,
        release=release,
        seed=seed,
    )

    # DC block (redundant with LFSR's internal DC block, but belt-and-suspenders)
    audio = audio - np.mean(audio)

    # Normalize peak to 0.95
    peak = np.max(np.abs(audio))
    if peak > 0.0:
        audio = audio / peak * 0.95

    return audio.astype(np.float32)


def render_note(freq: float, duration: float, **kwargs) -> np.ndarray:
    """Public entry point matching the synthesis pipeline interface.

    Accepts SYNTHESIS_DEFAULTS as kwargs.
    Returns mono float32 array.
    """
    return render_digital_ghost_note(freq, duration, **kwargs)