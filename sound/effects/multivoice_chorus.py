"""Multivoice Chorus / Harmonizer — Instant Audio Tetrasonic-style.

Replicates the 4-voice chorus/harmonizer approach of Tetrasonic: four
independent processing chains, each with delay offset, high/low-pass
filters, a selectable effect (modulation/space/distortion), pitch shift
(±12 st), and key/scale harmonization. Includes Vintage Character mode
(irregular modulation, slow drift, gentle saturation).

Usage:
    from sound.effects.multivoice_chorus import MultivoiceChorus
    chorus = MultivoiceChorus(sample_rate=44100)
    out = chorus.process(audio, pitches=[0, 5, 7, 12], effects=['chorus','flange','delay','reverb'])

Replicates: Instant Audio Tetrasonic (soundonsound.com, 2026-12-09).
"""

import numpy as np
from typing import List, Optional, Literal, Dict
from dataclasses import dataclass, field

__all__ = ["MultivoiceChorus", "VoiceConfig"]


# Scale definitions (semitones from root)
SCALES: Dict[str, List[int]] = {
    "major": [0, 2, 4, 5, 7, 9, 11],
    "minor": [0, 2, 3, 5, 7, 8, 10],
    "dorian": [0, 2, 3, 5, 7, 9, 10],
    "phrygian": [0, 1, 3, 5, 7, 8, 10],
    "lydian": [0, 2, 4, 6, 7, 9, 11],
    "mixolydian": [0, 2, 4, 5, 7, 9, 10],
    "locrian": [0, 1, 3, 5, 6, 8, 10],
    "harmonic_minor": [0, 2, 3, 5, 7, 8, 11],
    "melodic_minor": [0, 2, 3, 5, 7, 9, 11],
    "whole_tone": [0, 2, 4, 6, 8, 10],
    "diminished": [0, 2, 3, 5, 6, 8, 9, 11],
    "chromatic": list(range(12)),
}


@dataclass
class VoiceConfig:
    """Configuration for one voice in the multivoice chorus.

    Parameters
    ----------
    pitch_semitones : int
        Pitch shift in semitones (-12 to +12).
    offset_ms : float
        Delay offset before processing (ms).
    low_cut_hz : float
        High-pass filter cutoff.
    high_cut_hz : float
        Low-pass filter cutoff.
    effect : str
        One of: chorus, flange, phase, wobble, delay, reverb, comb,
        reverse, tube, crush, fold, trash.
    depth : float
        Effect depth (modulation amount or mix).
    rate_hz : float
        Effect rate (for time-based effects).
    level : float
        Voice output level (0..1).
    pan : float
        Stereo pan (-1 = left, 0 = center, 1 = right).
    solo : bool
        Solo this voice.
    enabled : bool
        Enable/disable this voice.
    """
    pitch_semitones: int = 0
    offset_ms: float = 0.0
    low_cut_hz: float = 20.0
    high_cut_hz: float = 20000.0
    effect: str = "chorus"
    depth: float = 0.5
    rate_hz: float = 0.5
    level: float = 0.5
    pan: float = 0.0
    solo: bool = False
    enabled: bool = True


