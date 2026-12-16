# -*- coding: utf-8 -*-
"""Chladni Plate — physical-modal bowed/struck metal plate instrument.

Identity: A vibrating metal plate (square or rectangular, free edges) excited
by a bow or strike — the classic Chladni figure experiment as a pitched
musical instrument. The plate's normal-mode spectrum is *inharmonic* (not
integer multiples), producing a complex metallic/glassy timbre between a
singing bowl and a bowed gong, but with a characteristic "liquid metal"
evolving texture as different modes dominate at different bow pressures.

Physics: A thin elastic plate with free edges has mode frequencies that
follow plate-bending-wave dispersion (f ∝ k² where k is the wavenumber),
yielding the ratio set 1.0, 1.593, 2.135, 2.295, 2.917, 3.598, 4.059 for
the first 7 modes of a square plate (Leissa 1969, "Vibration of Plates").

Engine: modal.ResonatorBank (sound/synthesis/modal.py) with custom plate
mode ratios and frequency-dependent damping. Two excitation types:
  - struck: short impulse → metallic ring-down (fast attack, long tail)
  - bowed: shaped noise burst → slow attack, evolving sustain
"""

import numpy as np

MIDI_PROGRAM = 99          # Stand-in (free GM FX slot; real audio = modal engine)
GM_NAME = "Chladni Plate"
STEM_LABEL = "Chladni_Plate"

# Range: C3 (48) to C7 (96) — the plate speaks across a wide tessitura
RANGE_MIN = 48
RANGE_MAX = 96
SOLO_RANGE = (60, 84)      # C4–C6: richest partial structure, clearest pitch
SWEET_SPOT = (64, 79)      # E4–G5: the "singing" register — bowed plate rings best here

ZONES = {
    "low":     (48, 59),   # C3–B3 — dark, rumbling, more noise-like
    "mid":     (60, 79),   # C4–G5 — the sweet zone, clear metallic pitch
    "high":    (80, 96),   # G#5–C7 — glassy shimmer, fast decay
}

# Articulations map to (excite_type, mode_amp_scale, global_decay_scale, noise_scale)
ARTICULATIONS = {
    "struck":       ("impulse", 1.0, 1.0, 0.0),    # sharp mallet strike — classic plate hit
    "bowed":        ("noise",   0.8, 0.6, 0.4),     # slow bow attack — evolving sustain
    "harmonic":     ("impulse", 0.3, 0.5, 0.0),     # gentle touch — purest partials
    "glassy":       ("impulse", 1.0, 0.7, 0.05),    # bright, long ring — glass-like shimmer
    "muffled":      ("impulse", 0.6, 1.5, 0.1),     # damped plate — darker, muted
    "roar":         ("noise",   1.2, 0.8, 0.6),     # heavy bow pressure — all modes chaotic
    "ping":         ("impulse", 0.5, 0.4, 0.0),     # very short, clean ping — pure mode
}

# Synthesis engine
SYNTHESIS = "modal"

# Plate mode frequency ratios (square plate, free edges, ν = 0.3)
# After Leissa 1969; Leissa & Narita 1980; anukari_modal validation.
PLATE_MODE_RATIOS = np.array([1.0, 1.593, 2.135, 2.295, 2.917, 3.598, 4.059,
                              4.305, 4.709, 5.132, 5.378])

# Mode amplitude weights (1/k² rolloff approximates plate bending wave coupling)
PLATE_MODE_AMPS = np.array([1.0, 0.62, 0.38, 0.28, 0.18, 0.12, 0.08,
                             0.06, 0.04, 0.03, 0.02])

# Mode decay rates (1/s) — frequency-dependent: higher modes decay faster
PLATE_MODE_DECAYS = np.array([1.8, 2.5, 3.2, 3.8, 4.5, 5.5, 6.8,
                               8.0, 9.5, 11.0, 13.0])

# Default synthesis parameters
CHLADNI_PLATE_DEFAULTS = {
    "excite_type": "impulse",
    "mode_amp_scale": 1.0,
    "global_decay_scale": 1.0,
    "noise_scale": 0.0,
    "brightness": 0.7,
    "sample_rate": 44100,
}

SYNTHESIS_DEFAULTS = {
    "instrument": "chladni_plate",
    "excite_type": "impulse",
    "mode_amp_scale": 1.0,
    "global_decay_scale": 1.0,
    "noise_scale": 0.0,
    "brightness": 0.7,
    "sample_rate": 44100,
}

