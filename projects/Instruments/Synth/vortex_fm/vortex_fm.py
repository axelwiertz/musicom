# -*- coding: utf-8 -*-
"""Vortex FM — morphing 4-operator FM cyclone instrument.

Identity: A Sandbender 4-operator FM voice whose algorithm cycles through
all five routing topologies over the note's duration, creating a swirling,
evolving timbre that never settles — like light passing through a spinning
prism, or a cyclone of FM sidebands. The instrument morphs from a bright
serial stack through parallel pairs, a folded tower, and back, producing a
constantly shifting harmonic spectrum that no single-algorithm FM instrument
produces.

The name "Vortex" captures the cyclonic character: harmonics spiral outward
as the algorithm rotates, folding back in as the cycle completes.

Engine: SandbenderFM (sound/synthesis/sandbender_fm.py).
"""

import numpy as np

MIDI_PROGRAM = 123          # GM stand-in: free SFX slot (never used as real patch)
GM_NAME = "Vortex FM"
STEM_LABEL = "Vortex_FM"

# Range: C2 (36) to C7 (96) — the FM vortex is effective across the full span
RANGE_MIN = 36
RANGE_MAX = 96

# Solo range: where the algorithm morphing is most audible and musical
SOLO_RANGE = (55, 84)      # G3–C6

# Sweet spot: the richest, most swirling register
SWEET_SPOT = (60, 79)      # C4–G5

ZONES = {
    "low":      (36, 53),   # C2–F3: dark, rumbling vortex; folded harmonics blur into sub
    "mid":      (54, 79),   # F#3–G5: sweet zone — clearest algorithm morph, richest sidebands
    "high":     (80, 96),   # G#5–C7: thin, piercing vortex top; fast algorithm cycling
}

# Articulations: presets that shape the vortex behaviour
# (ratios tuple, shapes tuple, folder_amount, folder_mode, filter_cutoff,
#  lpg_response, algorithm_morph_speed, noise_level, noise_kind, sub_level)
ARTICULATIONS = {
    "cyclone":  dict(ratios=(1.0, 2.0, 3.0, 5.0), shapes=(0.5, 0.7, 0.3, 0.6),
                     folder_amount=1.5, folder_mode="symmetric",
                     filter_cutoff=7000.0, lpg_response=0.6,
                     morph_speed=0.5, noise_level=0.0, noise_kind="white",
                     sub_level=0.0,
                     desc="Default cyclone — balanced algorithm morph, moderate fold"),
    "bright":   dict(ratios=(1.0, 3.0, 7.0, 2.0), shapes=(0.8, 0.9, 0.4, 0.7),
                     folder_amount=2.5, folder_mode="asymmetric",
                     filter_cutoff=10000.0, lpg_response=0.4,
                     morph_speed=0.7, noise_level=0.0, noise_kind="white",
                     sub_level=0.0,
                     desc="Bright piercing vortex — high ratios, asymmetric fold, fast morph"),
    "dark":     dict(ratios=(1.0, 1.5, 2.0, 4.0), shapes=(0.2, 0.3, 0.5, 0.4),
                     folder_amount=0.8, folder_mode="soft",
                     filter_cutoff=3000.0, lpg_response=0.8,
                     morph_speed=0.3, noise_level=0.05, noise_kind="pink",
                     sub_level=0.2,
                     desc="Dark, slow vortex — low ratios, soft fold, slow morph, pink noise bed"),
    "spiral":   dict(ratios=(1.0, 2.0, 4.0, 8.0), shapes=(0.6, 0.5, 0.7, 0.8),
                     folder_amount=2.0, folder_mode="symmetric",
                     filter_cutoff=8000.0, lpg_response=0.5,
                     morph_speed=1.0, noise_level=0.0, noise_kind="white",
                     sub_level=0.0,
                     desc="Fast spiral — octave ratios, fast algorithm cycling, clear sidebands"),
    "metallic": dict(ratios=(1.0, 2.3, 4.1, 6.8), shapes=(0.3, 0.8, 0.2, 0.9),
                     folder_amount=3.0, folder_mode="asymmetric",
                     filter_cutoff=6000.0, lpg_response=0.55,
                     morph_speed=0.6, noise_level=0.08, noise_kind="metal",
                     sub_level=0.0,
                     desc="Metallic vortex — inharmonic ratios, heavy asymmetric fold, metal noise"),
    "sub":      dict(ratios=(1.0, 1.0, 0.5, 2.0), shapes=(0.4, 0.3, 0.2, 0.5),
                     folder_amount=0.5, folder_mode="symmetric",
                     filter_cutoff=2000.0, lpg_response=0.7,
                     morph_speed=0.25, noise_level=0.0, noise_kind="white",
                     sub_level=0.4,
                     desc="Sub vortex — sub-octave heavy, slow morph, bass-dominant"),
}

