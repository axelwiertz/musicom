"""Panomatrix-style M/S + Transient/Sustain Matrix Processor.

Inspired by Panorama Labs Panomatrix: a 5-band matrix processor that applies
dynamics and saturation to Mid/Side and Transient/Sustain components with
continuous 2D blending (M↔S × T↔S) per band.

Signal flow per band:
    stereo → LR4 band-split → M/S encode
        → T/S split for M → [M_T, M_S]
        → T/S split for S → [S_T, S_S]
        → dynamics matrix blend → envelope applied to full band
        → saturation matrix blend → waveshaping applied to full band
        → M/S decode → stereo
    → sum bands

Usage:
    proc = Panomatrix(sample_rate=44100)
    out = proc.process(stereo_audio)
"""

import numpy as np
from typing import List, Optional, Tuple

__all__ = ['Panomatrix', 'BandConfig', 'CrossoverBank',
           'TransientSustainSplit', 'DynamicsProcessor', 'SaturationProcessor',
           'demo']

CROSSOVER_FREQS = [150, 400, 2000, 6000]  # Hz, 4 crossovers = 5 bands


class CrossoverBank:
    """5-band LR4 (Linkwitz-Riley 4th-order) crossover bank.

    Splits stereo or mono audio into 5 frequency bands.
    """

    def __init__(self, sample_rate: int, crossovers: List[float] = None):
        self.sr = sample_rate
        self.freqs = crossovers or CROSSOVER_FREQS
        self._coeffs = [self._lr2_coeffs(f) for f in self.freqs]

    def _lr2_coeffs(self, fc: float) -> Tuple[float, float, float, float, float, float]:
        w0 = 2 * np.pi * fc / self.sr
        cos_w0 = np.cos(w0)
        sin_w0 = np.sin(w0)
        alpha = sin_w0 / np.sqrt(2)  # Q = 1/√2 for Butterworth
        b0 = (1 - cos_w0) / 2
        b1 = 1 - cos_w0
        b2 = (1 - cos_w0) / 2
        a0 = 1 + alpha
        a1 = -2 * cos_w0
        a2 = 1 - alpha
        return b0, b1, b2, a0, a1, a2

    def _biquad(self, x: np.ndarray, coeffs: Tuple) -> np.ndarray:
        b0, b1, b2, a0, a1, a2 = coeffs
        b0_a, b1_a, b2_a = b0 / a0, b1 / a0, b2 / a0
        a1_a, a2_a = a1 / a0, a2 / a0
        y = np.empty_like(x)
        z1 = z2 = 0.0
        for i in range(len(x)):
            w = x[i] - a1_a * z1 - a2_a * z2
            y[i] = b0_a * w + b1_a * z1 + b2_a * z2
            z2 = z1
            z1 = w
        return y

    def _lr4_lowpass(self, x: np.ndarray, idx: int) -> np.ndarray:
        """Two cascaded LR2 filters = LR4 lowpass."""
        c = self._coeffs[idx]
        t = self._biquad(x, c)
        return self._biquad(t, c)

    def split(self, x: np.ndarray) -> List[np.ndarray]:
        """Split signal into 5 bands: [sub, low-mid, mid, high-mid, presence]."""
        bands = []
        remaining = x.copy().astype(np.float64)
        for i in range(len(self.freqs)):
            lp = self._lr4_lowpass(remaining, i)
            bands.append(lp)
            remaining = remaining - lp  # complementary highpass
        bands.append(remaining)
        return bands


