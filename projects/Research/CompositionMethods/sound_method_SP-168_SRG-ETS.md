# Shepard-Risset Glissando / Endless Tone Synthesis (SRG-ETS) — SP-168

## Overview

| Field | Value |
|---|---|
| **Method ID** | SP-168 |
| **Acronym** | SRG-ETS |
| **Full Name** | Shepard-Risset Glissando / Endless Tone Synthesis |
| **Layer** | absolute (Sound Production) |
| **Category** | Post-Processing / DSP |
| **Subcategory** | Psychoacoustic Perpetual Motion Illusion |
| **Candidate Path** | `sound/effects/shepard_glissando.py` |
| **Complexity** | $\\mathcal{O}(K)$ per sample ($K$ = octave layers, typically 7–11) |
| **Determinism** | Deterministic per seed (random initial phases) |
| **Zero-Drift** | Yes (sample-count preserving) |

## References

- Shepard, R. N. (1964). "Circularity in Judgments of Relative Pitch." *Journal of the Acoustical Society of America* 36(12), 2346–2353.
- Risset, J.-C. (1969). "An Introductory Catalogue of Computer-Synthesized Sounds." Bell Labs, Murray Hill, NJ.
- Deutsch, D. (1986). "A musical paradox." *Music Perception* 3(3), 275–280.
- Tenney, J. (1971). *For Ann (rising)* [composition, entire piece is a Shepard-Risset glissando].
- Patricio, P. (2012). "Perpetual melody — the auditory illusion of a continuously ascending scale."
- Vitric Audio (2026). "The Shepard Tone: how it works."
- Brown, R. (2017). "The Shepard Tone" [PyWaveTools implementation, NumPy sine stacking with octave fades].

## Mathematical Model

### Octave-Stacked Sine Wave Sum

$$s(t) = \sum_{k=0}^{K-1} w\left(\frac{f(t) \cdot 2^k}{f_{\text{ref}}}\right) \cdot \sin\left(2\pi \int_0^t f(\tau) \cdot 2^k\, d\tau\right)$$

where:
- $f(t)$ = instantaneous fundamental frequency (rising or falling)
- $2^k$ = octave doublings
- $f_{\text{ref}}$ = reference frequency (spectral envelope peak)
- $w(x)$ = spectral window function

### Spectral Envelope (Raised Cosine)

$$w(x) = \begin{cases} \frac{1}{2}\left[1 + \cos\left(\pi \cdot \frac{\log_2 x}{R}\right)\right] & \text{if } |\log_2 x| \le R \\ 0 & \text{otherwise} \end{cases}$$

$R$ = half-width in octaves (typically $R=4$).

### Gaussian Alternative

$$w(x) = \exp\left(-\frac{(\log_2 x)^2}{2\sigma^2}\right), \quad \sigma = \frac{R}{3}$$

Smoother tapering with no hard cutoff.

### Continuous Logarithmic Glissando

$$f(t) = f_{\text{start}} \cdot \left(\frac{f_{\text{end}}}{f_{\text{start}}}\right)^{t/T}$$

$T$ = glide duration (typically 8–20 seconds per perceptual octave).

### Phase Accumulation (Continuous Glissando)

$$\phi_k(t) = 2\pi \int_0^t f(\tau) \cdot 2^k\, d\tau$$

For a logarithmic glissando:

$$\phi_k(t) = 2\pi f_{\text{start}} 2^k \cdot \frac{T}{\ln(f_{\text{end}}/f_{\text{start}})} \left(\left(\frac{f_{\text{end}}}{f_{\text{start}}}\right)^{t/T} - 1\right)$$

### Discrete Shepard Scale

$$S_n(t) = \sum_{k=0}^{K-1} A_{n,k} \cdot \sin\left(2\pi f_n 2^k t + \phi_{n,k}\right)$$

where $A_{n,k} = w\left(f_n 2^k / f_{\text{ref}}\right)$ and $f_n = f_0 \cdot 2^{n/N}$ for $N$ semitone steps.

## Python/NumPy Implementation Sketch

