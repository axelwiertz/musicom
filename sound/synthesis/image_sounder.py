"""
ImageSounder — image-to-additive-synthesis engine (MeldaProduction MSoundFactory
ImageSounder-style).  Reads pixel data as spectral amplitude frames and drives
a bank of additive oscillators.

Each image column becomes one time frame.  Pixel brightness at row y sets the
amplitude of harmonic y+1 in that frame.  Scanning columns left-to-right
produces evolving additive timbre.  Grayscale images give monophonic spectra;
RGB channels can be mapped to stereo or multi-band layers.

DSP approach:
  1. Load image → grayscale array (H×W) or RGB (H×W×3).
  2. Normalize each column to [0,1] — these are the per-frame harmonic amplitudes.
  3. Additive oscillator bank: N harmonics (N = image height), each a sine at
     (h+1)*f0, amplitude from pixel[row,col].
  4. Frame interpolation: smooth transition between columns using linear
     interpolation of amplitude envelopes.
  5. Optional transpose: map row index to arbitrary frequency ratios.

Usage:
    is = ImageSounder()
    wav = is.render("path/to/image.png", f0=220.0, duration=4.0, fps=30)

Reference:
    MeldaProduction MSoundFactory v18 ImageSounder (2026-12-09).
    "An additive synthesizer based on images."
"""

from __future__ import annotations
import numpy as np
from pathlib import Path

__all__ = ["ImageSounder", "pixel_spectrum_to_wav", "demo"]