class TransientSustainSplit:
    """Complementary transient/sustain decomposition via differential envelope."""

    def __init__(self, sample_rate: int, fast_attack_ms: float = 1.0,
                 fast_release_ms: float = 15.0, slow_ms: float = 50.0):
        self.sr = sample_rate
        self.a_fast_att = float(np.exp(-1.0 / (sample_rate * fast_attack_ms / 1000.0)))
        self.a_fast_rel = float(np.exp(-1.0 / (sample_rate * fast_release_ms / 1000.0)))
        self.a_slow = float(np.exp(-1.0 / (sample_rate * slow_ms / 1000.0)))
        self.a_smooth = float(np.exp(-1.0 / (sample_rate * 2.0 / 1000.0)))

    def split(self, x: np.ndarray) -> Tuple[np.ndarray, np.ndarray]:
        """Returns (transient, sustain) — sum(x) = transient + sustain."""
        rect = np.abs(x)
        fast = np.empty_like(rect)
        slow = np.empty_like(rect)
        s_f = s_s = 0.0
        for i in range(rect.size):
            a = self.a_fast_att if rect[i] > s_f else self.a_fast_rel
            s_f = a * s_f + (1.0 - a) * rect[i]
            fast[i] = s_f
            s_s = self.a_slow * s_s + (1.0 - self.a_slow) * rect[i]
            slow[i] = s_s

        g = np.maximum(0.0, fast - slow) / np.maximum(fast, 1e-12)
        gs = np.empty_like(g)
        s = 0.0
        for i in range(g.size):
            s = self.a_smooth * s + (1.0 - self.a_smooth) * g[i]
            gs[i] = s
        gs = np.clip(gs, 0.0, 1.0)

        transient = x * gs
        sustain = x - transient
        return transient, sustain


class DynamicsProcessor:
    """Per-band compressor/expander with soft knee."""

    def __init__(self, threshold_db: float = -20.0, ratio: float = 3.0,
                 attack_ms: float = 2.0, release_ms: float = 40.0,
                 mode: str = 'comp'):
        self.threshold_db = float(threshold_db)
        self.ratio = float(ratio)
        self.mode = mode
        # Time constants at 44100 Hz reference; adjusted per call
        self.attack_ms = float(attack_ms)
        self.release_ms = float(release_ms)

    def process(self, x: np.ndarray, sr: int) -> np.ndarray:
        a_att = float(np.exp(-1.0 / (sr * self.attack_ms / 1000.0)))
        a_rel = float(np.exp(-1.0 / (sr * self.release_ms / 1000.0)))
        env = np.abs(x)
        gain = np.ones_like(x)
        s = 0.0
        for i in range(len(x)):
            a = a_att if env[i] > s else a_rel
            s = a * s + (1.0 - a) * env[i]
            if s < 1e-12:
                continue
            level_db = 20.0 * np.log10(s + 1e-12)
            if self.mode == 'comp':
                gain_db = -max(0.0, level_db - self.threshold_db) * (1 - 1/self.ratio)
            else:  # expand
                gain_db = max(0.0, self.threshold_db - level_db) * (1/self.ratio - 1)
            gain[i] = 10.0 ** (np.clip(gain_db, -24, 24) / 20.0)
        return x * gain


class SaturationProcessor:
    """Odd/even/both harmonic saturation."""

    def __init__(self, drive: float = 1.0, harmonics: str = 'both'):
        self.drive = float(drive)
        self.harmonics = harmonics  # 'odd', 'even', 'both'

    def process(self, x: np.ndarray) -> np.ndarray:
        y = x * self.drive
        if self.harmonics == 'odd':
            return np.tanh(y)
        elif self.harmonics == 'even':
            return np.tanh(y + 0.3 * y ** 2)
        else:  # 'both'
            return np.tanh(y + 0.15 * y ** 2)


class BandConfig:
    """Per-band configuration for Panomatrix."""

    def __init__(self):
        self.dynamics_threshold_db: float = -20.0
        self.dynamics_ratio: float = 3.0
        self.dynamics_mode: str = 'comp'
        self.dynamics_ms_blend: float = 0.5   # 0=Mid, 1=Side
        self.dynamics_ts_blend: float = 0.5   # 0=Transient, 1=Sustain
        self.saturation_drive: float = 1.0
        self.saturation_harmonics: str = 'both'
        self.saturation_ms_blend: float = 0.5
        self.saturation_ts_blend: float = 0.5
        self.output_gain_db: float = 0.0


