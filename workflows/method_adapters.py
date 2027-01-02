# -*- coding: utf-8 -*-
"""CellMethod adapters for the implemented methods (Phase 4 P1).

PLAN_vary-instrumentation-rhythm.md P2: make ``registry_method(id)`` return a
REAL ``CellMethod`` for the 9 implemented methods (001/002/003/010/012/018/
023/040/079), so a method can drive (a part of) a piece instead of every cell
routing through ``DefaultMethod``'s fixed fillers.

Each adapter's ``generate(ctx, role)`` emits RAW ``RawNote`` (pitch_index in
[0,1] + fractional onset) with the method's character. ``realize_spine.realize``
then maps pitch_index into ``ctx.register``, snaps strong beats to chord tones /
weak beats to scale, grid-locks onsets, and adds the zero-drift landmark. The
method stays independent of the realization — exactly the two-half split.

Determinism: each adapter seeds a ``random.Random`` from ``ctx.seed`` and the
role, so ``compose(..., seed=N)`` is reproducible (same contract as the
humanizer's ``seed * 101 + row``; a distinct multiplier avoids collision).
"""

from __future__ import annotations

import random
from typing import List, Sequence

from structures import MusicEvent  # noqa: F401 (re-export convenience)

from workflows.cell_engine import CellContext, default_resolve_role
from workflows.method_contract import CellMethod, RawNote

from generators.nature_sim import fitzhugh_nagumo_spikes, lorenz, rossler

__all__ = ["ADAPTERS", "adapter_for", "ROLE_REGISTER"]

# role -> (lo, hi) MIDI register for RAW pitch_index mapping. The default
# compose() fillers hardcode these implicitly; the method spine needs them
# explicit so realize_spine maps pitch_index [0,1] into a sensible register.
ROLE_REGISTER = {
    "lead": (60, 84),
    "pad": (48, 72),
    "harmony": (48, 71),
    "bass": (36, 55),
    "arp": (60, 84),
    "counter": (55, 79),
}

_ROLE_OFFSET = {"lead": 0, "pad": 1, "harmony": 1, "bass": 2, "arp": 3, "counter": 4}


def _rng(ctx: CellContext, role: str) -> random.Random:
    # 977 multiplier keeps method seeds disjoint from the humanizer's 101.
    return random.Random(((ctx.seed or 0) * 977) + _ROLE_OFFSET.get(role, 0))


def _chord_indices(ctx: CellContext) -> List[float]:
    """Chord tones mapped into [0,1] over ctx.register (pitch_index attractors)."""
    lo, hi = ctx.register
    if hi <= lo:
        return [0.33, 0.5, 0.67]
    idx = [(t - lo) / (hi - lo) for t in ctx.chord_tones if lo <= t <= hi]
    return idx or [0.33, 0.5, 0.67]


def _n_steps(ctx: CellContext, step_ticks: int) -> int:
    return max(1, int(ctx.section_len / step_ticks))


def _density_at(ctx: CellContext, t: float) -> float:
    """Per-bar note-emission density for a method-driven voice.

    When ``ctx.intensity`` is set (the P0/P1 per-bar arc), the emission
    probability follows the arc — sparse intro -> dense chorus -> sparse outro —
    so a method-driven voice's RHYTHM varies through time instead of emitting
    at the flat ``ctx.density``. ``intensity is None`` -> flat legacy density
    (byte-neutral; the golden-hash path never sets intensity).
    """
    if ctx.intensity is not None:
        bar = int(t) // ctx.bar_ticks
        return min(1.0, ctx.intensity(bar))
    return ctx.density


class _BaseMethod:
    """Shared resolve_role: position-based (matches DefaultMethod)."""

    def resolve_role(self, ctx: CellContext) -> str:
        role = default_resolve_role(ctx.voice_idx, ctx.instrument_name, ctx)
        if role is None:
            raise ValueError(
                f"no role for voice {ctx.voice_idx!r} instrument {ctx.instrument_name!r}")
        return role


