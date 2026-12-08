# Sound Production Method SP-158 — Multiband Crossover Dynamics Processor (MBCD)

**Layer:** absolute — Sound Production (Post-Processing / DSP)
**Candidate code path:** `sound/effects/multiband_dynamics.py`

---

## Overview

The **Multiband Crossover Dynamics Processor (MBCD)** is a frequency-split dynamics processing architecture that applies independent dynamic range control to each of $N$ frequency bands obtained via Linkwitz-Riley (L-R) 4th-order crossover filters. Unlike full-band compressors (SP-008 DRC) which apply one gain reduction curve to the entire spectrum, MBCD lets each frequency region have its own threshold, ratio, attack, release, knee, and makeup gain.

**Key uses:**
- **De-essing**: compress only the high band (5–12 kHz) to tame sibilance
- **Bass control**: limit/gate the sub-bass band (< 100 Hz) to prevent rumble
- **Midrange clarity**: gentle compression on the mid band (200 Hz–4 kHz) to prevent muddiness
- **Mastering**: 3-band gentle compression (2:1 ratio) on each band with slow release for transparent leveling
- **Drum bus**: fast attack (3 ms) on all bands for punch, extra compression on low band for kick consistency

---

## Technical Mechanics

### 1. Linkwitz-Riley 4th-Order Crossover

A 4th-order L-R filter is formed by cascading two 2nd-order Butterworth filters. For a crossover at frequency $f_c$:

**Lowpass L-R4**: $H_{LP}(s) = H_{B2}(s) \cdot H_{B2}(s)$ where each 2nd-order Butterworth stage is:

$$H_{B2}(s) = \frac{\omega_c^2}{s^2 + \sqrt{2}\,\omega_c s + \omega_c^2}, \quad \omega_c = 2\pi f_c$$

In the discrete-time domain (bilinear transform with pre-warping), each biquad section:

$$H_{LP,biquad}(z) = \frac{b_0 + b_1 z^{-1} + b_2 z^{-1}}{1 + a_1 z^{-1} + a_2 z^{-2}}$$

Coefficients for cutoff $\omega_c$ at sample rate $f_s$:

$$\Omega_c = \tan\left(\frac{\pi f_c}{f_s}\right)$$
$$c = 1 + \sqrt{2}\,\Omega_c + \Omega_c^2$$
$$b_0 = b_2 = \frac{\Omega_c^2}{c}, \quad b_1 = \frac{2\Omega_c^2}{c}$$
$$a_1 = \frac{2(\Omega_c^2 - 1)}{c}, \quad a_2 = \frac{1 - \sqrt{2}\,\Omega_c + \Omega_c^2}{c}$$

The L-R4 output is two such biquads in series. For $N$ bands ($N-1$ crossover frequencies):
- Band 0: $LP(f_{c0})$
- Band $i$: $HP(f_{c,i-1}) \cdot LP(f_{c,i})$ for $1 \le i \le N-2$
- Band $N-1$: $HP(f_{c,N-2})$

The sum of all bands yields unity gain at all frequencies (allpass behavior), a defining property of L-R crossovers.

### 2. Per-Band Dynamics Processor

Each band gets an independent dynamics processor supporting four modes: **compressor** (downward), **limiter** (infinite-ratio compressor), **expander** (downward expansion), and **noise gate** (high-ratio expander).

#### a) Level Detection

- **RMS detection** (default): $L_b[n] = \sqrt{\alpha L_b^2[n-1] + (1-\alpha) x_b^2[n]}$, $\alpha = e^{-1/(\tau_{rms} f_s)}$, $\tau_{rms} \in [5, 50]$ ms
- **Peak detection** (transient): $L_b[n] = \max(|x_b[n]|, \beta L_b[n-1])$, $\beta = e^{-1/(\tau_{release} f_s)}$

Level converted to dB: $L_{dB}[n] = 20\log_{10}(L_b[n])$

#### b) Gain Computer

