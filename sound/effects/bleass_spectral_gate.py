"""BLEASS Spectral Gate — FFT-based per-frequency threshold gating.

Replicates the BLEASS Spectral Gate plugin (Dec 2026): splits audio into FFT
bins, applies a threshold per frequency band, allowing or attenuating bins
individually. Manual mode uses a fixed threshold; Automatic mode follows
loudest frequencies. Supports Mid/Side detection, tilt slope, sharpness,
attack/release temporal smoothing, freeze, delta mode, and energy compensation.

Usage:
    from sound.effects.bleass_spectral_gate import BleassSpectralGate
    gate = BleassSpectralGate(sample_rate=44100)
    out = gate.process(audio, threshold_db=-30, mode='auto')

Replicates: BLEASS Spectral Gate (synthtopia.com, 2026-12-26).
"""

import numpy as np
from numpy.fft import rfft, irfft
from typing import Optional, Literal

__all__ = ["BleassSpectralGate"]


class BleassSpectralGate:
    """FFT spectral gate with per-frequency threshold detection.

    Parameters
    ----------
    sample_rate : int
        Audio sample rate in Hz.
    fft_size : int
        FFT window size (default 2048).
    hop_size : int
        STFT hop size (default 512). Larger = smoother, smaller = lower latency.
    block_size : int
        Analysis block size (default = hop_size).
    """

    def __init__(
        self,
        sample_rate: int = 44100,
        fft_size: int = 2048,
        hop_size: int = 512,
        block_size: Optional[int] = None,
    ):
        self.sr = sample_rate
        self.fft_size = fft_size
        self.hop_size = hop_size
        self.block_size = block_size or hop_size
        self._window = np.hanning(fft_size)
        self._frozen_state: Optional[np.ndarray] = None

        # Per-band energy smoothing state
        self._energy_state: Optional[np.ndarray] = None

    def _mid_side_split(self, stereo: np.ndarray) -> tuple:
        """Split stereo into Mid and Side."""
        if stereo.ndim == 1:
            return stereo, np.zeros_like(stereo)
        mid = (stereo[:, 0] + stereo[:, 1]) * 0.5
        side = (stereo[:, 0] - stereo[:, 1]) * 0.5
        return mid, side

    def _mid_side_merge(self, mid: np.ndarray, side: np.ndarray) -> np.ndarray:
        """Merge Mid and Side back to stereo."""
        left = mid + side
        right = mid - side
        return np.column_stack([left, right])

    def _compute_magnitude_spectrum(self, frame: np.ndarray) -> np.ndarray:
        """Compute magnitude spectrum from a windowed frame."""
        spec = rfft(frame)
        mag = np.abs(spec)
        return mag

    def _apply_tilt(self, mag: np.ndarray, tilt_db_per_octave: float) -> np.ndarray:
        """Apply frequency tilt (dB per octave) to magnitude spectrum."""
        n_bins = len(mag)
        if tilt_db_per_octave == 0:
            return mag
        freqs = np.linspace(0, self.sr / 2, n_bins)
        ref_freq = 1000.0
        # Convert dB/octave to linear multiplier per bin
        octaves = np.log2(np.maximum(freqs, 1.0) / ref_freq)
        tilt_linear = 10.0 ** (tilt_db_per_octave * octaves / 20.0)
        return mag * tilt_linear

    def _compute_gate_mask(
        self,
        mag: np.ndarray,
        threshold_db: float,
        mode: str = "manual",
        sharpness: float = 1.0,
        reference_mag: Optional[np.ndarray] = None,
    ) -> np.ndarray:
        """Compute per-bin gate mask.

        In Manual mode, each bin is compared against threshold_db (dB relative to peak).
        In Auto mode, threshold tracks the loudest bins (or an external sidechain).
        """
        n_bins = len(mag)
        eps = 1e-12
        mag_db = 20 * np.log10(np.maximum(mag, eps))

        if mode == "auto" and reference_mag is not None:
            # Track reference: threshold relative to reference peak
            ref_db = 20 * np.log10(np.maximum(reference_mag, eps))
            ref_peak = np.max(ref_db)
            thresh_line = ref_peak + threshold_db  # threshold_db is negative, e.g. -30
        elif mode == "auto":
            # Track loudest bins of self
            peak_db = np.max(mag_db)
            thresh_line = peak_db + threshold_db
        else:
            # Manual: fixed threshold relative to full scale
            thresh_line = threshold_db

        # Gate: 0 = closed (attenuate), 1 = open (pass)
        # Use sharpness to control the transition width
        diff = mag_db - thresh_line
        if sharpness >= 10.0:
            # Hard gate
            mask = (diff > 0).astype(np.float64)
        else:
            # Soft gate: sigmoid transition
            # sharpness=1 → gentle slope; sharpness=10 → steep
            mask = 1.0 / (1.0 + np.exp(-sharpness * diff))

        return mask

    def _smooth_mask(self, mask: np.ndarray, smooth_size: int) -> np.ndarray:
        """Apply frequency-domain smoothing to gate mask."""
        if smooth_size <= 1:
            return mask
        kernel = np.ones(smooth_size) / smooth_size
        return np.convolve(mask, kernel, mode="same")

    def process(
        self,
        audio: np.ndarray,
        threshold_db: float = -30.0,
        mode: Literal["manual", "auto"] = "manual",
        tilt_db_per_octave: float = 0.0,
        sharpness: float = 2.0,
        attack_ms: float = 5.0,
        release_ms: float = 50.0,
        smooth_size: int = 3,
        low_cut_hz: float = 20.0,
        high_cut_hz: float = 20000.0,
        mid_side: bool = False,
        freeze: bool = False,
        delta: bool = False,
        energy_compensation: bool = True,
        dry_wet: float = 1.0,
    ) -> np.ndarray:
        """Process audio through the spectral gate.

        Parameters
        ----------
        audio : (N,) or (N,2) ndarray
            Mono or stereo input.
        threshold_db : float
            Gate threshold in dB (negative = below peak, e.g. -30).
        mode : 'manual' or 'auto'
            Manual = fixed threshold; Auto = tracks loudest frequencies.
        tilt_db_per_octave : float
            Frequency tilt applied to detection (e.g. -3 for pink-noise weighting).
        sharpness : float
            Gate transition sharpness (1 = soft, 10 = hard).
        attack_ms : float
            Attack time for temporal smoothing (ms).
        release_ms : float
            Release time for temporal smoothing (ms).
        smooth_size : int
            Frequency smoothing kernel size (1 = none).
        low_cut_hz : float
            Lowest frequency to process.
        high_cut_hz : float
            Highest frequency to process.
        mid_side : bool
            Process Mid and Side independently.
        freeze : bool
            Hold the current gate mask (freeze state).
        delta : bool
            Output only the gated-out (removed) signal.
        energy_compensation : bool
            Compensate output energy to match input.
        dry_wet : float
            Mix ratio (0 = dry only, 1 = wet only).

        Returns
        -------
        ndarray matching input shape.
        """
        is_stereo = audio.ndim == 2 and audio.shape[1] == 2

        if is_stereo and mid_side:
            mid, side = self._mid_side_split(audio)
            mid_out = self._process_mono(
                mid, threshold_db, mode, tilt_db_per_octave,
                sharpness, attack_ms, release_ms, smooth_size,
                low_cut_hz, high_cut_hz, freeze, delta, energy_compensation, dry_wet,
            )
            side_out = self._process_mono(
                side, threshold_db, mode, tilt_db_per_octave,
                sharpness, attack_ms, release_ms, smooth_size,
                low_cut_hz, high_cut_hz, freeze, delta, energy_compensation, dry_wet,
            )
            return self._mid_side_merge(mid_out, side_out)
        elif is_stereo:
            # Process each channel independently
            left = self._process_mono(
                audio[:, 0], threshold_db, mode, tilt_db_per_octave,
                sharpness, attack_ms, release_ms, smooth_size,
                low_cut_hz, high_cut_hz, freeze, delta, energy_compensation, dry_wet,
            )
            right = self._process_mono(
                audio[:, 1], threshold_db, mode, tilt_db_per_octave,
                sharpness, attack_ms, release_ms, smooth_size,
                low_cut_hz, high_cut_hz, freeze, delta, energy_compensation, dry_wet,
            )
            return np.column_stack([left, right])
        else:
            return self._process_mono(
                audio, threshold_db, mode, tilt_db_per_octave,
                sharpness, attack_ms, release_ms, smooth_size,
                low_cut_hz, high_cut_hz, freeze, delta, energy_compensation, dry_wet,
            )

    def _process_mono(
        self,
        audio: np.ndarray,
        threshold_db: float,
        mode: str,
        tilt_db_per_octave: float,
        sharpness: float,
        attack_ms: float,
        release_ms: float,
        smooth_size: int,
        low_cut_hz: float,
        high_cut_hz: float,
        freeze: bool,
        delta: bool,
        energy_compensation: bool,
        dry_wet: float,
    ) -> np.ndarray:
        """Process mono channel through spectral gate (OLA method)."""
        audio = np.asarray(audio, dtype=np.float64)
        n_orig = len(audio)
        if n_orig < self.fft_size:
            return audio.copy()

        # Zero-pad the tail so OLA normalization has full overlap everywhere,
        # then trim back to the original length (avoids edge blow-up).
        n_pad = self.fft_size
        audio = np.pad(audio, (0, n_pad))
        n = len(audio)

        # Time constants for attack/release smoothing
        attack_coeff = np.exp(-1.0 / (attack_ms * self.sr / 1000.0 / self.hop_size))
        release_coeff = np.exp(-1.0 / (release_ms * self.sr / 1000.0 / self.hop_size))

        # Compute frame count
        n_frames = (n - self.fft_size) // self.hop_size + 1
        if n_frames < 1:
            n_frames = 1

        # Output buffer
        out = np.zeros(n, dtype=np.float64)
        norm = np.zeros(n, dtype=np.float64)

        # Frequency bin boundaries for low/high cut
        bin_res = self.sr / self.fft_size
        n_bins = self.fft_size // 2 + 1
        low_bin = max(0, int(low_cut_hz / bin_res))
        high_bin = min(n_bins, int(high_cut_hz / bin_res) + 1)

        # Previous mask for attack/release smoothing
        prev_mask = np.ones(n_bins, dtype=np.float64)
        frozen_mask: Optional[np.ndarray] = self._frozen_state
        if frozen_mask is not None and len(frozen_mask) != n_bins:
            frozen_mask = None

        for frame in range(n_frames):
            offset = frame * self.hop_size
            # Extract windowed frame
            audio_frame = audio[offset:offset + self.fft_size]
            if len(audio_frame) < self.fft_size:
                audio_frame = np.pad(audio_frame, (0, self.fft_size - len(audio_frame)))
            windowed = audio_frame * self._window

            # FFT
            spec = rfft(windowed)
            mag = np.abs(spec)
            phase = np.angle(spec)

            # Apply frequency tilt to detection
            tilted_mag = self._apply_tilt(mag, tilt_db_per_octave)

            # Compute gate mask
            if freeze and frozen_mask is not None:
                gate_mask = frozen_mask.copy()
            else:
                gate_mask = self._compute_gate_mask(
                    tilted_mag, threshold_db, mode, sharpness,
                )
                # Apply frequency smoothing
                gate_mask = self._smooth_mask(gate_mask, smooth_size)
                # Apply attack/release temporal smoothing
                for i in range(n_bins):
                    if gate_mask[i] > prev_mask[i]:
                        # Attack: gate opening
                        prev_mask[i] = attack_coeff * prev_mask[i] + (1 - attack_coeff) * gate_mask[i]
                    else:
                        # Release: gate closing
                        prev_mask[i] = release_coeff * prev_mask[i] + (1 - release_coeff) * gate_mask[i]
                gate_mask = prev_mask.copy()
                if freeze:
                    self._frozen_state = gate_mask.copy()

            # Apply band limiting
            gate_mask[:low_bin] = 1.0  # Pass low frequencies
            if high_bin < n_bins:
                gate_mask[high_bin:] = 1.0  # Pass high frequencies

            # Apply gate to magnitude
            gated_mag = mag * gate_mask

            # Reconstruct
            if delta:
                # Output only the removed signal
                delta_mag = mag * (1.0 - gate_mask)
                gated_spec = delta_mag * np.exp(1j * phase)
            else:
                gated_spec = gated_mag * np.exp(1j * phase)

            # IFFT
            gated_frame = irfft(gated_spec).real
            if len(gated_frame) < self.fft_size:
                gated_frame = np.pad(gated_frame, (0, self.fft_size - len(gated_frame)))
            gated_frame = gated_frame[:self.fft_size]

            # Overlap-add
            out[offset:offset + self.fft_size] += gated_frame * self._window
            norm[offset:offset + self.fft_size] += self._window ** 2

        # Normalize by window overlap (COLA-safe)
        norm = np.maximum(norm, 1e-6)
        out /= norm

        # Trim padding back to original length
        out = out[:n_orig]

        # Mix dry/wet against the ORIGINAL (unpadded) signal
        orig = audio[:n_orig]
        dry_wet = np.clip(dry_wet, 0.0, 1.0)
        result = orig * (1.0 - dry_wet) + out * dry_wet

        # Energy compensation: match RMS of output to input (gain clamped to ≤ +12 dB)
        if energy_compensation and not delta:
            in_rms = np.sqrt(np.mean(orig ** 2) + 1e-12)
            out_rms = np.sqrt(np.mean(result ** 2) + 1e-12)
            if out_rms > 1e-10 and in_rms > 1e-10:
                gain = min(in_rms / out_rms, 4.0)
                result *= gain

        return result