# --- 002 / 010 Markov (Hierarchical Diffusion aliases the same core) --------

class _MarkovMethod(_BaseMethod):
    """Markov walk over pitch_index, attracted to chord-tone indices."""

    def generate(self, ctx: CellContext, role: str) -> List[RawNote]:
        rng = _rng(ctx, role)
        targets = _chord_indices(ctx)
        step = 480  # 8th-note grid
        cur = rng.choice(targets)
        notes = []
        t = 0
        while t < ctx.section_len - step:
            if rng.random() < _density_at(ctx, t):
                notes.append(RawNote(pitch_index=cur, onset=float(t),
                                     velocity=int(rng.randint(74, 100))))
            nxt = rng.choice(targets)
            cur = cur + 0.55 * (nxt - cur) + rng.uniform(-0.05, 0.05)
            cur = max(0.0, min(1.0, cur))
            t += step
        return notes


# --- 023 Tendency Masking ----------------------------------------------------

class _TendencyMethod(_BaseMethod):
    """Pitch walks inside a moving corridor (bounds narrow/expand over time)."""

    def generate(self, ctx: CellContext, role: str) -> List[RawNote]:
        rng = _rng(ctx, role)
        lo0, hi0 = rng.uniform(0.05, 0.35), rng.uniform(0.65, 0.95)
        lo1, hi1 = rng.uniform(0.2, 0.5), rng.uniform(0.5, 0.8)
        step = 480
        cur = (lo0 + hi0) / 2
        notes = []
        t = 0
        total = ctx.section_len
        while t < total - step:
            p = t / total
            lo = lo0 + p * (lo1 - lo0)
            hi = hi0 + p * (hi1 - hi0)
            if rng.random() < _density_at(ctx, t):
                notes.append(RawNote(pitch_index=cur, onset=float(t),
                                     velocity=int(rng.randint(70, 96))))
            cur += rng.uniform(-0.09, 0.09)
            cur = max(lo, min(hi, cur))
            t += step
        return notes


# --- 018 Schillinger ---------------------------------------------------------

class _SchillingerMethod(_BaseMethod):
    """Rhythm = algebraic resultant (a vs b); pitch cycles chord tones."""

    def generate(self, ctx: CellContext, role: str) -> List[RawNote]:
        from generators.schillinger import SchillingerGenerator
        rng = _rng(ctx, role)
        a, b = rng.choice([(3, 2), (4, 3), (5, 3), (5, 2)])
        gen = SchillingerGenerator(generator_a=a, generator_b=b)
        durs = gen.generate_resultant()
        targets = _chord_indices(ctx)
        # scale resultant durations into section-length tick budget
        unit = ctx.section_len / sum(durs)
        notes = []
        t = 0.0
        i = 0
        while t < ctx.section_len - 60 and durs:
            dur = durs[i % len(durs)] * unit
            notes.append(RawNote(pitch_index=targets[i % len(targets)],
                                 onset=t, velocity=int(rng.randint(80, 100))))
            t += dur
            i += 1
        return notes


# --- 012 Euclidean -----------------------------------------------------------

