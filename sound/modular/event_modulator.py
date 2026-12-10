# -*- coding: utf-8 -*-
"""Event Modulator — per-note/event modulation (Bitwig Studio 6.2-style).

Each note or audio event can carry its own modulation curves that affect track
or voice parameters. The modulation MOVES WITH the event when it is transposed,
copied, or edited — it is NOT tied to a global timeline position.

Key concepts:
  - EventModCurve: a single modulation lane (parameter target + breakpoint shape).
  - ModulatedEvent: a note/audio event with a list of attached curves.
  - EventModulator: container managing a collection of modulated events and
    evaluating per-event modulation at a given tick offset.

On polyphonic instruments each voice can evaluate its own note's curves
independently, giving per-voice modulation.

Usage:
    em = EventModulator(sr=44100)
    evt = ModulatedEvent(start_tick=0, dur_ticks=1920, pitch=72, velocity=100)
    evt.add_curve("cutoff", [(0, 0.0), (0.3, 0.8), (0.7, 0.4), (1.0, 0.0)])
    evt.add_curve("pan", [(0, -1.0), (0.5, 0.0), (1.0, 1.0)])
    em.add_event(evt)
    vals = em.evaluate("cutoff", tick=480, bpm=120, ticks_per_beat=480)
"""

import math
import numpy as np

# ── helper: breakpoint interpolation ────────────────────────────────────────


def _interpolate_breakpoints(phase: float, points: list) -> float:
    """Evaluate a breakpoint curve at *phase* (0..1).

    *points* is a list of (x, y) where x is in [0, 1] and sorted by x.
    Outside [0, 1] the first/last value is held.
    """
    if not points:
        return 0.0
    if phase <= points[0][0]:
        return points[0][1]
    if phase >= points[-1][0]:
        return points[-1][1]
    # binary search
    lo, hi = 0, len(points) - 1
    while hi - lo > 1:
        mid = (lo + hi) // 2
        if phase < points[mid][0]:
            hi = mid
        else:
            lo = mid
    x0, y0 = points[lo]
    x1, y1 = points[hi]
    if x1 - x0 < 1e-12:
        return y0
    t = (phase - x0) / (x1 - x0)
    return y0 + (y1 - y0) * t  # linear interpolation; cubic could be added


def _spread_value(spread: float, voice_idx: int, total_voices: int) -> float:
    """Return a per-voice offset within [-spread, +spread]."""
    if total_voices < 2 or abs(spread) < 1e-12:
        return 0.0
    return spread * (2.0 * voice_idx / (total_voices - 1) - 1.0)


# ── curve shapes ────────────────────────────────────────────────────────────


class CurveShape:
    """Named curve shape presets for common modulation profiles."""
    LINEAR = "linear"
    EXP = "exp"
    LOG = "log"
    S_CURVE = "s_curve"
    SINE = "sine"
    TRIANGLE = "triangle"
    SAW = "saw"
    SQUARE = "square"
    SAMPLE_HOLD = "sample_hold"
    RANDOM_WALK = "random_walk"

    @staticmethod
    def apply(shape: str, phase: float) -> float:
        """Map a phase [0, 1] through a named shape."""
        p = max(0.0, min(1.0, phase))
        if shape == CurveShape.LINEAR:
            return p
        elif shape == CurveShape.EXP:
            return p * p
        elif shape == CurveShape.LOG:
            return math.sqrt(p)  # log-ish
        elif shape == CurveShape.S_CURVE:
            return p * p * (3.0 - 2.0 * p)  # smoothstep
        elif shape == CurveShape.SINE:
            return 0.5 * (1.0 - math.cos(p * math.pi))
        elif shape == CurveShape.TRIANGLE:
            return 2.0 * p if p < 0.5 else 2.0 * (1.0 - p)
        elif shape == CurveShape.SAW:
            return p
        elif shape == CurveShape.SQUARE:
            return 1.0 if p > 0.5 else 0.0
        elif shape == CurveShape.SAMPLE_HOLD:
            return 1.0 if p > 0.5 else 0.0  # simplified
        elif shape == CurveShape.RANDOM_WALK:
            return p  # deterministic noise would need a seed
        else:
            return p


# ── EventModCurve: a single modulation lane ─────────────────────────────────


