# -*- coding: utf-8 -*-
"""Fulgur Vox — plasma-arc aeolian voice.

Identity: An electronic aeolian instrument where a high-voltage plasma arc
(Tesla-coil discharge) excites tuned resonant cavities, producing a singing,
crackling, continuously-pitched tone.  The arc's chaotic electrical discharge
(the "frying" noise source) is filtered through two resonant structures: a
harmonic partial stack (the "singing body") and a VA saw oscillator (the
"electrical buzz" character).  A bandpass filter focuses the energy into a
hollow, vocal-like midrange, and soft clipping adds the saturation of an
overdriven plasma arc.

The result is a timbre that is part electrical storm, part singing flame —
a pitched, buzzing, ethereal voice that no acoustic instrument produces.
Inspired by the singing Tesla coil (Erikson's "Zeusaphone") and the Expressive
E Noisy "noise through resonance" paradigm.

Physics: A Tesla coil creates a continuous corona discharge (the "frying" noise
source — AM-burst noise at ~220 Hz, modelling the chaotic arc).  The arc excites
a resonant cavity whose harmonic modes ring at the note's fundamental.  A second
resonator adds the electrical buzz/sizzle.  The bandpass filter represents the
acoustic filtering of the cavity's port, and the soft clipper models the
electrical saturation of the arc.

Engine: NoiseResonatorVoice (sound/synthesis/noise_resonator.py)
"""

import numpy as np

MIDI_PROGRAM = 124          # GM stand-in: free SFX slot (124-127 free)
GM_NAME = "Fulgur Vox"     # Human-readable name
STEM_LABEL = "Fulgur_Vox"   # Stem-file label for RenderPipeline

# Range: C3 (48) to C7 (96) — the plasma arc is tunable across 4 octaves
RANGE_MIN = 48
RANGE_MAX = 96

# Solo range: where the crackling singing voice cuts through best
SOLO_RANGE = (60, 84)       # C4-C6

# Sweet spot: the most articulate, singing zone
SWEET_SPOT = (64, 79)       # E4-G5

ZONES = {
    "low":      (48, 59),   # C3-B3 — dark, rumbling arc, more noise than pitch
    "mid":      (60, 79),   # C4-G5 — sweet spot, singing plasma, articulate
    "high":     (80, 96),   # G#5-C7 — thin, sizzling arc shriek
}

# Articulations: (noise_kind, detune_semi, filter_cutoff, drive, expression)
# Each articulation varies the arc character and resonator tuning.
ARTICULATIONS = {
    "sing":     ("frying", 0.0,  3500.0, 0.45, 0.90),  # default — singing plasma arc
    "crackle":  ("frying", 0.0,  5000.0, 0.60, 0.95),  # bright, more crackle, higher drive
    "dark":     ("metallic", 0.0, 2000.0, 0.35, 0.80), # darker arc, metallic noise
    "hollow":   ("frying", 7.0,  2800.0, 0.40, 0.85),  # hollow fifth — resonant cavity
    "breathy":  ("white",  0.0,  3000.0, 0.25, 0.65),  # more noise, less resonator
    "shriek":   ("frying", 0.0,  6000.0, 0.70, 0.90),  # piercing arc shriek
    "pulse":    ("frying", 0.0,  2500.0, 0.50, 0.80),  # pulsed arc, moderate everything
}

# Synthesis engine
SYNTHESIS = "noise_resonator"   # sound/synthesis/noise_resonator.py NoiseResonatorVoice

# Engine defaults — frying noise + 2 resonators (harmonic + VA) + bandpass
NOISE_RESONATOR_DEFAULTS = {
    "noise_kind": "frying",
    "n_resonators": 2,
    "filter_mode": "bp",
    "filter_slope": 12,
    "cutoff": 3500.0,
    "q": 1.5,
    "drive": 0.45,
    "seed": 0xFA57,  # "FAST" hex — plasma arc seed
    "resonator_modes": ["harmonic", "va"],
    "resonator_params": [0.35, 0.50],  # harmonic: 8 partials, gentle rolloff; va: saw
    "pitch_offsets_semi": [0.0, 0.0],   # both at fundamental
}

