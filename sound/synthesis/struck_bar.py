"""Physically modeled struck-bar / chime instrument.

VirtualRobot Chime-style: a struck-bar physical model using modal synthesis.
Mode frequencies follow a free-free bar's inharmonic series:
    f_n ∝ m_n²  where m = [4.730, 7.853, 10.996, 14.137, 17.279, ...]

Material character controls the damping/amplitude profile across modes.
Decay, detune, and material are exposed as the main controls.

Usage:
    chime = StruckBar(sample_rate=44100)
    audio = chime.render(frequency=440.0, duration=2.0, material='metal')
"""

import numpy as np
from typing import Optional

__all__ = ['StruckBar', 'MATERIALS', 'demo']

# Free-free bar mode roots: cos(m)*cosh(m) = 1
BAR_ROOTS = np.array([4.73004074, 7.85320462, 10.9956078, 14.1371655,
                      17.2787597, 20.4203522, 23.5619449, 26.7035376,
                      29.8451302, 32.9867229, 36.1283155, 39.2699082])

# Frequency ratios relative to fundamental
BAR_RATIOS = (BAR_ROOTS / BAR_ROOTS[0]) ** 2

MATERIALS = {
    'metal': {
        'amp_profile': [1.0, 0.85, 0.70, 0.55, 0.40, 0.30, 0.20, 0.15, 0.10, 0.08, 0.05, 0.03],
        'decay_profile': [5.0, 6.0, 7.0, 8.0, 9.0, 10.0, 11.0, 12.0, 13.0, 14.0, 15.0, 16.0],
        'name': 'Metal (glockenspiel/bell-like)'
    },
    'wood': {
        'amp_profile': [1.0, 0.60, 0.35, 0.20, 0.10, 0.05, 0.02, 0.01, 0.005, 0.002, 0.001, 0.0005],
        'decay_profile': [3.0, 4.0, 5.0, 6.0, 7.0, 8.0, 9.0, 10.0, 11.0, 12.0, 13.0, 14.0],
        'name': 'Wood (marimba/xylophone-like)'
    },
    'glass': {
        'amp_profile': [1.0, 0.90, 0.80, 0.70, 0.60, 0.50, 0.40, 0.30, 0.20, 0.15, 0.10, 0.08],
        'decay_profile': [6.0, 7.0, 8.0, 9.0, 10.0, 11.0, 12.0, 13.0, 14.0, 15.0, 16.0, 17.0],
        'name': 'Glass (crystalline/brittle)'
    },
    'synthetic': {
        'amp_profile': [1.0, 0.75, 0.60, 0.45, 0.35, 0.25, 0.20, 0.15, 0.12, 0.10, 0.08, 0.06],
        'decay_profile': [4.0, 5.0, 6.0, 7.0, 8.0, 9.0, 10.0, 11.0, 12.0, 13.0, 14.0, 15.0],
        'name': 'Synthetic (adjustable blend)'
    }
}


