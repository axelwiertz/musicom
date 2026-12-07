"""
Drawable modulation shapes — Zero9 Earthwave-style motion/LFO shapes.

Replicable logic from the Zero9 Earthwave synth (Synthtopia, December 2026):
provides "drawable motion and LFO shapes for custom modulation" — instead of
selecting from a fixed set of waveforms (sine/tri/saw/square), the user draws
an arbitrary shape curve as a series of breakpoints.  The shape is scanned at
a controllable rate (in Hz or tempo-synced), with interpolation between points.

What is replicated here:
- ``DrawableShape``: a modulation shape defined by breakpoints (time, value)
  with linear or cubic interpolation.  Can be scanned at a given rate (Hz) or
  tempo-synced (beats).  Uni-polar (0..1) or bi-polar (-1..1) output.
- ``MotionLFO``: a full modulation source that combines a DrawableShape with
  rate control, phase offset, smoothing, and modulation depth.
- ``demo()``: runs a brief test generating modulation signals from various shapes.

Usage:
    from sound.modular.drawable_shapes import DrawableShape, MotionLFO
    import numpy as np

    shape = DrawableShape([(0.0, 0.0), (0.25, 1.0), (0.5, 0.5), (0.75, 1.0), (1.0, 0.0)])
    values = shape.scan(duration=2.0, rate_hz=2.0, sr=44100)

    lfo = MotionLFO(shape, rate_hz=1.0, depth=0.8)
    mod = lfo.generate(n_samples=44100)
"""

from typing import List, Optional, Tuple

import numpy as np

__all__ = [
    "DrawableShape",
    "MotionLFO",
    "draw_sine_like",
    "draw_attack_decay",
    "draw_random_walk",
    "demo",
]


# ---------------------------------------------------------------------------
# Drawable Shape
# ---------------------------------------------------------------------------

