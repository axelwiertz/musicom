# Constant-Q Non-Stationary Gabor Transform Synthesis (CQ-NSGT) — SP-176

**Layer:** absolute
**Code path:** `sound/synthesis/cqt_nsgt_synthesis.py`
**Paradigm:** Spectral Analysis / Resynthesis Engine

## Overview

Constant-Q Non-Stationary Gabor Transform Synthesis (CQ-NSGT) is an invertible spectral analysis-modification-resynthesis framework that operates on a logarithmically spaced (constant-Q) frequency grid. Unlike the linear FFT bins of the conventional STFT phase vocoder (SP-026), CQT bins have constant Q = center frequency / bandwidth, giving high frequency resolution at low frequencies and high time resolution at high frequencies — matching human auditory perception and musical harmonic structure.

The key innovation is the **Non-Stationary Gabor Transform** framework (Velasco et al. 2011, Balazs et al. 2011), which achieves **perfect reconstruction** from a non-uniform filter bank by constructing a canonical dual frame for each analysis window.

## Core Mathematics

### Constant-Q Filter Bank

Center frequencies span logarithmically from $f_{\min}$ to $f_{\max}$:

$$f_k = f_{\min} \cdot 2^{k/n}, \quad k = 0, 1, \dots, K-1$$

where $n$ = bins per octave (BPO). The quality factor is:

$$Q = \frac{f_k}{\Delta f_k} = \frac{1}{2^{1/n} - 1}$$

For $n=12$ BPO: $Q \approx 16.8$. For $n=48$ BPO: $Q \approx 68.6$.

### Analysis Window

Each bin $k$ has its own Hann window of length $N_k$:

$$N_k = Q \cdot \frac{f_s}{f_k} = \frac{f_s}{\Delta f_k}$$

The CQT coefficient is:

$$X[k, m] = \sum_{n=0}^{N_k-1} x[n + m a_k] \, g_k[n] \, e^{-j 2\pi f_k n / f_s}$$

where $g_k$ is the analysis window and $a_k$ is the hop size for bin $k$.

### Dual Frame (Perfect Reconstruction)

The synthesis windows $\gamma_k$ are the canonical dual frame:

