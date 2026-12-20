# -*- coding: utf-8 -*-
"""Aura Chime — noise-resonator crystalline shimmer pad.

Identity: An electronic pad timbre that sounds like wind through crystal —
white noise exciting three slightly detuned VA oscillators through a lowpass
filter. The noise modulation creates a unique "breathing" / evolving texture
that reads as neither string, brass, nor voice — a synthesized *crystalline*
shimmer. Inspired by the Expressive E Noisy "noise through resonance" paradigm.

Physics: The white noise source provides broadband excitation. Three VA
(sawtooth) resonators tuned to the note frequency with ±0.3 semitone detuning
create a thick chorus effect. The lowpass filter at 4 kHz tames the high end
for a warm, glassy sheen. Low drive preserves clarity.

Engine: NoiseResonatorVoice (sound/synthesis/noise_resonator.py)
"""

import numpy as np

MIDI_PROGRAM = 103          # Stand-in (free GM FX slot; real audio = noise_resonator engine)
GM_NAME = "Aura Chime"
STEM_LABEL = "Aura_Chime"

# Range: C3 (48) to C7 (96) — wide pad register
RANGE_MIN = 48
RANGE_MAX = 96
SOLO_RANGE = (60, 84)       # C4–C6: richest shimmer, clearest pitch
SWEET_SPOT = (64, 79)       # E4–G5: the "singing" register — pad rings best here

ZONES = {
    "low":     (48, 59),    # C3–B3 — dark, rumbling, more noise-like
    "mid":     (60, 79),    # C4–G5 — the sweet zone, clear crystalline pitch
    "high":    (80, 96),    # G#5–C7 — glassy shimmer, thinner texture
}

# Articulations map to noise_resonator parameters.
# (noise_kind, detune_semi, filter_cutoff, drive, expression)
ARTICULATIONS = {
    "shimmer":    ("white", 0.30, 4000.0, 0.20, 0.9),  # default — crystalline shimmer
    "bright":     ("white", 0.15, 6000.0, 0.30, 0.9),  # brighter, less detune
    "dark":       ("pink",  0.50, 2500.0, 0.15, 0.8),  # darker, pink noise, more detune
    "evolving":   ("white", 0.80, 3500.0, 0.25, 0.7),  # wide detune — slow phase evolution
    "breathy":    ("white", 0.20, 3000.0, 0.10, 0.5),  # more noise character, less oscillator
    "glass":      ("metallic", 0.10, 5000.0, 0.15, 0.8),  # metallic noise for glassy edge
}

# Synthesis engine
SYNTHESIS = "noise_resonator"   # sound/synthesis/noise_resonator.py NoiseResonatorVoice

# Engine defaults — white noise + 3 VA resonators + lowpass
NOISE_RESONATOR_DEFAULTS = {
    "noise_kind": "white",
    "n_resonators": 3,
    "filter_mode": "lp",
    "filter_slope": 12,
    "cutoff": 4000.0,
    "q": 0.707,
    "drive": 0.20,
    "seed": 42,
    "resonator_modes": ["va", "va", "va"],
    "resonator_params": [0.30, 0.30, 0.30],
    "pitch_offsets_semi": [0.0, 0.3, -0.3],
}

SYNTHESIS_DEFAULTS = {
    "instrument": "aura_chime",
    "noise_kind": "white",
    "n_resonators": 3,
    "filter_mode": "lp",
    "filter_slope": 12,
    "cutoff": 4000.0,
    "q": 0.707,
    "drive": 0.20,
    "seed": 42,
    "sample_rate": 44100,
}

# Production defaults — shimmer pad in a medium hall
REVERB_TAIL = 2.5           # seconds — medium hall for the shimmer to bloom
EQ_BODY = (400, -2.0)       # cut Hz, dB — reduce mud from low-mid noise buildup
EQ_PRESENCE = (3500, 2.5)   # boost Hz, dB — the crystalline shimmer band
EQ_AIR = (8000, 1.5)        # highshelf Hz, dB — air and sparkle
PAN = 0.0


def midi_to_freq(midi: int) -> float:
    """Standard MIDI to Hz conversion (A4 = 440 Hz, MIDI 69)."""
    return 440.0 * 2.0 ** ((midi - 69) / 12.0)


def render_note(freq: float, duration: float, **kwargs) -> np.ndarray:
    """Public entry point matching the synthesis pipeline interface.

    Builds a NoiseResonatorVoice with the given parameters and renders
    one note at the specified frequency and duration.

    Args:
        freq: Fundamental frequency in Hz.
        duration: Note duration in seconds.
        **kwargs: Engine parameters (noise_kind, n_resonators, filter_mode,
                  filter_slope, cutoff, q, drive, seed, sample_rate).

    Returns:
        Mono audio array, DC-removed.
    """
    from sound.synthesis.noise_resonator import NoiseResonatorVoice, Resonator

    sr = int(kwargs.get("sample_rate", 44100))
    noise_kind = kwargs.get("noise_kind", "white")
    n_res = int(kwargs.get("n_resonators", 3))
    filter_mode = kwargs.get("filter_mode", "lp")
    filter_slope = int(kwargs.get("filter_slope", 12))
    cutoff = float(kwargs.get("cutoff", 4000.0))
    q = float(kwargs.get("q", 0.707))
    drive = float(kwargs.get("drive", 0.20))
    seed = int(kwargs.get("seed", 42))
    expression = float(kwargs.get("expression", 0.9))

    # Get per-resonator overrides
    res_modes = kwargs.get("resonator_modes", ["va", "va", "va"])
    res_params = kwargs.get("resonator_params", [0.30, 0.30, 0.30])
    pitch_offsets = kwargs.get("pitch_offsets_semi", [0.0, 0.3, -0.3])

    voice = NoiseResonatorVoice(
        noise_kind=noise_kind,
        n_resonators=n_res,
        filter_mode=filter_mode,
        filter_slope=filter_slope,
        cutoff=cutoff,
        q=q,
        drive=drive,
        seed=seed,
    )

    # Configure each resonator
    for i in range(min(n_res, len(res_modes))):
        mode = res_modes[i] if i < len(res_modes) else "va"
        param = res_params[i] if i < len(res_params) else 0.3
        offset = pitch_offsets[i] if i < len(pitch_offsets) else 0.0
        voice.resonators[i] = Resonator(
            mode=mode,
            pitch_offset_semi=offset,
            param=param,
            seed=seed + i + 1,
        )

    audio = voice.render_note(freq, duration, expression=expression)
    audio = audio.astype(np.float64)

    # DC removal
    audio -= audio.mean()

    # Gentle fade-out on last 15% to prevent click
    n = len(audio)
    fade_len = int(n * 0.15)
    if fade_len > 0:
        fade = np.linspace(1.0, 0.001, fade_len) ** 1.5
        audio[-fade_len:] *= fade

    return audio.astype(np.float32)