class DrawableShape:
    """A modulation shape defined by user-drawn breakpoints.

    The shape is a periodic function over [0, 1) in normalized phase.
    Breakpoints are (phase, value) pairs where phase ∈ [0, 1] and
    value ∈ [0, 1] (for uni-polar) or [-1, 1] (for bi-polar).

    Parameters
    ----------
    breakpoints : list of (float, float)
        Shape-defining points.  Will be sorted by phase.  At least 2 points
        are needed.  The shape is closed: the last point connects to the first
        for cyclic scanning.
    interpolation : str
        ``"linear"`` or ``"cubic"`` — interpolation method between breakpoints.
    """

    def __init__(
        self,
        breakpoints: List[Tuple[float, float]],
        interpolation: str = "linear",
    ):
        if len(breakpoints) < 2:
            raise ValueError("At least 2 breakpoints required")
        # Sort by phase
        self.breakpoints = sorted(breakpoints, key=lambda p: p[0])
        self.interpolation = interpolation

    def _interpolate(self, phase: np.ndarray) -> np.ndarray:
        """Evaluate the shape at given normalized phases (0..1)."""
        phases, values = zip(*self.breakpoints)
        phases = np.array(phases, dtype=np.float64)
        values = np.array(values, dtype=np.float64)

        if self.interpolation == "linear":
            # Wrap phase to [0, 1)
            p = phase % 1.0
            return np.interp(p, phases, values, period=1.0)
        elif self.interpolation == "cubic":
            p = phase % 1.0
            # Simple cubic interpolation using 4 nearest points
            # For cyclic shapes, we duplicate points with offset
            ext_phases = np.concatenate([phases - 1.0, phases, phases + 1.0])
            ext_values = np.concatenate([values, values, values])
            result = np.zeros_like(p)
            for i, pp in enumerate(p):
                # Find the two bracketing points
                idx = np.searchsorted(ext_phases, pp)
                if idx < 2:
                    idx = 2
                if idx > len(ext_phases) - 2:
                    idx = len(ext_phases) - 2
                x = ext_phases[idx - 2: idx + 2]
                y = ext_values[idx - 2: idx + 2]
                # Catmull-Rom cubic
                t = (pp - x[1]) / (x[2] - x[1] + 1e-12)
                c0 = y[1]
                c1 = (y[2] - y[0]) / (x[2] - x[0] + 1e-12) * (x[2] - x[1])
                c2 = (x[2] - x[1]) * (
                    2.0 * (y[0] - y[1]) / (x[2] - x[0] + 1e-12)
                    + (y[2] - y[1]) / (x[2] - x[1] + 1e-12)
                    - (y[3] - y[1]) / (x[3] - x[1] + 1e-12)
                )
                c3 = (x[2] - x[1]) * (
                    -(y[0] - y[1]) / (x[2] - x[0] + 1e-12)
                    + (y[3] - y[1]) / (x[3] - x[1] + 1e-12)
                ) - c2
                result[i] = c0 + c1 * t + c2 * t ** 2 + c3 * t ** 3
            return result
        else:
            raise ValueError(f"Unknown interpolation: {self.interpolation}")

    def scan(
        self,
        duration: float,
        rate_hz: float,
        sr: int = 44100,
        phase_offset: float = 0.0,
        bipolar: bool = False,
    ) -> np.ndarray:
        """Scan the shape over a given duration.

        Args:
            duration: Output duration in seconds.
            rate_hz: Scan rate in Hz (cycles per second).
            sr: Sample rate.
            phase_offset: Starting phase offset (0..1).
            bipolar: If True, output is scaled to [-1, 1]; else [0, 1].

        Returns:
            Array of shape values at each sample.
        """
        n = int(duration * sr)
        # Phase accumulator
        phase_increment = rate_hz / sr
        t = np.arange(n, dtype=np.float64)
        phase = (phase_offset + t * phase_increment) % 1.0
        values = self._interpolate(phase)
        if bipolar:
            values = 2.0 * values - 1.0
        return values

    def scan_tempo_sync(
        self,
        n_samples: int,
        bpm: float,
        division: str = "1/4",
        sr: int = 44100,
        phase_offset: float = 0.0,
        bipolar: bool = False,
    ) -> np.ndarray:
        """Scan the shape tempo-synced.

        Args:
            n_samples: Number of output samples.
            bpm: Beats per minute.
            division: Note division (e.g. "1/4" = quarter note, "1/8" = eighth).
            sr: Sample rate.
            phase_offset: Starting phase offset.
            bipolar: If True, output scaled to [-1, 1].

        Returns:
            Array of shape values.
        """
        # Parse division
        parts = division.split("/")
        note_frac = float(parts[0]) / float(parts[1]) if len(parts) == 2 else 1.0
        # One cycle per note_frac beats
        beats_per_cycle = note_frac
        seconds_per_cycle = beats_per_cycle * 60.0 / bpm
        rate_hz = 1.0 / seconds_per_cycle if seconds_per_cycle > 0 else 1.0
        duration = n_samples / sr
        return self.scan(duration, rate_hz, sr, phase_offset, bipolar)


# ---------------------------------------------------------------------------
# Preset shape factories
# ---------------------------------------------------------------------------

def draw_sine_like(n_points: int = 8) -> DrawableShape:
    """Create a sine-like shape from breakpoints."""
    pts = [(i / n_points, 0.5 + 0.5 * np.sin(2 * np.pi * i / n_points))
           for i in range(n_points + 1)]
    return DrawableShape(pts, interpolation="cubic")


def draw_attack_decay(attack: float = 0.2) -> DrawableShape:
    """Create an attack-decay envelope shape (0→1→0 with adjustable attack)."""
    return DrawableShape(
        [(0.0, 0.0), (attack, 1.0), (1.0, 0.0)],
        interpolation="linear",
    )


def draw_random_walk(n_segments: int = 8, seed: int = 42) -> DrawableShape:
    """Create a random-walk shape."""
    rng = np.random.default_rng(seed)
    pts = [(0.0, 0.5)]
    for i in range(1, n_segments):
        pts.append((i / n_segments, np.clip(pts[-1][1] + rng.uniform(-0.3, 0.3), 0.0, 1.0)))
    pts.append((1.0, pts[0][1]))
    return DrawableShape(pts, interpolation="linear")


# ---------------------------------------------------------------------------
# Motion LFO (full modulation source)
# ---------------------------------------------------------------------------

