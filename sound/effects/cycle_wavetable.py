"""
Time-Domain Cycle Slicer / Wavetable Scanner — extracts individual cycles
from a sampled waveform via zero-crossing detection, normalises them, and
allows wavetable-like scanning through the cycle frames.

Inspired by VirSyn Tera Pro 3.4 Sample Oscillator Cycles Mode (2026).
"""

import numpy as np
from dataclasses import dataclass, field
from typing import Optional


@dataclass
class CycleFrame:
    """A single extracted cycle from a waveform."""
    samples: np.ndarray          # the cycle samples (variable length)
    zero_idx: int               # index in original signal where this cycle starts
    amplitude: float = 1.0      # peak amplitude of this cycle
    period_samples: int = 0     # length in samples

    def resample(self, target_len: int) -> np.ndarray:
        """Resample cycle to a fixed length via linear interpolation."""
        n = len(self.samples)
        if n == 0:
            return np.zeros(target_len)
        indices = np.linspace(0, n - 1, target_len)
        i0 = indices.astype(np.int64)
        i1 = np.minimum(i0 + 1, n - 1)
        frac = indices - i0
        return (1.0 - frac) * self.samples[i0] + frac * self.samples[i1]


class CycleWavetable:
    """Extract cycles from a waveform and scan through them as a wavetable.

    Detects zero-crossings (falling-edge) to segment the waveform into
    individual cycles.  Each cycle is normalised and stored as a frame
    in the wavetable.  The wavetable can be scanned with a phase
    accumulator, interpolating between frames for smooth morphing.

    Attributes:
        frames: list of CycleFrame objects
        frame_len: length in samples of each frame (after resampling)
        normalized: whether cycles were amplitude-normalised
    """

    def __init__(self, frame_len: int = 256):
        self.frames: list[CycleFrame] = []
        self.frame_len = frame_len
        self.normalized = False

    @staticmethod
    def extract_cycles(signal: np.ndarray, min_period: int = 8,
                       max_period: int = 2048,
                       edge: str = "falling") -> list[CycleFrame]:
        """Extract individual cycles from a signal by zero-crossing detection.

        Args:
            signal: input waveform (1D array)
            min_period: minimum samples between zero-crossings
            max_period: maximum samples between zero-crossings
            edge: 'falling' (negative-going) or 'rising' (positive-going)

        Returns:
            List of CycleFrame objects.
        """
        cycles = []
        # Find zero crossings
        signs = np.sign(signal)
        if edge == "falling":
            crossings = np.where((signs[:-1] > 0) & (signs[1:] <= 0))[0]
        else:
            crossings = np.where((signs[:-1] < 0) & (signs[1:] >= 0))[0]

        if len(crossings) < 2:
            return cycles

        # Group into cycles between consecutive crossings
        for i in range(len(crossings) - 1):
            start = crossings[i]
            end = crossings[i + 1]
            period = end - start
            if min_period <= period <= max_period:
                seg = signal[start:end]
                if len(seg) > 0:
                    peak_amp = np.max(np.abs(seg)) if len(seg) > 0 else 1.0
                    cycles.append(CycleFrame(
                        samples=seg.copy(),
                        zero_idx=start,
                        amplitude=peak_amp,
                        period_samples=period
                    ))

        return cycles

    def build_from_signal(self, signal: np.ndarray,
                          min_period: int = 8,
                          max_period: int = 2048,
                          normalize: bool = True) -> int:
        """Build wavetable from a signal by extracting cycles.

        Args:
            signal: input waveform
            min_period: minimum cycle length
            max_period: maximum cycle length
            normalize: whether to normalise each cycle's amplitude

        Returns:
            Number of cycles extracted.
        """
        cycles = self.extract_cycles(signal, min_period, max_period)
        self.frames = cycles
        self.normalized = normalize

        if normalize:
            for frame in self.frames:
                peak = frame.amplitude
                if peak > 0:
                    frame.samples = frame.samples / peak

        return len(self.frames)

    def scan(self, freq: float, duration: float, sr: float = 44100.0,
             scan_rate: float = 1.0,
             scan_offset: float = 0.0,
             interpolate: bool = True) -> np.ndarray:
        """Scan through the wavetable at a given frequency, producing audio.

        The phase accumulator advances at `freq` Hz.  The wavetable index
        is derived from `scan_offset + phase * scan_rate`, wrapping modulo
        the number of frames.

        Args:
            freq: oscillator frequency in Hz
            duration: output duration in seconds
            sr: sample rate
            scan_rate: how fast to scan through frames (1.0 = one full
                       cycle per oscillator cycle; 0.5 = half speed;
                       0.0 = freeze at scan_offset)
            scan_offset: starting frame index (0..1)
            interpolate: smooth interpolation between frames

        Returns:
            Audio array of shape (N,).
        """
        n = int(sr * duration)
        n_frames = len(self.frames)
        if n_frames == 0:
            return np.zeros(n)

        out = np.zeros(n)
        phase = 0.0
        fl = self.frame_len
        frame_inc = freq / sr

        for i in range(n):
            # Current wavetable position
            wt_pos = (scan_offset + phase * scan_rate) % 1.0
            frame_idx = wt_pos * n_frames

            if interpolate and n_frames > 1:
                # Linear interpolation between adjacent frames
                f0 = int(np.floor(frame_idx)) % n_frames
                f1 = (f0 + 1) % n_frames
                frac = frame_idx - np.floor(frame_idx)

                # Get sample within frame
                samp_pos = phase * fl % fl
                s0 = int(np.floor(samp_pos)) % fl
                s1 = (s0 + 1) % fl
                samp_frac = samp_pos - np.floor(samp_pos)

                v0 = self.frames[f0].resample(fl)
                v1 = self.frames[f1].resample(fl)

                # Cross-fade between frames, interpolate within frame
                val = ((1 - frac) * v0[s0] * (1 - samp_frac) +
                       (1 - frac) * v0[s1] * samp_frac +
                       frac * v1[s0] * (1 - samp_frac) +
                       frac * v1[s1] * samp_frac)
            else:
                # Nearest neighbour
                fi = int(round(frame_idx)) % n_frames
                samp_pos = phase * fl % fl
                si = int(samp_pos) % fl
                v = self.frames[fi].resample(fl)
                val = v[si]

            out[i] = val
            phase = (phase + frame_inc) % 1.0

        return out

    def scan_cycles(self, cycle_positions: np.ndarray,
                    sr: float = 44100.0,
                    interpolate: bool = True) -> np.ndarray:
        """Scan through the wavetable at explicit cycle positions.

        Each element of cycle_positions is a float 0..1 mapping to a
        frame in the table.  Useful for LFO-driven or envelope-driven
        scanning.

        Args:
            cycle_positions: array of frame positions (0..1)
            sr: sample rate (for frame-length calculation)
            interpolate: smooth interpolation between frames

        Returns:
            Audio array of same length as cycle_positions.
        """
        n = len(cycle_positions)
        n_frames = len(self.frames)
        if n_frames == 0:
            return np.zeros(n)

        out = np.zeros(n)
        fl = self.frame_len

        for i in range(n):
            wt_pos = cycle_positions[i] % 1.0
            frame_idx = wt_pos * n_frames

            if interpolate and n_frames > 1:
                f0 = int(np.floor(frame_idx)) % n_frames
                f1 = (f0 + 1) % n_frames
                frac = frame_idx - np.floor(frame_idx)
                samp_pos = (i / n) * fl % fl
                s0 = int(np.floor(samp_pos)) % fl
                s1 = (s0 + 1) % fl
                samp_frac = samp_pos - np.floor(samp_pos)

                v0 = self.frames[f0].resample(fl)
                v1 = self.frames[f1].resample(fl)

                out[i] = ((1 - frac) * v0[s0] * (1 - samp_frac) +
                          (1 - frac) * v0[s1] * samp_frac +
                          frac * v1[s0] * (1 - samp_frac) +
                          frac * v1[s1] * samp_frac)
            else:
                fi = int(round(frame_idx)) % n_frames
                samp_pos = (i / n) * fl % fl
                si = int(samp_pos) % fl
                v = self.frames[fi].resample(fl)
                out[i] = v[si]

        return out

    @property
    def n_frames(self) -> int:
        return len(self.frames)

    @property
    def stats(self) -> dict:
        """Return statistics about the wavetable."""
        if not self.frames:
            return {"n_frames": 0}
        periods = [f.period_samples for f in self.frames]
        return {
            "n_frames": len(self.frames),
            "min_period": min(periods),
            "max_period": max(periods),
            "mean_period": np.mean(periods),
            "frame_len": self.frame_len,
            "normalized": self.normalized,
        }


