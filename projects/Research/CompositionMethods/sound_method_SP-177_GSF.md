# Granular Synthesis Framework (GSF) — SP-177

**Layer:** absolute
**Code path:** `sound/synthesis/granular_synthesis.py`
**Paradigm:** Synthesis Engine / Time-Frequency Resampling

## Overview

Granular Synthesis Framework (GSF) is a general-purpose sound production method that decomposes an audio signal into thousands of micro-sonic particles called *grains* (1–100 ms), processes each grain independently, and reassembles them via overlap-add to produce new sounds. The framework supports synchronous (pitched), quasi-synchronous (evolving), and asynchronous (cloud/texture) grain scheduling, enabling the full spectrum from precise pitched tones to massive statistical sound masses.

The atomic unit is the *grain* — a short windowed segment of audio defined by its source position, duration, pitch shift ratio, amplitude, spatial position, and envelope shape. By independently controlling each grain's parameters and their statistical distributions, GSF provides decoupled control over pitch, time, texture, and spatialization.

## Theoretical Foundation

Granular synthesis was first proposed by Iannis Xenakis (1971) in *Formalized Music*, where he described sound as "grains of sound" that could be organized into "screens" — statistical distributions of sonic quanta. Curtis Roads (1978) implemented the first digital granular synthesis system, and Barry Truax (1988) developed the first real-time implementation (PODX). Roads's *Microsound* (2001) remains the definitive reference.

The key insight: sound can be represented at multiple time scales. At the macro level (seconds to minutes) we have musical form. At the meso level (tenths of seconds) we have notes and motifs. At the micro level (milliseconds) we have grains — and by manipulating the microstructure, we directly shape the macrostructure. This is the "grain-to-form" paradigm.

## Mathematical Framework

### Grain Definition

A grain $g$ is a tuple:

$$g = (t_s, L_g, r, A, p, w, \phi)$$

where $t_s$ = source start position (samples), $L_g$ = grain length (samples), $r$ = pitch shift ratio, $A$ = amplitude, $p$ = spatial pan, $w$ = envelope window, $\phi$ = phase offset.

### Grain Extraction and Windowing

$$x_g[n] = S[t_s + n], \quad n = 0, 1, \dots, L_g - 1$$
$$y_g[n] = A \cdot w[n] \cdot \text{resample}(x_g, r)[n]$$

### Overlap-Add Resynthesis

$$y[n] = \sum_{k=0}^{N_g-1} y_{g_k}[n - n_k]$$

where $n_k$ is the onset of grain $g_k$ in the output.

### Synchronous Mode

Grains emitted at fixed rate $R_g$ (Hz). Inter-onset interval $\Delta t = f_s / R_g$. If $R_g > 20$ Hz, $R_g$ is heard as fundamental pitch.

### Asynchronous Mode (Poisson Process)

Inter-onset intervals are exponentially distributed:

$$P(\tau) = \rho e^{-\rho \tau}$$

where $\rho$ is grain density (grains/s). Expected grains in duration $T$: $\mathbb{E}[N_g] = \rho T$.

Per-grain parameters drawn from independent distributions:
$$t_s \sim \mathcal{U}[0, L_{\text{source}} - L_g]$$
$$r \sim \mathcal{N}(\mu_r, \sigma_r^2)$$
$$A \sim \mathcal{U}[A_{\min}, A_{\max}]$$
$$L_g \sim \mathcal{U}[L_{\min}, L_{\max}]$$

### Perfect Reconstruction Condition

For Hann window with 50% overlap:

$$\sum_{m=-\infty}^{\infty} w^2[n - m \cdot L/2] = 1, \quad \forall n$$

## Grain Envelope Windows

