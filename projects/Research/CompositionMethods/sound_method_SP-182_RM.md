# Sound Production Method SP-182 — Ring Modulation Synthesis (RM)

**Layer:** absolute (sound production — Synthesis Engines)
**Candidate code path:** `sound/synthesis/ring_modulation.py`

## Overview

Ring Modulation Synthesis (RM) is the simplest nonlinear synthesis technique: sample-wise multiplication of two input signals (carrier and modulator) to produce sum and difference sideband frequencies. Unlike Amplitude Modulation (SP-102), RM suppresses both the carrier and modulator from the output — a configuration called **double-sideband suppressed-carrier (DSB-SC)**.

For two sinusoidal inputs:

$$y(t) = \cos(2\pi f_c t) \cdot \cos(2\pi f_m t) = \frac{1}{2}\cos(2\pi (f_c - f_m) t) + \frac{1}{2}\cos(2\pi (f_c + f_m) t)$$

The output contains only the sum $f_c + f_m$ and difference $f_c - f_m$ frequencies — neither original frequency appears.

## Architecture

```
Carrier ──┐
          ├── [×] ── Ring-Modulated Output
Modulator ──┘

Frequency-domain view:
  C(f) * M(f) = ∫C(ν)M(f-ν)dν   (convolution)
  
  Each carrier harmonic × each modulator harmonic → sum+diff pair
  Total sideband count = K × L (K = carrier harmonics, L = modulator harmonics)
```

## Technical Mechanics

### Core Equations

**Fundamental operation:**
$$y[n] = c[n] \cdot m[n]$$

**Sine × Sine (trigonometric identity):**
$$\sin(2\pi f_c t) \cdot \sin(2\pi f_m t) = \frac{1}{2}\cos(2\pi (f_c - f_m) t) - \frac{1}{2}\cos(2\pi (f_c + f_m) t)$$

**Complex spectra (multi-harmonic):**
$$y(t) = \sum_{k=1}^K \sum_{l=1}^L \frac{A_k B_l}{2} \big[ \cos(2\pi (a_k f_c - b_l f_m) t) + \cos(2\pi (a_k f_c + b_l f_m) t) \big]$$

**Frequency-domain (convolution theorem):**
$$Y(f) = C(f) * M(f) = \int_{-\infty}^{\infty} C(\nu) M(f - \nu) \, d\nu$$

**Discrete-time (circular convolution):**
$$Y[k] = \sum_{p=0}^{N-1} C[p] \cdot M[(k-p) \bmod N]$$

### Square-Wave Carrier

A square wave at $f_c$ has odd harmonics $1, 3, 5, \ldots$ with amplitude $4/(\pi k)$:

$$c(t) = \frac{4}{\pi} \sum_{k=1,3,5,\ldots}^{\infty} \frac{\sin(2\pi k f_c t)}{k}$$

Ring-modulated with sine $m(t) = \sin(2\pi f_m t)$:

$$y(t) = \frac{4}{\pi} \sum_{k=1,3,5,\ldots}^{\infty} \frac{1}{2k} \big[ \cos(2\pi (k f_c - f_m) t) - \cos(2\pi (k f_c + f_m) t) \big]$$

Each odd harmonic produces a sideband pair with amplitude decaying as $1/k$.

### Harmonic vs. Inharmonic Output

| $f_c : f_m$ ratio | Output character | Example |
|---|---|---|
| 1:1 | DC + 2nd harmonic | 440 Hz × 440 Hz → 0 Hz + 880 Hz |
| 2:1 | 1st + 3rd harmonic | 880 Hz × 440 Hz → 440 Hz + 1320 Hz |
| 3:2 | Harmonic (gcd=1) | 660 Hz × 440 Hz → 220 Hz + 1100 Hz |
| Irrational | Inharmonic (bell-like) | 440 Hz × 349.23 Hz → 90.77 Hz + 789.23 Hz |

### Anti-Aliasing

RM doubles bandwidth: $B_{\text{out}} = B_c + B_m$. For $f_s = 44100$:
- Both inputs must be bandlimited to $f_s/4 = 11025$ Hz
- Or: 2× oversample → RM → lowpass → decimate

