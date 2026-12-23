# -*- coding: utf-8 -*-
"""Anukari Glass — coupled bar+bell modal resonator instrument.

Identity: A pair of physically-modelled resonant objects — a struck metal bar
coupled to a passive bell — producing a shimmering, evolving glass-and-bronze
hybrid timbre.  The bar's inharmonic partial stack (1 : 2.756 : 5.404 : 8.933)
provides the glassy, metallic attack; energy couples through 3D space to the
bell, whose own inharmonic ratios (1 : 2.03 : 2.71 : 4.13 : 5.42) bloom in
the sustain.  The result is a timbre that *morphs* over time — part struck
glass, part ringing bell.

Physics: Anukari's 3D resonator network (sound/synthesis/anukari_modal.py).
Two ResonatorObjects positioned close together.  The "bar" is struck (impulse
excitation); the "bell" is silent (purely passive, excited only by the bar
through the coupling field).  A master one-pole lowpass (8 kHz) softens the
extreme highs.

Engine: AnukariScene (anukari_modal.py)
"""

import numpy as np

MIDI_PROGRAM = 122          # GM stand-in: free FX slot (never used as real patch)
GM_NAME = "Anukari Glass"
STEM_LABEL = "Anukari_Glass"

# Range: C3 (48) to C7 (96) — works as a melodic accent/pad voice
RANGE_MIN = 48
RANGE_MAX = 96

# Solo range: where the coupled partials are clearest
SOLO_RANGE = (60, 84)       # C4–C6

# Sweet spot: richest bar+bell interaction zone
SWEET_SPOT = (64, 79)       # E4–G5

ZONES = {
    "low":     (48, 59),    # C3–B3 — darker, bar-dominant, less bell bloom
    "mid":     (60, 79),    # C4–G5 — sweet zone, clear bar attack + bell ring
    "high":    (80, 96),    # G#5–C7 — glassy shimmer, faster decay
}

# Articulations map to (bar_damping, bell_damping, coupling_scale, brightness, velocity)
# damping = lower = longer sustain.  coupling_scale = 0-1 energy transfer.
ARTICULATIONS = {
    "ring":     (0.8, 0.25, 0.30, 0.7, 1.0),   # default — balanced bar+bell ring
    "bright":   (1.2, 0.40, 0.35, 0.9, 1.0),   # brighter attack, more coupling
    "dark":     (0.6, 0.20, 0.20, 0.4, 0.8),   # darker, less coupling, more bar
    "bell":     (1.5, 0.15, 0.45, 0.8, 1.0),   # bell-dominant: soft bar, loud bell
    "tap":      (0.5, 0.40, 0.15, 0.5, 0.6),   # quick tap: fast bar decay, minimal bell
    "sustain":  (0.7, 0.12, 0.30, 0.6, 0.9),   # long sustain: low damping on bell
}

# Synthesis engine
SYNTHESIS = "anukari_modal"   # sound/synthesis/anukari_modal.py AnukariScene

# Engine defaults
ANUKARI_DEFAULTS = {
    "bar_damping": 0.8,        # bar decay rate (1/s) — lower = longer
    "bell_damping": 0.25,      # bell decay rate — much lower for long ring
    "coupling_scale": 0.30,    # energy transfer between objects
    "coupling_delay": 48,      # "air" delay between objects (samples)
    "brightness": 0.7,         # mode brightness rolloff (0-1)
    "master_lp": 8000.0,       # master lowpass cutoff (Hz)
    "velocity": 1.0,           # strike velocity
    "bell_ratio": 2.0,         # bell pitch relative to fundamental (octave)
}

SYNTHESIS_DEFAULTS = {
    "instrument": "anukari_glass",
    "sample_rate": 44100,
    **ANUKARI_DEFAULTS,
}

# Production defaults — glass needs space to ring
REVERB_TAIL = 3.0              # seconds — medium hall
EQ_BODY = (350, -1.5)          # cut Hz, dB — reduce low-mid bloom
EQ_PRESENCE = (3200, 2.5)      # boost Hz, dB — the glassy partial band
EQ_AIR = (7500, 1.5)           # highshelf Hz, dB — shimmer
PAN = 0.0                      # centre


def midi_to_freq(midi: int) -> float:
    """Standard MIDI to Hz conversion (A4 = 440 Hz, MIDI 69)."""
    return 440.0 * 2.0 ** ((midi - 69) / 12.0)


def render_anukari_note(
    freq: float,
    duration: float,
    bar_damping: float = 0.8,
    bell_damping: float = 0.25,
    coupling_scale: float = 0.30,
    coupling_delay: int = 48,
    brightness: float = 0.7,
    master_lp: float = 8000.0,
    velocity: float = 1.0,
    bell_ratio: float = 2.0,
    sample_rate: int = 44100,
    seed: int = 7,
    **extra,
) -> np.ndarray:
    """Render an Anukari Glass note using the anukari_modal engine.

    Two coupled ResonatorObjects:
      - bar (struck): provides the metallic glass attack at fundamental freq
      - bell (silent, passive): rings at ``freq * bell_ratio``, adds bell
        inharmonic partials through coupling

    Args:
        freq: Fundamental frequency in Hz.
        duration: Note duration in seconds.
        bar_damping: Bar mode decay rate (1/s). Lower = longer sustain.
        bell_damping: Bell mode decay rate (1/s). Lower = longer ring.
        coupling_scale: Energy transfer scale between objects (0-1).
        coupling_delay: Inter-object delay in samples.
        brightness: Mode brightness rolloff (0-1, higher = brighter).
        master_lp: Master lowpass cutoff (Hz).
        velocity: Strike velocity (0-1).
        bell_ratio: Bell pitch ratio relative to fundamental.
        sample_rate: Audio sample rate.
        seed: Random seed for excitation.

    Returns:
        Mono audio array, DC-removed, peak-normalized to 0.95.
    """
    from sound.synthesis.anukari_modal import AnukariScene, ResonatorObject

    n_samples = int(duration * sample_rate)

    # Build two objects
    bar = ResonatorObject(
        kind="bar",
        freq=freq,
        pos=(0.0, 0.0, 0.0),
        radius=0.8,
        damping=bar_damping,
        gain=1.0,
        brightness=brightness,
        excite="strike",
    )

    bell = ResonatorObject(
        kind="bell",
        freq=freq * bell_ratio,
        pos=(0.8, 0.3, 0.0),
        radius=0.5,
        damping=bell_damping,
        gain=0.7,
        brightness=max(0.3, brightness * 0.85),
        excite="silent",
    )

    scene = AnukariScene(
        [bar, bell],
        coupling_scale=coupling_scale,
        coupling_delay=coupling_delay,
        master_lp=master_lp,
        sr=sample_rate,
    )

    audio = scene.render(n_samples, velocity=velocity, seed=seed)

    # Ensure finite
    audio = np.nan_to_num(audio, nan=0.0, posinf=0.0, neginf=0.0)

    # DC removal
    audio = audio.astype(np.float64)
    audio -= audio.mean()

    # Gentle fade-out on last 20% to prevent click
    n = len(audio)
    fade_len = int(n * 0.20)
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
    return render_anukari_note(freq, duration, **kwargs)