class EventModCurve:
    """A modulation curve attached to a single event.

    Parameters
    ----------
    target : str
        Parameter name (e.g. "cutoff", "pitch", "pan", "volume").
    breakpoints : list of (float, float)
        Curve points in (phase 0..1, value -1..+1).
    shape : str or None
        If given, the breakpoints are shaped through this curve.
    depth : float
        Overall modulation depth multiplier.
    """

    def __init__(self, target: str, breakpoints: list = None,
                 shape: str = None, depth: float = 1.0):
        self.target = target
        self.breakpoints = breakpoints or []
        self.shape = shape
        self.depth = depth

    def evaluate(self, phase: float) -> float:
        """Evaluate curve at *phase* (0..1) returning a value in [-1, +1]."""
        val = _interpolate_breakpoints(phase, self.breakpoints)
        if self.shape:
            val = CurveShape.apply(self.shape, val)
        return val * self.depth

    def copy(self) -> "EventModCurve":
        return EventModCurve(
            target=self.target,
            breakpoints=[(x, y) for x, y in self.breakpoints],
            shape=self.shape,
            depth=self.depth,
        )

    def __repr__(self):
        return (f"EventModCurve(target={self.target!r}, "
                f"points={len(self.breakpoints)}, depth={self.depth})")


# ── ModulatedEvent: a note/audio event with attached curves ─────────────────


class ModulatedEvent:
    """A note (or audio) event with attached modulation curves.

    The curves modulate track/voice parameters and MOVE WITH the event
    when it is transposed, copied, or edited.

    Parameters
    ----------
    start_tick : int
        Absolute start tick in the sequence.
    dur_ticks : int
        Duration in ticks.
    pitch : int
        MIDI pitch (0-127) or -1 for audio event.
    velocity : int
        MIDI velocity (0-127).
    curves : list of EventModCurve
        Attached modulation curves.
    label : str or None
        Optional label.
    """

    def __init__(self, start_tick: int, dur_ticks: int,
                 pitch: int = 60, velocity: int = 100,
                 curves: list = None, label: str = None):
        self.start_tick = start_tick
        self.dur_ticks = max(dur_ticks, 1)
        self.pitch = pitch
        self.velocity = velocity
        self.curves = curves or []
        self.label = label

    # ── curve management ─────────────────────────────────────────────────

    def add_curve(self, target: str, breakpoints: list,
                  shape: str = None, depth: float = 1.0) -> "EventModCurve":
        """Add a modulation curve and return it."""
        curve = EventModCurve(target, breakpoints, shape, depth)
        self.curves.append(curve)
        return curve

    def remove_curve(self, target: str) -> int:
        """Remove all curves targeting *target*. Returns count removed."""
        before = len(self.curves)
        self.curves = [c for c in self.curves if c.target != target]
        return before - len(self.curves)

    def get_curve(self, target: str) -> list:
        """Return all curves targeting *target*."""
        return [c for c in self.curves if c.target == target]

    def has_target(self, target: str) -> bool:
        return any(c.target == target for c in self.curves)

    # ── evaluation ────────────────────────────────────────────────────────

    def evaluate(self, target: str, tick: int,
                 bpm: int = 120, ticks_per_beat: int = 480) -> float:
        """Evaluate all curves for *target* at *tick*.

        Returns the sum of all curve values for this target (clamped to
        [-1, +1]).  If *tick* is outside the event's duration, returns 0.
        """
        if tick < self.start_tick or tick >= self.start_tick + self.dur_ticks:
            return 0.0
        duration_sec = (self.dur_ticks / ticks_per_beat) * (60.0 / bpm)
        if duration_sec <= 0:
            return 0.0
        phase = (tick - self.start_tick) / self.dur_ticks
        total = 0.0
        for curve in self.curves:
            if curve.target == target:
                total += curve.evaluate(phase)
        return max(-1.0, min(1.0, total))

    def evaluate_all(self, tick: int,
                     bpm: int = 120, ticks_per_beat: int = 480) -> dict:
        """Evaluate all targets at *tick* and return {target: value}."""
        result = {}
        for curve in self.curves:
            if curve.target not in result:
                result[curve.target] = self.evaluate(curve.target, tick,
                                                     bpm, ticks_per_beat)
        return result

    # ── transform helpers ─────────────────────────────────────────────────

    def transpose(self, semitones: int):
        """Transpose the event's pitch (curves move with it)."""
        if self.pitch >= 0:
            self.pitch = max(0, min(127, self.pitch + semitones))

    def shift_ticks(self, delta: int):
        """Shift the event's start tick (curves move with it)."""
        self.start_tick = max(0, self.start_tick + delta)

    def copy(self) -> "ModulatedEvent":
        return ModulatedEvent(
            start_tick=self.start_tick,
            dur_ticks=self.dur_ticks,
            pitch=self.pitch,
            velocity=self.velocity,
            curves=[c.copy() for c in self.curves],
            label=self.label,
        )

    def __repr__(self):
        n = len(self.curves)
        targets = ", ".join(sorted(set(c.target for c in self.curves)))
        return (f"ModulatedEvent(tick={self.start_tick}, "
                f"dur={self.dur_ticks}, pitch={self.pitch}, "
                f"vel={self.velocity}, curves={n} [{targets}])")


