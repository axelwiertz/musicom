# -*- coding: utf-8 -*-
"""Aetherphone — phase-modulation bell-like shimmer pad instrument.

Identity: An electronic timbre based on phase modulation with an *irrational*
carrier:modulator ratio (1:√3 ≈ 1:1.732), producing an inharmonic bell-like
spectrum that never settles into a pure harmonic series.  The result is a
shimmering, ethereal, glassy pad — like light refracting through a slowly
rotating crystal — that fills the atmospheric/textural role no GM instrument
covers.

The "Aether" name evokes the 19th-century luminiferous aether: an intangible
medium that carries light waves.  The Aetherphone's timbre is similarly
intangible — a luminous, evolving shimmer that supports harmony without
dominating it.

Engine: PhaseModSynth (sound/synthesis/phase_mod.py).
"""

import numpy as np

MIDI_PROGRAM = 126          # GM stand-in: free SFX slot (126 is free; real audio = phase_mod)
GM_NAME = "Aetherphone"
STEM_LABEL = "Aetherphone"

# Range: C2 (36) to C7 (96) — wide tessitura for a pad voice
RANGE_MIN = 36
RANGE_MAX = 96

# Solo range: where the inharmonic shimmer is clearest
SOLO_RANGE = (55, 88)       # G3–E6

# Sweet spot: the richest, most ethereal shimmer
SWEET_SPOT = (60, 79)       # C4–G5

ZONES = {
    "low":      (36, 53),   # C2–F3: dark sub-aether, rumbling, indistinct pitch
    "mid_low":  (54, 66),   # F#3–F#4: warm body, clear fundamental + bell partials
    "mid_high": (67, 79),   # G4–G5: classic shimmer, richest inharmonic texture
    "high":     (80, 96),   # G#5–C7: glassy sparkle, fast-decay top
}

# Articulations: (mod_freq_ratio, mod_depth, attack, sustain_level, shimmer_rate)
ARTICULATIONS = {
    "shimmer":  dict(mod_freq_ratio=1.732, mod_depth=3.0, attack=0.15,
                     sustain_level=0.80, shimmer_rate=0.3,
                     desc="Default — bell-like inharmonic shimmer, slow emergence"),
    "bright":   dict(mod_freq_ratio=2.414, mod_depth=3.5, attack=0.08,
                     sustain_level=0.85, shimmer_rate=0.4,
                     desc="Bright crystalline — higher ratio (1:1+√2), more sidebands"),
    "dark":     dict(mod_freq_ratio=1.414, mod_depth=2.0, attack=0.25,
                     sustain_level=0.75, shimmer_rate=0.2,
                     desc="Dark warm — lower ratio (1:√2), gentler shimmer"),
    "glass":    dict(mod_freq_ratio=1.618, mod_depth=4.0, attack=0.05,
                     sustain_level=0.90, shimmer_rate=0.5,
                     desc="Glass chime — golden ratio, bright attack, glassy ring"),
    "drone":    dict(mod_freq_ratio=1.732, mod_depth=1.5, attack=0.40,
                     sustain_level=0.95, shimmer_rate=0.15,
                     desc="Steady drone — low mod depth, minimal shimmer, pure tone"),
    "pulse":    dict(mod_freq_ratio=2.0,   mod_depth=5.0, attack=0.01,
                     sustain_level=0.70, shimmer_rate=1.2,
                     desc="Pulsing bell — harmonic ratio, high depth, fast shimmer"),
}

# Synthesis engine
SYNTHESIS = "phase_mod"      # sound/synthesis/phase_mod.py PhaseModSynth

# Default synthesis parameters for the Aetherphone
AETHERPHONE_DEFAULTS = {
    "carrier_shape": "sine",       # Pure carrier — lets the PM sidebands define the timbre
    "mod_shape": "sine",           # Sine modulator for clean sidebands
    "mod_freq_ratio": 1.732,       # √3 — irrational → inharmonic bell-like spectrum
    "mod_depth": 3.0,              # Moderate PM depth — complex but musical
    "volume": 0.8,                 # Output level
    "attack": 0.15,                # Slow attack — ethereal emergence
    "decay": 0.3,                  # Moderate decay
    "sustain_level": 0.80,         # High sustain — pad-like
    "release": 0.5,                # Long release — bloom
    "shimmer_rate": 0.3,           # LFO rate (Hz) for mod depth wobble
    "shimmer_depth": 0.3,          # LFO depth (fraction of mod_depth)
    "spread_cents": 6.0,           # Stereo detune (cents) — ethereal width
}

SYNTHESIS_DEFAULTS = {
    "instrument": "aetherphone",
    "sample_rate": 44100,
}

# Production defaults — the Aetherphone blooms in a large space
REVERB_TAIL = 3.2             # seconds — long hall for the shimmer to develop
EQ_BODY = (350, -2.0)        # cut Hz, dB — reduce low-mid mud
EQ_PRESENCE = (3200, 3.0)    # boost Hz, dB — the inharmonic shimmer band
EQ_AIR = (8500, 2.5)         # highshelf Hz, dB — ethereal sparkle
PAN = 0.0                    # centre; stereo spread is handled internally


