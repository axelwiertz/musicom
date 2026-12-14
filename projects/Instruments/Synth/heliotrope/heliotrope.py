# -*- coding: utf-8 -*-
"""Heliotrope — coupled mass-spring resonator instrument.

Physical model: a 3-mass chain (free → coupled → anchor) where two
oscillators exchange energy through a spring, producing a characteristic
warbling/chiming tone whose partial structure shifts over time as energy
flows between the coupled resonators. The two free masses have slightly
different natural frequencies (set by their spring stiffnesses), creating
a beating/phase-shifting timbre that no single-resonator instrument produces.

Engine: MassSpringSystem (sound/synthesis/mass_spring.py).
The render_note wrapper below constructs the system and renders it.
"""

import numpy as np

MIDI_PROGRAM = 97          # Stand-in (free FX slot; real audio = mass_spring)
GM_NAME = "Heliotrope"
STEM_LABEL = "Heliotrope"

# Range: C3 (48) to C7 (96)
RANGE_MIN = 48
RANGE_MAX = 96
SOLO_RANGE = (60, 84)      # C4–C6: the warble is most pronounced here
SWEET_SPOT = (60, 84)

ZONES = {
    "low": (48, 60),
    "mid": (60, 79),
    "high": (79, 96),
}

ARTICULATIONS = {
    "strike":   dict(damping=0.003, coupling=0.7, coupling_ratio=1.03),
    "warble":   dict(damping=0.002, coupling=0.9, coupling_ratio=1.05),
    "ping":     dict(damping=0.005, coupling=0.5, coupling_ratio=1.01),
    "muffled":  dict(damping=0.015, coupling=0.6, coupling_ratio=1.02),
}

# Synthesis engine
SYNTHESIS = "mass_spring"

# Default synthesis parameters
HELIOTROPE_DEFAULTS = {
    "damping": 0.003,
    "coupling": 0.7,
    "coupling_ratio": 1.03,
    "mass": 1.0,
    "excitation_strength": 1.0,
}

SYNTHESIS_DEFAULTS = {
    "instrument": "heliotrope",
    "damping": 0.003,
    "coupling": 0.7,
    "coupling_ratio": 1.03,
    "mass": 1.0,
    "excitation_strength": 1.0,
}

# Production defaults
REVERB_TAIL = 2.0
EQ_BODY = (400, -2.0)       # Cut low-mid boxiness from the coupled modes
EQ_PRESENCE = (3200, 2.5)   # Boost the metallic chime presence
EQ_AIR = (9000, 1.5)       # Air shelf for shimmer
PAN = 0.0


def midi_to_freq(midi: int) -> float:
    """Standard MIDI to Hz conversion."""
    return 440.0 * 2.0 ** ((midi - 69) / 12.0)


def render_heliotrope_note(freq: float, duration: float,
                           damping: float = 0.003,
                           coupling: float = 0.7,
                           coupling_ratio: float = 1.03,
                           mass: float = 1.0,
                           excitation_strength: float = 1.0,
                           sample_rate: int = 44100) -> np.ndarray:
    """Render a Heliotrope note using the mass-spring system.

    A coupled 2-mass system: anchor (fixed) ← spring1 → mass1 ← spring2 → mass2.
    Mass2 is NOT connected to the anchor — it only exchanges energy with mass1
    through the coupling spring. This creates two normal modes (a low and high
    resonance) whose splitting is controlled by the coupling parameter.

    The primary spring k1 is computed so that the lower normal mode of the
    coupled system matches the desired frequency. The coupling ratio controls
    how far apart the two modes are.

    Args:
        freq: Desired fundamental frequency in Hz (lowest normal mode).
        duration: Note duration in seconds.
        damping: Spring damping coefficient (higher = faster decay).
        coupling: Coupling spring stiffness as a fraction of k1 (0-1).
        coupling_ratio: Extra detuning factor for the coupled mass.
        mass: Mass of each free body.
        excitation_strength: Initial displacement impulse.
        sample_rate: Audio sample rate.

    Returns:
        Mono audio array, peak-normalized.
    """
    from sound.synthesis.mass_spring import MassSpringSystem

    system = MassSpringSystem(sample_rate=sample_rate)

    # For a 2-mass coupled system (anchor-k1-m1-k2-m2):
    #   M = [[k1+k2, -k2], [-k2, k2]]  (assuming m1=m2=m)
    #   λ_low = k1/m * ((1+2c) - sqrt(1+4c^2))/2  where c = k2/k1 = coupling
    #   Solve for k1 given desired f0:
    c = float(coupling)
    denom = ((1.0 + 2.0 * c) - np.sqrt(1.0 + 4.0 * c ** 2)) / 2.0
    if denom < 1e-12:
        denom = 1.0
    k1 = mass * (2.0 * np.pi * freq) ** 2 / denom
    k2 = coupling * k1 * coupling_ratio  # coupling_ratio adds extra detuning

    # Build the system
    anchor = system.add_body(pos=(0.0, 0.0, 0.0), fixed=True)
    m1 = system.add_body(pos=(0.1, 0.0, 0.0), mass=mass)
    m2 = system.add_body(pos=(0.25, 0.0, 0.0), mass=mass)

    # Primary spring (anchor → mass1)
    system.add_spring(anchor, m1, stiffness=k1, damping=damping, rest_length=0.0)
    # Coupling spring (mass1 ↔ mass2) — energy exchange path
    system.add_spring(m1, m2, stiffness=k2, damping=damping * 0.3,
                      rest_length=0.15)

    # Excite mass1 with a vertical impulse (the "strike")
    system.excite(m1, impulse=(0.0, 1.0, 0.0), strength=excitation_strength)

    # Render audio from mass1's microphone (vertical axis)
    audio = system.render_mic(m1, duration, axis=1)

    return audio


def render_note(freq: float, duration: float, **kwargs) -> np.ndarray:
    """Public entry point matching the synthesis pipeline interface.

    Accepts SYNTHESIS_DEFAULTS as kwargs.
    """
    return render_heliotrope_note(freq, duration, **kwargs)