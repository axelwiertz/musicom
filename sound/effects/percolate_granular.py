"""
Percolate Granular Engine — ebbandflow Lanes Percolate-style.

Replicable logic from ebbandflow Lanes (Sound On Sound, December 2026):
the "Percolate" engine randomly selects and combines short impulses from a
sound source.  Unlike traditional granular synthesis which scans through a
buffer at a fixed rate, Percolate treats the source as a pool of short
impulse-like segments (detected at transients or random positions) and
selects/combines them with controlled density, rate, and overlap.

What is replicated here:
- ``PercolateEngine``: core engine — detects/creates impulse segments from
  an audio buffer, then randomly selects and combines them into a new output.
  Parameters: density (impulses per second), impulse_length (ms), overlap,
  randomize_position, probability, amplitude_jitter.
- ``demo()``: runs a brief test on synthetic impulse audio.

Usage:
    from sound.effects.percolate_granular import PercolateEngine
    import numpy as np

    engine = PercolateEngine(density=20.0, impulse_length=30.0)
    output = engine.process(input_audio, sr=44100)
"""

from typing import Optional, Tuple

import numpy as np

__all__ = ["PercolateEngine", "demo"]


class PercolateEngine:
    """Random impulse selector/combiner — ebbandflow Lanes Percolate-style.

    Extracts short impulse segments from a source buffer and re-combines
    them at a controlled density with random selection, overlap, and
    amplitude jitter.

    Parameters
    ----------
    density : float, default 20.0
        Target number of impulses per second in the output.
    impulse_length_ms : float, default 30.0
        Length of each impulse segment in milliseconds.
    overlap : float, default 0.3
        Fractional overlap between consecutive impulses (0 = no overlap,
        1 = full overlap).  Higher values create denser, more blended textures.
    position_jitter : float, default 0.5
        How much the source read position can vary from the selected segment
        (0 = fixed at segment start, 1 = anywhere within the segment).
    probability : float, default 1.0
        Probability (0..1) that any given impulse slot actually fires.
        Less than 1.0 creates sparser, more irregular textures.
    amplitude_jitter_db : float, default 6.0
        Random amplitude variation per impulse in dB (+/- half this range).
    seed : int, optional
        Random seed for reproducibility.
    """

    def __init__(
        self,
        density: float = 20.0,
        impulse_length_ms: float = 30.0,
        overlap: float = 0.3,
        position_jitter: float = 0.5,
        probability: float = 1.0,
        amplitude_jitter_db: float = 6.0,
        seed: Optional[int] = None,
    ):
        self.density = max(0.1, density)
        self.impulse_length_ms = max(1.0, impulse_length_ms)
        self.overlap = np.clip(overlap, 0.0, 0.95)
        self.position_jitter = np.clip(position_jitter, 0.0, 1.0)
        self.probability = np.clip(probability, 0.0, 1.0)
        self.amplitude_jitter_db = max(0.0, amplitude_jitter_db)
        self._rng = np.random.default_rng(seed)

    def process(self, audio: np.ndarray, sr: int = 44100) -> np.ndarray:
        """Process audio through the Percolate engine.

        Args:
            audio: 1-D float32/64 source audio array.
            sr: Sample rate in Hz.

        Returns:
            Percolated output audio of the same length as the input.
        """
        n = len(audio)
        dur = n / sr
        impulse_samples = int(self.impulse_length_ms * sr / 1000.0)
        impulse_samples = max(4, impulse_samples)

        # Total number of impulse slots
        n_impulses = int(self.density * dur)
        if n_impulses < 1:
            return np.zeros(n, dtype=np.float64)

        # Spacing between impulse starts (with overlap)
        spacing = max(1, int((1.0 - self.overlap) * impulse_samples))

        # Pre-extract impulse pool from source audio
        # Use transient detection to find good impulse positions
        impulse_positions = self._detect_impulse_positions(audio, sr)
        if len(impulse_positions) < 1:
            impulse_positions = [0]

        # Output buffer
        out = np.zeros(n + impulse_samples, dtype=np.float64)

        # Generate impulses
        for i in range(n_impulses):
            # Probability gate
            if self._rng.random() > self.probability:
                continue

            # Select source position
            src_pos = int(self._rng.choice(impulse_positions))
            if self.position_jitter > 0:
                jitter = int(self._rng.uniform(
                    -self.position_jitter * impulse_samples,
                    self.position_jitter * impulse_samples,
                ))
                src_pos = np.clip(src_pos + jitter, 0, len(audio) - 1)

            # Extract impulse segment (with fade in/out to avoid clicks)
            end_src = min(src_pos + impulse_samples, len(audio))
            seg = audio[src_pos:end_src].copy()
            seg_len = len(seg)
            if seg_len < 4:
                continue

            # Apply amplitude jitter
            amp_db = self._rng.uniform(-self.amplitude_jitter_db / 2,
                                       self.amplitude_jitter_db / 2)
            amp = 10.0 ** (amp_db / 20.0)

            # Fade in/out (5% each end)
            fade_len = max(1, int(seg_len * 0.05))
            seg[:fade_len] *= np.linspace(0.0, 1.0, fade_len)
            seg[-fade_len:] *= np.linspace(1.0, 0.0, fade_len)
            seg *= amp

            # Write to output
            out_pos = i * spacing
            if out_pos >= n:
                break
            end_out = min(out_pos + seg_len, len(out))
            write_len = end_out - out_pos
            out[out_pos:end_out] += seg[:write_len]

        # Trim and normalize
        result = out[:n]
        peak = np.max(np.abs(result))
        if peak > 0.95:
            result *= 0.95 / peak
        return result

    def _detect_impulse_positions(
        self, audio: np.ndarray, sr: int
    ) -> np.ndarray:
        """Detect good impulse positions via spectral flux onset detection."""
        hop = 256
        n = len(audio)
        frames = max(1, n // hop)

        # Simple energy-based onset detection
        energy = np.zeros(frames)
        for i in range(frames):
            seg = audio[i * hop: min((i + 1) * hop, n)]
            energy[i] = np.sqrt(np.mean(seg ** 2)) if len(seg) else 0.0

        # Find peaks
        threshold = np.mean(energy) + 0.5 * np.std(energy)
        onsets = []
        for i in range(1, frames - 1):
            if energy[i] > threshold and energy[i] > energy[i - 1] and energy[i] > energy[i + 1]:
                onsets.append(i * hop)

        # Fallback: evenly spaced positions
        if len(onsets) < 3:
            n_pos = max(8, int(n / (hop * 4)))
            onsets = [int(i * n / n_pos) for i in range(n_pos)]

        return np.array(onsets, dtype=int)

    def reset(self, seed: Optional[int] = None) -> None:
        """Reset the internal RNG."""
        self._rng = np.random.default_rng(seed)


# ---------------------------------------------------------------------------
# Demo
# ---------------------------------------------------------------------------

def demo() -> None:
    """Run a brief Percolate test on synthetic audio."""
    sr = 44100
    dur = 2.0
    n = int(sr * dur)
    t = np.linspace(0, dur, n, endpoint=False)

    # Create synthetic source: noise bursts + tones
    audio = np.zeros(n, dtype=np.float64)
    for i in range(8):
        pos = int(i * sr * 0.25)
        burst_len = int(0.05 * sr)
        if pos + burst_len < n:
            # Noise burst
            audio[pos:pos + burst_len] = np.random.randn(burst_len) * 0.5
            # Add a tonal component
            freq = 220 * (i + 1)
            tone = 0.3 * np.sin(2 * np.pi * freq * np.arange(burst_len) / sr)
            audio[pos:pos + burst_len] += tone

    # Run Percolate
    engine = PercolateEngine(
        density=15.0,
        impulse_length_ms=40.0,
        overlap=0.4,
        position_jitter=0.3,
        probability=0.85,
        amplitude_jitter_db=8.0,
        seed=42,
    )
    output = engine.process(audio, sr=sr)

    src_rms = np.sqrt(np.mean(audio ** 2))
    out_rms = np.sqrt(np.mean(output ** 2))
    out_peak = np.max(np.abs(output))

    print(f"PercolateEngine demo ({n} samples @ {sr} Hz)")
    print(f"  Density: {engine.density}/s, Impulse: {engine.impulse_length_ms}ms")
    print(f"  Source RMS: {src_rms:.6f}")
    print(f"  Output RMS: {out_rms:.6f}")
    print(f"  Output peak: {out_peak:.4f}")
    print(f"  Non-zero samples: {np.count_nonzero(output)}/{n}")
    print("  [OK] Percolate engine processed audio.")

    # Test with shorter parameters
    engine2 = PercolateEngine(density=40.0, impulse_length_ms=15.0, seed=99)
    out2 = engine2.process(audio[:sr], sr=sr)
    rms2 = np.sqrt(np.mean(out2 ** 2))
    print(f"  High-density test RMS: {rms2:.6f}  [OK]")


if __name__ == "__main__":
    demo()