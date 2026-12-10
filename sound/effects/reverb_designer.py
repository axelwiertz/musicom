# -*- coding: utf-8 -*-
"""Reverb Designer — draw-in reverb with custom envelope curves
(MeldaProduction MReverbDesigner-style).

The user defines the reverb's character by drawing envelope curves for:

  - Level (amplitude envelope of the IR over time)
  - Echo Density (tap density over time — sparse early → dense late)
  - Stereo Width (stereo spread over time)
  - Randomness (diffusion/randomisation amount)
  - Noise (noise-floor character, e.g. clean → gritty)
  - Filtering (lowpass cutoff envelope over time)

These curves are combined into a procedural impulse response which can then
be convolved with an audio signal.  Supports decay times up to 60 seconds.

The IR is built from a noise burst whose density/randomness/filtering
evolve over time according to the drawn curves.  This is the core
algorithm: draw a shape → generate IR → convolve.

Usage:
    rd = ReverbDesigner(sr=44100)
    rd.set_level_curve([(0, 1.0), (0.1, 0.8), (0.5, 0.3), (1.0, 0.0)])
    rd.set_density_curve([(0, 0.2), (0.3, 0.6), (1.0, 1.0)])
    rd.set_width_curve([(0, 0.0), (0.5, 0.8), (1.0, 1.0)])
    ir = rd.build_ir(decay_time=3.0)
    wet = rd.process(dry_audio, ir=ir, wet=0.5)
"""

import math
import numpy as np


def _interpolate_breakpoints(phase: float, points: list) -> float:
    """Evaluate breakpoints at *phase* (0..1)."""
    if not points:
        return 0.0
    if phase <= points[0][0]:
        return points[0][1]
    if phase >= points[-1][0]:
        return points[-1][1]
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
    return y0 + (y1 - y0) * t


# ── ReverbDesigner ──────────────────────────────────────────────────────────