### Complexity

| Operation | Cost |
|-----------|------|
| Sample multiply | $\mathcal{O}(1)$ |
| With 2× oversampling AA | $\mathcal{O}(N)$ per sample ($N$ = filter order) |
| Dry/wet mix | $\mathcal{O}(1)$ |

## Python/NumPy Implementation

```python
import numpy as np

class RingModulator:
    """Ring Modulation Synthesis — DSB-SC sample-wise multiplication."""

    def __init__(self, sample_rate: float = 44100.0):
        self.sample_rate = sample_rate

    def process(self, carrier: np.ndarray, modulator: np.ndarray,
                modulator_gain: float = 1.0,
                dry_wet: float = 1.0) -> np.ndarray:
        """Apply ring modulation to carrier using modulator signal."""
        n = min(len(carrier), len(modulator))
        c, m = carrier[:n], modulator[:n] * modulator_gain
        y = c * m
        if dry_wet < 1.0:
            y = dry_wet * y + (1.0 - dry_wet) * c
        return y

    def process_with_oscillators(self, carrier_freq: float,
                                  modulator_freq: float,
                                  duration: float,
                                  carrier_waveform: str = "sine",
                                  modulator_waveform: str = "sine",
                                  modulator_gain: float = 1.0) -> np.ndarray:
        """Generate ring-modulated audio from two oscillator specs."""
        n = int(duration * self.sample_rate)
        t = np.arange(n) / self.sample_rate
        c = self._osc(carrier_freq, t, carrier_waveform)
        m = self._osc(modulator_freq, t, modulator_waveform)
        return self.process(c, m, modulator_gain)

    @staticmethod
    def _osc(freq: float, t: np.ndarray, wf: str) -> np.ndarray:
        phase = 2 * np.pi * freq * t
        if wf == "sine":
            return np.sin(phase)
        elif wf == "saw":
            return 2.0 * (freq * t - np.floor(0.5 + freq * t))
        elif wf == "square":
            return np.sign(np.sin(phase))
        elif wf == "triangle":
            return 2.0 * np.abs(2.0 * (freq * t - np.floor(0.5 + freq * t))) - 1.0
        raise ValueError(f"Unknown waveform: {wf}")
```

## Musical Applications

1. **Bell/chime synthesis**: Irrational $f_c/f_m$ ratios produce inharmonic spectra perceived as metallic percussion
2. **Dalek/Cylon voice effect**: Speech through a ring modulator with audio-rate carrier
3. **Tremolo**: Modulator frequency < 20 Hz produces rhythmic amplitude modulation (carrier-suppressed tremolo)
4. **Sideband synthesis**: Intentional generation of specific sum/difference tones for chord construction
5. **Spectral transfer**: Using one instrument's spectrum as carrier and another as modulator
6. **Sci-fi sound design**: The characteristic "alien" timbre from intermodulation distortion
7. **Robot voice**: Fixed carrier frequency (200–600 Hz) with speech as modulator

## Relationship to Other SP Methods

| Method | Relationship |
|--------|------------|
| SP-010/SP-017 FM | FM modulates frequency (Bessel sidebands); RM modulates amplitude (two sidebands per pair) |
| SP-102 AMS | AM preserves carrier (DSB+C); RM suppresses carrier (DSB-SC). RM = AM - carrier when m=1 |
| SP-055 FSHT | FSHT produces one sideband (Hilbert transform); RM produces both sidebands |
| SP-019 Waveshaping | Waveshaping uses nonlinear transfer function; RM uses multiplication (bilinear) |

## References

1. Zölzer, U. (2008). *Digital Audio Signal Processing*, 2nd ed. Wiley. Chapter 5.
2. Roads, C. (1996). *The Computer Music Tutorial*. MIT Press. Chapter 5.
3. Bode, H. (1961). Ring Modulator / Frequency Shifter. Bode Sound Co.
4. Smith, J. O. (2010). *Physical Audio Signal Processing*. W3K Publishing.
5. Puckette, M. (2007). *The Theory and Technique of Electronic Music*. World Scientific.