| Window | Equation $w[n]$, $0 \le n < L$ |
|--------|--------------------------------|
| Hann | $0.5 - 0.5\cos(2\pi n / L)$ |
| Hamming | $0.54 - 0.46\cos(2\pi n / L)$ |
| Blackman | $0.42 - 0.5\cos(2\pi n/L) + 0.08\cos(4\pi n/L)$ |
| Gaussian | $\exp(-(n - L/2)^2 / 2\sigma^2)$, $\sigma = L/6$ |
| Trapezoidal | Linear ramp-up, flat sustain, linear ramp-down |
| Welch | $1 - ((n - L/2)/(L/2))^2$ |

## Python/NumPy Implementation Sketch

```python
import numpy as np
from typing import Optional, Callable

def hann_window(L: int) -> np.ndarray:
    """Hann window of length L."""
    return 0.5 - 0.5 * np.cos(2 * np.pi * np.arange(L) / L)

def gaussian_window(L: int, sigma: Optional[float] = None) -> np.ndarray:
    """Gaussian window of length L."""
    if sigma is None:
        sigma = L / 6.0
    n = np.arange(L) - (L - 1) / 2.0
    return np.exp(-n**2 / (2 * sigma**2))

def resample_grain(grain: np.ndarray, ratio: float, kernel_taps: int = 4) -> np.ndarray:
    """Bandlimited resampling of a grain by ratio r.
    
    Uses sinc interpolation with Kaiser window.
    ratio > 1 = pitch up (shorter), ratio < 1 = pitch down (longer).
    """
    L_in = len(grain)
    L_out = max(1, int(round(L_in / ratio)))
    out = np.zeros(L_out)
    # Sinc interpolation (simplified — linear for demo)
    for i in range(L_out):
        src_idx = i * ratio
        lo = int(np.floor(src_idx))
        hi = min(lo + 1, L_in - 1)
        frac = src_idx - lo
        out[i] = grain[lo] * (1 - frac) + grain[hi] * frac
    return out

class GrainScheduler:
    """Abstract base for grain scheduling strategies."""
    def schedule(self, duration_samples: int, sr: int):
        """Return list of (onset_sample, grain_params) tuples."""
        raise NotImplementedError

class SynchronousScheduler(GrainScheduler):
    """Fixed-rate synchronous grain emission."""
    def __init__(self, rate_hz: float, grain_len: int, pitch_ratio: float = 1.0,
                 amp: float = 1.0, pan: float = 0.5):
        self.rate_hz = rate_hz
        self.grain_len = grain_len
        self.pitch_ratio = pitch_ratio
        self.amp = amp
        self.pan = pan
    
    def schedule(self, duration_samples: int, sr: int):
        hop = int(sr / self.rate_hz)
        onsets = list(range(0, duration_samples, hop))
        params = (self.grain_len, self.pitch_ratio, self.amp, self.pan)
        return [(o, params) for o in onsets]

class AsyncScheduler(GrainScheduler):
    """Poisson-process asynchronous grain emission."""
    def __init__(self, density: float, grain_len_range=(220, 2200),
                 pitch_range=(0.5, 2.0), amp_range=(0.3, 1.0),
                 pan_range=(0.0, 1.0), seed: int = 0):
        self.density = density
        self.grain_len_range = grain_len_range
        self.pitch_range = pitch_range
        self.amp_range = amp_range
        self.pan_range = pan_range
        self.rng = np.random.RandomState(seed)
    
    def schedule(self, duration_samples: int, sr: int):
        # Poisson process: inter-onset times are exponential
        rate_per_sample = self.density / sr
        schedule = []
        t = 0
        while t < duration_samples:
            tau = self.rng.exponential(1.0 / rate_per_sample)
            t += int(tau)
            if t >= duration_samples:
                break
            Lg = self.rng.randint(self.grain_len_range[0], self.grain_len_range[1] + 1)
            r = self.rng.uniform(*self.pitch_range)
            A = self.rng.uniform(*self.amp_range)
            p = self.rng.uniform(*self.pan_range)
            schedule.append((t, (Lg, r, A, p)))
        return schedule

class GranularEngine:
    """Core granular synthesis engine."""
    
    def __init__(self, source: np.ndarray, sr: int = 44100):
        self.source = source
        self.sr = sr
        self.window_fn = hann_window
    
    def set_window(self, fn: Callable[[int], np.ndarray]):
        """Set the grain envelope window function."""
        self.window_fn = fn
    
    def render(self, scheduler: GrainScheduler, duration_sec: float,
               source_start: int = 0) -> np.ndarray:
        """Render a granular texture from a scheduler."""
        duration_samples = int(duration_sec * self.sr)
        output = np.zeros(duration_samples, dtype=np.float64)
        
        schedule = scheduler.schedule(duration_samples, self.sr)
        
        for onset, (Lg, ratio, amp, pan) in schedule:
            if onset >= duration_samples:
                break
            # Extract grain from source
            src_pos = source_start + (onset % (len(self.source) - Lg))
            if src_pos + Lg > len(self.source):
                src_pos = len(self.source) - Lg
            grain = self.source[src_pos:src_pos + Lg].copy()
            
            # Apply window
            win = self.window_fn(Lg)
            grain = grain * win
            
            # Pitch shift
            grain = resample_grain(grain, ratio)
            
            # Apply amplitude
            grain = grain * amp
            
            # Overlap-add (mono)
            end = min(onset + len(grain), duration_samples)
            out_len = end - onset
            output[onset:end] += grain[:out_len]
        
        # Normalize to prevent clipping
        peak = np.max(np.abs(output))
        if peak > 1.0:
            output = output / peak * 0.95
        
        return output
    
    def cloud(self, density: float, duration_sec: float,
              grain_len_ms: tuple = (5, 50),
              pitch_range_semitones: tuple = (-12, 12),
              amp_range: tuple = (0.3, 1.0),
              source_window: tuple = (0, None),
              seed: int = 0) -> np.ndarray:
        """Render a sound cloud — the highest-level API."""
        Lmin = int(grain_len_ms[0] * self.sr / 1000)
        Lmax = int(grain_len_ms[1] * self.sr / 1000)
        r_min = 2.0 ** (pitch_range_semitones[0] / 12.0)
        r_max = 2.0 ** (pitch_range_semitones[1] / 12.0)
        
        scheduler = AsyncScheduler(
            density=density,
            grain_len_range=(Lmin, Lmax),
            pitch_range=(r_min, r_max),
            amp_range=amp_range,
            seed=seed
        )
        
        src_start = source_window[0] if source_window[0] else 0
        
        return self.render(scheduler, duration_sec, source_start=src_start)
```