class Panomatrix:
    """5-band M/S + Transient/Sustain matrix dynamics and saturation processor.

    Each frequency band has independent dynamics and saturation with continuous
    2D matrix targeting (Mid↔Side × Transient↔Sustain).
    """

    def __init__(self, sample_rate: int = 44100):
        self.sr = sample_rate
        self.crossover = CrossoverBank(sample_rate)
        self.bands: List[BandConfig] = [BandConfig() for _ in range(5)]
        self.mix: float = 1.0  # dry/wet blend

    def _process_band(self, left: np.ndarray, right: np.ndarray,
                      cfg: BandConfig) -> Tuple[np.ndarray, np.ndarray]:
        """Process one band: M/S → T/S → matrix → dynamics/saturation → recombine."""
        # M/S encode
        mid = (left + right) * 0.5
        side = (left - right) * 0.5

        # Transient/sustain split
        ts_m = TransientSustainSplit(self.sr)
        m_t, m_s = ts_m.split(mid)
        ts_s = TransientSustainSplit(self.sr)
        s_t, s_s = ts_s.split(side)

        # Matrix blend weights for dynamics target
        dm = cfg.dynamics_ms_blend
        dt = cfg.dynamics_ts_blend
        dyn_signal = ((1 - dm) * (1 - dt) * m_t +
                      (1 - dm) * dt * m_s +
                      dm * (1 - dt) * s_t +
                      dm * dt * s_s)

        # Compute dynamics gain from the blended control signal
        dyn = DynamicsProcessor(
            threshold_db=cfg.dynamics_threshold_db,
            ratio=cfg.dynamics_ratio,
            mode=cfg.dynamics_mode
        )
        dyn_processed = dyn.process(dyn_signal, self.sr)
        # Gain envelope: ratio of output to input
        dyn_gain = np.abs(dyn_processed) / np.maximum(np.abs(dyn_signal), 1e-12)
        dyn_gain = np.clip(dyn_gain, 0.01, 4.0)

        # Saturation on matrix-blended signal
        sm = cfg.saturation_ms_blend
        st = cfg.saturation_ts_blend
        sat_signal = ((1 - sm) * (1 - st) * m_t +
                      (1 - sm) * st * m_s +
                      sm * (1 - st) * s_t +
                      sm * st * s_s)
        sat_proc = SaturationProcessor(
            drive=cfg.saturation_drive,
            harmonics=cfg.saturation_harmonics
        ).process(sat_signal)

        # Reconstruct: apply dynamics gain to full band, blend with saturation
        # Dynamics envelope scales the full band; saturation is parallel
        band_mid = mid * np.minimum(dyn_gain, 2.0) * 0.7 + sat_proc * 0.3
        band_side = side * np.minimum(dyn_gain, 2.0) * 0.7 + sat_proc * 0.3

        # M/S decode back to L/R
        out_l = band_mid + band_side
        out_r = band_mid - band_side

        # Output gain
        gain_lin = 10.0 ** (cfg.output_gain_db / 20.0)
        return out_l * gain_lin, out_r * gain_lin

    def process(self, x: np.ndarray) -> np.ndarray:
        """Process stereo audio through the Panomatrix.

        Args:
            x: Audio array, shape (n_samples,) mono or (n_samples, 2) stereo.

        Returns:
            Processed stereo audio, same shape as input.
        """
        if x.ndim == 1:
            x = np.column_stack([x, x])
        elif x.shape[1] == 1:
            x = np.column_stack([x[:, 0], x[:, 0]])

        left_in = x[:, 0]
        right_in = x[:, 1]

        left_bands = self.crossover.split(left_in)
        right_bands = self.crossover.split(right_in)

        out_left = np.zeros_like(left_in)
        out_right = np.zeros_like(right_in)

        for band_idx in range(5):
            cfg = self.bands[band_idx]
            l_out, r_out = self._process_band(
                left_bands[band_idx], right_bands[band_idx], cfg
            )
            out_left += l_out
            out_right += r_out

        # Mix
        stereo = np.column_stack([out_left, out_right])
        if self.mix < 1.0:
            stereo = self.mix * stereo + (1.0 - self.mix) * x

        # Normalise peak
        peak = np.max(np.abs(stereo))
        if peak > 1.0:
            stereo /= peak

        return stereo