# Synthesis engine
SYNTHESIS = "sandbender_fm"   # sound/synthesis/sandbender_fm.py SandbenderFM

# Default synthesis parameters for Vortex FM
VORTEX_FM_DEFAULTS = {
    "ratios": (1.0, 2.0, 3.0, 5.0),
    "shapes": (0.5, 0.7, 0.3, 0.6),
    "levels": (0.9, 0.7, 0.5, 0.8),
    "detune": (0.0, 0.0, 0.0, 0.0),
    "regen": (0.0, 0.0, 0.0, 0.0),
    "spread": 0.0,
    "sub_octave": 2,
    "sub_level": 0.0,
    "sub_shape": 0.5,
    "noise_kind": "white",
    "noise_level": 0.0,
    "folder_amount": 1.5,
    "folder_mode": "symmetric",
    "filter_mode": "lp",
    "filter_cutoff": 7000.0,
    "filter_q": 0.9,
    "filter_poles": 2,
    "lpg": True,
    "lpg_response": 0.6,
    "morph_speed": 0.5,     # 0-1: how fast algorithms cycle (not a Sandbender native param)
    "amp": 0.9,
    "gate_curve": 0.35,
    "seed": 7,
}

SYNTHESIS_DEFAULTS = {
    "instrument": "vortex_fm",
    "sample_rate": 44100,
}

# Production defaults — the vortex needs hall space to swirl
REVERB_TAIL = 3.0           # seconds — medium hall for the evolving sidebands
EQ_BODY = (350, -2.0)      # cut Hz, dB — reduce low-mid buildup from the folded harmonics
EQ_PRESENCE = (2800, 2.5)  # boost Hz, dB — the algorithm-morph shimmer band
EQ_AIR = (8000, 2.0)       # highshelf Hz, dB — vortex sparkle
PAN = 0.0                  # centre


def midi_to_freq(midi: int) -> float:
    """Standard MIDI to Hz conversion (A4 = 440 Hz, MIDI 69)."""
    return 440.0 * 2.0 ** ((midi - 69) / 12.0)


# The five Sandbender algorithms, in morph order
_ALGORITHM_NAMES = ["stack4", "pair_pair", "three_into_one", "tower", "two_carriers"]


def _interpolate_algorithms(t: float, sandbender) -> list:
    """Return a matrix interpolated between two Sandbender algorithms at time t (0-1).

    Maps t ∈ [0,1] to a cycling through all 5 algorithms. Each algorithm
    occupies 0.2 of the cycle. The matrix is a list of (src, dst, depth) edges.
    """
    # Total cycle: 5 algorithms, each occupying 0.2 of the cycle
    # Map t to algorithm index and blend factor within that segment
    alg_idx = int(t * 5.0) % 5
    local_t = (t * 5.0) % 1.0
    next_idx = (alg_idx + 1) % 5

    alg_a = sandbender.ALGORITHMS[_ALGORITHM_NAMES[alg_idx]]
    alg_b = sandbender.ALGORITHMS[_ALGORITHM_NAMES[next_idx]]

    mat_a, carriers_a = alg_a
    mat_b, carriers_b = alg_b

    # Blend depths between the two algorithms
    # Build a combined edge set (union of both matrices)
    edges = {}
    for src, dst, depth in mat_a:
        edges[(src, dst)] = depth * (1.0 - local_t)
    for src, dst, depth in mat_b:
        if (src, dst) in edges:
            edges[(src, dst)] += depth * local_t
        else:
            edges[(src, dst)] = depth * local_t

    # Return the blended matrix as a list of edges
    return [(src, dst, depth) for (src, dst), depth in edges.items()]