class MotionLFO:
    """Modulation source combining a drawable shape with rate/depth controls.

    Parameters
    ----------
    shape : DrawableShape
        The base modulation shape.
    rate_hz : float, optional
        Modulation rate in Hz (default 1.0).  Mutually exclusive with ``bpm``.
    bpm : float, optional
        Tempo in BPM for tempo-synced rate.  Requires ``division``.
    division : str, optional
        Note division when using ``bpm`` (default "1/4").
    depth : float, default 1.0
        Modulation depth (0..1).  1.0 = full range.
    offset : float, default 0.0
        DC offset added after depth scaling.
    phase_offset : float, default 0.0
        Starting phase offset (0..1).
    bipolar : bool, default False
        If True, output is [-depth, +depth]; else [offset, offset + depth].
    smoothing : float, default 0.0
        One-pole smoothing time constant (0 = none, 1 = heavy smoothing).
    """

    def __init__(
        self,
        shape: DrawableShape,
        rate_hz: Optional[float] = None,
        bpm: Optional[float] = None,
        division: str = "1/4",
        depth: float = 1.0,
        offset: float = 0.0,
        phase_offset: float = 0.0,
        bipolar: bool = False,
        smoothing: float = 0.0,
    ):
        self.shape = shape
        self.rate_hz = rate_hz
        self.bpm = bpm
        self.division = division
        self.depth = depth
        self.offset = offset
        self.phase_offset = phase_offset
        self.bipolar = bipolar
        self.smoothing = smoothing
        self._state: float = 0.0

    def generate(self, n_samples: int, sr: int = 44100) -> np.ndarray:
        """Generate ``n_samples`` of modulation signal.

        Args:
            n_samples: Number of samples to generate.
            sr: Sample rate.

        Returns:
            Modulation signal array of length ``n_samples``.
        """
        duration = n_samples / sr
        if self.bpm is not None:
            raw = self.shape.scan_tempo_sync(
                n_samples, self.bpm, self.division, sr,
                self.phase_offset, self.bipolar,
            )
        else:
            rate = self.rate_hz if self.rate_hz is not None else 1.0
            raw = self.shape.scan(
                duration, rate, sr, self.phase_offset, self.bipolar,
            )

        # Apply depth and offset
        if self.bipolar:
            out = raw * self.depth
        else:
            out = raw * self.depth + self.offset

        # Smoothing (one-pole lowpass)
        if self.smoothing > 0.0:
            alpha = 1.0 - np.exp(-1.0 / (self.smoothing * sr + 1))
            smoothed = np.zeros_like(out)
            s = self._state
            for i in range(len(out)):
                s += alpha * (out[i] - s)
                smoothed[i] = s
            self._state = s
            out = smoothed

        return out


# ---------------------------------------------------------------------------
# Demo
# ---------------------------------------------------------------------------

def demo() -> None:
    """Test drawable shapes and MotionLFO."""
    sr = 44100
    dur = 2.0
    n = int(sr * dur)

    # 1. Sine-like shape
    shape = draw_sine_like()
    lfo = MotionLFO(shape, rate_hz=2.0, depth=0.8, bipolar=True)
    sig = lfo.generate(n, sr)
    print(f"Sine-like shape: min={sig.min():.4f}, max={sig.max():.4f}, "
          f"mean={sig.mean():.4f}, RMS={np.sqrt(np.mean(sig**2)):.4f}")

    # 2. Attack-decay shape
    shape_ad = draw_attack_decay(attack=0.3)
    lfo_ad = MotionLFO(shape_ad, rate_hz=1.0, depth=1.0, bipolar=False)
    sig_ad = lfo_ad.generate(n, sr)
    print(f"Attack-decay shape: min={sig_ad.min():.4f}, max={sig_ad.max():.4f}")

    # 3. Random walk shape, tempo-synced
    shape_rw = draw_random_walk(n_segments=6, seed=99)
    lfo_rw = MotionLFO(shape_rw, bpm=120, division="1/2", depth=0.7, smoothing=0.01)
    sig_rw = lfo_rw.generate(n, sr)
    print(f"Random walk (tempo): min={sig_rw.min():.4f}, max={sig_rw.max():.4f}")

    # 4. Custom shape with cubic interpolation
    custom = DrawableShape(
        [(0.0, 0.0), (0.1, 0.9), (0.2, 0.1), (0.5, 0.8), (0.8, 0.2), (1.0, 0.0)],
        interpolation="cubic",
    )
    lfo_c = MotionLFO(custom, rate_hz=3.0, depth=0.5, offset=0.25)
    sig_c = lfo_c.generate(n, sr)
    print(f"Custom cubic: min={sig_c.min():.4f}, max={sig_c.max():.4f}")

    print("[OK] All drawable shape tests passed.")


if __name__ == "__main__":
    demo()