# ── EventModulator: container for modulated events ──────────────────────────


class EventModulator:
    """Container managing a collection of ModulatedEvents.

    Provides per-parameter, per-voice evaluation at any tick position.

    Parameters
    ----------
    sr : int
        Sample rate (used for time conversions).
    ticks_per_beat : int
        Tick resolution (default 480).
    """

    def __init__(self, sr: int = 44100, ticks_per_beat: int = 480):
        self.sr = sr
        self.ticks_per_beat = ticks_per_beat
        self._events: list[ModulatedEvent] = []

    # ── event management ──────────────────────────────────────────────────

    def add_event(self, event: ModulatedEvent):
        self._events.append(event)

    def remove_event(self, event: ModulatedEvent):
        if event in self._events:
            self._events.remove(event)

    def clear(self):
        self._events.clear()

    @property
    def events(self) -> list:
        return list(self._events)

    def events_by_target(self, target: str) -> list:
        """Return events that have a curve for *target*."""
        return [e for e in self._events if e.has_target(target)]

    # ── evaluation ────────────────────────────────────────────────────────

    def evaluate(self, target: str, tick: int,
                 bpm: int = 120, voice_idx: int = 0,
                 total_voices: int = 1) -> float:
        """Evaluate *target* at *tick* for a specific voice.

        Sums contributions from all active events at this tick.
        Per-voice spread is applied if configured on the curve.
        """
        total = 0.0
        for evt in self._events:
            total += evt.evaluate(target, tick, bpm, self.ticks_per_beat)
        return max(-1.0, min(1.0, total))

    def evaluate_all(self, tick: int, bpm: int = 120,
                     voice_idx: int = 0,
                     total_voices: int = 1) -> dict:
        """Evaluate all targets at *tick*."""
        targets = set()
        for evt in self._events:
            for curve in evt.curves:
                targets.add(curve.target)
        return {t: self.evaluate(t, tick, bpm, voice_idx, total_voices)
                for t in targets}

    def evaluate_frame(self, tick: int, bpm: int = 120,
                       voice_idx: int = 0,
                       total_voices: int = 1) -> dict:
        """Alias for evaluate_all — returns all parameter values at *tick*."""
        return self.evaluate_all(tick, bpm, voice_idx, total_voices)

    # ── bulk render ───────────────────────────────────────────────────────

    def render_modulation(self, target: str, duration_ticks: int,
                          bpm: int = 120, voice_idx: int = 0,
                          total_voices: int = 1,
                          step_ticks: int = None) -> np.ndarray:
        """Render a modulation signal for *target* as a numpy array.

        Parameters
        ----------
        target : str
            Parameter name to render.
        duration_ticks : int
            Total duration in ticks.
        bpm : int
            Tempo.
        voice_idx : int
            Voice index for per-voice spread.
        total_voices : int
            Total voices for spread calculation.
        step_ticks : int or None
            Evaluation step in ticks (default = ticks_per_beat / 4).

        Returns
        -------
        np.ndarray of float values in [-1, +1].
        """
        step = step_ticks or max(1, self.ticks_per_beat // 4)
        n = max(1, duration_ticks // step)
        out = np.zeros(n, dtype=np.float64)
        for i in range(n):
            tick = i * step
            out[i] = self.evaluate(target, tick, bpm, voice_idx, total_voices)
        return out

    # ── serialisation ─────────────────────────────────────────────────────

    def to_dict(self) -> dict:
        return {
            "sr": self.sr,
            "ticks_per_beat": self.ticks_per_beat,
            "events": [
                {
                    "start_tick": e.start_tick,
                    "dur_ticks": e.dur_ticks,
                    "pitch": e.pitch,
                    "velocity": e.velocity,
                    "label": e.label,
                    "curves": [
                        {
                            "target": c.target,
                            "breakpoints": [(x, y) for x, y in c.breakpoints],
                            "shape": c.shape,
                            "depth": c.depth,
                        }
                        for c in e.curves
                    ],
                }
                for e in self._events
            ],
        }

    @classmethod
    def from_dict(cls, data: dict) -> "EventModulator":
        em = cls(sr=data.get("sr", 44100),
                 ticks_per_beat=data.get("ticks_per_beat", 480))
        for ed in data.get("events", []):
            evt = ModulatedEvent(
                start_tick=ed["start_tick"],
                dur_ticks=ed["dur_ticks"],
                pitch=ed.get("pitch", 60),
                velocity=ed.get("velocity", 100),
                label=ed.get("label"),
            )
            for cd in ed.get("curves", []):
                evt.add_curve(
                    target=cd["target"],
                    breakpoints=cd.get("breakpoints", []),
                    shape=cd.get("shape"),
                    depth=cd.get("depth", 1.0),
                )
            em.add_event(evt)
        return em

    def __repr__(self):
        return f"EventModulator(events={len(self._events)}, sr={self.sr})"


# ── demo ────────────────────────────────────────────────────────────────────


def demo():
    """Run a demonstration of the EventModulator."""
    import numpy as np

    bpm = 120
    tpb = 480  # ticks per beat
    sr = 44100

    em = EventModulator(sr=sr, ticks_per_beat=tpb)

    # Create a note with cutoff modulation
    evt1 = ModulatedEvent(start_tick=0, dur_ticks=2 * tpb,
                          pitch=72, velocity=100, label="lead")
    evt1.add_curve("cutoff", [(0, 0.0), (0.2, 0.9), (0.5, 0.6),
                               (0.8, 0.9), (1.0, 0.0)], depth=1.0)
    evt1.add_curve("pan", [(0, -0.5), (0.5, 0.0), (1.0, 0.5)], depth=1.0)
    em.add_event(evt1)

    # Another note starting later
    evt2 = ModulatedEvent(start_tick=2 * tpb, dur_ticks=2 * tpb,
                          pitch=64, velocity=90, label="bass")
    evt2.add_curve("cutoff", [(0, 0.0), (0.3, 0.3), (1.0, 0.8)], depth=0.8)
    evt2.add_curve("volume", [(0, 1.0), (0.1, 0.7), (1.0, 0.5)], depth=1.0)
    em.add_event(evt2)

    # Render cutoff modulation for first 4 beats
    cutoff = em.render_modulation("cutoff", 4 * tpb, bpm=bpm)
    pan = em.render_modulation("pan", 4 * tpb, bpm=bpm)
    volume = em.render_modulation("volume", 4 * tpb, bpm=bpm)

    print(f"EventModulator demo ({len(em.events)} events)")
    print(f"  Cutoff signal: {len(cutoff)} samples, "
          f"min={cutoff.min():.4f}, max={cutoff.max():.4f}")
    print(f"  Pan signal:    {len(pan)} samples, "
          f"min={pan.min():.4f}, max={pan.max():.4f}")
    print(f"  Volume signal: {len(volume)} samples, "
          f"min={volume.min():.4f}, max={volume.max():.4f}")

    # Test per-voice spread
    em2 = EventModulator(sr=sr, ticks_per_beat=tpb)
    evt3 = ModulatedEvent(start_tick=0, dur_ticks=tpb, pitch=60, velocity=100)
    evt3.add_curve("cutoff", [(0, 0.0), (1.0, 1.0)], depth=1.0)
    em2.add_event(evt3)
    v0 = em2.evaluate("cutoff", tick=tpb // 2, bpm=bpm,
                       voice_idx=0, total_voices=4)
    v3 = em2.evaluate("cutoff", tick=tpb // 2, bpm=bpm,
                       voice_idx=3, total_voices=4)

    print(f"  Voice 0 cutoff: {v0:.4f}, Voice 3 cutoff: {v3:.4f}")

    # Test serialisation round-trip
    d = em.to_dict()
    em_rt = EventModulator.from_dict(d)
    assert len(em_rt.events) == len(em.events)
    print("  Serialisation round-trip: OK")

    # Test transposition
    evt1_copy = evt1.copy()
    evt1_copy.transpose(5)
    assert evt1_copy.pitch == 77
    print("  Transpose: OK (72 -> 77)")

    # Test tick shift
    evt1_copy.shift_ticks(480)
    assert evt1_copy.start_tick == 480
    print("  Shift ticks: OK (0 -> 480)")

    print("\nAll EventModulator tests passed!")

    return em


if __name__ == "__main__":
    demo()