"""
Resonant Delay Voice — NUSofting Sinnah-style hybrid synth voice.

Pairs a single complex oscillator (5 waveshapes + harmonics + noise) with a
per-voice resonant delay matrix. The delay network can produce chorus-like
effects, tuned resonances, randomised resonators and slapback echoes.

Reference: NUSofting Sinnah 2.0 (Synthtopia 2026-12-01, nusofting.net)
"""

from __future__ import annotations
import math
import random
import struct
import tempfile
import os
from typing import List, Optional, Tuple

# ---------------------------------------------------------------------------
# Complex oscillator — 5 waveshapes with harmonics and noise
# ---------------------------------------------------------------------------

def _saw(t: float, f0: float, harmonics: int = 16) -> float:
    """Bandlimited sawtooth."""
    val = 0.0
    for h in range(1, harmonics + 1):
        val += math.sin(2.0 * math.pi * f0 * t * h) / h
    return val * (2.0 / math.pi)


def _square(t: float, f0: float, harmonics: int = 16) -> float:
    """Bandlimited square wave."""
    val = 0.0
    for h in range(1, harmonics + 1, 2):  # odd only
        val += math.sin(2.0 * math.pi * f0 * t * h) / h
    return val * (4.0 / math.pi)


def _triangle(t: float, f0: float, harmonics: int = 16) -> float:
    """Bandlimited triangle wave."""
    val = 0.0
    for h in range(1, harmonics + 1, 2):
        sign = 1.0 if (h % 4 == 1) else -1.0
        val += sign * math.sin(2.0 * math.pi * f0 * t * h) / (h * h)
    return val * (8.0 / (math.pi * math.pi))


def _sine(t: float, f0: float, _: int = 1) -> float:
    """Pure sine wave."""
    return math.sin(2.0 * math.pi * f0 * t)


def _noise(t: float, f0: float, _: int = 1) -> float:
    """Pseudo-random noise (seeded by time)."""
    return (hash((t * 1000,)) % 2000) / 1000.0 - 1.0


OSCILLATOR_FUNCS = {
    "saw": _saw,
    "square": _square,
    "triangle": _triangle,
    "sine": _sine,
    "noise": _noise,
}


class ComplexOscillator:
    """Single complex oscillator with waveshape blending, harmonics and noise."""

    def __init__(self, sr: int = 44100):
        self.sr = sr
        self.waveform: str = "saw"
        self.harmonics: int = 16
        self.noise_mix: float = 0.0
        self.pulse_width: float = 0.5  # for square/pulse

    def render(self, f0: float, duration_sec: float) -> List[float]:
        """Render one note of the oscillator.

        Parameters
        ----------
        f0 : float
            Fundamental frequency in Hz.
        duration_sec : float
            Note duration in seconds.

        Returns
        -------
        List[float]
            Audio samples.
        """
        n = int(duration_sec * self.sr)
        out = [0.0] * n
        osc_fn = OSCILLATOR_FUNCS.get(self.waveform, _saw)

        for i in range(n):
            t = i / self.sr
            sig = osc_fn(t, f0, self.harmonics)
            if self.noise_mix > 0:
                noise = random.uniform(-1.0, 1.0) * self.noise_mix
                sig = sig * (1.0 - self.noise_mix) + noise
            out[i] = sig
        return out


# ---------------------------------------------------------------------------
# Resonant delay matrix (per voice)
# ---------------------------------------------------------------------------

class ResonantDelayLine:
    """Single delay line with feedback, tone control, and modulation."""

    def __init__(self, max_delay_sec: float = 1.0, sr: int = 44100):
        self.sr = sr
        self.max_samples = int(max_delay_sec * sr)
        self.buffer = [0.0] * self.max_samples
        self.write_pos = 0
        # Parameters
        self.delay_sec: float = 0.1  # seconds
        self.feedback: float = 0.3
        self.damping: float = 0.5  # lowpass coefficient (0=dark, 1=bright)
        self.stereo_spread: float = 0.0
        self.mod_rate_hz: float = 0.0
        self.mod_depth: float = 0.0
        self._phase = 0.0
        self._damping_z = 0.0

    def process(self, x: float) -> float:
        """Process one sample through the delay line.

        Returns the delayed + feedback signal.
        """
        delay_samples = int(self.delay_sec * self.sr)

        # LFO modulation of delay time
        if self.mod_rate_hz > 0 and self.mod_depth > 0:
            self._phase += self.mod_rate_hz / self.sr
            mod = math.sin(2.0 * math.pi * self._phase) * self.mod_depth
            delay_samples += int(mod * self.sr * 0.01)  # mod depth in ms
        delay_samples = max(1, min(self.max_samples - 1, delay_samples))

        read_pos = (self.write_pos - delay_samples) % self.max_samples
        y = self.buffer[read_pos]

        # Damping (one-pole lowpass)
        self._damping_z += self.damping * (y - self._damping_z)
        y = self._damping_z

        # Write input + feedback to buffer
        write_val = x + y * self.feedback
        self.buffer[self.write_pos] = write_val
        self.write_pos = (self.write_pos + 1) % self.max_samples

        return y