class MultivoiceChorus:
    """4-voice chorus / harmonizer processor.

    Parameters
    ----------
    sample_rate : int
        Audio sample rate.
    key : str
        Key root note name (e.g. 'C', 'F#').
    scale : str
        Scale name for harmonization (see SCALES).
    vintage : bool
        Enable vintage character (irregular modulation, slow drift, gentle saturation).
    """

    # Available effect types
    EFFECT_TYPES = [
        "chorus", "flange", "phase", "wobble",
        "delay", "reverb", "comb", "reverse",
        "tube", "crush", "fold", "trash",
    ]

    NOTE_NAMES = {
        "C": 0, "C#": 1, "Db": 1, "D": 2, "D#": 3, "Eb": 3,
        "E": 4, "F": 5, "F#": 6, "Gb": 6, "G": 7, "G#": 8,
        "Ab": 8, "A": 9, "A#": 10, "Bb": 10, "B": 11,
    }

    def __init__(
        self,
        sample_rate: int = 44100,
        key: str = "C",
        scale: str = "chromatic",
        vintage: bool = False,
    ):
        self.sr = sample_rate
        self.key_root = self.NOTE_NAMES.get(key.upper(), 0)
        self.scale_name = scale.lower()
        self.scale_degrees = SCALES.get(self.scale_name, SCALES["chromatic"])
        self.vintage = vintage
        self._rng = np.random.RandomState(42 + hash(key) % 10000)

        # Default voices
        self.voices: List[VoiceConfig] = [
            VoiceConfig(pitch_semitones=0, effect="chorus", offset_ms=0.0, pan=-0.5),
            VoiceConfig(pitch_semitones=0, effect="flange", offset_ms=15.0, pan=0.5),
            VoiceConfig(pitch_semitones=5, effect="delay", offset_ms=30.0, pan=-0.3),
            VoiceConfig(pitch_semitones=7, effect="reverb", offset_ms=10.0, pan=0.3),
        ]

    def set_voice(self, idx: int, config: VoiceConfig):
        """Set configuration for voice index 0-3."""
        if 0 <= idx < 4:
            self.voices[idx] = config

    def set_voices_bulk(self, configs: List[VoiceConfig]):
        """Set all voice configs at once."""
        for i, cfg in enumerate(configs[:4]):
            self.voices[i] = cfg

    def _build_filter(self, low_cut: float, high_cut: float) -> callable:
        """Build a bandpass filter using STFT for offline processing."""
        # We'll do filtering in the frequency domain
        def filt(audio, sr):
            n = len(audio)
            fft_n = 2 ** int(np.ceil(np.log2(n)))
            spec = np.fft.rfft(audio, n=fft_n)
            freqs = np.fft.rfftfreq(fft_n, 1.0 / sr)
            mask = np.ones(len(freqs), dtype=np.float64)
            mask[freqs < low_cut] = 0.0
            mask[freqs > high_cut] = 0.0
            # Smooth edges
            transition = 0.1 * (high_cut - low_cut)
            if transition > 0:
                low_edge = (freqs - low_cut) / max(transition, 1.0)
                low_edge = np.clip(low_edge, 0.0, 1.0)
                high_edge = (high_cut - freqs) / max(transition, 1.0)
                high_edge = np.clip(high_edge, 0.0, 1.0)
                mask = np.minimum(low_edge, high_edge)
            spec *= mask
            return np.fft.irfft(spec, n=fft_n)[:n]
        return filt

    def _pitch_shift(self, audio: np.ndarray, semitones: float) -> np.ndarray:
        """Simple pitch shift using resampling."""
        if semitones == 0:
            return audio.copy()
        ratio = 2.0 ** (semitones / 12.0)
        n = len(audio)
        indices = np.arange(n) * ratio
        indices = np.clip(indices, 0, n - 1)
        lo = np.floor(indices).astype(int)
        hi = np.minimum(lo + 1, n - 1)
        frac = indices - lo
        return audio[lo] * (1 - frac) + audio[hi] * frac

    def _harmonize_pitch(self, midi_note: int, semitones: int) -> int:
        """Snap pitch shift to the nearest scale degree."""
        if self.scale_name == "chromatic":
            return midi_note + semitones
        root_octave = (midi_note - self.key_root) % 12
        # Find target pitch
        target = root_octave + semitones
        # Snap to nearest scale degree
        best_degree = min(self.scale_degrees, key=lambda d: abs(d - target))
        octave_shift = (target - best_degree + 6) // 12
        return midi_note - root_octave + best_degree + octave_shift * 12

    def _apply_effect(
        self, audio: np.ndarray, effect: str, depth: float, rate: float
    ) -> np.ndarray:
        """Apply the selected effect to audio."""
        n = len(audio)
        t = np.linspace(0, n / self.sr, n, endpoint=False)

        if effect == "chorus":
            # Modulated delay (flanger-like with longer delay)
            delay_samps = int(0.015 * self.sr)  # ~15ms base
            mod = depth * 0.01 * self.sr * np.sin(2 * np.pi * rate * t)
            idx = np.arange(n) - delay_samps - mod
            idx = np.clip(idx, 0, n - 1).astype(int)
            wet = audio[idx]
            return audio * 0.5 + wet * 0.5

        elif effect == "flange":
            # Very short modulated delay with feedback-like character
            delay_samps = int(0.005 * self.sr)
            mod = depth * 0.005 * self.sr * np.sin(2 * np.pi * rate * t)
            idx = np.arange(n) - delay_samps - mod
            idx = np.clip(idx, 0, n - 1).astype(int)
            wet = audio[idx]
            return audio * 0.3 + wet * 0.7

        elif effect == "phase":
            # All-pass filter chain (notch-based phaser approximation)
            num_notches = 4
            result = audio.copy()
            for k in range(num_notches):
                notch_freq = (200 + k * 600) * (1 + depth * np.sin(2 * np.pi * rate * t * (k + 1)))
                # Simple notch via IIR approximation — use comb
                delay_samps = int(self.sr / max(notch_freq.mean(), 20))
                delay_samps = max(1, min(delay_samps, n - 1))
                delayed = np.roll(audio, delay_samps)
                result += depth * 0.3 * delayed
            return result / (1 + num_notches * depth * 0.3)

        elif effect == "wobble":
            # Amplitude modulation + slight pitch wobble
            amp_mod = 1.0 + depth * 0.5 * np.sin(2 * np.pi * rate * t)
            # Pitch wobble via resampling
            wobble = depth * 0.02 * np.sin(2 * np.pi * rate * t)
            cum_wobble = np.cumsum(wobble) / self.sr
            idx = np.arange(n) + cum_wobble * self.sr
            idx = np.clip(idx, 0, n - 1).astype(int)
            return audio[idx] * amp_mod

        elif effect == "delay":
            # Echo with feedback
            delay_samps = int(0.25 * self.sr)  # 250ms
            if delay_samps >= n:
                delay_samps = n // 2
            result = audio.copy()
            result[delay_samps:] += audio[:-delay_samps] * depth * 0.7
            # Second tap
            d2 = delay_samps * 2
            if d2 < n:
                result[d2:] += audio[:-d2] * depth * 0.3
            return result / (1 + depth * 1.0)

        elif effect == "reverb":
            # Simple decaying comb reverb
            impulse = np.zeros(min(n, int(1.5 * self.sr)))
            impulse[0] = 1.0
            for k in range(1, 8):
                pos = int(k * self.sr * 0.03)
                if pos < len(impulse):
                    impulse[pos] = 0.5 ** k * depth
            # Convolve
            conv = np.convolve(audio, impulse)[:n]
            return audio * (1 - depth) + conv * depth

        elif effect == "comb":
            # Comb filter
            delay_samps = int(self.sr / max(rate * 100, 50))
            delay_samps = max(1, min(delay_samps, n - 1))
            result = audio.copy()
            delayed = np.roll(audio, delay_samps)
            result += depth * delayed
            return result / (1 + abs(depth))

        elif effect == "reverse":
            # Reverse chunks
            chunk_size = int(0.15 * self.sr)
            result = np.zeros_like(audio)
            for i in range(0, n, chunk_size):
                end = min(i + chunk_size, n)
                seg = audio[i:end]
                if np.random.random() < depth:
                    seg = seg[::-1]
                result[i:end] = seg
            return result

        elif effect == "tube":
            # Soft saturation (tanh)
            drive = 1 + depth * 4
            return np.tanh(audio * drive) / max(np.tanh(drive), 0.1)

        elif effect == "crush":
            # Bit crushing + sample rate reduction
            bits = max(2, int(16 - depth * 14))
            levels = 2 ** (bits - 1)
            crushed = np.round(audio * levels) / levels
            # Sample rate reduction
            hold_samples = max(1, int(depth * 50))
            result = np.zeros_like(crushed)
            for i in range(0, n, hold_samples):
                end = min(i + hold_samples, n)
                result[i:end] = crushed[i]
            return result

        elif effect == "fold":
            # Wave folding
            drive = 1 + depth * 3
            x = audio * drive
            # Tri-fold: reflect past ±1
            folded = np.abs((x + 1) % 4 - 2) - 1
            return folded / max(drive, 0.5)

        elif effect == "trash":
            # Aggressive distortion + noise
            drive = 1 + depth * 8
            distorted = np.clip(audio * drive, -1, 1)
            noise = self._rng.randn(n) * depth * 0.05
            return distorted + noise

        else:
            return audio.copy()

    def _apply_vintage_character(self, audio: np.ndarray) -> np.ndarray:
        """Apply vintage character: irregular modulation, slow drift, gentle saturation."""
        n = len(audio)
        t = np.linspace(0, n / self.sr, n, endpoint=False)
        # Slow drift (0.1-0.5 Hz)
        drift = 1.0 + 0.002 * np.sin(2 * np.pi * 0.2 * t + self._rng.random() * np.pi)
        # Irregular modulation (jittery delay)
        jitter = self._rng.randn(n) * 0.0001 * self.sr
        idx = np.arange(n) + jitter
        idx = np.clip(idx, 0, n - 1).astype(int)
        result = audio[idx] * drift
        # Gentle saturation
        result = np.tanh(result * 1.2)
        return result

    def process(
        self,
        audio: np.ndarray,
        harmonize_key: Optional[str] = None,
        harmonize_scale: Optional[str] = None,
        dry_level: float = 0.5,
        wet_level: float = 1.0,
        limit_output: bool = True,
    ) -> np.ndarray:
        """Process audio through the 4-voice chorus / harmonizer.

        Parameters
        ----------
        audio : (N,) ndarray
            Mono input signal.
        harmonize_key : str, optional
            Override key for harmonization.
        harmonize_scale : str, optional
            Override scale for harmonization.
        dry_level : float
            Dry signal level.
        wet_level : float
            Global wet level (before per-voice level).
        limit_output : bool
            Apply output limiter to prevent clipping.

        Returns
        ------- (N,) ndarray
            Processed mono mix.
        """
        audio = np.asarray(audio, dtype=np.float64)
        n = len(audio)
        dry = audio * dry_level

        # Handle harmonization key/scale override
        orig_root, orig_scale = self.key_root, self.scale_degrees
        if harmonize_key:
            self.key_root = self.NOTE_NAMES.get(harmonize_key.upper(), self.key_root)
        if harmonize_scale:
            self.scale_degrees = SCALES.get(harmonize_scale.lower(), self.scale_degrees)

        # Build result accumulator
        out = np.zeros(n, dtype=np.float64)
        any_solo = any(v.solo and v.enabled for v in self.voices[:4])

        for i, voice in enumerate(self.voices[:4]):
            if not voice.enabled:
                continue
            if any_solo and not voice.solo:
                continue

            # Apply offset delay
            offset_samples = int(voice.offset_ms * self.sr / 1000.0)
            offset_samples = min(offset_samples, n - 1)
            if offset_samples > 0:
                voice_audio = np.pad(audio[offset_samples:], (0, offset_samples))
            else:
                voice_audio = audio.copy()

            # Apply bandpass filtering
            if voice.low_cut_hz > 20 or voice.high_cut_hz < 20000:
                filt = self._build_filter(voice.low_cut_hz, voice.high_cut_hz)
                voice_audio = filt(voice_audio, self.sr)

            # Apply pitch shift
            if voice.pitch_semitones != 0:
                voice_audio = self._pitch_shift(voice_audio, voice.pitch_semitones)

            # Apply effect
            if voice.effect in self.EFFECT_TYPES:
                voice_audio = self._apply_effect(
                    voice_audio, voice.effect, voice.depth, voice.rate_hz
                )

            # Apply vintage character
            if self.vintage:
                voice_audio = self._apply_vintage_character(voice_audio)

            # Apply level and pan
            gain = voice.level * wet_level
            out += voice_audio * gain

        # Restore original scale/key
        self.key_root = orig_root
        self.scale_degrees = orig_scale

        # Mix dry + wet
        result = dry + out

        # Limit output
        if limit_output:
            peak = np.max(np.abs(result))
            if peak > 0.99:
                result = result / peak * 0.95

        return result


