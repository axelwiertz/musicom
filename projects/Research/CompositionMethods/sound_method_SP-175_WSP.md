# Warped Spectral Processing (WSP) — SP-175

**Layer:** absolute
**Code path:** `sound/effects/warped_spectral.py`
**Paradigm:** Post-Processing / DSP

## Overview

Warped Spectral Processing (WSP) is a frequency-domain transformation framework that nonlinearly remaps the frequency axis of a digital audio signal by replacing every unit delay $z^{-1}$ in a filter, delay line, or analysis chain with a first-order allpass filter:

$$A(z) = \frac{z^{-1} - \lambda}{1 - \lambda z^{-1}}, \quad |\lambda| < 1$$

The warping parameter $\lambda \in (-1, 1)$ controls the frequency mapping: $\lambda > 0$ expands low frequencies (better perceptual resolution) and compresses high frequencies; $\lambda < 0$ does the opposite. At $\lambda = 0$, the allpass degenerates to a unit delay $z^{-1}$ and the system is linear.

## Frequency Mapping

The bilinear (conformal) map from the linear frequency $\omega$ to the warped frequency $\tilde{\omega}$ is:

$$\tilde{\omega} = \omega + 2\arctan\left(\frac{\lambda \sin\omega}{1 - \lambda \cos\omega}\right)$$

This is a one-to-one, order-preserving, stable mapping of the unit circle to itself. The inverse map is obtained by replacing $\lambda$ with $-\lambda$:

$$\omega = \tilde{\omega} + 2\arctan\left(\frac{-\lambda \sin\tilde{\omega}}{1 + \lambda \cos\tilde{\omega}}\right)$$

The group delay of the allpass section determines the local frequency stretching:

$$\tau(\omega) = \frac{1 - \lambda^2}{1 + \lambda^2 - 2\lambda\cos\omega}$$

At DC ($\omega=0$): $\tau(0) = \frac{1+\lambda}{1-\lambda}$ — maximum expansion.
At Nyquist ($\omega=\pi$): $\tau(\pi) = \frac{1-\lambda}{1+\lambda}$ — maximum compression.
The stretch ratio $\tau(0)/\tau(\pi) = ((1+\lambda)/(1-\lambda))^2$ quantifies the perceptual vs. linear trade-off.

## Bark/ERB Warping Parameter

For psychoacoustic frequency scales, the optimal $\lambda$ depends on sample rate $f_s$:

**Bark-scale** (Smith-Abel optimal Chebyshev):
$$\lambda_{\text{Bark}}(f_s) = 0.8517 \cdot \arctan(0.06583 \cdot f_s/1000)^{-0.5}$$

| $f_s$ (Hz) | $\lambda_{\text{Bark}}$ |
|:----------:|:-----------------------:|
| 22050      | 0.707                   |
| 44100      | 0.756                   |
| 48000      | 0.768                   |
| 96000      | 0.847                   |

**ERB-scale**:
$$\lambda_{\text{ERB}}(f_s) = 0.798 \cdot \arctan(0.097 \cdot f_s/1000)^{-0.5}$$

## Tapped Allpass Chain (Warped FIR)

A conventional $M$-tap FIR filter:

$$y[n] = \sum_{k=0}^{M-1} h_k \cdot x[n-k]$$

becomes a warped FIR by replacing the delay line with a tapped allpass chain:

$$y[n] = \sum_{k=0}^{M-1} h_k \cdot w_k[n]$$

where the allpass states $w_k[n]$ are computed recursively:

$$w_0[n] = x[n]$$
$$w_{k+1}[n] = \lambda\big(w_k[n] - w_{k+1}[n-1]\big) + w_k[n-1]$$

This is $M$ multiplications per sample — same as a conventional $M$-tap FIR — but with frequency-dependent tap spacing: low-frequency details are resolved by more effective taps.

## Warped Linear Prediction (WLP)

Standard LPC solves the Yule-Walker equations:

$$\sum_{k=1}^{p} a_k R_{xx}(|i-k|) = -R_{xx}(i), \quad i = 1,\dots,p$$

where $R_{xx}(k) = \sum_n x[n] x[n-k]$ is the autocorrelation. WLP replaces the linear delay $k$ with the warped allpass $A^k(z)$, computing:

$$R_w(k) = \sum_n x[n] \cdot w_k[n]$$

where $w_k[n]$ is the $k$-th output of the tapped allpass chain driven by $x[n]$. The resulting Toeplitz system is solved identically by Levinson-Durbin — only the autocorrelation sequence differs. The warped LP spectrum concentrates poles in the low-frequency region, giving 2-3× better formant resolution for the same model order $p$.

## Applications

