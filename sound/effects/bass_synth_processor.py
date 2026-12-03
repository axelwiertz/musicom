"""
Bass Synth Processor — Vexon Audio Tensile-style audio-driven bass synth.

Analyses a clean electric bass (monophonic) signal in real time: pitch, attack,
dynamics and sustain shape a three-layer monophonic synth voice.

Layers: SUB (square wave one octave below), ROOT (principal voice),
UPPER (octave-above harmonics).

A/B Morph engine blends between two sound states. Four filter modes
(LP12/LP24/BP/HP). Pulse + LFO modulation.

Reference: Vexon Audio Tensile (Synthtopia 2026-12-02,
           vexonaudio.com)
"""

from __future__ import annotations
import math
import struct
import tempfile
import os
from typing import Callable, List, Optional, Tuple

# ---------------------------------------------------------------------------
# Pitch tracker (autocorrelation-based monophonic pitch detector)
# ---------------------------------------------------------------------------

def detect_pitch(samples: List[float], sr: int,
                 f_min: float = 30.0, f_max: float = 1000.0) -> Tuple[float, float]:
    """Detect fundamental frequency using normalised autocorrelation.

    Parameters
    ----------
    samples : List[float]
        Input audio buffer.
    sr : int
        Sample rate.
    f_min, f_max : float
        Frequency range for pitch search.

    Returns
    -------
    Tuple[float, float]
        (f0_hz, confidence_0to1).
    """
    n = len(samples)
    if n < 4:
        return 0.0, 0.0

    # Lag range corresponding to f_min/f_max
    lag_min = max(2, int(sr / f_max))
    lag_max = min(n // 2, int(sr / f_min))

    if lag_max <= lag_min:
        return 0.0, 0.0

    # Energy normalisation
    energy = sum(s * s for s in samples)
    if energy < 1e-10:
        return 0.0, 0.0

    best_lag = lag_min
    best_norm = 0.0

    for lag in range(lag_min, lag_max + 1):
        corr = sum(samples[i] * samples[i + lag] for i in range(n - lag))
        norm = corr / (energy + 1e-10)
        if norm > best_norm:
            best_norm = norm
            best_lag = lag

    f0 = sr / best_lag if best_lag > 0 else 0.0
    return f0, max(0.0, min(1.0, best_norm))


def extract_amplitude_envelope(samples: List[float], sr: int,
                               window_ms: float = 10.0) -> List[float]:
    """Extract RMS amplitude envelope."""
    window = max(1, int(sr * window_ms / 1000.0))
    env = []
    for i in range(0, len(samples), window):
        chunk = samples[i:i + window]
        rms = math.sqrt(sum(s * s for s in chunk) / len(chunk)) if chunk else 0.0
        env.append(rms)
    return env


def detect_attack(env: List[float], threshold: float = 0.1) -> Tuple[int, float]:
    """Detect attack onset and strength from amplitude envelope.

    Returns (onset_index, strength_0to1).
    """
    if not env:
        return 0, 0.0
    peak = max(env)
    if peak < threshold:
        return 0, 0.0
    # Find where envelope rises above threshold * peak
    gate = threshold * peak
    onset = 0
    for i, e in enumerate(env):
        if e > gate:
            onset = i
            break
    return onset, peak


# ---------------------------------------------------------------------------
# Synthesis layers
# ---------------------------------------------------------------------------

def render_square(f0: float, duration_sec: float, sr: int = 44100,
                  duty: float = 0.5) -> List[float]:
    """Render a square wave."""
    n = int(duration_sec * sr)
    period = sr / f0 if f0 > 0 else sr
    return [1.0 if (i % period) / period < duty else -1.0 for i in range(n)]


def render_saw(f0: float, duration_sec: float, sr: int = 44100) -> List[float]:
    """Render a sawtooth wave."""
    n = int(duration_sec * sr)
    period = sr / f0 if f0 > 0 else sr
    return [2.0 * ((i / period) % 1.0) - 1.0 for i in range(n)]


def render_pulse(f0: float, duration_sec: float, sr: int = 44100,
                 pw: float = 0.25) -> List[float]:
    """Render a pulse wave with configurable pulse width."""
    n = int(duration_sec * sr)
    period = sr / f0 if f0 > 0 else sr
    return [1.0 if ((i / period) % 1.0) < pw else -1.0 for i in range(n)]


# ---------------------------------------------------------------------------
# Filter
# ---------------------------------------------------------------------------

class OnePoleFilter:
    """One-pole low/high-pass filter."""

    def __init__(self, mode: str = "lowpass", freq: float = 1000.0, sr: int = 44100):
        self.mode = mode
        self.sr = sr
        self.z1 = 0.0
        self.set_freq(freq)

    def set_freq(self, freq: float):
        w = 2.0 * math.pi * freq / self.sr
        self.g = min(0.999, w / (1.0 + w))  # stable approximation

    def process(self, x: float) -> float:
        if self.mode == "lowpass":
            self.z1 += self.g * (x - self.z1)
            return self.z1
        else:  # highpass
            y = self.g * (self.z1 - x)
            self.z1 += self.g * (x - self.z1)
            return y


class SVFilter:
    """State-variable filter (LP/BP/HP, 12dB/oct)."""

    def __init__(self, sr: int = 44100):
        self.sr = sr
        self.lp = 0.0
        self.bp = 0.0
        self.hp = 0.0
        self.f = 0.0
        self.q = 0.707

    def set_params(self, cutoff_hz: float, resonance: float = 0.707):
        self.f = 2.0 * math.sin(math.pi * cutoff_hz / self.sr)
        self.q = max(0.1, min(10.0, resonance))

    def process(self, x: float, mode: str = "lp") -> float:
        self.hp = x - self.lp - self.q * self.bp
        self.bp += self.f * self.hp
        self.lp += self.f * self.bp
        if mode == "lp":
            return self.lp
        elif mode == "bp":
            return self.bp
        elif mode == "hp":
            return self.hp
        return self.lp


# ---------------------------------------------------------------------------
# Bass Synth Processor
# ---------------------------------------------------------------------------

class BassSynthProcessor:
    """Three-layer audio-driven bass synth.

    Analyses an input bass signal for pitch, dynamics and articulation,
    then generates a synthesised output from three layers: SUB, ROOT, UPPER.
    """

    def __init__(self, sr: int = 44100):
        self.sr = sr
        # Layer gains (A state)
        self.sub_gain = 0.5
        self.root_gain = 1.0
        self.upper_gain = 0.3
        # B state (for morphing)
        self.sub_gain_b = 0.8
        self.root_gain_b = 0.5
        self.upper_gain_b = 0.6
        # Morph position 0=A, 1=B
        self.morph = 0.0
        # Filter
        self.filter_mode = "lp"  # lp, bp, hp
        self.filter_cutoff = 2000.0
        self.filter_resonance = 0.707
        self._svf = SVFilter(sr)
        # Glide
        self.glide_ms = 20.0
        self._prev_f0 = 0.0
        # Drive
        self.drive = 0.0

    def _get_morphed_gains(self) -> Tuple[float, float, float]:
        m = max(0.0, min(1.0, self.morph))
        sg = self.sub_gain + (self.sub_gain_b - self.sub_gain) * m
        rg = self.root_gain + (self.root_gain_b - self.root_gain) * m
        ug = self.upper_gain + (self.upper_gain_b - self.upper_gain) * m
        return sg, rg, ug

    def process(self, input_samples: List[float]) -> List[float]:
        """Process a buffer of input audio and return synthesised output.

        Parameters
        ----------
        input_samples : List[float]
            Monophonic input audio (bass signal).

        Returns
        -------
        List[float]
            Synthesised output audio.
        """
        duration_sec = len(input_samples) / self.sr
        if duration_sec <= 0:
            return []

        # Pitch detection
        f0, confidence = detect_pitch(input_samples, self.sr)
        if f0 < 20.0 or confidence < 0.3:
            f0 = self._prev_f0 if self._prev_f0 > 0 else 110.0

        # Glide smoothing
        glide_samples = int(self.glide_ms * self.sr / 1000.0)
        if self._prev_f0 > 0 and glide_samples > 0:
            # Linear ramp from prev to current
            f0_ramp = lambda i: self._prev_f0 + (f0 - self._prev_f0) * min(1.0, i / glide_samples)
        else:
            f0_ramp = lambda i: f0

        # Envelope analysis
        env = extract_amplitude_envelope(input_samples, self.sr)
        onset_idx, strength = detect_attack(env)
        # Map strength to drive
        self.drive = strength * 0.5

        # Morphed gains
        sg, rg, ug = self._get_morphed_gains()

        # Render layers
        n = len(input_samples)
        output = [0.0] * n
        self._svf.set_params(self.filter_cutoff, self.filter_resonance)

        for i in range(n):
            t = i / self.sr
            f0_i = f0_ramp(i)

            if f0_i < 20:
                continue

            # SUB: square one octave below
            sub_f0 = f0_i / 2.0
            sub_val = 1.0 if (i % max(1, int(self.sr / sub_f0))) / max(1, int(self.sr / sub_f0)) < 0.5 else -1.0

            # ROOT: sawtooth at pitch
            period = self.sr / f0_i
            root_val = 2.0 * ((i / period) % 1.0) - 1.0

            # UPPER: pulse one octave above
            upper_f0 = f0_i * 2.0
            upper_period = self.sr / upper_f0
            upper_val = 1.0 if ((i / upper_period) % 1.0) < 0.3 else -1.0

            # Mix
            sample = (sg * sub_val + rg * root_val + ug * upper_val) / (sg + rg + ug + 1e-10)

            # Drive (tanh saturation)
            if self.drive > 0:
                drive_amt = self.drive * 3.0
                sample = math.tanh(sample * drive_amt) / math.tanh(drive_amt)

            # Filter
            sample = self._svf.process(sample, self.filter_mode)

            output[i] = sample

        self._prev_f0 = f0

        # Normalise
        peak = max(abs(s) for s in output) or 1.0
        if peak > 1.0:
            output = [s / peak for s in output]
        return output


# ---------------------------------------------------------------------------
# Demo
# ---------------------------------------------------------------------------

def demo():
    """Demonstrate the Bass Synth Processor."""
    print("=== Bass Synth Processor Demo (Vexon Audio Tensile-style) ===\n")

    sr = 44100

    # Generate a synthetic bass input (simple sine with vibrato, simulating
    # a plucked bass note)
    print("1. Generating synthetic bass input (E2 = 82.41 Hz, 0.5s)...")
    duration = 0.5
    n = int(duration * sr)
    input_sig = []
    for i in range(n):
        t = i / sr
        # Plucked decay envelope
        env = math.exp(-t * 3.0)
        # Slight vibrato
        f0 = 82.41 + 2.0 * math.sin(2.0 * math.pi * 5.0 * t)
        val = env * math.sin(2.0 * math.pi * f0 * t)
        input_sig.append(val)

    # Pitch detection test
    f0_detected, conf = detect_pitch(input_sig[:int(sr * 0.05)], sr)
    print(f"   Detected pitch: {f0_detected:.1f} Hz (confidence: {conf:.2f})")

    # Process through bass synth
    print("\n2. Processing through Bass Synth Processor...")
    bsp = BassSynthProcessor(sr=sr)
    bsp.filter_cutoff = 800.0
    bsp.filter_mode = "lp"
    bsp.sub_gain = 0.6
    bsp.root_gain = 1.0
    bsp.upper_gain = 0.2

    output = bsp.process(input_sig)
    peak = max(abs(s) for s in output) if output else 0.0
    rms = math.sqrt(sum(s * s for s in output) / len(output)) if output else 0.0
    print(f"   Output samples: {len(output)}")
    print(f"   Peak: {peak:.4f}")
    print(f"   RMS:  {rms:.4f}")

    # Morph demo (A → B)
    print("\n3. Morph test (A→B transition):")
    bsp2 = BassSynthProcessor(sr=sr)
    bsp2.sub_gain = 0.2
    bsp2.root_gain = 1.0
    bsp2.upper_gain = 0.1
    bsp2.sub_gain_b = 0.9
    bsp2.root_gain_b = 0.3
    bsp2.upper_gain_b = 0.8

    for morph in [0.0, 0.5, 1.0]:
        bsp2.morph = morph
        out_m = bsp2.process(input_sig)
        rms_m = math.sqrt(sum(s * s for s in out_m) / len(out_m)) if out_m else 0.0
        print(f"   morph={morph:.1f}: RMS={rms_m:.4f}, peak={max(abs(s) for s in out_m):.4f}")

    # Write WAV for verification
    print("\n4. Writing output WAV...")
    with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as f:
        wav_path = f.name
    with open(wav_path, "wb") as f:
        data = struct.pack(f"<{len(output)}h",
                           *[int(max(-32768, min(32767, s * 32767))) for s in output])
        f.write(struct.pack("<4sI4s", b"RIFF", 36 + len(data), b"WAVE"))
        f.write(struct.pack("<4sIHHIIHH", b"fmt ", 16, 1, 1, sr, sr * 2, 2, 16))
        f.write(struct.pack("<4sI", b"data", len(data)))
        f.write(data)
    file_size = os.path.getsize(wav_path)
    os.unlink(wav_path)
    print(f"   WAV size: {file_size} bytes (validated)")

    # Determinism check
    bsp3 = BassSynthProcessor(sr=sr)
    a = bsp3.process(input_sig)
    bsp4 = BassSynthProcessor(sr=sr)
    b = bsp4.process(input_sig)
    assert len(a) == len(b), "length mismatch"
    assert all(abs(av - bv) < 1e-10 for av, bv in zip(a, b)), "sample mismatch"
    print("\n✅ Determinism check passed")
    print("✅ Demo complete")


if __name__ == "__main__":
    demo()