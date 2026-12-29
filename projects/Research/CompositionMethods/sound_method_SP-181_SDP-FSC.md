# Sound Production Method SP-181 — Spectral Dynamics Processor / Frequency-Selective Compander (SDP-FSC)

**Layer:** absolute (sound production — Post-Processing / DSP)
**Candidate code path:** `sound/effects/spectral_dynamics.py`

## Overview

The Spectral Dynamics Processor / Frequency-Selective Compander (SDP-FSC) is a unified STFT-domain dynamics processing framework that independently applies compression, expansion, and gating to individual frequency bins or perceptually grouped critical bands. Unlike time-domain dynamics processors (SP-008 multiband DRC, SP-073 TSDE, SP-107 LBL) that operate on the full-band or split-band amplitude envelope, SDP-FSC operates on the short-time Fourier transform magnitude, computing a per-bin gain curve with independent threshold, ratio, attack, and release per frequency region.

Three unified modes:
1. **Spectral Gate** — per-bin binary or soft-knee gating for noise reduction and creative spectral muting
2. **Spectral Compander** — per-bin continuous gain curve with compression (ratio > 1) or expansion (ratio < 1)
3. **De-Esser** — sibilance-band (4–8 kHz) spectral compression with fast attack (1–5 ms)

## Technical Mechanics

### STFT Analysis–Modification–Resynthesis Pipeline

**Analysis:** Signal $x[n]$ is windowed with a Hanning window of length $L$ and hop size $H = L/4$ (75% overlap). The FFT of each frame produces the complex spectrum $X[k,m] = |X[k,m]| e^{j\phi[k,m]}$.

**Noise Floor Estimation:** Per-bin noise floor $N[k]$ estimated via minimum statistics (Martin 2001) over a sliding window of 0.5–2 seconds, or from the first $K$ frames assumed noise-only.

**Per-Bin Gain:** For each bin $k$ and frame $m$, the raw gain $G_{\text{raw}}[k,m]$ is computed from the threshold $T[k]$, ratio $R$, and knee width $W$:

$$G_{\text{raw}}(|X|) = \begin{cases}
1, & |X| \leq T - W/2 \\
\left(\frac{|X|}{T}\right)^{1/R - 1}, & T - W/2 < |X| \leq T + W/2 \\
\left(\frac{T}{|X|}\right)^{1 - 1/R}, & |X| > T + W/2
\end{cases}$$

For gate mode, $R \to \infty$ below threshold gives $G \to G_{\text{floor}}$.

**Envelope Follower Smoothing:**

$$G[k,m] = \begin{cases}
\alpha_a G[k,m-1] + (1-\alpha_a) G_{\text{raw}}[k,m], & G_{\text{raw}} < G[k,m-1] \\
\alpha_r G[k,m-1] + (1-\alpha_r) G_{\text{raw}}[k,m], & G_{\text{raw}} \geq G[k,m-1]
\end{cases}$$

$$\alpha_a = \exp\left(-\frac{H}{\tau_a f_s}\right), \quad \alpha_r = \exp\left(-\frac{H}{\tau_r f_s}\right)$$

**Apply Gain:** $Y[k,m] = G[k,m] \cdot X[k,m]$ (original phase preserved).

**Resynthesis:** Overlap-add ISTFT with the same window.

### Complexity

| Operation | Cost |
|-----------|------|
| STFT (FFT) | $\mathcal{O}(L \log L)$ per frame |
| Per-bin gain + envelope | $\mathcal{O}(L)$ per frame |
| ISTFT (IFFT) | $\mathcal{O}(L \log L)$ per frame |
| **Total** | $\mathcal{O}(L \log L \cdot M)$, $M = N/H$ |

### Python/NumPy Implementation Sketch