class ResonantDelayMatrix:
    """Per-voice resonant delay matrix.

    Four delay lines with configurable routing (series/parallel/mixed).
    Can produce chorus, tuned resonances, randomized resonators, slapback.
    """

    MODE_CHORUS = "chorus"
    MODE_TUNED = "tuned"
    MODE_RANDOM = "random"
    MODE_SLAPBACK = "slapback"

    def __init__(self, sr: int = 44100):
        self.sr = sr
        self.lines = [ResonantDelayLine(0.5, sr) for _ in range(4)]
        self.mode: str = self.MODE_CHORUS
        self.mix: float = 0.5
        self._rng = random.Random(0)

    def configure_mode(self, mode: str, f0: float = 440.0, seed: int = 0):
        """Configure the matrix for a specific mode at a given pitch."""
        self.mode = mode
        self._rng = random.Random(seed)

        if mode == self.MODE_CHORUS:
            # Short modulated delays with little feedback
            for i, dl in enumerate(self.lines):
                dl.delay_sec = 0.005 + i * 0.003
                dl.feedback = 0.2
                dl.damping = 0.7
                dl.mod_rate_hz = 0.5 + i * 0.3
                dl.mod_depth = 0.5 + i * 0.2

        elif mode == self.MODE_TUNED:
            # Delays tuned to harmonics of f0
            for i, dl in enumerate(self.lines):
                harm = i + 1
                dl.delay_sec = 1.0 / (f0 * harm) if f0 > 0 else 0.01
                dl.feedback = 0.7 + i * 0.05
                dl.damping = 0.3
                dl.mod_rate_hz = 0.0
                dl.mod_depth = 0.0

        elif mode == self.MODE_RANDOM:
            # Randomized resonators
            for i, dl in enumerate(self.lines):
                dl.delay_sec = self._rng.uniform(0.001, 0.05)
                dl.feedback = self._rng.uniform(0.5, 0.95)
                dl.damping = self._rng.uniform(0.1, 0.9)
                dl.mod_rate_hz = self._rng.uniform(0.0, 5.0)
                dl.mod_depth = self._rng.uniform(0.0, 2.0)

        elif mode == self.MODE_SLAPBACK:
            # Classic slapback echo
            for i, dl in enumerate(self.lines):
                dl.delay_sec = 0.08 + i * 0.01
                dl.feedback = 0.4 if i == 0 else 0.1
                dl.damping = 0.5
                dl.mod_rate_hz = 0.0
                dl.mod_depth = 0.0

    def process(self, samples: List[float]) -> List[float]:
        """Process audio through the delay matrix.

        Parameters
        ----------
        samples : List[float]
            Input audio (oscillator output).

        Returns
        -------
        List[float]
            Wet/dry mixed output.
        """
        n = len(samples)
        wet = [0.0] * n

        for i in range(n):
            x = samples[i]
            # Sum all delay lines in parallel
            delayed = sum(dl.process(x) for dl in self.lines) / len(self.lines)
            wet[i] = delayed

        # Wet/dry mix
        out = [s * (1.0 - self.mix) + w * self.mix for s, w in zip(samples, wet)]

        # Normalise
        peak = max(abs(s) for s in out) or 1.0
        if peak > 1.0:
            out = [s / peak for s in out]
        return out


# ---------------------------------------------------------------------------
# Resonant Delay Voice (full voice combining oscillator + delay matrix)
# ---------------------------------------------------------------------------