SYNTHESIS_DEFAULTS = {
    "instrument": "fulgur_vox",
    "noise_kind": "frying",
    "n_resonators": 2,
    "filter_mode": "bp",
    "filter_slope": 12,
    "cutoff": 3500.0,
    "q": 1.5,
    "drive": 0.45,
    "seed": 0xFA57,
    "sample_rate": 44100,
}

# Production defaults — the plasma arc needs a medium room with early reflections
REVERB_TAIL = 2.0           # seconds — medium hall for the arc to bloom
EQ_BODY = (350, -3.0)      # cut Hz, dB — reduce low-mid mud from the frying noise
EQ_PRESENCE = (3200, 3.0)  # boost Hz, dB — bring out the singing arc character
EQ_AIR = (7500, 1.5)       # highshelf Hz, dB — electrical sizzle shimmer
PAN = 0.0                  # centre


def midi_to_freq(midi: int) -> float:
    """Standard MIDI to Hz conversion (A4 = 440 Hz, MIDI 69)."""
    return 440.0 * 2.0 ** ((midi - 69) / 12.0)


def render_fulgur_vox_note(
    freq: float,
    duration: float,
    noise_kind: str = "frying",
    n_resonators: int = 2,
    filter_mode: str = "bp",
    filter_slope: int = 12,
    cutoff: float = 3500.0,
    q: float = 1.5,
    drive: float = 0.45,
    seed: int = 0xFA57,
    expression: float = 0.9,
    sample_rate: int = 44100,
    resonator_modes=None,
    resonator_params=None,
    pitch_offsets_semi=None,
) -> np.ndarray:
    """Render a Fulgur Vox note using the noise-resonator engine.

    The plasma arc (frying noise) excites two resonators: a harmonic
    partial stack for the singing body, and a VA saw for the electrical
    buzz character.  A bandpass filter focuses the energy, and soft
    clipping adds arc saturation.

    Args:
        freq: Fundamental frequency in Hz.
        duration: Note duration in seconds.
        noise_kind: Noise source type ("frying", "white", "metallic", etc.).
        n_resonators: Number of parallel resonators (1-3).
        filter_mode: Filter type ("lp", "bp", "hp").
        filter_slope: Filter slope (12 or 24 dB/oct).
        cutoff: Filter cutoff frequency in Hz.
        q: Filter resonance Q factor.
        drive: Soft-clipper drive (0-1).
        seed: RNG seed for noise source.
        expression: Note expression/gain (0-1).
        sample_rate: Audio sample rate.
        resonator_modes: List of resonator mode names.
        resonator_params: List of per-resonator param values.
        pitch_offsets_semi: List of per-resonator pitch offsets in semitones.

    Returns:
        Mono audio array, float32, DC-removed, peak-normalized.
    """
    from sound.synthesis.noise_resonator import NoiseResonatorVoice, Resonator

    sr = int(sample_rate)

    if resonator_modes is None:
        resonator_modes = ["harmonic", "va"]
    if resonator_params is None:
        resonator_params = [0.35, 0.50]
    if pitch_offsets_semi is None:
        pitch_offsets_semi = [0.0, 0.0]

    voice = NoiseResonatorVoice(
        noise_kind=noise_kind,
        n_resonators=n_resonators,
        filter_mode=filter_mode,
        filter_slope=filter_slope,
        cutoff=cutoff,
        q=q,
        drive=drive,
        seed=seed,
    )

    # Configure each resonator
    for i in range(min(n_resonators, len(resonator_modes))):
        mode = resonator_modes[i] if i < len(resonator_modes) else "harmonic"
        param = resonator_params[i] if i < len(resonator_params) else 0.35
        offset = pitch_offsets_semi[i] if i < len(pitch_offsets_semi) else 0.0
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

    # Gentle fade-out on last 10% to prevent click
    n = len(audio)
    fade_len = int(n * 0.10)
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

    Accepts SYNTHESIS_DEFAULTS as kwargs (filters out non-engine keys).
    Returns mono float32 array.
    """
    # Filter out keys that aren't engine parameters
    engine_keys = {
        "noise_kind", "n_resonators", "filter_mode", "filter_slope",
        "cutoff", "q", "drive", "seed", "expression", "sample_rate",
        "resonator_modes", "resonator_params", "pitch_offsets_semi",
    }
    filtered = {k: v for k, v in kwargs.items() if k in engine_keys}
    return render_fulgur_vox_note(freq, duration, **filtered)