# ---------------------------------------------------------------------------
# Demo
# ---------------------------------------------------------------------------

def demo():
    """Build a cycle wavetable from a sawtooth wave, scan through it,
    and report output stats."""
    sr = 44100
    dur = 0.5
    t = np.linspace(0, dur, int(sr * dur), endpoint=False)

    # Source: a harmonically rich saw wave at 110 Hz
    saw = 0.5 * (2 * (t * 110 % 1) - 1)
    # Add some harmonics
    for h in range(2, 7):
        saw += 0.5 / h * np.sin(2 * np.pi * 110 * h * t)
    saw = np.clip(saw, -1, 1)

    # Build wavetable
    wt = CycleWavetable(frame_len=128)
    n = wt.build_from_signal(saw, normalize=True)
    print(f"CycleWavetable demo")
    print(f"  Source: 110 Hz saw + harmonics, {dur}s")
    print(f"  Cycles extracted: {n}")
    print(f"  Stats: {wt.stats}")

    # Scan at original pitch (110 Hz)
    out = wt.scan(freq=110.0, duration=1.0, sr=sr, scan_rate=1.0)
    rms = np.sqrt(np.mean(out ** 2))
    print(f"\n  Scan at 110 Hz, scan_rate=1.0:")
    print(f"  RMS: {rms:.4f}, Peak: {np.max(np.abs(out)):.4f}")
    print(f"  Length: {len(out)} samples")

    # Slow scan (morph through frames)
    out2 = wt.scan(freq=110.0, duration=1.0, sr=sr, scan_rate=0.25)
    rms2 = np.sqrt(np.mean(out2 ** 2))
    print(f"\n  Scan at 110 Hz, scan_rate=0.25 (slow morph):")
    print(f"  RMS: {rms2:.4f}, Peak: {np.max(np.abs(out2)):.4f}")

    # Fast scan (wavetable sweep)
    out3 = wt.scan(freq=55.0, duration=2.0, sr=sr, scan_rate=4.0)
    rms3 = np.sqrt(np.mean(out3 ** 2))
    print(f"\n  Scan at 55 Hz, scan_rate=4.0 (fast sweep):")
    print(f"  RMS: {rms3:.4f}, Peak: {np.max(np.abs(out3)):.4f}")

    # Test with sine (single cycle type)
    sine = np.sin(2 * np.pi * 220 * t)
    wt2 = CycleWavetable(frame_len=128)
    n2 = wt2.build_from_signal(sine, normalize=True)
    print(f"\n  Sine source (220 Hz): {n2} cycles extracted")

    print("\n  Demo OK")


if __name__ == "__main__":
    demo()