## Cloud Parameter Space

The grain cloud parameter space spans several perceptual continua:

| Continuum | Sparse End | Dense End |
|-----------|-----------|-----------|
| Density | < 10 g/s (individual events) | > 500 g/s (fused mass) |
| Grain duration | 1–5 ms (click/impulse) | 50–100 ms (pitched event) |
| Pitch spread | 0 semitones (single pitch) | 24+ semitones (noise-like) |
| Source window | Single position (looping grain) | Full source range (textural) |
| Spatial spread | Mono center | Full stereo/ambisonic width |
| Amplitude variation | None (uniform) | Wide (dynamic) |

## References

- Roads, C. (2001). *Microsound*. MIT Press. ISBN 0-262-18215-7.
- Roads, C. (1978). "Automated granular synthesis of sound." *Computer Music Journal* 2(2), 61–62.
- Xenakis, I. (1971). *Formalized Music*. Indiana University Press.
- Truax, B. (1988). "Real-time granular synthesis with a digital signal processor." *Computer Music Journal* 12(2), 14–26.
- Roads, C., Kilgore, J., & DuPlessis, R. (2021). "Architecture for real-time granular synthesis with per-grain processing: EmissionControl2." *Computer Music Journal* 45(3), 20–38.
- De Poli, G., Piccialli, A., & Roads, C. (1991). *Representations of Musical Signals*. MIT Press.
- Wishart, T. (1994). *Audible Design*. Orpheus the Pantomime Ltd.