```python
import numpy as np
from scipy.signal import stft, istft

class SpectralDynamicsProcessor:
    """STFT-domain frequency-selective dynamics processor."""

    def __init__(self, fft_size=2048, hop_size=512, fs=44100.0):
        self.fft_size = fft_size
        self.hop_size = hop_size
        self.fs = fs
        self.num_bins = fft_size // 2 + 1

    def estimate_noise_floor(self, X_mag, method="first_frames", n_frames=10):
        if method == "first_frames":
            return np.mean(X_mag[:, :n_frames], axis=1)
        elif method == "min_statistics":
            return np.min(X_mag, axis=1)

    def compute_gain(self, X_mag, threshold, ratio=1.0, knee=1.0,
                     mode="gate", floor_gain=0.0):
        T = np.asarray(threshold)[:, np.newaxis]
        G = np.ones_like(X_mag)

        if mode == "gate":
            G[X_mag <= T] = floor_gain
        else:
            lower = T - knee / 2
            upper = T + knee / 2
            # Below knee
            below = X_mag <= lower
            if ratio < 1.0:  # expansion
                G[below] = (X_mag[below] / T[below]) ** (1.0/ratio - 1.0)
            # In knee (linear interpolation)
            in_knee = (X_mag > lower) & (X_mag <= upper)
            if ratio != 1.0 and np.any(in_knee):
                G_knee_hi = (T[in_knee] / X_mag[in_knee]) ** (1.0 - 1.0/ratio)
                G[in_knee] = 1.0 + ((X_mag[in_knee] - lower[in_knee]) / knee) * (G_knee_hi - 1.0)
            # Above knee
            above = X_mag > upper
            if ratio > 1.0:  # compression
                G[above] = (T[above] / X_mag[above]) ** (1.0 - 1.0/ratio)
        return G

    def smooth_gain(self, G_raw, attack_ms=10.0, release_ms=100.0):
        aa = np.exp(-self.hop_size / (attack_ms * 1e-3 * self.fs))
        ar = np.exp(-self.hop_size / (release_ms * 1e-3 * self.fs))
        G = np.zeros_like(G_raw)
        G[:, 0] = G_raw[:, 0]
        for m in range(1, G_raw.shape[1]):
            is_attack = G_raw[:, m] < G[:, m-1]
            G[:, m] = np.where(is_attack,
                aa * G[:, m-1] + (1-aa) * G_raw[:, m],
                ar * G[:, m-1] + (1-ar) * G_raw[:, m])
        return G

    def process(self, x, threshold, ratio=1.0, knee=1.0,
                mode="gate", attack_ms=10.0, release_ms=100.0,
                noise_floor=None, floor_gain=0.0):
        f, t, X = stft(x, fs=self.fs, window='hann',
                       nperseg=self.fft_size,
                       noverlap=self.fft_size - self.hop_size)
        X_mag, X_phase = np.abs(X), np.angle(X)

        if noise_floor is None:
            noise_floor = self.estimate_noise_floor(X_mag)
        if np.isscalar(threshold) and threshold <= 0:
            threshold = noise_floor * 1.5

        G_raw = self.compute_gain(X_mag, threshold, ratio, knee, mode, floor_gain)
        G = self.smooth_gain(G_raw, attack_ms, release_ms)
        Y = G * X_mag * np.exp(1j * X_phase)

        _, y = istft(Y, fs=self.fs, window='hann',
                     nperseg=self.fft_size,
                     noverlap=self.fft_size - self.hop_size)
        return y[:len(x)]
```

## Musical Elements Framework

| Element | How SDP-FSC Controls It |
|---------|-------------------------|
| **PITCH** | Pitch preserved via original-phase resynthesis. Spectral compression flattens envelope (reduces brightness); spectral expansion enhances partial contrast. |
| **RHYTHM** | Sample-count-preserving. Attack/release times shape feel: fast (1/10 ms) = percussive gating; slow (50/500 ms) = smooth dynamics. Tempo-synced gate modulation creates rhythmic spectral patterns. |
| **HARMONY** | Harmony preserved. Compression evens chord-tone prominence; expansion emphasizes strongest partial. De-esser targets 4–8 kHz only. |
| **STRUCTURE** | Per-section parameter trajectories: threshold profile $T_s[k]$, ratio $R_s$, attack $\tau_{a,s}$, release $\tau_{r,s}$, mode $m_s$. Section transitions crossfaded 10–50 ms. |
| **TEXTURE** | Primary output dimension. Gate = spectral sparseness/density. Compression = homogeneous. Expansion = articulated, detailed. Per-band gate/compress mix creates multi-texture layers. |

## UnitMatrix Integration

| Component | Mapping |
|-----------|---------|
| **Voices (rows)** | Each voice gets independent SDP-FSC with own $(\mathbf{T}_v, R_v, \tau_{a,v}, \tau_{r,v}, m_v)$. Per-voice STFT analysis enables independent spectral dynamics. |
| **Sections (columns)** | Each section $s$ defines parameter vector for all voices. Threshold profile $\mathbf{T}_{v,s}[k]$ is primary section-varying parameter (low = broadband, high = sparse). Can be learned from reference recordings. |
| **Cells (MusicUnit)** | Cell $(v,s)$ receives section parameters interpolated to cell position. Sample-count-exact output (zero-drift safe). |
| **Hybridization** | Pairs with: SP-072 (HPSS — independent gate/compress per stem), SP-008 (DRC — cascaded spectral + broadband dynamics), SP-073 (TSDE — transient shaping pre/post spectral), SP-026 (Phase Vocoder — shared STFT), SP-031 (Spectral Cross-Synthesis — noise-reduced source), SP-107 (LBL — brickwall limiter on output). |

## Pitfalls

1. **Musical noise**: Hard thresholds without smoothing produce isolated tonal artifacts. Mitigation: soft knee, gain smoothing ($\tau > 20$ ms), spectral floor $\beta = 0.01$–$0.1$, per-band grouping.
2. **Phase inconsistency**: Magnitude-only gain leaves phase inconsistent with modified magnitude → smearing. Mitigation: short FFT for percussive material, 87.5% overlap, Griffin-Lim for critical phase quality.
3. **Latency**: Minimum-statistics noise estimation requires 0.5–2 s look-ahead. Mitigation: pre-roll noise estimate or first-frames method.
4. **Transient smearing**: STFT window smears transients across FFT length. Mitigation: adaptive FFT size, transient detection bypass, HPSS pre-separation.
5. **Not a standalone synthesizer**: Requires existing audio buffer (SP-001 through SP-180).
6. **FFT size trade-off**: Large FFT = fine frequency resolution but poor time resolution. Small FFT = good time but coarse frequency. Compromise: 1024–2048 at 75–87.5% overlap.
7. **Threshold calibration**: Material-dependent. Always auto-calibrate from noise floor + margin; provide "learn" function from audio sample.
