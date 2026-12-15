# -*- coding: utf-8 -*-
"""BBD Glass — bucket-brigade device analog resonator voice.

Identity: A lo-fi analog resonator whose tuned element is a clocked
bucket-brigade delay line — the same BBD technology that powered 1970s
analogue chorus/flanger/echo units (Panasonic MN3000 series, Reticon
SAD-1024).  Unlike a digital delay, the BBD's per-stage charge-transfer
loss acts as a natural lowpass that gets darker as the note rises, and
the sample-and-hold output between clock edges adds a characteristic
grain.  The result is a glassy, ethereal tone that sounds like striking
a crystal glass *through* a vintage analogue delay — warm, slightly
gritty, with a subtle pitch wobble from the clock jitter.

The timbre is between a glass harmonica (pure, ethereal) and a music box
(tinkly, mechanical), but with the unmistakable warm grain of a 1970s
analogue bucket-brigade circuit.

Engine: BBDResonatorVoice (sound/synthesis/bbd_resonator.py).
"""

import numpy as np

MIDI_PROGRAM = 98          # Stand-in (free FX slot; real audio = BBD resonator)
GM_NAME = "BBD Glass"
STEM_LABEL = "BBD_Glass"

# Range: C2 (36) to C7 (96)
RANGE_MIN = 36
RANGE_MAX = 96
SOLO_RANGE = (60, 84)      # C4–C6: the glassy BBD ring is most pronounced here
SWEET_SPOT = (64, 80)      # E4–G5: fullest glassy resonance, clearest partials

ZONES = {
    "low": (36, 53),        # C2–F3 — dark BBD thrum, sub-aqueous, most charge loss
    "mid_low": (54, 66),    # F#3–F#4 — warm glass body, cello-like BBD ring
    "mid_high": (67, 79),   # G4–G5 — the classic BBD singing register
    "high": (80, 96),       # Ab5–C7 — shimmer top, BBD clock grain most audible
}

ARTICULATIONS = {
    # (decay, tone, excite)
    "strike":    (0.85, 0.50, "impulse"),   # clean glass strike — bell-like attack
    "glassy":    (0.99, 0.50, "impulse"),   # bright, ethereal — the default glass tone
    "warm":      (0.95, 0.35, "click"),     # darker, softer attack — vintage analog warmth
    "muffled":   (0.90, 0.20, "click"),     # very dark — maximum BBD charge loss character
    "bright":    (0.97, 0.70, "impulse"),   # shimmering — brighter tone
    "bell":      (0.99, 0.55, "impulse"),   # long ring — bell-like sustain
    "pluck":     (0.90, 0.40, "noise"),     # noise burst excite — lo-fi pluck
    "pad":       (0.98, 0.40, "click"),     # medium ring, soft attack — pad texture
}

# Synthesis engine
SYNTHESIS = "bbd_resonator"

# Default synthesis parameters for BBD Glass
BBD_GLASS_DEFAULTS = {
    "decay": 0.99,           # Very high feedback gain (g=0.9985) for sustained ring
    "tone": 0.50,            # Moderate brightness (~6 kHz cutoff)
    "excite": "impulse",     # Clean impulse attack — like striking glass
    "stages": 1024,
    "stage_alpha": 0.06,     # Low charge-transfer loss = cleaner tone
    "clock_jitter": 0.002,   # Minimal clock jitter for stable pitch
    "pre_emphasis": 0.0,     # No HF compensation — natural BBD charge loss
}

SYNTHESIS_DEFAULTS = {
    "instrument": "bbd_glass",
    "decay": 0.99,
    "tone": 0.50,
    "excite": "impulse",
    "stages": 1024,
    "stage_alpha": 0.06,
    "clock_jitter": 0.002,
    "pre_emphasis": 0.0,
}

# Production defaults
REVERB_TAIL = 2.5          # seconds — hall ambiance: the BBD glass needs space
EQ_BODY = (500, -2.0)      # cut Hz, dB — reduce low-mid mud from the BBD dark zone
EQ_PRESENCE = (3200, 2.8)  # boost Hz, dB — the glass shimmer band
EQ_AIR = (8000, 1.5)       # highshelf Hz, dB — BBD clock grain air
PAN = 0.0


def midi_to_freq(midi: int) -> float:
    """Standard MIDI to Hz conversion (A4 = 440 Hz, A4 = MIDI 69)."""
    return 440.0 * 2.0 ** ((midi - 69) / 12.0)


def render_bbd_glass_note(freq: float, duration: float,
                          decay: float = 0.99,
                          tone: float = 0.50,
                          excite: str = "impulse",
                          stages: int = 1024,
                          stage_alpha: float = 0.06,
                          clock_jitter: float = 0.002,
                          pre_emphasis: float = 0.0,
                          vel: int = 100,
                          sample_rate: int = 44100) -> np.ndarray:
    """Render a BBD Glass note.

    Converts frequency to MIDI pitch and passes through to the
    BBDResonatorVoice engine.

    Args:
        freq: Desired frequency in Hz.
        duration: Note duration in seconds.
        decay: Feedback decay (0-1, maps to 0.90-0.9995 gain).
        tone: Output brightness (0-1, maps to 500-12000 Hz cutoff).
        excite: Exciter type: "impulse", "click", or "noise".
        stages: BBD stage count.
        stage_alpha: Charge-transfer loss per stage (0.02-0.9).
        clock_jitter: Fractional clock rate jitter.
        pre_emphasis: HF pre-emphasis compensation (0-1).
        vel: MIDI velocity (0-127).
        sample_rate: Audio sample rate.

    Returns:
        Mono audio array.
    """
    from sound.synthesis.bbd_resonator import BBDResonatorVoice

    # Convert frequency to nearest MIDI pitch
    pitch = int(round(69 + 12 * np.log2(freq / 440.0)))
    pitch = max(0, min(127, pitch))

    # Create voice with custom parameters
    voice = BBDResonatorVoice(
        sample_rate=sample_rate,
        stages=stages,
        clock_target=96000.0,
        stage_alpha=stage_alpha,
        clock_jitter=clock_jitter,
        pre_emphasis=pre_emphasis,
        seed=42,
    )

    audio = voice.render_note(
        pitch=pitch,
        dur=duration,
        decay=decay,
        tone=tone,
        excite=excite,
        vel=vel,
    )

    return audio


def render_note(freq: float, duration: float, **kwargs) -> np.ndarray:
    """Public entry point matching the synthesis pipeline interface.

    Accepts SYNTHESIS_DEFAULTS as kwargs (filters out non-engine keys).
    """
    # Filter out keys not accepted by render_bbd_glass_note
    engine_keys = {"decay", "tone", "excite", "stages", "stage_alpha",
                   "clock_jitter", "pre_emphasis", "vel", "sample_rate"}
    filtered = {k: v for k, v in kwargs.items() if k in engine_keys}
    return render_bbd_glass_note(freq, duration, **filtered)