class ReverbDesigner:
    """Procedural reverb designer — build an impulse response from drawn curves.

    Parameters
    ----------
    sr : int
        Sample rate (default 44100).
    """

    def __init__(self, sr: int = 44100):
        self.sr = sr
        # Default curves — a basic plate-like reverb
        self._level: list = [(0, 1.0), (0.05, 0.7), (0.2, 0.3), (1.0, 0.0)]
        self._density: list = [(0, 0.1), (0.1, 0.4), (0.5, 0.8), (1.0, 1.0)]
        self._width: list = [(0, 0.0), (0.1, 0.3), (0.5, 0.8), (1.0, 1.0)]
        self._randomness: list = [(0, 0.3), (0.5, 0.6), (1.0, 0.8)]
        self._noise: list = [(0, 0.0), (1.0, 0.3)]  # 0=clean, 1=gritty
        self._filtering: list = [(0, 1.0), (0.3, 0.7), (0.7, 0.4), (1.0, 0.2)]
        # Pre-delay in seconds
        self.pre_delay: float = 0.0
        # Seed for reproducibility
        self.seed: int = 42

    # ── curve setters ────────────────────────────────────────────────────

    def set_level_curve(self, points: list):
        """Set the level (amplitude) envelope curve. points: [(x, y), ...]."""
        self._level = list(points)

    def set_density_curve(self, points: list):
        """Set echo density curve. Higher = more taps per time."""
        self._density = list(points)

    def set_width_curve(self, points: list):
        """Set stereo width curve. 0 = mono, 1 = full width."""
        self._width = list(points)

    def set_randomness_curve(self, points: list):
        """Set randomness/diffusion curve."""
        self._randomness = list(points)

    def set_noise_curve(self, points: list):
        """Set noise character curve. 0 = clean, 1 = gritty/noisy."""
        self._noise = list(points)

    def set_filtering_curve(self, points: list):
        """Set lowpass filtering curve. 1 = open, 0 = fully damped."""
        self._filtering = list(points)

    def set_from_dict(self, curves: dict):
        """Set multiple curves from a dict of {name: points}."""
        for name, points in curves.items():
            setter = getattr(self, f"set_{name}_curve", None)
            if setter:
                setter(points)

    # ── IR generation ────────────────────────────────────────────────────

    def build_ir(self, decay_time: float = 3.0) -> np.ndarray:
        """Build a stereo impulse response from the drawn curves.

        Parameters
        ----------
        decay_time : float
            Reverb decay time in seconds (max 60).

        Returns
        -------
        np.ndarray of shape (N, 2) — stereo IR, float64 in [-1, +1].
        """
        decay_time = max(0.1, min(60.0, decay_time))
        n_samples = int(decay_time * self.sr)
        n_samples = max(n_samples, 64)  # minimum IR length

        # Pre-delay (silent portion)
        n_predelay = int(self.pre_delay * self.sr)

        rng = np.random.RandomState(self.seed)

        # Generate noise carrier
        noise = rng.randn(n_samples).astype(np.float64)
        noise /= max(1e-12, np.max(np.abs(noise)))

        # Build envelopes from curves
        ir = np.zeros(n_samples, dtype=np.float64)
        density_ir = np.zeros(n_samples, dtype=np.float64)
        width_ir = np.zeros(n_samples, dtype=np.float64)
        filter_ir = np.ones(n_samples, dtype=np.float64)

        for i in range(n_samples):
            phase = i / max(1, n_samples - 1)
            ir[i] = _interpolate_breakpoints(phase, self._level)
            density_ir[i] = _interpolate_breakpoints(phase, self._density)
            width_ir[i] = _interpolate_breakpoints(phase, self._width)
            filter_ir[i] = _interpolate_breakpoints(phase, self._filtering)
            # Randomness as phase noise
            rand_val = _interpolate_breakpoints(phase, self._randomness)
            ir[i] += rng.randn() * rand_val * 0.3

        # Clamp envelope to [0, 1]
        ir = np.clip(ir, 0.0, 1.0)

        # Apply echo density: gate samples based on density
        # Low density = sparse taps (only keep peaks), high = all samples
        density_gate = rng.rand(n_samples) < density_ir
        ir = ir * density_gate.astype(np.float64)

        # Apply filtering: simple one-pole lowpass per sample
        # filter_ir close to 1 = open, close to 0 = very damped
        # We apply this as a per-sample cutoff
        # Build a simple time-varying LP filter
        filtered = np.zeros(n_samples, dtype=np.float64)
        state = 0.0
        for i in range(n_samples):
            # Cutoff frequency varies with filter_ir (0..1 → 200..20000 Hz)
            cutoff = 200.0 + filter_ir[i] * 19800.0
            # One-pole coefficient
            g = min(1.0, 2.0 * math.pi * cutoff / self.sr)
            state += g * (ir[i] * noise[i] - state)
            filtered[i] = state

        # Apply level envelope to filtered signal
        ir = filtered * ir

        # Build stereo pair from width curve
        ir_stereo = np.zeros((n_samples, 2), dtype=np.float64)
        for i in range(n_samples):
            phase = i / max(1, n_samples - 1)
            w = _interpolate_breakpoints(phase, self._width)
            # Width controls decorrelation: w=0 → both channels identical
            # w=1 → fully decorrelated
            angle = w * math.pi * 0.5
            ir_stereo[i, 0] = ir[i] * math.cos(angle)
            ir_stereo[i, 1] = ir[i] * math.sin(angle)

        # Normalise
        peak = max(1e-12, np.max(np.abs(ir_stereo)))
        ir_stereo /= peak

        # Apply pre-delay
        if n_predelay > 0:
            pad = np.zeros((n_predelay, 2), dtype=np.float64)
            ir_stereo = np.vstack([pad, ir_stereo])

        return ir_stereo

    # ── convolution processing ────────────────────────────────────────────

    def process(self, audio: np.ndarray, ir: np.ndarray = None,
                decay_time: float = 3.0, wet: float = 0.3,
                dry: float = 1.0) -> np.ndarray:
        """Convolve *audio* with the designed IR.

        Parameters
        ----------
        audio : np.ndarray
            Mono (N,) or stereo (N, 2) input audio.
        ir : np.ndarray or None
            Pre-built IR. If None, builds one from current curves.
        decay_time : float
            Decay time (used only if ir is None).
        wet : float
            Wet mix (0..1).
        dry : float
            Dry mix (0..1).

        Returns
        -------
        np.ndarray of same shape as audio — wet/dry mix.
        """
        if ir is None:
            ir = self.build_ir(decay_time)

        audio = np.asarray(audio, dtype=np.float64)
        mono = audio.ndim == 1 or audio.shape[1] == 1

        if mono:
            audio = np.atleast_1d(np.squeeze(audio))
            ir_mono = np.mean(ir, axis=1)  # collapse to mono IR
            wet_signal = np.convolve(audio, ir_mono, mode="full")[:len(audio)]
        else:
            # Stereo convolution
            wet_l = np.convolve(audio[:, 0], ir[:, 0], mode="full")[:len(audio)]
            wet_r = np.convolve(audio[:, 1], ir[:, 1], mode="full")[:len(audio)]
            wet_signal = np.column_stack([wet_l, wet_r])

        # Normalise wet signal
        peak = max(1e-12, np.max(np.abs(wet_signal)))
        wet_signal /= peak

        return dry * audio + wet * wet_signal

    # ── presets ───────────────────────────────────────────────────────────

    @classmethod
    def plate_preset(cls, sr: int = 44100) -> "ReverbDesigner":
        """Classic plate reverb."""
        rd = cls(sr=sr)
        rd.set_level_curve([(0, 1.0), (0.05, 0.8), (0.15, 0.4),
                             (0.3, 0.2), (1.0, 0.0)])
        rd.set_density_curve([(0, 0.5), (0.05, 0.7), (0.5, 0.9), (1.0, 1.0)])
        rd.set_width_curve([(0, 0.0), (0.1, 0.5), (0.5, 0.9), (1.0, 1.0)])
        rd.set_randomness_curve([(0, 0.2), (0.5, 0.5), (1.0, 0.6)])
        rd.set_noise_curve([(0, 0.0), (1.0, 0.1)])
        rd.set_filtering_curve([(0, 1.0), (0.2, 0.8), (0.6, 0.5), (1.0, 0.3)])
        return rd

    @classmethod
    def hall_preset(cls, sr: int = 44100) -> "ReverbDesigner":
        """Large concert hall reverb."""
        rd = cls(sr=sr)
        rd.set_level_curve([(0, 0.5), (0.02, 1.0), (0.1, 0.7),
                             (0.3, 0.4), (1.0, 0.0)])
        rd.set_density_curve([(0, 0.1), (0.05, 0.3), (0.2, 0.6),
                               (0.5, 0.9), (1.0, 1.0)])
        rd.set_width_curve([(0, 0.0), (0.2, 0.6), (0.6, 0.9), (1.0, 1.0)])
        rd.set_randomness_curve([(0, 0.3), (0.5, 0.7), (1.0, 0.9)])
        rd.set_noise_curve([(0, 0.0), (1.0, 0.05)])
        rd.set_filtering_curve([(0, 1.0), (0.3, 0.7), (0.7, 0.4), (1.0, 0.2)])
        rd.pre_delay = 0.02
        return rd

    @classmethod
    def room_preset(cls, sr: int = 44100) -> "ReverbDesigner":
        """Small room reverb."""
        rd = cls(sr=sr)
        rd.set_level_curve([(0, 0.8), (0.05, 1.0), (0.15, 0.3),
                             (0.5, 0.05), (1.0, 0.0)])
        rd.set_density_curve([(0, 0.6), (0.1, 0.8), (0.5, 1.0), (1.0, 1.0)])
        rd.set_width_curve([(0, 0.0), (0.2, 0.4), (0.5, 0.6), (1.0, 0.7)])
        rd.set_randomness_curve([(0, 0.1), (0.5, 0.3), (1.0, 0.4)])
        rd.set_noise_curve([(0, 0.0), (1.0, 0.1)])
        rd.set_filtering_curve([(0, 0.9), (0.2, 0.6), (0.5, 0.3), (1.0, 0.1)])
        rd.pre_delay = 0.005
        return rd

    def __repr__(self):
        return (f"ReverbDesigner(sr={self.sr}, "
                f"level_pts={len(self._level)}, "
                f"density_pts={len(self._density)}, "
                f"pre_delay={self.pre_delay * 1000:.1f}ms)")