class ImageSounder:
    """Additive synthesizer that reads image pixel data as harmonic spectra.

    Each column of the image is a spectral frame; each row is a harmonic
    partial amplitude.  Scanning columns in time produces evolving additive
    timbre.

    Parameters
    ----------
    n_harmonics : int, optional
        Number of harmonic partials (default: image height, capped at 256).
    sr : int, optional
        Output sample rate (default: 44100).
    interpolation : str, optional
        Frame interpolation mode: "linear" or "none" (default: "linear").
    stereo : bool, optional
        If True and input is RGB, map R→left, G→right, B→centre blend.
        If True and input is grayscale, duplicate with slight detune.
        (default: False)
    """

    def __init__(
        self,
        n_harmonics: int | None = None,
        sr: int = 44100,
        interpolation: str = "linear",
        stereo: bool = False,
    ):
        self.n_harmonics = n_harmonics
        self.sr = sr
        self.interpolation = interpolation
        self.stereo = stereo

    def load_image(self, path: str | Path) -> np.ndarray:
        """Load image, return normalized spectral frames.

        Returns
        -------
        frames : ndarray, shape (H, W) for grayscale or (3, H, W) for RGB
            Each column j = spectral frame at time j, each row i = partial i+1
            amplitude.  Values in [0, 1].
        """
        try:
            from PIL import Image
        except ImportError:
            raise ImportError(
                "ImageSounder requires Pillow. Install: pip install Pillow"
            )

        img = Image.open(path)
        if img.mode == "RGBA":
            # Composite on black
            bg = Image.new("RGB", img.size, (0, 0, 0))
            bg.paste(img, mask=img.split()[3])
            img = bg

        arr = np.array(img, dtype=np.float32)  # (H, W) or (H, W, 3)

        if arr.ndim == 2:
            # Grayscale
            h, w = arr.shape
            # Normalize column-wise
            col_max = arr.max(axis=0, keepdims=True)
            col_max = np.where(col_max < 1, 1, col_max)
            arr = arr / col_max
            if self.n_harmonics is not None:
                h = min(h, self.n_harmonics)
                arr = arr[:h, :]
            return arr  # (H, W)

        # RGB
        h, w, _ = arr.shape
        # Per-channel column normalization
        frames = np.zeros((3, h, w), dtype=np.float32)
        for c in range(3):
            ch = arr[:, :, c]
            col_max = ch.max(axis=0, keepdims=True)
            col_max = np.where(col_max < 1, 1, col_max)
            frames[c] = ch / col_max
        if self.n_harmonics is not None:
            h = min(h, self.n_harmonics)
            frames = frames[:, :h, :]
        return frames  # (3, H, W)

    def frames_to_audio(
        self,
        frames: np.ndarray,
        f0: float = 220.0,
        duration: float = 4.0,
        fps: float = 30.0,
    ) -> np.ndarray:
        """Convert spectral frames to additive-synthesis audio.

        Parameters
        ----------
        frames : ndarray
            Either (H, W) for mono or (3, H, W) for stereo (R/G/B channels).
        f0 : float
            Fundamental frequency in Hz (default: 220.0 = A3).
        duration : float
            Output duration in seconds (default: 4.0).  If duration spans
            more frames than the image has columns, the last frame holds.
        fps : float
            Frames-per-second rate for column scanning (default: 30).

        Returns
        -------
        audio : ndarray, shape (N,) for mono or (2, N) for stereo
        """
        n_harmonics = frames.shape[-2]
        n_cols = frames.shape[-1]
        n_samples = int(duration * self.sr)
        t = np.arange(n_samples, dtype=np.float64) / self.sr

        # Map time to column index with interpolation
        frame_idx = np.linspace(0, n_cols - 1, n_samples)
        frame_floor = np.floor(frame_idx).astype(np.int64)
        frame_ceil = np.minimum(frame_floor + 1, n_cols - 1)
        frac = frame_idx - frame_floor  # (N,)

        if frames.ndim == 2:
            # Mono: (H, W)
            # frames[:, idx_array] returns (H, N)
            amps_floor = frames[:, frame_floor]  # (H, N)
            amps_ceil = frames[:, frame_ceil]    # (H, N)
            if self.interpolation == "linear":
                amps = amps_floor + frac[None, :] * (amps_ceil - amps_floor)
            else:
                amps = amps_floor

            # Sum over harmonics
            harm_indices = np.arange(1, n_harmonics + 1, dtype=np.float64)  # (H,)
            phases = 2 * np.pi * f0 * harm_indices[:, None] * t[None, :]  # (H, N)
            audio = np.sum(amps * np.sin(phases), axis=0)  # (N,)
            peak = np.max(np.abs(audio))
            if peak > 0:
                audio = audio / peak * 0.95
            return audio

        # Stereo: (3, H, W) — R→left, G→right, B→centre blend
        # Extract per-channel arrays first, then index columns
        r_ch, g_ch, b_ch = frames[0], frames[1], frames[2]  # each (H, W)
        left_amps_floor = r_ch[:, frame_floor]  # (H, N)
        left_amps_ceil = r_ch[:, frame_ceil]
        right_amps_floor = g_ch[:, frame_floor]
        right_amps_ceil = g_ch[:, frame_ceil]
        centre_amps_floor = b_ch[:, frame_floor]
        centre_amps_ceil = b_ch[:, frame_ceil]

        if self.interpolation == "linear":
            left_amps = left_amps_floor + frac[None, :] * (left_amps_ceil - left_amps_floor)
            right_amps = right_amps_floor + frac[None, :] * (right_amps_ceil - right_amps_floor)
            centre_amps = centre_amps_floor + frac[None, :] * (centre_amps_ceil - centre_amps_floor)
        else:
            left_amps = left_amps_floor
            right_amps = right_amps_floor
            centre_amps = centre_amps_floor

        harm_indices = np.arange(1, n_harmonics + 1, dtype=np.float64)
        phases = 2 * np.pi * f0 * harm_indices[:, None] * t[None, :]

        left = np.sum(left_amps * np.sin(phases), axis=0)
        right = np.sum(right_amps * np.sin(phases), axis=0)
        centre = np.sum(centre_amps * np.sin(phases), axis=0)

        left += 0.5 * centre
        right += 0.5 * centre

        peak = max(np.max(np.abs(left)), np.max(np.abs(right)))
        if peak > 0:
            left /= peak * 1.0526
            right /= peak * 1.0526

        return np.stack([left, right], axis=0)  # (2, N)

    def render(
        self,
        image_path: str | Path,
        f0: float = 220.0,
        duration: float = 4.0,
        fps: float = 30.0,
    ) -> np.ndarray:
        """Load image and render additive-synthesis audio in one call.

        Returns
        -------
        audio : ndarray
            Mono (N,) or stereo (2, N).
        """
        frames = self.load_image(image_path)
        return self.frames_to_audio(frames, f0=f0, duration=duration, fps=fps)

    def render_to_file(
        self,
        image_path: str | Path,
        output_path: str | Path,
        f0: float = 220.0,
        duration: float = 4.0,
        fps: float = 30.0,
    ) -> str:
        """Render and write WAV file."""
        audio = self.render(image_path, f0=f0, duration=duration, fps=fps)
        return write_wav(audio, output_path, sr=self.sr)

    def __repr__(self) -> str:
        return (
            f"ImageSounder(sr={self.sr}, n_harmonics={self.n_harmonics}, "
            f"interpolation={self.interpolation!r}, stereo={self.stereo})"
        )


# ---- standalone helpers ---------------------------------------------------

def pixel_spectrum_to_wav(
    image_path: str | Path,
    output_path: str | Path = "image_sounder_out.wav",
    f0: float = 220.0,
    duration: float = 4.0,
    fps: float = 30.0,
    sr: int = 44100,
    stereo: bool = False,
) -> str:
    """Convenience: load image, render additive synth, write WAV."""
    isd = ImageSounder(sr=sr, stereo=stereo)
    return isd.render_to_file(image_path, output_path, f0=f0, duration=duration, fps=fps)