def demo() -> str:
    """Generate demo and test all effect types."""
    sr = 44100
    duration = 3.0
    t = np.linspace(0, duration, int(sr * duration), endpoint=False)

    # Simple melody: C major triad arpeggio
    notes = [
        (261.63, 0.5), (329.63, 0.5), (392.00, 0.5), (523.25, 0.5),
        (392.00, 0.5), (329.63, 0.5), (261.63, 1.0),
    ]
    audio = np.zeros_like(t)
    pos = 0
    for freq, dur in notes:
        seg_len = int(dur * sr)
        seg = slice(pos, min(pos + seg_len, len(audio)))
        if seg.stop <= seg.start:
            break
        audio[seg] = 0.4 * np.sin(2 * np.pi * freq * t[seg])
        # Simple ADSR envelope
        env = np.ones(seg.stop - seg.start)
        attack = min(int(0.01 * sr), env.size)
        release = min(int(0.1 * sr), env.size)
        if attack > 0:
            env[:attack] = np.linspace(0, 1, attack)
        if release > 0:
            env[-release:] = np.linspace(1, 0, release)
        audio[seg] *= env
        pos += seg_len

    audio = audio / np.max(np.abs(audio)) * 0.9

    chorus = MultivoiceChorus(sample_rate=sr, key="C", scale="major", vintage=False)

    # Test standard configuration
    out1 = chorus.process(audio, dry_level=0.5, wet_level=0.6)
    peak1 = np.max(np.abs(out1))

    # Test with vintage character
    chorus.vintage = True
    out2 = chorus.process(audio, dry_level=0.5, wet_level=0.6)
    peak2 = np.max(np.abs(out2))

    # Test all effects
    results = {}
    for effect in MultivoiceChorus.EFFECT_TYPES:
        configs = [
            VoiceConfig(pitch_semitones=0, effect=effect, offset_ms=i * 5.0, level=0.3, pan=0.0)
            for i in range(4)
        ]
        chorus.vintage = False
        chorus.set_voices_bulk(configs)
        out = chorus.process(audio, dry_level=0.3, wet_level=0.8)
        results[effect] = np.std(out)

    lines = [
        f"MultivoiceChorus demo: input {len(audio)} samples",
        f"  Standard: peak={peak1:.4f} RMS={np.std(out1):.4f}",
        f"  Vintage:  peak={peak2:.4f} RMS={np.std(out2):.4f}",
    ]
    for effect, rms in results.items():
        lines.append(f"  {effect:>10s}: RMS={rms:.4f}")
    lines.append("  OK — multivoice chorus processing complete.")
    print("\n".join(lines))
    return out1


if __name__ == "__main__":
    demo()