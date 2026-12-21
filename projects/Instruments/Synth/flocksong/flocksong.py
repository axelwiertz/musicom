# -*- coding: utf-8 -*-
"""Flocksong — boid-flock wavetable swarm pad instrument.

Physical model: a flock of 16 virtual oscillators ("boids") moving across a
7×7 grid of single-cycle waveforms. The flocking behaviour (separation,
alignment, cohesion) creates an ever-evolving, organic choral-like texture
that no static wavetable or sample-and-hold random-walk can produce. Each
boid's position on the grid selects the waveform it plays; the attractor
pulls the flock along a lissajous path so the timbre morphs continuously.

Identity: The Flocksong is not a model of any acoustic instrument — it is an
*electronic* timbre whose identity IS the flocking behaviour. It sounds like
a choir of celestial voices that are never quite in the same place twice.
GM has no such patch.

Engine: sound/synthesis/boids_wavetable.py (BoidFlock + WavetableGrid).
"""

import numpy as np

MIDI_PROGRAM = 120          # GM stand-in: free slot (120–127 range)
GM_NAME = "Flocksong"
STEM_LABEL = "Flocksong"

# Range: C2 (36) to C7 (96) — the swarm is effective across the full span
RANGE_MIN = 36
RANGE_MAX = 96

# Solo range: where the flock voice is richest and most ethereal
SOLO_RANGE = (55, 88)       # G3–E6

# Sweet spot: the most choral, shimmering register
SWEET_SPOT = (60, 84)       # C4–C6

ZONES = {
    "low":      (36, 53),   # C2–F3: dark drone, sub-aqueous rumble
    "mid_low":  (54, 66),   # F#3–F#4: warm body, cello-like flock
    "mid_high": (67, 79),   # G4–G5: classic choral shimmer, sweet spot core
    "high":     (80, 96),   # Ab5–C7: airy sparkle, thin celestial top
}

# Articulations: flocking presets that shape the swarm behaviour
# (n_boids, attractor, detune_cents, fm_depth, separation, alignment, cohesion)
ARTICULATIONS = {
    "celestial":    dict(n_boids=16, attractor="lissajous", detune_cents=12,
                         fm_depth=0.12, separation=0.55, alignment=0.45,
                         cohesion=0.35, n_predators=0,
                         desc="Calm floating flock — default ethereal shimmer"),
    "swarm":        dict(n_boids=20, attractor="figure8", detune_cents=18,
                         fm_depth=0.25, separation=0.65, alignment=0.55,
                         cohesion=0.40, n_predators=2,
                         desc="Dense active swarm — brighter, more motion"),
    "drone":        dict(n_boids=12, attractor="point", detune_cents=8,
                         fm_depth=0.08, separation=0.40, alignment=0.35,
                         cohesion=0.50, n_predators=0,
                         desc="Steady drone — flock converges near centre"),
    "nebula":       dict(n_boids=18, attractor="drift", detune_cents=15,
                         fm_depth=0.20, separation=0.50, alignment=0.40,
                         cohesion=0.30, n_predators=1,
                         desc="Slow drifting cloud — diffuse, evolving"),
    "flare":        dict(n_boids=22, attractor="spiral_in", detune_cents=22,
                         fm_depth=0.35, separation=0.70, alignment=0.60,
                         cohesion=0.25, n_predators=3,
                         desc="Bright agitated flock — piercing, metallic"),
}

# Synthesis engine
SYNTHESIS = "boids_wavetable"

# Default synthesis parameters for the Flocksong
FLOCKSONG_DEFAULTS = {
    "n_boids": 16,
    "grid_n": 7,
    "grid_harmonics": 48,
    "attractor": "lissajous",
    "n_predators": 0,
    "sep_radius": 0.18,
    "separation": 0.55,
    "alignment": 0.45,
    "cohesion": 0.35,
    "attractor_force": 0.12,
    "predator_force": 0.9,
    "boundary": 0.9,
    "detune_cents": 12.0,
    "fm_depth": 0.12,
    "tempo_sync": False,
    "bpm": 120.0,
    "level": 0.85,
    "seed": 7,
}