```python
import numpy as np

def shepard_glissando(
    f_start: float = 220.0,       # Hz
    f_end: float = 440.0,         # Hz
    duration: float = 12.0,       # seconds
    sr: int = 44100,
    ref_freq: float = 440.0,      # Hz (window peak)
    window_half_octaves: float = 4.0,
    n_layers: int = 7,
    waveform: str = "sine",       # "sine", "saw", "square"
    seed: int = 42
) -> np.ndarray:
    """Generate a Shepard-Risset continuous glissando."""
    rng = np.random.default_rng(seed)
    t = np.arange(int(duration * sr)) / sr

    # Logarithmic frequency sweep
    f = f_start * (f_end / f_start) ** (t / duration)

    # Phase integral for each layer
    phase_const = 2 * np.pi * f_start * (duration / np.log(f_end / f_start))
    scale = (f_end / f_start) ** (t / duration) - 1.0

    out = np.zeros_like(t)
    sigma = window_half_octaves / 3.0

    for k in range(n_layers):
        # Octave offset
        oct_mult = 2.0 ** k
        # Spectral envelope (Gaussian)
        log_ratio = np.log2(f * oct_mult / ref_freq)
        w = np.exp(-0.5 * (log_ratio / sigma) ** 2)

        # Phase
        phi = phase_const * oct_mult * scale
        # Add random initial phase
        phi += rng.uniform(0, 2 * np.pi)

        if waveform == "sine":
            layer = w * np.sin(phi)
        elif waveform == "saw":
            # Bandlimited saw approximation
            layer = w * (2.0 * ((phi % (2 * np.pi)) / (2 * np.pi)) - 1.0)
        elif waveform == "square":
            layer = w * np.sign(np.sin(phi))
        else:
            layer = w * np.sin(phi)

        out += layer

    # Normalize
    peak = np.max(np.abs(out))
    if peak > 0:
        out /= peak

    return out

def shepard_scale(
    steps: int = 12,
    note_duration: float = 0.5,
    sr: int = 44100,
    ref_freq: float = 440.0,
    n_layers: int = 7,
    window_half_octaves: float = 4.0,
    seed: int = 42
) -> np.ndarray:
    """Generate a discrete Shepard scale (chromatic steps)."""
    rng = np.random.default_rng(seed)
    n_samples = int(steps * note_duration * sr)
    out = np.zeros(n_samples)

    sigma = window_half_octaves / 3.0
    base_freq = ref_freq * 2.0 ** (-steps / 24.0)  # start below ref

    for step in range(steps):
        f0 = base_freq * 2.0 ** (step / 12.0)
        start = int(step * note_duration * sr)
        end = int((step + 1) * note_duration * sr)
        t = np.arange(end - start) / sr

        for k in range(n_layers):
            oct_mult = 2.0 ** k
            log_ratio = np.log2(f0 * oct_mult / ref_freq)
            w = np.exp(-0.5 * (log_ratio / sigma) ** 2)
            phi = 2 * np.pi * f0 * oct_mult * t + rng.uniform(0, 2 * np.pi)
            out[start:end] += w * np.sin(phi)

    # Normalize
    peak = np.max(np.abs(out))
    if peak > 0:
        out /= peak

    return out
```

## Three Canonical Forms

| Form | Description | Parameters |
|---|---|---|
| **Discrete Shepard Scale** | Chromatic semitone steps, each tone is an octave stack under the window | Steps (12), note duration (0.3–1.0 s) |
| **Continuous Shepard-Risset Glissando** | Smooth logarithmic frequency glide | Start/end freq, duration (8–20 s/oct) |
| **Perpetual Melody** | Melodic sequence where each note is a Shepard-tone stack | Melody MIDI, note durations |

## UnitMatrix Integration

- **Per-voice independent glissandi**: each Voice row has independent (direction, rate, duration, center_freq, window_width, waveform).
- **Section-controlled macro-form**: Section columns define the glissando schedule (slow ascent → fast ascent → descent).
- **Waveform substitution**: sine → saw/square/PWM/FM per voice.
- **Window envelope morphing**: raised cosine ↔ Gaussian ↔ exponential per section.
- **Cross-voice coupling**: multiple Shepard streams at different rates produce emergent polyrhythmic beating.

## Pitfalls

1. **Window too narrow** (< 3 octaves): fades become audible, breaking the illusion.
2. **Linear Hz sweep**: not perceived linearly; use logarithmic (exponential) sweeps.
3. **Equal layer levels**: fades are essential — without them the top jumps audibly.
4. **Phase discontinuities**: continuous phase accumulation required across layer fade boundaries.
5. **Limited pitch range**: illusion works best at 50 Hz–5 kHz.
6. **Staccato vs. legato**: discrete scale works best with staccato articulation.
7. **Auditory fatigue**: best used in short sections or with dynamic parameter changes.
8. **Noise floor**: ≥16-bit depth required for quiet fade regions (−30+ dB).

## Distinction from Similar Methods

- **SP-055 (FSHT)**: additive frequency shift breaks harmonic ratios; SRG-ETS preserves them per layer.
- **SP-157 (TZFL)**: comb-filter notch sweep illusion vs. SRG-ETS pitch-height illusion.
- **SP-026 (Phase Vocoder)**: spectral modification of existing audio vs. additive synthesis from scratch.