def demo() -> str:
    """Generate demo audio and apply spectral gate."""
    sr = 44100
    duration = 3.0
    t = np.linspace(0, duration, int(sr * duration), endpoint=False)

    # Create a mix: sine sweep + noise
    sweep = 0.3 * np.sin(2 * np.pi * (100 + 900 * t / duration) * t)
    rng = np.random.RandomState(42)
    noise = rng.randn(len(t)) * 0.1
    audio = sweep + noise
    audio = audio / np.max(np.abs(audio)) * 0.9

    gate = BleassSpectralGate(sample_rate=sr)

    # Manual mode: threshold at -20 dB
    out_manual = gate.process(
        audio, threshold_db=-20, mode="manual",
        sharpness=3.0, attack_ms=2.0, release_ms=30.0,
        energy_compensation=True,
    )
    peak_manual = np.max(np.abs(out_manual))

    # Auto mode: threshold at -15 dB relative to peak
    out_auto = gate.process(
        audio, threshold_db=-15, mode="auto",
        sharpness=2.0, attack_ms=5.0, release_ms=50.0,
    )
    peak_auto = np.max(np.abs(out_auto))

    # Delta mode
    out_delta = gate.process(
        audio, threshold_db=-25, mode="auto",
        delta=True, dry_wet=1.0,
    )
    peak_delta = np.max(np.abs(out_delta))

    # Mid/Side stereo test
    stereo = np.column_stack([audio * 0.8, audio * 0.4])
    out_ms = gate.process(
        stereo, threshold_db=-20, mode="manual",
        mid_side=True, dry_wet=0.8,
    )

    lines = [
        f"BLEASS Spectral Gate demo: input {len(audio)} samples, sr={sr}",
        f"  Manual mode: peak={peak_manual:.4f} RMS={np.std(out_manual):.4f}",
        f"  Auto mode:   peak={peak_auto:.4f} RMS={np.std(out_auto):.4f}",
        f"  Delta mode:  peak={peak_delta:.4f} RMS={np.std(out_delta):.4f}",
        f"  M/S stereo:  shape={out_ms.shape}, peak={np.max(np.abs(out_ms)):.4f}",
        "  OK — spectral gate processing complete.",
    ]
    print("\n".join(lines))
    return out_ms


if __name__ == "__main__":
    demo()