class _EuclideanMethod(_BaseMethod):
    """Euclidean onset grid; pitch cycles chord tones."""

    def generate(self, ctx: CellContext, role: str) -> List[RawNote]:
        rng = _rng(ctx, role)
        steps = 16
        onsets = rng.choice([3, 4, 5, 6])
        # Bjorklund positions (even spacing), onset in 16th ticks
        pos = sorted({i * steps // onsets for i in range(onsets)})
        targets = _chord_indices(ctx)
        step = ctx.section_len / steps
        notes = []
        for i in range(steps):
            if i in pos:
                notes.append(RawNote(pitch_index=targets[i % len(targets)],
                                     onset=i * step, velocity=int(rng.randint(80, 100))))
        return notes


# --- 040 Perlin --------------------------------------------------------------

class _PerlinMethod(_BaseMethod):
    """Smoothed (interpolated) random walk — Perlin-ish pitch contour."""

    def generate(self, ctx: CellContext, role: str) -> List[RawNote]:
        rng = _rng(ctx, role)
        step = 240  # 16th-note density
        anchors = [rng.uniform(0.0, 1.0) for _ in range(6)]
        notes = []
        n = _n_steps(ctx, step)
        for i in range(n):
            t = i * step
            if t >= ctx.section_len - step:
                break
            # cosine interpolation between two anchors
            f = (i / max(1, n - 1)) * (len(anchors) - 1)
            a0 = anchors[int(f)]
            a1 = anchors[min(int(f) + 1, len(anchors) - 1)]
            u = f - int(f)
            smooth = (1 - (__import__("math").cos(u * __import__("math").pi))) / 2
            pi = a0 + (a1 - a0) * smooth
            if rng.random() < _density_at(ctx, t):
                notes.append(RawNote(pitch_index=pi, onset=float(t),
                                     velocity=int(rng.randint(70, 96))))
        return notes


# --- 079 Tintinnabuli --------------------------------------------------------

class _TintinnabuliMethod(_BaseMethod):
    """Stepwise (conjunct) mode walk — the M-voice's inherent stepwise drift."""

    def generate(self, ctx: CellContext, role: str) -> List[RawNote]:
        rng = _rng(ctx, role)
        targets = _chord_indices(ctx)
        step = 480
        cur = rng.choice(targets)
        notes = []
        t = 0
        while t < ctx.section_len - step:
            if rng.random() < _density_at(ctx, t):
                notes.append(RawNote(pitch_index=cur, onset=float(t),
                                     velocity=int(rng.randint(76, 98))))
            # small step toward the nearest target (stepwise tendency)
            nearest = min(targets, key=lambda x: abs(x - cur))
            cur += rng.choice([-1, 1]) * min(0.06, abs(nearest - cur))
            cur = max(0.0, min(1.0, cur))
            t += step
        return notes


# --- 001 Skeleton-First ------------------------------------------------------

class _SkeletonMethod(_BaseMethod):
    """Framework skeleton: chord tones on strong beats, passing on weak."""

    def generate(self, ctx: CellContext, role: str) -> List[RawNote]:
        rng = _rng(ctx, role)
        targets = _chord_indices(ctx)
        step = 480  # 8ths; strong = beat 1 & 3
        notes = []
        t = 0
        while t < ctx.section_len - step:
            beat_in_bar = int(t) % ctx.bar_ticks
            strong = beat_in_bar in (0, 960)
            if strong:
                pi = targets[(int(t) // ctx.bar_ticks) % len(targets)]
            else:
                pi = rng.choice(targets)
            if rng.random() < _density_at(ctx, t):
                notes.append(RawNote(pitch_index=pi, onset=float(t),
                                     velocity=int(rng.randint(78, 100))))
            t += step
        return notes


# --- 003 Genetic -------------------------------------------------------------

class _GeneticMethod(_BaseMethod):
    """Seeded population; select the pitch_index nearest a chord-tone index."""

    def generate(self, ctx: CellContext, role: str) -> List[RawNote]:
        rng = _rng(ctx, role)
        targets = _chord_indices(ctx)
        step = 480
        notes = []
        t = 0
        while t < ctx.section_len - step:
            if rng.random() < _density_at(ctx, t):
                # small "population" of candidates, keep the fittest (closest
                # to a chord tone) — a tiny evolutionary selection step.
                pop = [rng.uniform(0.0, 1.0) for _ in range(5)]
                best = min(pop, key=lambda p: min(abs(p - c) for c in targets))
                notes.append(RawNote(pitch_index=best, onset=float(t),
                                     velocity=int(rng.randint(75, 100))))
            t += step
        return notes


# --- 037 FitzHugh-Nagumo neural spiking (nature-led, promoted P1) ------------

class _FitzhughNagumoMethod(_BaseMethod):
    """ISI -> pitch, not voltage (the documented monophonic-bug fix).

    A noisy FHN neuron fires a sequence of spikes; the inter-spike interval is
    inverted into a [0,1] pitch contour (shorter ISI = higher pitch). The result
    is an aperiodic, self-exciting (bursty) contour — genuinely distinct from the
    chord-walk cluster. Rhythm is the standard 16th grid (realize grid-locks
    anyway); the *pitch contour* is the method's identity.
    """

    def _contour(self, rng: random.Random) -> List[float]:
        spikes = fitzhugh_nagumo_spikes(20000, noise_std=0.15, rng=rng)
        isis = [spikes[i + 1] - spikes[i] for i in range(len(spikes) - 1)]
        if len(isis) < 2:
            return [0.5]
        # rank-normalize: the ISI distribution is skewed (tight limit-cycle cluster
        # with a few long gaps), so a min-max inverse collapses to a flat-high pitch.
        # Ranking spreads every ISI onto [0,1] uniformly while preserving ordering
        # (a burst of short ISIs -> low rank -> high pitch; a gap -> low pitch).
        order = sorted(range(len(isis)), key=lambda k: isis[k])  # ascending ISI
        rank = {k: r for r, k in enumerate(order)}
        n = len(isis)
        return [1.0 - rank[k] / (n - 1) for k in range(n)]  # shorter ISI -> higher

    def generate(self, ctx: CellContext, role: str) -> List[RawNote]:
        rng = _rng(ctx, role)
        contour = self._contour(rng)
        step = 240  # 16th
        notes = []
        t = 0
        i = 0
        while t < ctx.section_len - step:
            if rng.random() < _density_at(ctx, t):
                notes.append(RawNote(pitch_index=contour[i % len(contour)],
                                     onset=float(t),
                                     velocity=int(rng.randint(72, 98))))
                i += 1
            t += step
        return notes


# --- 043 Strange Attractor trajectory (nature-led, promoted P1) ---------------

class _StrangeAttractorMethod(_BaseMethod):
    """Lorenz/Rössler x-coordinate -> pitch; |y| -> velocity.

    Bounded, aperiodic chaotic orbit. The x-signal gives a wide, structured
    pitch spread (two-winged for Lorenz, single-funnel for Rössler); the y
    magnitude scales velocity. ``generate_poly`` exposes all three axes as
    CORRELATED voices (P0 ``realize_poly``), each carrying the full ``(x,y,z)``
    state in its ``field`` payload.
    """

    _KIND = "lorenz"

    def _traj(self, rng: random.Random):
        n = 4000
        kw = dict(x0=rng.uniform(-1, 1), y0=rng.uniform(-1, 1), z0=rng.uniform(-1, 1))
        fn = rossler if self._KIND == "rossler" else lorenz
        return fn(n, **kw)[500:]  # drop the transient

    @staticmethod
    def _norm(values: List[float]) -> List[float]:
        lo, hi = min(values), max(values)
        span = hi - lo or 1.0
        return [(v - lo) / span for v in values]

    def generate(self, ctx: CellContext, role: str) -> List[RawNote]:
        rng = _rng(ctx, role)
        pts = self._traj(rng)
        xs = self._norm([p[0] for p in pts])
        ys = [abs(p[1]) for p in pts]
        step = 240  # 16th
        n_slots = max(1, int(ctx.section_len // step))
        stride = max(1, len(xs) // n_slots)
        notes = []
        t = 0
        for s in range(n_slots):
            if rng.random() < _density_at(ctx, t):
                j = min(s * stride, len(xs) - 1)
                vel = int(min(100, 72 + (ys[j] / 30.0) * 26))
                notes.append(RawNote(pitch_index=xs[j], onset=float(t),
                                     velocity=vel))
            t += step
        return notes

    def generate_poly(self, ctx: CellContext, role: str) -> List[List[RawNote]]:
        rng = _rng(ctx, role)
        pts = self._traj(rng)
        axes = [self._norm([p[k] for p in pts]) for k in (0, 1, 2)]
        step = 240  # 16th
        n_slots = max(1, int(ctx.section_len // step))
        stride = max(1, len(pts) // n_slots)
        streams: List[List[RawNote]] = [[], [], []]
        t = 0
        for s in range(n_slots):
            if rng.random() < _density_at(ctx, t):
                j = min(s * stride, len(pts) - 1)
                for k in range(3):
                    p = pts[j]
                    streams[k].append(RawNote(
                        pitch_index=axes[k][j], onset=float(t),
                        layer=k, field=(p[0], p[1], p[2])))
            t += step
        return streams


# --- 010 Hierarchical Diffusion (midpoint-displacement fractal contour) -------
# De-aliased from Markov on 2027-01-02 (P2): 010 now emits a SELF-SIMILAR fractal
# contour, not a chord-tone walk.

class _DiffusionMethod(_BaseMethod):
    """Midpoint-displacement fractal contour -> pitch (self-similar, 1/f-like)."""

    def generate(self, ctx: CellContext, role: str) -> List[RawNote]:
        from generators.nature_sim import midpoint_displacement
        rng = _rng(ctx, role)
        step = 480  # 8th
        n = max(1, int(ctx.section_len // step))
        contour = midpoint_displacement(n, rng=rng)
        notes = []
        t = 0
        for i in range(n):
            if rng.random() < _density_at(ctx, t):
                notes.append(RawNote(pitch_index=contour[i], onset=float(t),
                                     velocity=int(rng.randint(74, 100))))
            t += step
        return notes


# --- 053 Lévy Flight (heavy-tailed jumps) ------------------------------------

class _LevyFlightMethod(_BaseMethod):
    """Heavy-tail Lévy flight: clusters of conjunct motion + rare register leaps."""

    def generate(self, ctx: CellContext, role: str) -> List[RawNote]:
        from generators.nature_sim import levy_flight
        rng = _rng(ctx, role)
        step = 240  # 16th
        n = max(1, int(ctx.section_len // step))
        contour = levy_flight(n, rng=rng)
        notes = []
        t = 0
        for i in range(n):
            if rng.random() < _density_at(ctx, t):
                notes.append(RawNote(pitch_index=contour[i], onset=float(t),
                                     velocity=int(rng.randint(72, 100))))
            t += step
        return notes


# --- 049 IFS (chaos-game fractal point cloud) --------------------------------

class _IFSMethod(_BaseMethod):
    """Chaos-game IFS: fractal x-coordinate -> self-similar (gapped) pitch cloud."""

    def generate(self, ctx: CellContext, role: str) -> List[RawNote]:
        from generators.nature_sim import ifs_points
        rng = _rng(ctx, role)
        step = 240  # 16th
        n = max(1, int(ctx.section_len // step))
        pts = ifs_points(n, rng=rng)
        notes = []
        t = 0
        for i in range(n):
            if rng.random() < _density_at(ctx, t):
                notes.append(RawNote(pitch_index=pts[i][0], onset=float(t),
                                     velocity=int(rng.randint(72, 100))))
            t += step
        return notes


# --- 031 Flocking (Reynolds' boids — correlated multi-voice) ------------------

class _FlockingMethod(_BaseMethod):
    """Boids flocking: emergent CORRELATED multi-voice (generate_poly).

    ``generate_poly`` returns one stream per boid (3 boids -> 3 correlated
    voices); each note carries ``layer=k`` + the full ``(x, y)`` state in
    ``field``. The correlation between boids is the method's identity — the
    single-voice ``generate`` (the flock centroid) is a degenerate fallback.
    """

    _N_BOIDS = 3

    def _contours(self, rng, n_slots):
        from generators.nature_sim import flock
        hist = flock(self._N_BOIDS, n_slots, rng=rng)
        xs = [[p[0] for p in hist[k]] for k in range(self._N_BOIDS)]
        lo = min(min(v) for v in xs)
        hi = max(max(v) for v in xs)
        span = (hi - lo) or 1.0
        # shared lo/hi across ALL boids so the relative (correlated) positions
        # are preserved, not per-boid normalized away.
        return hist, [[(hist[k][s][0] - lo) / span for s in range(len(hist[k]))]
                      for k in range(self._N_BOIDS)]

    def generate(self, ctx: CellContext, role: str) -> List[RawNote]:
        from generators.nature_sim import flock
        rng = _rng(ctx, role)
        step = 240  # 16th
        n_slots = max(1, int(ctx.section_len // step))
        hist, contours = self._contours(rng, n_slots)
        notes = []
        t = 0
        for s in range(n_slots):
            if rng.random() < _density_at(ctx, t):
                # centroid = the flock's collective contour (degenerate single voice)
                cx = sum(contours[k][s] for k in range(self._N_BOIDS)) / self._N_BOIDS
                notes.append(RawNote(pitch_index=cx, onset=float(t),
                                     velocity=int(rng.randint(72, 98))))
            t += step
        return notes

    def generate_poly(self, ctx: CellContext, role: str) -> List[List[RawNote]]:
        from generators.nature_sim import flock
        rng = _rng(ctx, role)
        step = 240  # 16th
        n_slots = max(1, int(ctx.section_len // step))
        hist, contours = self._contours(rng, n_slots)
        streams: List[List[RawNote]] = [[] for _ in range(self._N_BOIDS)]
        t = 0
        for s in range(n_slots):
            if rng.random() < _density_at(ctx, t):
                for k in range(self._N_BOIDS):
                    p = hist[k][s]
                    streams[k].append(RawNote(
                        pitch_index=contours[k][s], onset=float(t),
                        layer=k, field=(p[0], p[1])))
            t += step
        return streams


# --- registry ----------------------------------------------------------------

ADAPTERS = {
    "001": _SkeletonMethod,
    "002": _MarkovMethod,
    "003": _GeneticMethod,
    "010": _DiffusionMethod,     # Hierarchical Diffusion — real fractal head (P2)
    "012": _EuclideanMethod,
    "018": _SchillingerMethod,
    "023": _TendencyMethod,
    "031": _FlockingMethod,               # P3 — Reynolds boids (correlated poly)
    "037": _FitzhughNagumoMethod,     # P1 — nature-led, promoted
    "040": _PerlinMethod,
    "043": _StrangeAttractorMethod,   # P1 — nature-led, promoted
    "049": _IFSMethod,                # P2 — IFS fractal point cloud
    "053": _LevyFlightMethod,         # P2 — heavy-tailed Lévy flight
    "079": _TintinnabuliMethod,
}


def adapter_for(method_id: str) -> CellMethod:
    """Return a CellMethod adapter, or explain why not (spec-only / gap)."""
    if method_id in ADAPTERS:
        return ADAPTERS[method_id]()

    from generators.generator_registry import GENERATOR_REGISTRY
    if method_id not in GENERATOR_REGISTRY:
        raise KeyError(
            f"method {method_id!r} is not in generator_registry (spec-only, no "
            f"shared code). The composition cron's bespoke generate() is the "
            f"realization for these methods.")
    mod_path, _cls, _ = GENERATOR_REGISTRY[method_id]
    if mod_path is None:
        raise NotImplementedError(
            f"method {method_id!r} is spec-only (no code) — cannot adapt to a CellMethod.")
    raise NotImplementedError(
        f"method {method_id!r} has code but no CellMethod adapter yet.")