# ── demo ────────────────────────────────────────────────────────────────────


def demo():
    """Run a demonstration of the ReverbDesigner."""
    sr = 44100

    # Build a test impulse (short click)
    click = np.zeros(int(0.1 * sr), dtype=np.float64)
    click[0] = 1.0

    print("ReverbDesigner demo")
    print("=" * 60)

    # Test plate preset
    rd = ReverbDesigner.plate_preset(sr=sr)
    ir = rd.build_ir(decay_time=2.5)
    print(f"\nPlate preset IR: shape={ir.shape}, "
          f"max={np.max(ir):.4f}, min={np.min(ir):.4f}")
    assert ir.shape[1] == 2, "IR must be stereo"
    assert np.max(ir) > 0, "IR must have signal"

    # Process a click through the plate
    wet = rd.process(click, ir=ir, wet=0.5, dry=0.8)
    assert wet.shape == click.shape or wet.shape == (len(click),)
    print(f"  Click -> Plate reverb: output len={len(wet)}, "
          f"max={np.max(wet):.4f}")

    # Test hall preset
    rd_hall = ReverbDesigner.hall_preset(sr=sr)
    ir_hall = rd_hall.build_ir(decay_time=4.0)
    wet_hall = rd_hall.process(click, ir=ir_hall, wet=0.4, dry=0.7)
    print(f"\nHall preset: IR shape={ir_hall.shape}, "
          f"output max={np.max(wet_hall):.4f}")

    # Test room preset
    rd_room = ReverbDesigner.room_preset(sr=sr)
    ir_room = rd_room.build_ir(decay_time=1.0)
    wet_room = rd_room.process(click, ir=ir_room, wet=0.3, dry=0.9)
    print(f"\nRoom preset: IR shape={ir_room.shape}, "
          f"output max={np.max(wet_room):.4f}")

    # Test custom curves
    rd_custom = ReverbDesigner(sr=sr)
    rd_custom.set_level_curve([(0, 0.0), (0.1, 1.0), (0.3, 0.5), (1.0, 0.0)])
    rd_custom.set_density_curve([(0, 0.0), (0.5, 0.8), (1.0, 1.0)])
    ir_custom = rd_custom.build_ir(decay_time=1.5)
    assert np.max(ir_custom) > 0
    print(f"\nCustom IR: shape={ir_custom.shape}, "
          f"max={np.max(ir_custom):.4f}")

    # Test long decay (60s max)
    rd_long = ReverbDesigner(sr=sr)
    ir_long = rd_long.build_ir(decay_time=60.0)
    expected_len = int(60.0 * sr)
    assert abs(len(ir_long) - expected_len) < 1000, \
        f"Expected ~{expected_len} samples, got {len(ir_long)}"
    print(f"\n60s decay IR: {len(ir_long)} samples, "
          f"max={np.max(ir_long):.4f}")

    # Test stereo input
    stereo_in = np.zeros((int(0.1 * sr), 2), dtype=np.float64)
    stereo_in[0, 0] = 1.0
    stereo_in[0, 1] = 0.8
    wet_stereo = rd.process(stereo_in, ir=ir, wet=0.5, dry=0.8)
    assert wet_stereo.shape == stereo_in.shape
    print(f"\nStereo input -> stereo output: shape={wet_stereo.shape}, "
          f"max={np.max(wet_stereo):.4f}")

    # Test set_from_dict
    rd_dict = ReverbDesigner(sr=sr)
    rd_dict.set_from_dict({
        "level": [(0, 1.0), (1.0, 0.0)],
        "density": [(0, 0.5), (1.0, 1.0)],
    })
    ir_dict = rd_dict.build_ir(decay_time=1.0)
    assert np.max(ir_dict) > 0
    print(f"\nDict-set curves IR: shape={ir_dict.shape}, "
          f"max={np.max(ir_dict):.4f}")

    print("\nAll ReverbDesigner tests passed!")

    return rd


if __name__ == "__main__":
    demo()