SYNTHESIS_DEFAULTS = {
    "instrument": "flocksong",
    "sample_rate": 44100,
}

# Production defaults
REVERB_TAIL = 3.0           # seconds — hall bloom: the flock needs space
EQ_BODY = (350, -2.5)      # cut Hz, dB — reduce low-mid drone buildup
EQ_PRESENCE = (3200, 3.0)  # boost Hz, dB — bring out the choral shimmer
EQ_AIR = (8500, 2.5)       # highshelf Hz, dB — celestial air
PAN = 0.0                  # centre; the flock naturally spreads in stereo


def midi_to_freq(midi: int) -> float:
    """Standard MIDI to Hz conversion (A4 = 440 Hz)."""
    return 440.0 * 2.0 ** ((midi - 69) / 12.0)


def render_note(freq: float, duration: float,
                n_boids: int = 16, grid_n: int = 7,
                grid_harmonics: int = 48,
                attractor: str = "lissajous",
                n_predators: int = 0,
                sep_radius: float = 0.18,
                separation: float = 0.55,
                alignment: float = 0.45,
                cohesion: float = 0.35,
                attractor_force: float = 0.12,
                predator_force: float = 0.9,
                boundary: float = 0.9,
                detune_cents: float = 12.0,
                fm_depth: float = 0.12,
                tempo_sync: bool = False,
                bpm: float = 120.0,
                level: float = 0.85,
                seed: int = 7,
                sample_rate: int = 44100,
                **kwargs) -> np.ndarray:
    """Render a Flocksong note using the boid-flock wavetable engine.

    The flock of virtual oscillators moves across a wavetable grid,
    producing an ever-evolving, organic choral-like texture.

    Args:
        freq: Fundamental frequency in Hz.
        duration: Note duration in seconds.
        n_boids: Number of oscillators in the flock (1–24).
        grid_n: Grid edge length for the wavetable (≥2).
        grid_harmonics: Max harmonics in the grid frames.
        attractor: Attractor trajectory type.
        n_predators: Number of predators that scatter the flock.
        sep_radius: Separation radius in grid units.
        separation: Separation force gain.
        alignment: Alignment force gain.
        cohesion: Cohesion force gain.
        attractor_force: Attractor pull strength.
        predator_force: Predator repulsion strength.
        boundary: Boundary reflection damping.
        detune_cents: Total detune spread across boids.
        fm_depth: Per-boid FM modulation depth (0–1).
        tempo_sync: Whether attractor follows bar phase.
        bpm: Beats per minute (for tempo sync).
        level: Output level.
        seed: Random seed for deterministic placement.
        sample_rate: Audio sample rate.

    Returns:
        Mono float32 audio array.
    """
    from sound.synthesis.boids_wavetable import BoidFlock, WavetableGrid

    grid = WavetableGrid(n=grid_n, n_harmonics=grid_harmonics, seed=seed)
    flock = BoidFlock(
        freq=freq,
        n_boids=n_boids,
        grid=grid,
        attractor=attractor,
        n_predators=n_predators,
        sep_radius=sep_radius,
        separation=separation,
        alignment=alignment,
        cohesion=cohesion,
        attractor_force=attractor_force,
        predator_force=predator_force,
        boundary=boundary,
        detune_cents=detune_cents,
        fm_depth=fm_depth,
        tempo_sync=tempo_sync,
        bpm=bpm,
        level=level,
        seed=seed,
    )

    # Render stereo audio, fold to mono
    stereo = flock.render(duration=duration, sr=sample_rate)
    audio = stereo.mean(axis=1)  # fold to mono

    # DC block
    audio = audio - np.mean(audio)

    # Normalize peak to 0.95
    peak = np.max(np.abs(audio))
    if peak > 0.0:
        audio = audio / peak * 0.95

    return audio.astype(np.float32)