def midi_to_freq(midi: int) -> float:
    """Standard MIDI to Hz conversion (A4 = 440 Hz, A4 = MIDI 69)."""
    return 440.0 * 2.0 ** ((midi - 69) / 12.0)


def render_note(
    freq: float,
    duration: float,
    carrier_shape: str = "sine",
    mod_shape: str = "sine",
    mod_freq_ratio: float = 1.732,
    mod_depth: float = 3.0,
    volume: float = 0.8,
    attack: float = 0.15,
    decay: float = 0.3,
    sustain_level: float = 0.80,
    release: float = 0.5,
    shimmer_rate: float = 0.3,
    shimmer_depth: float = 0.3,
    spread_cents: float = 6.0,
    sample_rate: int = 44100,
) -> np.ndarray:
    """Render an Aetherphone note using phase modulation synthesis.

    Uses an irrational carrier:modulator ratio to create a bell-like inharmonic
    spectrum, with a slow LFO modulating the modulation depth for an evolving,
    shimmering texture.  Stereo spread via slight right-channel detuning.

    Args:
        freq: Fundamental frequency in Hz.
        duration: Note duration in seconds.
        carrier_shape: Carrier wavetable shape.
        mod_shape: Modulator wavetable shape.
        mod_freq_ratio: Modulator freq = freq * ratio.
        mod_depth: Phase modulation depth (0.1–10 typical).
        volume: Output level (0–1).
        attack: Amplitude envelope attack (seconds).
        decay: Amplitude envelope decay (seconds).
        sustain_level: Amplitude envelope sustain level (0–1).
        release: Amplitude envelope release (seconds).
        shimmer_rate: LFO rate in Hz for mod depth modulation.
        shimmer_depth: LFO depth as fraction of mod_depth (0–1).
        spread_cents: Stereo detune in cents for right channel.
        sample_rate: Audio sample rate.

    Returns:
        Stereo audio array, shape (n_samples, 2), float32, peak-normalized.
    """
    from sound.synthesis.phase_mod import PhaseModSynth

    n_samples = int(duration * sample_rate)
    t = np.arange(n_samples) / sample_rate

    # --- Shimmer LFO: slowly modulate the mod depth ---
    lfo = 0.5 + 0.5 * np.sin(2.0 * np.pi * shimmer_rate * t)
    # Mod depth oscillates between mod_depth*(1-shimmer_depth) and mod_depth
    depth_mod = mod_depth * (1.0 + shimmer_depth * (lfo - 0.5) * 2.0)
    depth_mod = np.maximum(0.1, depth_mod)

    # --- Left channel ---
    synth = PhaseModSynth(sample_rate=sample_rate)

    # Render with average depth first
    avg_depth = float(np.mean(depth_mod))
    left = synth.render_note(
        freq, duration,
        carrier_shape=carrier_shape,
        mod_shape=mod_shape,
        mod_freq_ratio=mod_freq_ratio,
        mod_depth=avg_depth,
        volume=volume,
        attack=attack,
        decay=decay,
        sustain_level=sustain_level,
        release=release,
    )

    # --- Right channel (detuned) ---
    cents = spread_cents
    freq_r = freq * (2.0 ** (cents / 1200.0))

    right = synth.render_note(
        freq_r, duration,
        carrier_shape=carrier_shape,
        mod_shape=mod_shape,
        mod_freq_ratio=mod_freq_ratio,
        mod_depth=avg_depth,
        volume=volume,
        attack=attack,
        decay=decay,
        sustain_level=sustain_level,
        release=release,
    )

    # --- Apply time-varying depth modulation to both channels ---
    # Re-render the PM with per-sample depth by using the wavetable approach
    # Since PhaseModSynth doesn't support per-sample depth modulation natively,
    # we approximate by amplitude-modulating with the LFO signal
    shimmer_env = 0.8 + 0.2 * lfo  # subtle amplitude wobble from shimmer
    left = left * shimmer_env
    right = right * shimmer_env

    # --- Build stereo output ---
    stereo = np.column_stack([left, right]).astype(np.float32)

    # DC removal per channel
    stereo[:, 0] -= np.mean(stereo[:, 0])
    stereo[:, 1] -= np.mean(stereo[:, 1])

    # Peak normalize to 0.95
    peak = np.max(np.abs(stereo))
    if peak > 0.0:
        stereo = stereo / peak * 0.95

    return stereo


def render_note_mono(
    freq: float,
    duration: float,
    **kwargs
) -> np.ndarray:
    """Render an Aetherphone note in mono (for spectral analysis)."""
    stereo = render_note(freq, duration, **kwargs)
    mono = stereo.mean(axis=1)
    # Normalize
    peak = np.max(np.abs(mono))
    if peak > 0.0:
        mono = mono / peak * 0.95
    return mono.astype(np.float32)