def render_vortex_note(
    freq: float,
    duration: float,
    ratios=(1.0, 2.0, 3.0, 5.0),
    shapes=(0.5, 0.7, 0.3, 0.6),
    levels=(0.9, 0.7, 0.5, 0.8),
    detune=(0.0, 0.0, 0.0, 0.0),
    regen=(0.0, 0.0, 0.0, 0.0),
    spread: float = 0.0,
    sub_octave: int = 2,
    sub_level: float = 0.0,
    sub_shape: float = 0.5,
    noise_kind: str = "white",
    noise_level: float = 0.0,
    folder_amount: float = 1.5,
    folder_mode: str = "symmetric",
    filter_mode: str = "lp",
    filter_cutoff: float = 7000.0,
    filter_q: float = 0.9,
    filter_poles: int = 2,
    lpg: bool = True,
    lpg_response: float = 0.6,
    morph_speed: float = 0.5,
    amp: float = 0.9,
    gate_curve: float = 0.35,
    seed: int = 7,
    sample_rate: int = 44100,
    **extra,
) -> np.ndarray:
    """Render a Vortex FM note using the Sandbender FM engine with algorithm morphing.

    Renders the note in N segments, each using a different algorithm matrix
    blended from the five Sandbender algorithms. The result is a swirling,
    evolving timbre that cycles through all routing topologies.

    Args:
        freq: Fundamental frequency in Hz.
        duration: Note duration in seconds.
        ratios: 4-operator frequency ratios.
        shapes: Per-operator waveshaper morph (0=tri, 0.5=sine, 1=pulse).
        levels: Operator output levels.
        detune: Per-operator detune in Hz.
        regen: Per-operator self-feedback.
        spread: Stereo spread in cents.
        sub_octave: Sub-oscillator octave shift.
        sub_level: Sub-oscillator level.
        sub_shape: Sub-oscillator waveshaper morph.
        noise_kind: Noise type (white, pink, velvet, digital, crackle, metal).
        noise_level: Noise mix level.
        folder_amount: Wavefolder drive amount.
        folder_mode: Wavefolder mode (symmetric, asymmetric, soft).
        filter_mode: Filter mode (lp, bp, hp).
        filter_cutoff: Filter cutoff in Hz.
        filter_q: Filter resonance (Q).
        filter_poles: Filter poles (1 or 2).
        lpg: Whether to use low-pass gate envelope.
        lpg_response: LPG response curve (0-1).
        morph_speed: Algorithm morph speed (0-1, higher = faster cycling).
        amp: Output amplitude.
        gate_curve: Gate envelope curve shape.
        seed: Random seed.
        sample_rate: Audio sample rate.

    Returns:
        Mono audio array, DC-removed, peak-normalized.
    """
    from sound.synthesis.sandbender_fm import SandbenderFM

    # Number of morph segments (at least 1 per algorithm, more for smoother morph)
    n_segments = max(16, int(morph_speed * 32 + 8))
    seg_duration = duration / n_segments

    # Build base voice
    voice = SandbenderFM(
        ratios=ratios,
        ratio_mode=("harmonic",) * 4,
        levels=levels,
        shapes=shapes,
        detune=detune,
        regen=regen,
        spread=spread,
        sub_octave=sub_octave,
        sub_level=sub_level,
        sub_shape=sub_shape,
        noise_kind=noise_kind,
        noise_level=noise_level,
        folder_amount=folder_amount,
        folder_mode=folder_mode,
        filter_mode=filter_mode,
        filter_cutoff=filter_cutoff,
        filter_q=filter_q,
        filter_poles=filter_poles,
        lpg=lpg,
        lpg_response=lpg_response,
        sr=sample_rate,
    )

    segments = []
    for seg_idx in range(n_segments):
        # t cycles through 0..1 over the full duration
        t = seg_idx / max(1, n_segments - 1)
        # Determine the matrix for this segment
        matrix = _interpolate_algorithms(t * morph_speed, voice)
        voice.matrix = matrix

        # Render this segment
        seg = voice.render_note(freq, seg_duration, amp=amp,
                                gate_curve=gate_curve, seed=seed + seg_idx)
        segments.append(seg)

    # Concatenate segments
    audio = np.concatenate(segments) if segments else np.zeros(1)

    # Trim/pad to expected duration
    expected = int(duration * sample_rate)
    if len(audio) > expected:
        audio = audio[:expected]
    elif len(audio) < expected:
        audio = np.pad(audio, (0, expected - len(audio)), mode='constant')

    # DC removal
    audio = audio.astype(np.float64)
    audio -= audio.mean()

    # Fade-out last 15% to prevent click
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
    return render_vortex_note(freq, duration, **kwargs)