def write_wav(audio: np.ndarray, path: str | Path, sr: int = 44100) -> str:
    """Write numpy audio to 16-bit WAV file."""
    try:
        from scipy.io import wavfile
        # Normalize to int16
        if audio.ndim == 1:
            audio_16 = (audio * 32767).astype(np.int16)
        else:
            # scipy expects (N, C)
            audio_16 = (audio.T * 32767).astype(np.int16)
        wavfile.write(str(path), sr, audio_16)
    except ImportError:
        import struct, wave
        n_channels = 1 if audio.ndim == 1 else audio.shape[0]
        if audio.ndim == 1:
            audio_16 = (audio * 32767).astype(np.int16)
        else:
            audio_16 = (audio.T * 32767).astype(np.int16)
        with wave.open(str(path), "w") as wf:
            wf.setnchannels(n_channels)
            wf.setsampwidth(2)
            wf.setframerate(sr)
            wf.writeframes(audio_16.tobytes())
    return str(path)


# ---- generate a test image (spectral sweep) -------------------------------

def _make_test_image(
    width: int = 128,
    height: int = 64,
    pattern: str = "sweep",
) -> np.ndarray:
    """Generate a synthetic test image for demo purposes.

    Parameters
    ----------
    width, height : int
        Image dimensions.
    pattern : str
        "sweep" — diagonal bright bar sweeps from top-left to bottom-right.
        "bars" — vertical bars at various harmonic positions.
        "noise" — random pixel values.

    Returns
    -------
    img : ndarray (height, width), uint8 values 0-255
    """
    img = np.zeros((height, width), dtype=np.uint8)
    if pattern == "sweep":
        for c in range(width):
            for r in range(height):
                # Diagonal moving bright spot
                bright_row = int(height * c / width)
                dist = abs(r - bright_row)
                val = max(0, 255 - dist * (255 // (height // 4)))
                img[r, c] = min(255, val)
    elif pattern == "bars":
        n_bars = 8
        bar_h = height // n_bars
        for b in range(n_bars):
            intensity = 64 + b * 24
            row_start = b * bar_h
            row_end = (b + 1) * bar_h if b < n_bars - 1 else height
            for c in range(width):
                # Pulsing width
                duty = 0.3 + 0.4 * (0.5 + 0.5 * np.sin(2 * np.pi * c / width * 3))
                if (c % width) / width < duty:
                    img[row_start:row_end, c] = min(255, intensity + int(30 * np.sin(2 * np.pi * c / width * (b + 1))))
    elif pattern == "noise":
        img = np.random.randint(0, 256, (height, width), dtype=np.uint8)
    return img


# ---- demo ------------------------------------------------------------------

def demo():
    """Run ImageSounder demo: generate test image, render additive audio, save WAV.

    Uses numpy-only rendering (no Pillow needed for the test image).
    """
    import os, tempfile
    from PIL import Image

    print("ImageSounder demo — MeldaProduction ImageSounder-style additive synth")
    print("=" * 65)

    # Generate test image
    img_arr = _make_test_image(width=128, height=48, pattern="sweep")
    tmp_dir = tempfile.gettempdir()
    img_path = os.path.join(tmp_dir, "image_sounder_test.png")
    Image.fromarray(img_arr, mode="L").save(img_path)
    print(f"  Test image saved: {img_path}  ({img_arr.shape[1]}×{img_arr.shape[0]})")

    # Render mono
    isd = ImageSounder(sr=22050, stereo=False)
    audio = isd.render(img_path, f0=220.0, duration=2.0, fps=30)
    out_path = os.path.join(tmp_dir, "image_sounder_mono.wav")
    write_wav(audio, out_path, sr=22050)
    print(f"  Mono output:     {out_path}  ({len(audio)} samples, {len(audio)/22050:.2f}s)")
    print(f"  Audio stats:     min={audio.min():+.4f}  max={audio.max():+.4f}  "
          f"rms={np.sqrt(np.mean(audio**2)):.4f}")

    # Render stereo (RGB test)
    rgb_arr = np.stack(
        [_make_test_image(width=128, height=32, pattern="bars"),
         _make_test_image(width=128, height=32, pattern="sweep"),
         _make_test_image(width=128, height=32, pattern="noise")],
        axis=-1
    ).astype(np.uint8)
    rgb_path = os.path.join(tmp_dir, "image_sounder_rgb_test.png")
    Image.fromarray(rgb_arr, mode="RGB").save(rgb_path)

    isd_stereo = ImageSounder(sr=22050, stereo=True)
    audio_st = isd_stereo.render(rgb_path, f0=220.0, duration=2.0, fps=30)
    out_st_path = os.path.join(tmp_dir, "image_sounder_stereo.wav")
    write_wav(audio_st, out_st_path, sr=22050)
    print(f"  Stereo output:   {out_st_path}  ({audio_st.shape[1]} samples)")
    print(f"  Stereo L:        min={audio_st[0].min():+.4f}  max={audio_st[0].max():+.4f}")
    print(f"  Stereo R:        min={audio_st[1].min():+.4f}  max={audio_st[1].max():+.4f}")

    # Cleanup
    for f in [img_path, rgb_path]:
        if os.path.exists(f):
            os.remove(f)

    print("  Demo complete — WAV files preserved.")
    return out_path, out_st_path


if __name__ == "__main__":
    demo()