$$\hat{\gamma}_k(\omega) = \frac{\hat{g}_k(\omega)}{\sum_{k'} \sum_m |\hat{g}_{k'}(\omega - 2\pi m / a_{k'})|^2}$$

### Resynthesis

$$y[n] = \sum_{k=0}^{K-1} \sum_{m=0}^{M_k-1} \tilde{X}[k, m] \, \gamma_k[n - m a_k] \, e^{j 2\pi f_k n / f_s}$$

## Python/NumPy Implementation Sketch

```python
import numpy as np
from scipy.signal import get_window

class CQT_NSGT:
    """Constant-Q Non-Stationary Gabor Transform."""
    
    def __init__(self, fs: float, fmin: float, fmax: float, bpo: int = 12):
        self.fs = fs
        self.fmin = fmin
        self.fmax = min(fmax, fs/2)
        self.bpo = bpo
        self.Q = 1 / (2**(1/bpo) - 1)
        self._design_filterbank()
    
    def _design_filterbank(self):
        """Design analysis windows for all CQT bins."""
        n_octaves = int(np.ceil(np.log2(self.fmax / self.fmin)))
        K = self.bpo * n_octaves + 1
        self.freqs = self.fmin * 2**(np.arange(K) / self.bpo)
        # Clip to Nyquist
        self.freqs = self.freqs[self.freqs <= self.fmax]
        K = len(self.freqs)
        
        self.windows = []
        self.hops = []
        self.dual_windows = []
        
        for fk in self.freqs:
            Nk = int(np.ceil(self.Q * self.fs / fk))
            Nk = max(Nk, 4)  # minimum window length
            win = get_window('hann', Nk)
            self.windows.append(win)
            self.hops.append(Nk // 2)  # 50% overlap
        
        # Dual frame computation (simplified — conjugate gradient in practice)
        # For perfect reconstruction, solve the dual frame system
        # Here we approximate by using the same windows (tight frame approx)
        self.dual_windows = [w.copy() for w in self.windows]
    
    def analysis(self, x: np.ndarray):
        """Compute CQT coefficients."""
        N = len(x)
        K = len(self.freqs)
        coeffs = []
        for k in range(K):
            win = self.windows[k]
            hop = self.hops[k]
            Nk = len(win)
            # Generate complex sinusoid
            t = np.arange(Nk) / self.fs
            carrier = np.exp(-2j * np.pi * self.freqs[k] * t)
            # Frame-by-frame analysis
            frames = []
            for m in range(0, N - Nk + 1, hop):
                segment = x[m:m+Nk] * win * carrier
                frames.append(np.sum(segment))
            coeffs.append(np.array(frames))
        return coeffs  # list of arrays, one per bin
    
    def synthesis(self, coeffs, output_length: int):
        """Resynthesize from CQT coefficients."""
        K = len(self.freqs)
        y = np.zeros(output_length, dtype=np.float64)
        for k in range(K):
            dwin = self.dual_windows[k]
            hop = self.hops[k]
            Nk = len(dwin)
            t = np.arange(Nk) / self.fs
            carrier = np.exp(2j * np.pi * self.freqs[k] * t)
            frames = coeffs[k]
            for m_idx, Xkm in enumerate(frames):
                start = m_idx * hop
                if start + Nk > output_length:
                    break
                y[start:start+Nk] += (Xkm * dwin * carrier).real
        return y
    
    def pitch_shift(self, coeffs, semitones: float):
        """Shift pitch by shifting coefficients along the bin axis."""
        bin_shift = semitones * self.bpo / 12
        shifted = []
        for k in range(len(coeffs)):
            src_idx = k - bin_shift
            if src_idx < 0 or src_idx >= len(coeffs) - 1:
                shifted.append(np.zeros_like(coeffs[k]))
            else:
                # Linear interpolation between adjacent bins
                lo = int(np.floor(src_idx))
                hi = min(lo + 1, len(coeffs) - 1)
                frac = src_idx - lo
                # Resample to match target bin's time axis
                target = np.interp(
                    np.linspace(0, 1, len(coeffs[k])),
                    np.linspace(0, 1, len(coeffs[lo])),
                    coeffs[lo]
                ) * (1 - frac) + \
                        np.interp(
                    np.linspace(0, 1, len(coeffs[k])),
                    np.linspace(0, 1, len(coeffs[hi])),
                    coeffs[hi]
                ) * frac
                shifted.append(target)
        return shifted
    
    def harmonic_filter(self, coeffs, f0_bin: int, n_harmonics: int, boost_db: float = 0):
        """Boost/cut specific harmonics by index."""
        modified = [c.copy() for c in coeffs]
        gain = 10**(boost_db / 20)
        for h in range(1, n_harmonics + 1):
            bin_idx = int(round(f0_bin + self.bpo * np.log2(h)))
            if 0 <= bin_idx < len(modified):
                modified[bin_idx] *= gain
        return modified
```

## Spectral Modifications

1. **Log-frequency pitch shifting**: Shift coefficients along $k$ axis (integer $\Delta k$ = semitone transposition; fractional via interpolation). Harmonic structure is preserved exactly because all partials shift by the same log-frequency offset.

2. **Time stretching**: Resample along the $m$ axis. Unlike STFT phase vocoder, no phase unwrapping needed — CQT magnitude is approximately time-scale invariant for harmonic signals.

3. **Formant preservation**: Apply a per-bin gain mask $G[k, m]$ that compensates for the spectral envelope shift caused by pitch transposition. Formant shifting is a multiplicative warp of the $k$ axis.

4. **Harmonic filter / spectral editing**: Paint out or boost specific harmonic partials directly — each harmonic falls in exactly one bin for integer $n$ BPO (e.g., $n=12$ means each semitone is one bin; harmonics land on exact bin indices).

5. **Spectral morph**: Interpolate magnitude spectra between two sounds in the CQT domain — timbre morphs without pitch artifacts because the log-frequency grid aligns partials.

## Complexity

| Operation | Cost | Notes |
|-----------|------|-------|
| Direct CQT analysis ($K$ bins, $N$ samples) | $\mathcal{O}(K \cdot N \cdot \log N)$ | Each bin has different window length |
| Sliced CQT (SCQT) | $\mathcal{O}(N \log N + N \cdot n_{\text{bpo}})$ | Octave-split + QMF merge |
| Pitch shift ($\Delta k$ bins) | $\mathcal{O}(K \cdot M_{\text{avg}})$ | Interpolation along bin axis |
| Time stretch ($\alpha$ factor) | $\mathcal{O}(K \cdot M_{\text{avg}} \cdot \alpha)$ | Resample time axis per bin |
| Harmonic filter | $\mathcal{O}(H)$ per frame | $H$ = number of harmonics |

## References

- Velasco, G. A., Holighaus, N., Dörfler, M., & Grill, T. (2011). "Constructing an invertible constant-Q transform with nonstationary Gabor frames." *Proc. 14th Int. Conf. on Digital Audio Effects (DAFx-11)*, Paris.
- Balazs, P., Dörfler, M., Jaillet, F., Holighaus, N., & Velasco, G. (2011). "Theory, implementation and applications of nonstationary Gabor frames." *Journal of Computational and Applied Mathematics* 236(6), 1481–1496.
- Holighaus, N., Dörfler, M., Velasco, G. A., & Grill, T. (2013). "A framework for invertible, real-time constant-Q transforms." *IEEE Trans. Audio, Speech, Lang. Process.* 21(4), 775–785.
- Brown, J. C. (1991). "Calculation of a constant Q spectral transform." *J. Acoust. Soc. Am.* 89(1), 425–434.
- Schörkhuber, C., Klapuri, A., Holighaus, N., & Dörfler, M. (2013). "A Matlab toolbox for efficient perfect reconstruction time-frequency transforms with log-frequency resolution." *Proc. 53rd AES Int. Conf.*, London.
- Grill, T. (2011). "Non Stationary Gabor Transform (NSGT) Python implementation." https://grrrr.org/research/software/nsgt/