1. **Warped FIR/IIR filtering** — perceptual-scale EQ with frequency-dependent Q.
2. **Warped Linear Prediction (WLP)** — formant analysis with Bark-scale resolution.
3. **Warped filter banks** — uniform→Bark/ERB filter banks without FFT.
4. **Warped spectral envelope morphing** — extract envelope via WLP, modify (formant shift, tilt), inverse-warp, resynthesize.
5. **Warped reverb** — replace FDN/Schroeder delay lines with warped allpass chains for frequency-dependent echo density (sparse early, dense late).
6. **Warped cross-synthesis** — combine two signals' warped envelopes for psychoacoustic timbre morph.

## Python/NumPy Implementation Sketch

```python
import numpy as np
from scipy.linalg import solve_toeplitz

class TappedAllpassChain:
    """M-tap warped FIR delay line (first-order allpass per tap)."""
    def __init__(self, M: int, lam: float):
        self.M = M
        self.lam = lam
        # internal state: w_k[n-1] for k = 0..M-1
        self.state = np.zeros(M)

    def process(self, x: np.ndarray, h: np.ndarray) -> np.ndarray:
        """Process a block of samples with FIR coefficients h (length M)."""
        y = np.zeros_like(x)
        for n in range(len(x)):
            w_prev = x[n]  # w_0[n] = x[n]
            acc = h[0] * w_prev
            for k in range(1, self.M):
                # w_k[n] = lam*(w_{k-1}[n] - w_k[n-1]) + w_{k-1}[n-1]
                w_curr = self.lam * (w_prev - self.state[k]) + self.state[k-1]
                self.state[k-1] = w_prev  # save w_{k-1}[n-1] for next sample
                acc += h[k] * w_curr
                w_prev = w_curr
            self.state[self.M-1] = w_prev
            y[n] = acc
        return y


def bark_lambda(fs: float) -> float:
    """Optimal Bark-scale warping parameter (Smith-Abel 1999)."""
    return 0.8517 * np.arctan(0.06583 * fs / 1000) ** (-0.5)


def warped_autocorrelation(x: np.ndarray, p: int, lam: float) -> np.ndarray:
    """Compute warped autocorrelation for WLP of order p."""
    chain = TappedAllpassChain(p + 1, lam)
    # Drive the chain with x, record all w_k[n]
    N = len(x)
    W = np.zeros((N, p + 1))
    w_prev = x.copy()
    W[:, 0] = w_prev
    for k in range(1, p + 1):
        w_curr = np.zeros(N)
        for n in range(1, N):
            w_curr[n] = lam * (w_prev[n] - w_curr[n-1]) + w_prev[n-1]
        W[:, k] = w_curr
        w_prev = w_curr
    # Warped autocorrelation: R_w(k) = sum_n x[n] * w_k[n]
    Rw = np.array([np.dot(x, W[:, k]) for k in range(p + 1)])
    return Rw


def warped_lpc(x: np.ndarray, p: int, lam: float) -> np.ndarray:
    """Solve WLP Yule-Walker equations via Levinson-Durbin."""
    Rw = warped_autocorrelation(x, p, lam)
    # Levinson-Durbin on warped autocorrelation
    a = np.zeros(p + 1)
    a[0] = 1.0
    E = Rw[0]
    for i in range(1, p + 1):
        k = -np.dot(a[:i], Rw[1:i+1][::-1]) / E
        a_new = a[:i] + k * a[:i][::-1]
        a[1:i+1] = a_new
        a[i] = k
        E *= (1 - k * k)
    return a  # a[0]=1, a[1..p] = LP coefficients
```

## Complexity

| Operation | Cost | Notes |
|-----------|------|-------|
| Warped FIR ($M$ taps) | $O(M)$ per sample | Same as conventional FIR |
| WLP analysis ($p$ order, $N$ samples) | $O(Np + p^2)$ | Same as conventional LPC |
| Warped filter bank ($B$ bands) | $O(BM)$ per sample | $M$ = allpass chain length |
| Warped reverb ($D$ delays) | $O(D)$ per sample | $D$ = delay line count |

## References

- Härmä, A., & Karjalainen, M. (2000). "Frequency-warped signal processing for audio applications." *J. Audio Eng. Soc.* 48(11), 1011–1031.
- Smith, J. O., & Abel, J. S. (1999). "Bilinear transform for Bark and ERB frequency warping." *J. Audio Eng. Soc.* 47(12), 1052–1069.
- Karjalainen, M., Harma, A., & Laine, U. K. (1997). "Realizable warped IIR filters." *Proc. IEEE ICASSP* 3, 2265–2268.
- Strube, H. W. (1980). "Linear prediction on a warped frequency scale." *J. Acoust. Soc. Am.* 68(4), 1071–1076.
- Karjalainen, M., et al. (1997). "Warped filters and their audio applications." *Proc. IEEE Workshop on Applications of Signal Processing to Audio and Acoustics*.