Static gain reduction with soft-knee option:

$$G_{static}[n] = 
\begin{cases} 
L_{dB}[n] - T + \frac{(L_{dB}[n] - T + W/2)^2}{2W} & \text{if } L_{dB}[n] > T + W/2 \\
0 & \text{if } L_{dB}[n] \le T - W/2 \\
\frac{(L_{dB}[n] - T + W/2)^2}{2W} & \text{otherwise (soft knee)}
\end{cases}$$

$$G_{scaled}[n] = G_{static}[n] \left(\frac{1}{R} - 1\right)$$

Where $T$ = threshold (dB), $R$ = ratio, $W$ = knee width (dB).

#### c) Envelope Smoothing

$$G_{sm}[n] = 
\begin{cases}
\alpha_A G_{sm}[n-1] + (1-\alpha_A) G_{scaled}[n] & \text{if } G_{scaled}[n] < G_{sm}[n-1] \\
\alpha_R G_{sm}[n-1] + (1-\alpha_R) G_{scaled}[n] & \text{otherwise}
\end{cases}$$

$\alpha_A = e^{-1/(\tau_{attack} f_s)}$, $\alpha_R = e^{-1/(\tau_{release} f_s)}$

#### d) Gain Application + Makeup

$$y_b[n] = 10^{G_{sm}[n]/20} \cdot x_b[n]$$
$$z_b[n] = 10^{M_b/20} \cdot y_b[n]$$

### 3. Reconstruction

$$y[n] = \sum_{b=0}^{N-1} z_b[n]$$

### 4. Computational Cost

$\mathcal{O}(B)$ per sample for $B$ bands (2 biquads per band boundary + 1 compressor per band).

---

## Python/NumPy Implementation Sketch