# Production defaults — plate needs a large, airy space
REVERB_TAIL = 3.0           # seconds — long hall for the plate to ring
EQ_BODY = (300, -3.0)       # cut Hz, dB — reduce low-end rumble from lowest modes
EQ_PRESENCE = (2800, 3.5)   # boost Hz, dB — the metallic shimmer band
EQ_AIR = (9000, 2.0)        # highshelf Hz, dB — air and sparkle
PAN = 0.0


def midi_to_freq(midi: int) -> float:
    """Standard MIDI to Hz conversion (A4 = 440 Hz, A4 = MIDI 69)."""
    return 440.0 * 2.0 ** ((midi - 69) / 12.0)


def render_chladni_plate_note(
    freq: float,
    duration: float,
    excite_type: str = "impulse",
    mode_amp_scale: float = 1.0,
    global_decay_scale: float = 1.0,
    noise_scale: float = 0.0,
    brightness: float = 0.7,
    sample_rate: int = 44100,
) -> np.ndarray:
    """Render a Chladni Plate note using modal resonator bank synthesis.

    Builds a ResonatorBank with square-plate mode ratios and excites it
    with either an impulse (struck) or shaped noise burst (bowed).

    Args:
        freq: Desired fundamental frequency in Hz.
        duration: Note duration in seconds.
        excite_type: "impulse" (struck) or "noise" (bowed).
        mode_amp_scale: Global amplitude multiplier for all modes.
        global_decay_scale: Multiplier for all decay rates (1=default, >1=faster).
        noise_scale: Noise mixing amount for bowed excitation (0-1).
        brightness: Spectral tilt (0-1, higher = brighter modes).
        sample_rate: Audio sample rate.

    Returns:
        Mono audio array, DC-removed and peak-normalized.
    """
    from sound.synthesis.modal import ResonatorBank

    bank = ResonatorBank(sample_rate=sample_rate)

    # Build plate modes — each mode is a damped sinusoid at ratio * freq
    n_modes = len(PLATE_MODE_RATIOS)
    for i in range(n_modes):
        mode_freq = PLATE_MODE_RATIOS[i] * freq
        if mode_freq > sample_rate / 2.1:
            break  # Nyquist safety

        # Amplitude: base amp * mode_amp_scale * brightness tilt
        amp = PLATE_MODE_AMPS[i] * mode_amp_scale
        # Brightness: higher = less high-mode rolloff
        tilt = brightness ** i
        amp *= tilt

        # Decay: base decay * global_decay_scale, clamped
        decay = PLATE_MODE_DECAYS[i] * global_decay_scale
        decay = max(0.1, min(50.0, decay))

        bank.add_mode(freq=mode_freq, amplitude=amp, decay=decay)

    # Render with chosen excitation
    if excite_type == "noise":
        # Bowed excitation: shaped noise burst with attack/release envelope
        audio = bank.excite_noise(duration * 0.15)  # noise burst excites modes
        # Trim to requested duration
        expected_len = int(duration * sample_rate)
        if len(audio) > expected_len:
            audio = audio[:expected_len]
        elif len(audio) < expected_len:
            audio = np.pad(audio, (0, expected_len - len(audio)))
    else:
        # Struck excitation: clean impulse
        audio = bank.excite_impulse(duration)

    # Trim/pad to exact duration
    expected_len = int(duration * sample_rate)
    if len(audio) > expected_len:
        audio = audio[:expected_len]
    elif len(audio) < expected_len:
        audio = np.pad(audio, (0, expected_len - len(audio)))

    # DC removal
    audio = audio.astype(np.float64)
    audio -= audio.mean()

    # Gentle fade-out on last 20% to prevent click
    fade_len = int(expected_len * 0.20)
    if fade_len > 0:
        fade = np.linspace(1.0, 0.001, fade_len) ** 0.5
        audio[-fade_len:] *= fade

    # Peak normalize (preserve dynamics, just ensure no clipping)
    peak = np.max(np.abs(audio))
    if peak > 1.0:
        audio = audio / peak * 0.95

    return audio.astype(np.float32)


def render_note(freq: float, duration: float, **kwargs) -> np.ndarray:
    """Public entry point matching the synthesis pipeline interface.

    Accepts SYNTHESIS_DEFAULTS as kwargs (filters out non-engine keys).
    """
    engine_keys = {"excite_type", "mode_amp_scale", "global_decay_scale",
                   "noise_scale", "brightness", "sample_rate"}
    filtered = {k: v for k, v in kwargs.items() if k in engine_keys}
    return render_chladni_plate_note(freq, duration, **filtered)