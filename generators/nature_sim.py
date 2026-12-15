# -*- coding: utf-8 -*-
"""Nature-led generative dynamics — pure stdlib, deterministic per seed.

GENERATION_DIVERSITY_PLAN.md (§3 P1): promote the nature-led methods that emit
genuinely DISTINCT material (not the chord-walk cluster) to real code.

- **043 strange attractors** — Lorenz / Rössler chaotic trajectories. Bounded,
  aperiodic 3-D orbits; coordinates map to pitch, magnitude to velocity.
- **037 FitzHugh-Nagumo** — neural spiking. The inter-spike interval (ISI)
  drives pitch (shorter ISI = higher), NOT the voltage at threshold (which is
  ~constant and yields the documented monophonic bug — see
  musicom-method-master-map — FHN pitfall).

Pure functions, zero MusicUnit/MusicEvent deps — the method_adapters wrap them
into ``RawNote`` streams and ``realize_spine`` snaps. All RNG is injected
(``random.Random``) so ``compose(seed=N)`` stays reproducible. Euler integration
with fixed ``dt``; no numpy (stdlib only, matching rules/ornament.py).
"""

from __future__ import annotations

import random as _random
from typing import List, Tuple

__all__ = ["lorenz", "rossler", "fitzhugh_nagumo_spikes"]


# ---------------------------------------------------------------------------
# 043 — strange attractors
# ---------------------------------------------------------------------------

def lorenz(n: int, dt: float = 0.01, sigma: float = 10.0, rho: float = 28.0,
           beta: float = 8.0 / 3.0,
           x0: float = 0.1, y0: float = 0.0, z0: float = 0.0) -> List[Tuple[float, float, float]]:
    """Integrate the Lorenz system for ``n`` steps -> list of ``(x, y, z)``.

    Bounded, aperiodic, two-winged attractor. ``x`` oscillates between the two
    wings (macro-sectional contrast); ``z`` is a slower height signal. Both are
    useful pitch drivers.
    """
    x, y, z = x0, y0, z0
    out: List[Tuple[float, float, float]] = []
    for _ in range(n):
        dx = sigma * (y - x)
        dy = x * (rho - z) - y
        dz = x * y - beta * z
        x += dx * dt
        y += dy * dt
        z += dz * dt
        out.append((x, y, z))
    return out


def rossler(n: int, dt: float = 0.01, a: float = 0.2, b: float = 0.2,
            c: float = 5.7,
            x0: float = 0.1, y0: float = 0.0, z0: float = 0.0) -> List[Tuple[float, float, float]]:
    """Integrate the Rössler system for ``n`` steps -> list of ``(x, y, z)``.

    Simpler single-funnel topology than Lorenz: smoother pitch contour, fewer
    register jumps. A gentler "ambient" alternative to Lorenz.
    """
    x, y, z = x0, y0, z0
    out: List[Tuple[float, float, float]] = []
    for _ in range(n):
        dx = -y - z
        dy = x + a * y
        dz = b + z * (x - c)
        x += dx * dt
        y += dy * dt
        z += dz * dt
        out.append((x, y, z))
    return out


# ---------------------------------------------------------------------------
# 037 — FitzHugh-Nagumo neural spiking
# ---------------------------------------------------------------------------

def fitzhugh_nagumo_spikes(n_steps: int, dt: float = 0.1, a: float = 0.7,
                           b: float = 0.8, tau: float = 12.5, I: float = 0.4,
                           v0: float = 0.0, w0: float = 0.0,
                           rng=None, noise_std: float = 0.0) -> List[float]:
    """Return spike times (step indices) for the FitzHugh-Nagumo neuron.

    Standard FHN::

        dv/dt = v - v^3/3 - w + I
        dw/dt = (v + a - b*w) / tau

    A spike is an upward crossing of ``v`` through 0.0 with a refractory window.
    Drive current ``I`` MUST exceed the bifurcation threshold (~0.3 for
    a=0.7, b=0.8) or there are no spikes.

    ``noise_std > 0`` adds slow-filtered noise to ``I`` (alpha=0.005) so the
    inter-spike intervals spread — REQUIRED for pitch variation, because a
    constant spike rate maps every spike to the same pitch (the monophonic bug).
    """
    rng = rng or _random.Random(0)
    v, w = v0, w0
    spikes: List[float] = []
    last_spike = -10**9
    refractory = 20  # steps
    noise_filtered = 0.0
    alpha = 0.005
    for step in range(n_steps):
        if noise_std > 0.0:
            noise_filtered += alpha * (rng.gauss(0, noise_std) - noise_filtered)
            i_eff = I + noise_filtered
        else:
            i_eff = I
        dv = v - (v ** 3) / 3.0 - w + i_eff
        dw = (v + a - b * w) / tau
        v += dv * dt
        w += dw * dt
        if v > 0.0 and (step - last_spike) > refractory:
            spikes.append(float(step))
            last_spike = step
    return spikes