```python
import numpy as np
from scipy import signal

class BiquadButterworth2:
    """Second-order Butterworth lowpass or highpass."""
    def __init__(self, fc: float, fs: float, mode: str = 'lowpass'):
        omega_c = np.tan(np.pi * fc / fs)
        c = 1 + np.sqrt(2) * omega_c + omega_c**2
        if mode == 'lowpass':
            b = np.array([omega_c**2, 2*omega_c**2, omega_c**2]) / c
        else:
            b = np.array([1, -2, 1]) / c
        a = np.array([1, 2*(omega_c**2 - 1)/c, (1 - np.sqrt(2)*omega_c + omega_c**2)/c])
        self.z = np.zeros(2)
        self.b, self.a = b, a
    
    def process(self, x: np.ndarray) -> np.ndarray:
        y = np.zeros_like(x)
        for n in range(len(x)):
            y[n] = self.b[0]*x[n] + self.z[0]
            self.z[0] = self.b[1]*x[n] + self.z[1] - self.a[1]*y[n]
            self.z[1] = self.b[2]*x[n] - self.a[2]*y[n]
        return y

class LRCrossover4:
    """Linkwitz-Riley 4th-order crossover (two Butterworth2 in series)."""
    def __init__(self, fc: float, fs: float):
        self.lp1 = BiquadButterworth2(fc, fs, 'lowpass')
        self.lp2 = BiquadButterworth2(fc, fs, 'lowpass')
        self.hp1 = BiquadButterworth2(fc, fs, 'highpass')
        self.hp2 = BiquadButterworth2(fc, fs, 'highpass')
    
    def process(self, x: np.ndarray) -> tuple:
        return (self.lp2.process(self.lp1.process(x)),
                self.hp2.process(self.hp1.process(x)))

class DynamicsBand:
    """Single-band compressor/expander/gate."""
    def __init__(self, threshold_db=-24, ratio=4, attack_ms=10, release_ms=100,
                 knee_db=6, makeup_db=0, mode='compressor', rms_ms=10, fs=44100):
        self.T = threshold_db
        self.R = ratio if mode != 'gate' else 100  # gate = infinite ratio
        self.W = knee_db
        self.M = makeup_db
        self.alpha = np.exp(-1/(rms_ms*1e-3*fs))
        self.alpha_a = np.exp(-1/(attack_ms*1e-3*fs))
        self.alpha_r = np.exp(-1/(release_ms*1e-3*fs))
        self.l_sq = 0.0  # smoothed squared level
        self.g_sm = 0.0  # smoothed gain
    
    def process(self, x: np.ndarray) -> np.ndarray:
        y = np.zeros_like(x)
        for n in range(len(x)):
            # Level detection
            self.l_sq = self.alpha * self.l_sq + (1 - self.alpha) * x[n]**2
            L_db = 10 * np.log10(max(self.l_sq, 1e-10))
            # Gain computer (soft knee)
            if L_db > self.T + self.W/2:
                G = (L_db - self.T) * (1/self.R - 1)
            elif L_db < self.T - self.W/2:
                G = 0.0
            else:
                G = (L_db - self.T + self.W/2)**2 / (2*self.W) * (1/self.R - 1)
            # Envelope smoothing
            alpha = self.alpha_a if G < self.g_sm else self.alpha_r
            self.g_sm = alpha * self.g_sm + (1 - alpha) * G
            # Gain + makeup
            y[n] = x[n] * 10**((self.g_sm + self.M)/20)
        return y

class MultibandDynamics:
    """Multiband Crossover Dynamics Processor."""
    def __init__(self, crossover_freqs_hz, fs=44100, band_params=None):
        # Build N bands from N-1 crossover frequencies
        self.freqs = crossover_freqs_hz
        self.n_bands = len(self.freqs) + 1
        self.fs = fs
        
        # Build crossover filters
        self.xovers = [LRCrossover4(fc, fs) for fc in self.freqs]
        
        # Build per-band dynamics processors
        if band_params is None:
            band_params = [{} for _ in range(self.n_bands)]
        self.bands = [DynamicsBand(fs=fs, **bp) for bp in band_params]
    
    def process(self, x: np.ndarray) -> np.ndarray:
        # Split into bands
        bands = []
        remainder = x.copy()
        for xov in self.xovers:
            lp, hp = xov.process(remainder)
            bands.append(lp)
            remainder = hp
        bands.append(remainder)  # final high band
        
        # Process each band independently
        processed = [band.process(b) for band, b in zip(self.bands, bands)]
        
        # Sum all bands
        return sum(processed)
```

---

## Musical Elements Framework

| Element | MBCD Mapping |
|---------|-------------|
| **PITCH** | Indirect — selective compression/expansion by pitch register (bass band vs treble band) |
| **RHYTHM** | Attack/release times interact with rhythmic density; band split separates rhythmic layers |
| **HARMONY** | Prevents masking in dense chords via mid-band compression while bass/treble ring free |
| **STRUCTURE** | Per-section MBCD presets create dynamic arcs (verse gentle, chorus aggressive) |
| **TEXTURE** | Direct control: heavy high-band compression tames sizzle; low-band expansion tightens sub-bass |

---

## UnitMatrix Integration

- **Voices (Rows)**: Each voice gets its own MBCD instance tuned to its spectral range
- **Sections (Columns)**: Per-section parameter sets with crossfade at transitions
- **Cells (MusicUnit)**: Per-cell parameter deltas for accent effects

---

## References

- Giannoulis, D., Massberg, M., & Reiss, J. D. (2012). "Digital Dynamic Range Compressor Design — A Tutorial and Analysis." *J. Audio Eng. Soc.* 60(6), 399–408.
- Linkwitz, S. H. (1976). "Active Crossover Networks for Noncoincident Drivers." *J. Audio Eng. Soc.* 24(1), 2–8.
- Zölzer, U. (2011). *DAFX: Digital Audio Effects*, 2nd ed., Ch. 5. Wiley.
- Bohn, D. (2005). "Linkwitz-Riley Crossovers: A Primer." RaneNote 160.