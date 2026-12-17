"""Spectral Unmasking Delay — PhotonDSP 3D GammaDelay-style.

A delay/echo processor whose feedback path includes spectral analysis of the
overlap between dry and wet signals.  N frequency-band detectors measure how
much the delayed repeats compete with the dry signal at each band; bands that
show strong competition are attenuated *in the repeats only*, keeping the
source clear as repetitions build up.

Architecture
------------
Dry signal flows through unchanged (passed to output directly).  A tap is sent
to a delay line whose output feeds back into itself.  Before each feedback
iteration an STFT-based spectral mask is computed:

    mask[b] = 1 - amount * clamp(overlap[b] / threshold, 0, 1)

where overlap is the ratio of repeat energy to dry energy in each of N bands.
The repeat spectrum is multiplied by this mask before overlap-add resynthesis
and mixing back into the delay line.

Controls
--------
- amount:    0..1 — how aggressively unmasking is applied (0 = off)
- threshold: 0..1 — overlap ratio above which attenuation kicks in
- selectivity: 0..1 — how sharply the mask transitions (low = smooth, high = hard gate)
- delay_ms:  delay time in ms
- feedback:  0..1 — delay feedback gain
- n_bands:   number of frequency bands (default 32, like the original)
"""

import numpy as np
from numpy.fft import rfft, irfft


