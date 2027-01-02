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

__all__ = ["lorenz", "rossler", "fitzhugh_nagumo_spikes",
           "midpoint_displacement", "levy_flight", "ifs_points"]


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


# ---------------------------------------------------------------------------
# 010 — Hierarchical Diffusion (midpoint displacement fractal contour)
# ---------------------------------------------------------------------------

def midpoint_displacement(n: int, roughness: float = 0.5, rng=None) -> List[float]:
    """1-D midpoint displacement -> self-similar (fractal) contour in [0,1].

    "Hierarchical Diffusion" (010): a coarse random skeleton refined by
    recursive subdivision with shrinking-amplitude noise — structure echoes at
    multiple scales (1/f-like). Distinct from Markov (local transition walk) and
    Perlin (anchor cosine-interpolation): the contour is *self-similar*, not a
    smooth or memoryless walk. Deterministic per injected ``rng``.
    """
    rng = rng or _random.Random(0)
    size = 1
    while size < n - 1:
        size *= 2
    vals = [0.0] * (size + 1)
    vals[0] = rng.uniform(0.0, 1.0)
    vals[size] = rng.uniform(0.0, 1.0)
    step = size
    scale = 1.0
    while step > 1:
        half = step // 2
        for i in range(half, size, step):
            vals[i] = ((vals[i - half] + vals[i + half]) / 2.0
                       + rng.uniform(-1.0, 1.0) * scale * roughness)
        step = half
        scale *= 0.5
    lo, hi = min(vals), max(vals)
    span = (hi - lo) or 1.0
    return [(v - lo) / span for v in vals[:n]]


# ---------------------------------------------------------------------------
# 053 — Lévy flight (heavy-tailed step sizes)
# ---------------------------------------------------------------------------

def levy_flight(n: int, alpha: float = 1.0, rng=None) -> List[float]:
    """Lévy flight -> normalized positions in [0,1] (heavy-tailed step sizes).

    Accumulates power-law step magnitudes ``(1-u)^(-1/alpha)`` (heavy tail: rare
    large jumps) then min-max normalizes the trajectory — matching the strange-
    attractor's ``_norm`` approach. The result is a contour of clusters of small
    (conjunct) motion punctuated by rare register-spanning leaps. Distinct from
    Markov's uniform small steps and from Gaussian walks. Deterministic per
    injected ``rng``.
    """
    rng = rng or _random.Random(0)
    p = 0.0
    raw: List[float] = []
    scale = 0.03
    for _ in range(n):
        u = rng.random()
        mag = (1.0 - u + 1e-9) ** (-1.0 / alpha)   # heavy tail
        mag = min(mag, 15.0)
        p += mag * scale * (1.0 if rng.random() < 0.5 else -1.0)
        raw.append(p)
    lo, hi = min(raw), max(raw)
    span = (hi - lo) or 1.0
    return [(v - lo) / span for v in raw]


# ---------------------------------------------------------------------------
# 049 — Iterated Function Systems (chaos-game fractal point cloud)
# ---------------------------------------------------------------------------

def ifs_points(n: int, rng=None) -> List[Tuple[float, float]]:
    """Chaos-game IFS (Sierpinski-like) -> list of ``(x, y)`` in [0,1]^2.

    Three contraction maps toward the vertices of a triangle produce a fractal
    point cloud with self-similar gaps — motifs echo at multiple scales. The
    x-coordinate is a strongly NON-uniform pitch driver (fractal, not a walk or
    smooth contour). Deterministic per injected ``rng``.
    """
    rng = rng or _random.Random(0)
    corners = [(0.0, 0.0), (1.0, 0.0), (0.5, 1.0)]
    x = rng.uniform(0.0, 1.0)
    y = rng.uniform(0.0, 1.0)
    out: List[Tuple[float, float]] = []
    for _ in range(n):
        cx, cy = corners[rng.randrange(3)]
        x = (x + cx) * 0.5
        y = (y + cy) * 0.5
        out.append((x, y))
    return out