def demo():
    """Run a demonstration of the Panomatrix processor."""
    import os
    from pathlib import Path

    sr = 44100
    duration = 2.0
    n = int(sr * duration)
    t = np.arange(n) / sr

    # Generate a simple test signal: chord + noise burst
    chord = (np.sin(2 * np.pi * 261.63 * t) +
             np.sin(2 * np.pi * 329.63 * t) +
             np.sin(2 * np.pi * 392.00 * t))
    chord /= np.max(np.abs(chord))
    # Add percussive burst
    burst = np.exp(-t * 10) * np.sin(2 * np.pi * 800 * t)
    test = np.column_stack([chord + burst * 0.3, chord - burst * 0.2])
    test /= np.max(np.abs(test))

    print("Panomatrix Demo — 5-Band M/S × T/S Matrix Processor")
    print("=" * 60)

    # Process with default settings
    proc = Panomatrix(sample_rate=sr)
    out = proc.process(test)
    peak = np.max(np.abs(out))
    rms = np.sqrt(np.mean(out ** 2))
    print(f"Input:  {test.shape}, peak={np.max(np.abs(test)):.4f}")
    print(f"Output: {out.shape}, peak={peak:.4f}, RMS={rms:.4f}")

    # Test with different band configs
    for band_idx in range(5):
        cfg = proc.bands[band_idx]
        print(f"  Band {band_idx}: dyn_ms={cfg.dynamics_ms_blend:.2f}, "
              f"dyn_ts={cfg.dynamics_ts_blend:.2f}, "
              f"sat_ms={cfg.saturation_ms_blend:.2f}, "
              f"sat_ts={cfg.saturation_ts_blend:.2f}")

    # Extreme settings: dynamics on Side-Transient, saturation on Mid-Sustain
    for band_idx in range(5):
        cfg = proc.bands[band_idx]
        cfg.dynamics_ms_blend = 1.0  # Side
        cfg.dynamics_ts_blend = 0.0  # Transient
        cfg.saturation_ms_blend = 0.0  # Mid
        cfg.saturation_ts_blend = 1.0  # Sustain
        cfg.saturation_drive = 2.0
        cfg.output_gain_db = -3.0

    out2 = proc.process(test)
    peak2 = np.max(np.abs(out2))
    print(f"\nExtreme matrix (Side-Transient dyn, Mid-Sustain sat):")
    print(f"  Output: peak={peak2:.4f}, RMS={np.sqrt(np.mean(out2**2)):.4f}")

    # Save demo WAV
    out_dir = Path('/opt/data/repos/musicom/output')
    out_dir.mkdir(exist_ok=True)

    # Create A/B comparison: dry then processed
    gap = np.zeros((int(0.25 * sr), 2))
    full = np.concatenate([test, gap, out, gap, out2])
    full = np.clip(full, -1.0, 1.0)

    wav_path = out_dir / 'panomatrix_demo.wav'
    try:
        from scipy.io import wavfile
        wavfile.write(str(wav_path), sr, (full * 32767).astype(np.int16))
    except ImportError:
        import struct
        with open(wav_path, 'wb') as f:
            data_size = full.size * 2
            f.write(b'RIFF')
            f.write(struct.pack('<I', 36 + data_size))
            f.write(b'WAVE')
            f.write(b'fmt ')
            f.write(struct.pack('<I', 16))
            f.write(struct.pack('<H', 1))
            f.write(struct.pack('<H', 2))
            f.write(struct.pack('<I', sr))
            f.write(struct.pack('<I', sr * 2 * 2))
            f.write(struct.pack('<H', 4))
            f.write(struct.pack('<H', 16))
            f.write(b'data')
            f.write(struct.pack('<I', data_size))
            interleaved = np.column_stack([full[:, 0], full[:, 1]]).ravel()
            f.write((interleaved * 32767).astype(np.int16).tobytes())

    print(f"\nDemo WAV saved: {wav_path}")
    print("Dry → processed (default) → processed (extreme matrix)")
    print("Done. Use `from sound.effects.panomatrix import Panomatrix, demo`")

    return out


if __name__ == '__main__':
    demo()