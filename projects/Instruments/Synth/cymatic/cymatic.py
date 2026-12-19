# -*- coding: utf-8 -*-
"""Cymatic — west-coast wavefolded fluid-resonance pad instrument.

Identity: A west-coast (wavefolder + lowpass gate) instrument whose
timbre models the standing-wave patterns formed by vibrations in a fluid
surface — cymatic figures (Chladni patterns in liquid).  The wavefolder
emulates the nonlinear surface tension "folding" of the fluid layer,
while the vactrol-style LPG shapes the resonance as the fluid settles
after excitation.

The result is a rich, evolving pad/texture with harmonics that fold and
unfold over time, creating a characteristic "liquid metal" shimmer that
no static-filter or FM instrument produces.  A slow LFO modulates the
wavefolder amount, giving the sound an organic, breathing quality.

Electronic model: complex oscillator (saw/tri/sine) → Serge-style
wavefolder → vactrol lowpass gate → stereo spread.

Engine: WestCoastVoice (sound/synthesis/west_coast.py).
"""

import numpy as np

MIDI_PROGRAM = 102          # Stand-in (free GM FX slot; real audio = west_coast)
GM_NAME = "Cymatic"
STEM_LABEL = "Cymatic"

# Range: C2 (36) to C7 (96) — wide tessitura for a pad voice
RANGE_MIN = 36
RANGE_MAX = 96

# Solo range: where the wavefold harmonics are clearest and most articulate
SOLO_RANGE = (55, 84)       # G3–C6

# Sweet spot: the richest, most "liquid" folding zone
SWEET_SPOT = (60, 79)       # C4–G5

ZONES = {
    "low":      (36, 47),   # C2–B2 — dark sub-bass fold, rumbling
    "mid_low":  (48, 59),   # C3–B3 — warm pad body, moderate fold
    "mid":      (60, 79),   # C4–G5 — sweet zone, richest fold harmonics
    "high":     (80, 96),   # G#5–C7 — glassy shimmer, fast LPG decay
}

# Articulations: (wavefolder_amount, cutoff, decay, waveform, mod_rate)
ARTICULATIONS = {
    "evolve":   (2.5, 3000, 0.55, "saw",   0.25),  # default — evolving fluid fold
    "bright":   (3.5, 5000, 0.40, "saw",   0.30),  # bright, complex folding
    "dark":     (1.5, 1500, 0.60, "sine",  0.20),  # dark, smooth, minimal fold
    "fold":     (4.0, 3000, 0.50, "saw",   0.15),  # maximum folding — complex
    "liquid":   (2.0, 2500, 0.70, "tri",   0.35),  # gentle, liquid, slow gate
    "spike":    (3.0, 4000, 0.30, "square",0.20),  # aggressive, spiky fold
    "drone":    (1.5, 1200, 0.85, "sine",  0.12),  # smooth drone, long decay
}

# Synthesis engine
SYNTHESIS = "west_coast"      # sound/synthesis/west_coast.py WestCoastVoice

# Default synthesis parameters for Cymatic
CYMATIC_DEFAULTS = {
    "wavefolder_amount": 2.5,  # Moderate-heavy folding — complex fluid surface
    "cutoff": 3000.0,          # Bright attack decays to warmth
    "decay": 0.55,             # Moderate LPG decay — fluid settles gradually
    "waveform": "saw",         # Rich harmonics to fold
    "volume": 0.7,             # Output level
    "mod_rate": 0.25,          # LFO rate (Hz) — slow fluid undulation
    "mod_depth": 0.8,          # LFO depth on wavefolder amount
    "spread_cents": 5.0,       # Stereo detune (cents) — geometric spread
    "attack": 0.05,            # Amplitude attack (seconds)
    "release": 0.15,           # Amplitude release (seconds)
}

SYNTHESIS_DEFAULTS = {
    "instrument": "cymatic",
    "sample_rate": 44100,
    **CYMATIC_DEFAULTS,
}

# Production defaults — the cymatic fluid pad needs space to bloom
REVERB_TAIL = 3.5              # seconds — long hall for the evolving fold
EQ_BODY = (300, -2.5)          # cut Hz, dB — reduce low-mid mud
EQ_PRESENCE = (2800, 3.0)      # boost Hz, dB — the fold-harmonic shimmer band
EQ_AIR = (9000, 2.0)           # highshelf Hz, dB — cymatic sparkle
PAN = 0.0                      # centre (stereo spread is handled internally)


def midi_to_freq(midi: int) -> float:
    """Standard MIDI to Hz conversion (A4 = 440 Hz, A4 = MIDI 69)."""
    return 440.0 * 2.0 ** ((midi - 69) / 12.0)