class SpectralUnmaskingDelay:
    """Delay processor with per-band spectral unmasking of repeats.

    Parameters
    ----------
    sample_rate : int
        Audio sample rate in Hz.
    n_bands : int
        Number of frequency bands for overlap analysis (default 32).
    fft_size : int
        FFT window size (default 2048).
    hop_size : int
        STFT hop size (default 512).
    """

    def __init__(
        self,
        sample_rate: int = 44100,
        n_bands: int = 32,
        fft_size: int = 2048,
        hop_size: int = 512,
    ):
        self.sr = sample_rate
        self.n_bands = n_bands
        self.fft_size = fft_size
        self.hop_size = hop_size
        self._delay_buffer = None
        self._write_ptr = 0
        self._delay_len = 0

        # Precompute band edges (log-spaced from ~20 Hz to Nyquist)
        nyq = sample_rate / 2
        low_hz = 20.0
        self.band_edges_hz = np.logspace(
            np.log10(low_hz), np.log10(nyq), n_bands + 1
        )
        # Map band edges to FFT bin indices
        bin_resolution = sample_rate / fft_size
        self.band_bins = (self.band_edges_hz / bin_resolution).astype(int)
        self.band_bins = np.clip(self.band_bins, 0, fft_size // 2)

        # Windowing
        self._window = np.hanning(fft_size)

    def _ensure_delay(self, delay_ms: float):
        """Allocate delay buffer if needed."""
        needed = int(delay_ms * self.sr / 1000) + self.fft_size
        if self._delay_buffer is None or needed > self._delay_buffer.shape[0]:
            self._delay_buffer = np.zeros(needed + self.fft_size)
            self._delay_len = needed
            self._write_ptr = 0

    def _compute_mask(self, dry_spec: np.ndarray, wet_spec: np.ndarray,
                      amount: float, threshold: float, selectivity: float) -> np.ndarray:
        """Compute per-band spectral mask.

        For each band, measure overlap = |wet|^2 / (|dry|^2 + eps).
        Mask = 1 - amount * clamp(overlap / threshold, 0, 1),
        then smoothed by selectivity.
        """
        dry_mag = np.abs(dry_spec) + 1e-10
        wet_mag = np.abs(wet_spec) + 1e-10
        overlap = wet_mag / dry_mag  # per-bin overlap ratio

        # Per-band mask
        mask = np.ones_like(overlap)
        for b in range(self.n_bands):
            lo, hi = self.band_bins[b], self.band_bins[b + 1]
            if lo >= hi:
                continue
            band_overlap = np.mean(overlap[lo:hi])
            atten = np.clip(band_overlap / max(threshold, 1e-10), 0.0, 1.0)
            atten = atten ** (1.0 / max(selectivity, 0.01))  # selectivity as exponent
            mask[lo:hi] = 1.0 - amount * atten

        # Smooth mask to avoid musical noise (moving average in freq)
        if selectivity < 1.0:
            kernel_width = max(1, int((1.0 - selectivity) * 8))
            kernel = np.ones(kernel_width) / kernel_width
            mask = np.convolve(mask, kernel, mode='same')
        return np.clip(mask, 0.0, 1.0)

    def process(
        self,
        audio: np.ndarray,
        delay_ms: float = 200.0,
        feedback: float = 0.4,
        amount: float = 0.5,
        threshold: float = 0.3,
        selectivity: float = 0.5,
        wet: float = 0.3,
        dry: float = 1.0,
    ) -> np.ndarray:
        """Process mono audio through the spectral unmasking delay.

        Parameters
        ----------
        audio : (N,) ndarray
            Mono input signal.
        delay_ms : float
            Delay time in milliseconds.
        feedback : float
            Feedback gain (0..1).
        amount : float
            Unmasking amount (0 = off, 1 = full).
        threshold : float
            Overlap threshold (0..1).
        selectivity : float
            Mask sharpness (0 = smooth, 1 = hard).
        wet : float
            Wet level.
        dry : float
            Dry level.

        Returns
        -------
        (N,) ndarray
            Processed stereo/mono audio.
        """
        self._ensure_delay(delay_ms)
        delay_samples = int(delay_ms * self.sr / 1000)
        out = np.zeros_like(audio)
        n_frames = (len(audio) - self.fft_size) // self.hop_size
        if n_frames < 1:
            # Too short — just pass through
            return audio * dry

        # Process STFT frame by frame
        for frame in range(n_frames):
            offset = frame * self.hop_size

            # Read dry frame
            dry_frame = audio[offset:offset + self.fft_size] * self._window

            # Read wet frame from delay buffer
            read_ptr = (self._write_ptr - delay_samples) % self._delay_len
            wet_frame = np.zeros(self.fft_size)
            for i in range(self.fft_size):
                idx = (read_ptr + i) % self._delay_len
                wet_frame[i] = self._delay_buffer[idx]

            # STFT
            dry_spec = rfft(dry_frame)
            wet_spec = rfft(wet_frame * self._window)

            # Compute spectral mask
            mask = self._compute_mask(dry_spec, wet_spec, amount, threshold, selectivity)

            # Apply mask to wet spectrum and resynthesize
            masked_spec = wet_spec * mask
            masked_frame = irfft(masked_spec).real[:self.fft_size]

            # Write to delay buffer (feedback path: masked wet + new dry)
            feedback_signal = masked_frame * feedback + dry_frame * 0.3
            for i in range(self.fft_size):
                self._delay_buffer[(self._write_ptr + i) % self._delay_len] += feedback_signal[i]

            self._write_ptr = (self._write_ptr + self.hop_size) % self._delay_len

            # Output: dry + wet
            out_frame = dry_frame * dry + masked_frame * wet
            out[offset:offset + self.fft_size] += out_frame * self._window

        return out


def demo():
    """Generate a simple demo tone and process it through the delay."""
    sr = 44100
    duration = 3.0
    t = np.linspace(0, duration, int(sr * duration), endpoint=False)

    # Simple melody: C4-E4-G4-C5
    freqs = [261.63, 329.63, 392.00, 523.25]
    audio = np.zeros_like(t)
    seg_len = len(t) // len(freqs)
    for i, f in enumerate(freqs):
        seg = slice(i * seg_len, (i + 1) * seg_len)
        audio[seg] = 0.5 * np.sin(2 * np.pi * f * t[seg])

    delay = SpectralUnmaskingDelay(sample_rate=sr, n_bands=32)
    result = delay.process(
        audio,
        delay_ms=150.0,
        feedback=0.5,
        amount=0.7,
        threshold=0.3,
        selectivity=0.5,
        wet=0.4,
        dry=1.0,
    )

    peak = np.max(np.abs(result))
    if peak > 0:
        result /= peak * 1.1  # normalize

    print(f"SpectralUnmaskingDelay demo: input {len(audio)} samples, output {len(result)} samples")
    print(f"  Peak level (normalised): {np.max(np.abs(result)):.4f}")
    print(f"  RMS: {np.std(result):.4f}")
    print("  OK — spectral unmasking delay produced output.")

    # Also test with n_bands=16 (lower resolution)
    delay16 = SpectralUnmaskingDelay(sample_rate=sr, n_bands=16)
    result16 = delay16.process(audio, delay_ms=200.0, feedback=0.3, amount=0.5)
    print(f"  16-band variant: output {len(result16)} samples, RMS {np.std(result16):.4f}")

    return result


if __name__ == "__main__":
    out = demo()