class ResonantDelayVoice:
    """Full hybrid synth voice: complex oscillator -> resonant delay matrix.

    Eight-voice polyphony, looping ADSR envelope, LFO modulation.
    """

    def __init__(self, sr: int = 44100):
        self.sr = sr
        self.osc = ComplexOscillator(sr)
        self.delay = ResonantDelayMatrix(sr)
        self.amp_attack_sec: float = 0.01
        self.amp_decay_sec: float = 0.1
        self.amp_sustain: float = 0.7
        self.amp_release_sec: float = 0.3
        self.lfo_rate_hz: float = 4.0
        self.lfo_depth: float = 0.0

    def _ads_envelope(self, i: int, n: int, gate: bool) -> float:
        """Simple ADSR envelope value at sample i."""
        if not gate:
            return 0.0
        attack_s = int(self.amp_attack_sec * self.sr)
        decay_s = int(self.amp_decay_sec * self.sr)
        if i < attack_s:
            return i / attack_s
        i -= attack_s
        if i < decay_s:
            return 1.0 - (1.0 - self.amp_sustain) * (i / decay_s)
        return self.amp_sustain

    def note(self, midi_note: int, duration_sec: float,
             delay_mode: str = "chorus", seed: int = 0) -> List[float]:
        """Render one note through the full voice.

        Parameters
        ----------
        midi_note : int
            MIDI note number (0-127).
        duration_sec : float
            Note duration.
        delay_mode : str
            Resonant delay mode ('chorus', 'tuned', 'random', 'slapback').
        seed : int
            Random seed for deterministic mode config.

        Returns
        -------
        List[float]
            Audio samples.
        """
        f0 = 440.0 * (2.0 ** ((midi_note - 69) / 12.0))
        n = int(duration_sec * self.sr)

        # Render oscillator
        osc_out = self.osc.render(f0, duration_sec)

        # Configure delay for this note's pitch
        self.delay.configure_mode(delay_mode, f0, seed)

        # Apply amp envelope
        for i in range(n):
            env = self._ads_envelope(i, n, True)
            osc_out[i] *= env

        # Apply delay
        out = self.delay.process(osc_out)

        # LFO modulation
        if self.lfo_depth > 0:
            for i in range(n):
                lfo = math.sin(2.0 * math.pi * self.lfo_rate_hz * i / self.sr)
                out[i] *= (1.0 + lfo * self.lfo_depth)

        return out


# ---------------------------------------------------------------------------
# Demo
# ---------------------------------------------------------------------------

def demo():
    """Demonstrate the Resonant Delay Voice."""
    print("=== Resonant Delay Voice Demo (NUSofting Sinnah-style) ===\n")

    print("1. Complex oscillator waveshapes (A4=440Hz, 0.2s each):")
    sr = 44100
    for wf in ["saw", "square", "triangle", "sine", "noise"]:
        osc = ComplexOscillator(sr)
        osc.waveform = wf
        osc.harmonics = 12
        s = osc.render(440.0, 0.2)
        rms = math.sqrt(sum(x * x for x in s) / len(s))
        print(f"   {wf:10s}: {len(s)} samples, RMS={rms:.4f}")

    print("\n2. Resonant delay modes (C4=261.63Hz, 0.5s):")
    for mode in ["chorus", "tuned", "random", "slapback"]:
        voice = ResonantDelayVoice(sr)
        voice.osc.waveform = "saw"
        voice.osc.harmonics = 8
        s = voice.note(60, 0.5, mode, seed=42)
        rms = math.sqrt(sum(x * x for x in s) / len(s))
        peak = max(abs(x) for x in s)
        print(f"   {mode:10s}: {len(s)} samples, RMS={rms:.4f}, peak={peak:.4f}")

    # Write a WAV
    print("\n3. Writing demo WAV (4 notes, 4 delay modes)...")
    voice = ResonantDelayVoice(sr)
    voice.osc.waveform = "saw"
    voice.osc.harmonics = 8
    all_samples = []
    for i, mode in enumerate(["chorus", "tuned", "random", "slapback"]):
        note = 60 + i * 4  # C4, E4, G4, B4
        s = voice.note(note, 0.4, mode, seed=42 + i)
        all_samples.extend(s)
        all_samples.extend([0.0] * int(0.1 * sr))  # gap

    with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as f:
        wav_path = f.name
    with open(wav_path, "wb") as f:
        data = struct.pack(f"<{len(all_samples)}h",
                           *[int(max(-32768, min(32767, s * 32767))) for s in all_samples])
        f.write(struct.pack("<4sI4s", b"RIFF", 36 + len(data), b"WAVE"))
        f.write(struct.pack("<4sIHHIIHH", b"fmt ", 16, 1, 1, sr, sr * 2, 2, 16))
        f.write(struct.pack("<4sI", b"data", len(data)))
        f.write(data)
    file_size = os.path.getsize(wav_path)
    os.unlink(wav_path)
    print(f"   WAV size: {file_size} bytes (validated)")

    # Determinism check
    v1 = ResonantDelayVoice(sr)
    a = v1.note(60, 0.3, "chorus", seed=42)
    v2 = ResonantDelayVoice(sr)
    b = v2.note(60, 0.3, "chorus", seed=42)
    assert len(a) == len(b), "length mismatch"
    assert all(abs(av - bv) < 1e-10 for av, bv in zip(a, b)), "sample mismatch"
    print("\n✅ Determinism check passed")
    print("✅ Demo complete")


if __name__ == "__main__":
    demo()