def render_cymatic_note(
    freq: float,
    duration: float,
    wavefolder_amount: float = 2.5,
    cutoff: float = 3000.0,
    decay: float = 0.55,
    waveform: str = "saw",
    volume: float = 0.7,
    mod_rate: float = 0.25,
    mod_depth: float = 0.8,
    spread_cents: float = 5.0,
    attack: float = 0.05,
    release: float = 0.15,
    sample_rate: int = 44100,
) -> np.ndarray:
    """Render a Cymatic note using the west-coast wavefolder + LPG engine.

    Generates a stereo pad with:
      - A slow LFO modulating the wavefolder amount (fluid undulation)
      - A stereo spread via slight right-channel detune
      - A shaped attack/release amplitude envelope

    Args:
        freq: Desired fundamental frequency in Hz.
        duration: Note duration in seconds.
        wavefolder_amount: Wavefolder drive amount (0-6+).
        cutoff: Initial LPG cutoff frequency (Hz).
        decay: LPG decay rate (0-1, higher = faster to low cutoff).
        waveform: Oscillator waveform ("saw", "sine", "square", "tri").
        volume: Output level (0-1).
        mod_rate: LFO rate in Hz for wavefolder modulation.
        mod_depth: LFO depth for wavefolder modulation (fraction of amount).
        spread_cents: Stereo detune in cents for right channel.
        attack: Amplitude envelope attack time (seconds).
        release: Amplitude envelope release time (seconds).
        sample_rate: Audio sample rate.

    Returns:
        Stereo audio array, shape (n_samples, 2), float32, peak-normalized.
    """
    from sound.synthesis.west_coast import WestCoastVoice

    n_samples = int(duration * sample_rate)
    t = np.arange(n_samples) / sample_rate

    # --- LFO for wavefolder modulation ---
    lfo = 0.5 + 0.5 * np.sin(2.0 * np.pi * mod_rate * t)
    # Map LFO: wavefolder_amount oscillates between amount*(1-depth) and amount
    mod_amount = wavefolder_amount * (1.0 + mod_depth * (lfo - 0.5) * 2.0)
    # Clamp to positive
    mod_amount = np.maximum(0.1, mod_amount)

    # --- Left channel ---
    vc_left = WestCoastVoice(sample_rate=sample_rate)
    left_raw = np.zeros(n_samples, dtype=np.float32)

    # Render in segments if mod_amount varies (use per-sample fold amounts)
    # Actually, render as a single pass with average amount then modulate
    # the output amplitude to simulate the fold change
    avg_amount = np.mean(mod_amount)
    left_raw = vc_left.render_note(
        freq, duration,
        wavefolder_amount=avg_amount,
        cutoff=cutoff, decay=decay,
        waveform=waveform, volume=volume,
    )

    # Re-process through wavefolder with time-varying amount
    # Better approach: use the Wavefolder directly with per-sample modulation
    from sound.synthesis.west_coast import Wavefolder, LowpassGate

    # Build the oscillator
    phase = 2.0 * np.pi * freq * t
    if waveform == "saw":
        osc = 2.0 * (freq * t % 1.0) - 1.0
    elif waveform == "square":
        osc = np.sign(np.sin(phase))
    elif waveform == "tri":
        osc = 2.0 * np.abs(2.0 * (freq * t % 1.0) - 1.0) - 1.0
    else:
        osc = np.sin(phase)

    # Apply time-varying wavefolder
    wf = Wavefolder(amount=1.0)
    # Process in chunks to keep per-sample modulation efficient
    chunk = 256
    folded = np.zeros(n_samples, dtype=np.float64)
    for start in range(0, n_samples, chunk):
        end = min(start + chunk, n_samples)
        amt = np.mean(mod_amount[start:end])
        folded[start:end] = wf.process(osc[start:end], amount=amt)

    # LPG with time-varying cutoff (use average)
    lpg = LowpassGate(sample_rate=sample_rate)
    gated = lpg.process(folded, cutoff=cutoff, decay=decay)

    left = gated * volume

    # --- Right channel (detuned) ---
    cents = spread_cents
    freq_r = freq * (2.0 ** (cents / 1200.0))

    phase_r = 2.0 * np.pi * freq_r * t
    if waveform == "saw":
        osc_r = 2.0 * (freq_r * t % 1.0) - 1.0
    elif waveform == "square":
        osc_r = np.sign(np.sin(phase_r))
    elif waveform == "tri":
        osc_r = 2.0 * np.abs(2.0 * (freq_r * t % 1.0) - 1.0) - 1.0
    else:
        osc_r = np.sin(phase_r)

    folded_r = np.zeros(n_samples, dtype=np.float64)
    for start in range(0, n_samples, chunk):
        end = min(start + chunk, n_samples)
        amt = np.mean(mod_amount[start:end])
        folded_r[start:end] = wf.process(osc_r[start:end], amount=amt)

    gated_r = lpg.process(folded_r, cutoff=cutoff, decay=decay)
    right = gated_r * volume

    # --- Amplitude envelope (attack / release) ---
    env = np.ones(n_samples, dtype=np.float64)
    attack_samples = int(attack * sample_rate)
    if attack_samples > 0:
        env[:attack_samples] = np.linspace(0.001, 1.0, attack_samples) ** 0.5

    release_samples = int(release * sample_rate)
    if release_samples > 0:
        env[-release_samples:] = np.linspace(1.0, 0.001, release_samples) ** 0.5

    left *= env
    right *= env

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


def render_note(freq: float, duration: float, **kwargs) -> np.ndarray:
    """Public entry point matching the synthesis pipeline interface.

    Accepts SYNTHESIS_DEFAULTS as kwargs.
    Returns stereo float32 array, shape (n_samples, 2).
    """
    return render_cymatic_note(freq, duration, **kwargs)