class StruckBar:
    """Physically modeled struck-bar / chime instrument using modal synthesis.

    Each mode is a damped sinusoid at the bar's inharmonic frequency series.
    Material character, decay rate, and detune are the main controls.
    """

    def __init__(self, sample_rate: int = 44100):
        self.sr = sample_rate

    def render(self, frequency: float = 440.0, duration: float = 2.0,
               material: str = 'metal', decay: float = 5.0,
               detune: float = 0.0, velocity: float = 1.0,
               num_modes: int = 12) -> np.ndarray:
        """Render a struck-bar/chime sound.

        Args:
            frequency: Fundamental frequency in Hz.
            duration: Output duration in seconds.
            material: One of 'metal', 'wood', 'glass', 'synthetic'.
            decay: Overall decay rate multiplier (higher = faster decay).
            detune: Random detune spread per mode in cents (0 = none).
            velocity: Strike velocity (0-1, affects overall amplitude).
            num_modes: Number of modes to use (max 12).

        Returns:
            Mono audio array of shape (n_samples,).
        """
        if material not in MATERIALS:
            raise ValueError(f"Unknown material: {material}. Options: {list(MATERIALS)}")

        mat = MATERIALS[material]
        n = min(num_modes, len(BAR_RATIOS))
        n_samples = int(duration * self.sr)
        t = np.arange(n_samples) / self.sr

        output = np.zeros(n_samples)
        amp_scale = np.clip(velocity, 0.0, 1.0)

        # Deterministic RNG seeded by frequency for reproducibility
        rng = np.random.RandomState(int(frequency * 1000) % 2**31)

        for i in range(n):
            mode_freq = frequency * BAR_RATIOS[i]
            if detune > 0:
                cents = rng.uniform(-detune, detune)
                mode_freq *= 2.0 ** (cents / 1200.0)

            amp = mat['amp_profile'][i] * amp_scale
            mode_decay = mat['decay_profile'][i] * decay

            # Damped sinusoid
            envelope = np.exp(-mode_decay * t)
            oscillation = np.sin(2 * np.pi * mode_freq * t
                                 + rng.uniform(0, 2 * np.pi))
            output += amp * envelope * oscillation

        # Normalise
        peak = np.max(np.abs(output))
        if peak > 0:
            output /= peak

        return output


def demo():
    """Run a demonstration of StruckBar with all materials across 4 notes."""
    import os
    from pathlib import Path

    sr = 22050
    chime = StruckBar(sample_rate=sr)

    print("StruckBar Demo — Physically Modeled Chime/Struck-Bar")
    print("=" * 50)

    notes = [261.63, 329.63, 392.00, 523.25]  # C4, E4, G4, C5

    for mat_name in ['metal', 'wood', 'glass', 'synthetic']:
        print(f"\nMaterial: {MATERIALS[mat_name]['name']}")
        for freq in notes:
            audio = chime.render(frequency=freq, duration=1.5,
                                 material=mat_name, decay=4.0, detune=5.0)
            peak = np.max(np.abs(audio))
            rms = np.sqrt(np.mean(audio**2))
            print(f"  Note {freq:.1f} Hz: {len(audio)} samples, "
                  f"peak={peak:.4f}, RMS={rms:.4f}")

    # Save demo WAV
    out_dir = Path('/opt/data/repos/musicom/output')
    out_dir.mkdir(exist_ok=True)

    all_audio = []
    for mat_name in ['metal', 'wood', 'glass', 'synthetic']:
        for freq in [261.63, 329.63, 392.00, 523.25]:
            audio = chime.render(frequency=freq, duration=1.0,
                                 material=mat_name, decay=4.0, detune=3.0)
            all_audio.append(audio)
            all_audio.append(np.zeros(int(0.1 * sr)))  # gap

    full = np.concatenate(all_audio)
    full = np.clip(full, -1.0, 1.0)

    wav_path = out_dir / 'struck_bar_demo.wav'
    try:
        from scipy.io import wavfile
        wavfile.write(str(wav_path), sr, (full * 32767).astype(np.int16))
    except ImportError:
        import struct
        with open(wav_path, 'wb') as f:
            data_size = len(full) * 2
            f.write(b'RIFF')
            f.write(struct.pack('<I', 36 + data_size))
            f.write(b'WAVE')
            f.write(b'fmt ')
            f.write(struct.pack('<I', 16))
            f.write(struct.pack('<H', 1))
            f.write(struct.pack('<H', 1))
            f.write(struct.pack('<I', sr))
            f.write(struct.pack('<I', sr * 2))
            f.write(struct.pack('<H', 2))
            f.write(struct.pack('<H', 16))
            f.write(b'data')
            f.write(struct.pack('<I', data_size))
            f.write((full * 32767).astype(np.int16).tobytes())

    print(f"\nDemo WAV saved: {wav_path}")
    print("Done. Use `from sound.synthesis.struck_bar import StruckBar, demo`")
    return full


if __name__ == '__main__':
    demo()