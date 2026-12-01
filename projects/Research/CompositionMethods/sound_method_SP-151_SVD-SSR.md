# Sound Production Method SP-151 — Spectral Subspace Decomposition and Resynthesis via Singular Value Decomposition (SVD-SSR)

**Layer:** absolute (Post-Processing / DSP)

**Candidate code path:** `sound/effects/svd_subspace.py`

**One-line description:** Decomposes a magnitude STFT spectrogram via SVD into spectral eigenmodes (U), energy ranking (Σ), and temporal activations (V^T), then resynthesizes a modified version via inverse STFT with Griffin-Lim phase reconstruction. The adaptive basis captures the sound's intrinsic co-variation patterns — unlike fixed-basis spectral methods (phase vocoder, wavelet, sinusoidal model).

---

## Technical Mechanics

### 1. STFT Analysis

Input buffer $x[n]$ → magnitude spectrogram $M$ via $N$-point FFT with frame shift $H$ (typically $N/4$):

$$X(m,k) = \sum_{n=0}^{N-1} x[mH + n]\, w[n]\, e^{-j2\pi kn/N}$$

$$M(m,k) = |X(m,k)|,\quad \phi(m,k) = \angle X(m,k)$$

Result: $M \in \mathbb{R}^{F \times T}$ where $F = N/2 + 1$, $T = \lceil (L-N)/H \rceil$.

### 2. Singular Value Decomposition

$$M = U\Sigma V^T$$

- $U \in \mathbb{R}^{F \times r}$: left singular vectors — spectral eigenmodes (frequency-shape patterns)
- $\Sigma = \text{diag}(\sigma_1,\dots,\sigma_r)$: singular values — energy ranking ($\sigma_1 \ge \sigma_2 \ge \dots \ge \sigma_r > 0$)
- $V \in \mathbb{R}^{T \times r}$: right singular vectors — temporal activation envelopes

$r = \min(F,T)$ for exact reconstruction via `numpy.linalg.svd(M, full_matrices=False)`.

### 3. Randomized SVD (for large spectrograms)

When $F \cdot T \gg 10^6$, the full SVD becomes expensive. The randomized algorithm (Halko et al. 2011):

1. Draw random projection matrix $\Omega \in \mathbb{R}^{T \times (k+p)}$, $\Omega_{ij} \sim \mathcal{N}(0,1)$
2. Project: $Y = M\Omega$
3. Orthogonalize: $Q = \text{orth}(Y)$ via QR decomposition
4. Project into low-dimensional space: $B = Q^T M$
5. Exact SVD of small matrix: $\tilde{U},\Sigma,V^T = \text{SVD}(B)$
6. Lift: $U = Q\tilde{U}$

Cost: $O(FTk + k^3)$ vs $O(FT\min(F,T))$ for full SVD. Oversampling $p = 5$ or $10$.

### 4. Rank-$k$ Approximation (Eckart-Young Theorem)

$$M_k = \sum_{i=1}^{k} \sigma_i u_i v_i^T$$

Optimal least-squares rank-$k$ approximation. **Explained variance fraction:**

$$\text{evf}(k) = \frac{\sum_{i=1}^k \sigma_i^2}{\sum_{i=1}^r \sigma_i^2} \times 100\%$$

Musical sounds: $k_{\text{eff}} \approx 4$–$12$ for 90%+ variance. Scree-plot elbow guides selection.

### 5. Phase Reconstruction

**Original-phase ISTFT** (for light modifications like rank truncation only):

$$x'(t) = \text{ISTFT}(M' \cdot e^{j\phi})$$

**Griffin-Lim iteration** (for basis-modified spectrograms, e.g., cross-source transfer):

$$x^{(0)} = \text{ISTFT}(M' e^{j\phi^{(0)}}),\quad \phi^{(0)} = \text{random}$$

$$X^{(i)} = \text{STFT}(x^{(i)})$$

$$X_R^{(i)} = M' \exp(j \angle X^{(i)})$$

$$x^{(i+1)} = \text{ISTFT}(X_R^{(i)})$$

Typically 32–256 iterations.

### 6. Cross-Source Transfer

$$M_s \xrightarrow{\text{SVD}} U_s \Sigma_s V_s^T,\quad M_t \xrightarrow{\text{SVD}} U_t \Sigma_t V_t^T$$

$$M' = U_t^{(k)} \Sigma_t^{(k)} V_s^{(k)T}$$

The target's spectral shapes animated by the source's temporal pattern.

### 7. Spectral Morphing

For morph parameter $\alpha \in [0,1]$:

$$\Sigma_\alpha = \Sigma_1^{1-\alpha} \Sigma_2^\alpha \quad\text{(geometric interpolation)}$$

$$U_\alpha(k,:) = (1-\alpha)\angle U_1^{(k)} + \alpha\angle U_2^{(k)} \quad\text{(phase interpolation)}$$

$$V_\alpha(k,:) = (1-\alpha) V_1^{(k)} + \alpha V_2^{(k)} \quad\text{(activation interpolation)}$$

$$M_\alpha = U_\alpha \Sigma_\alpha V_\alpha^T$$

### 8. Component Boost / Masking

Selectively amplify or zero out specific eigenmodes:

$$M' = \sum_{i=1}^r g_i \sigma_i u_i v_i^T$$

where $g_i = 1$ (pass), $g_i = 0$ (mask), or $g_i = 10^{d/20}$ (boost by $d$ dB).

---

## Python/NumPy Implementation Sketch

```python
import numpy as np
import librosa

def svd_ssr(x, sr, rank_k=8, mode='truncate', reference=None, alpha=0.5,
            n_fft=2048, hop_length=512, n_iter=64, randomized=True):
    """
    SVD/PCA Spectral Subspace Resynthesis

    Parameters
    ----------
    x : np.ndarray, shape=(n_samples,)
        Input audio buffer.
    sr : int
        Sample rate.
    rank_k : int
        Number of singular components to keep.
    mode : str
        'truncate' | 'transfer' | 'morph' | 'boost' | 'mask'
    reference : np.ndarray or None
        Reference audio for transfer/morph modes.
    alpha : float
        Morph parameter [0,1].
    n_fft : int
        FFT size.
    hop_length : int
        STFT hop length.
    n_iter : int
        Griffin-Lim iterations.
    randomized : bool
        Use randomized SVD for large spectrograms.

    Returns
    -------
    y : np.ndarray
        Resynthesized audio.
    """

    # 1. STFT analysis
    X = librosa.stft(x, n_fft=n_fft, hop_length=hop_length)
    M = np.abs(X)
    phase = np.angle(X)
    F, T = M.shape

    # 2. SVD (full or randomized)
    def compute_svd(matrix, k):
        Fs, Ts = matrix.shape
        r = min(Fs, Ts)
        if randomized and Fs * Ts > 1e6:
            # Randomized SVD (Halko et al. 2011)
            p = 10  # oversampling
            Omega = np.random.randn(Ts, min(k + p, Ts))
            Y = matrix @ Omega
            Q, _ = np.linalg.qr(Y)
            B = Q.T @ matrix
            U_tilde, s, Vt = np.linalg.svd(B, full_matrices=False)
            U = Q @ U_tilde
            return U[:, :k], s[:k], Vt[:k, :]
        else:
            U, s, Vt = np.linalg.svd(matrix, full_matrices=False)
            return U[:, :k], s[:k], Vt[:k, :]

    U, s, Vt = compute_svd(M, rank_k)

    if mode == 'truncate':
        M_mod = U @ np.diag(s) @ Vt

    elif mode in ('transfer', 'morph'):
        # Analyze reference
        X_ref = librosa.stft(reference, n_fft=n_fft, hop_length=hop_length)
        M_ref = np.abs(X_ref)
        U_ref, s_ref, Vt_ref = compute_svd(M_ref, rank_k)

        if mode == 'transfer':
            # Target spectral shapes, source temporal pattern
            M_mod = U_ref @ np.diag(s_ref) @ Vt
        else:
            # Morph between source and reference
            s_alpha = s**(1-alpha) * s_ref**alpha
            U_alpha = (1-alpha) * U + alpha * U_ref
            Vt_alpha = (1-alpha) * Vt + alpha * Vt_ref
            M_mod = U_alpha @ np.diag(s_alpha) @ Vt_alpha

    elif mode == 'boost':
        M_mod = M.copy()
        # Amplify the specified component
        i_comp = 2  # component index (0-indexed)
        gain_db = 6
        gain = 10**(gain_db/20)
        M_mod += (gain - 1) * (s[i_comp] * np.outer(U[:, i_comp], Vt[i_comp, :]))

    elif mode == 'mask':
        M_mod = U @ np.diag(s) @ Vt
        # Zero out first few (strongest) components
        k_omit = 2  # omit strongest 2 components
        M_mod -= sum(s[i] * np.outer(U[:, i], Vt[i, :]) for i in range(k_omit))

    # 3. Phase reconstruction (original phase, simplest)
    X_mod = M_mod * np.exp(1j * phase)
    y = librosa.istft(X_mod, hop_length=hop_length)

    # 4. Optional Griffin-Lim for better quality when phase is modified
    if n_iter > 0 and mode in ('transfer', 'morph'):
        y = librosa.griffinlim(M_mod, n_fft=n_fft, hop_length=hop_length,
                                n_iter=n_iter, window='hann')

    return y


# Convenience wrappers

def svd_truncate(x, sr, rank_k=8):
    """Optimal low-rank spectral approximation (spectral smoothing)."""
    return svd_ssr(x, sr, rank_k, mode='truncate')

def svd_transfer(source, target, sr, rank_k=12):
    """Transfer target's spectral eigenmodes onto source's temporal pattern."""
    return svd_ssr(source, sr, rank_k, mode='transfer', reference=target)

def svd_morph(source, target, sr, rank_k=12, alpha=0.5):
    """Spectral morph between source and target."""
    return svd_ssr(source, sr, rank_k, mode='morph', reference=target, alpha=alpha)

def svd_boost(x, sr, rank_k=8, component=2, gain_db=6):
    """Boost a specific spectral eigenmode."""
    # For boost mode, we need the full rank for reconstruction
    return svd_ssr(x, sr, rank_k=max(rank_k, component+3), mode='boost')
```

---

## Musical Elements Framework

| Element | Implementation |
|---------|---------------|
| **PITCH** | Pitch-agnostic (operates on spectral shape, not f0). Rank truncation can subtly erase weak partials; cross-source transfer can create pitch-ambiguous hybrids. |
| **RHYTHM** | $V^T$ encodes temporal activation per eigenmode. First column is the dominant envelope. Swapping $V$ between sources transfers rhythmic identity. |
| **HARMONY** | $U$ encodes harmonic/inharmonic structure. SVD does not enforce harmonicity — bells/gongs produce non-integer eigenmodes. Cross-source transfer fuses harmonic frameworks. |
| **STRUCTURE** | $V$ rows contain macro-form (verse-chorus blocks). Mid-rank amplification reveals masked structural patterns. Section boundaries appear as discontinuities in $V$. |
| **TEXTURE** | Singular value distribution $(\sigma_1,\dots,\sigma_r)$ is a texture fingerprint. Scree slope $s > 2$ → tonal, $s \approx 1$ → balanced, $s < 0.5$ → noisy. |

---

## UnitMatrix Integration

**Voices = rows = independent audio buffers.** Each voice rendered through its synthesis chain provides the input. Per-row SVD parameters control the spectral subspace processing independently.

**Sections = columns = rank and mode selectors.** Per-section parameters: `rank_k`, `mode` (truncate/transfer/morph/boost/mask), `reference`, `alpha`, `griffin_lim_iters`, `component`, `gain_db`.

**Produce dispatch:** `produce(midi_path, method="SP-151", params=...)`

Stage order: **per-row source → per-row EQ (SP-007) → SVD-SSR → spatialize (SP-021/SP-053/SP-119) → space/tail → bus dynamics → loudness (SP-126) → dither (SP-122)**

---

## Pitfalls

1. **Phase reconstruction quality** — use original phase for light modifications; Griffin-Lim for basis-modified spectrograms.
2. **Rank selection** — use scree-plot elbow; too low = thin/hollow; too high = retains noise.
3. **Spectral basis misalignment** — cross-source transfer requires matching frequency axis grids.
4. **Computational cost** — full SVD $O(FT\min(F,T))$; use randomized SVD for $FT > 10^6$.
5. **Double processing of stereo** — encode M/S, process independently, decode back.
6. **Transient smearing** — low $k$ removes high-rank transient components. Use gated sustain-only processing.
7. **Memory pressure** — process long files in 10-second overlapping chunks with crossfade.
8. **Over-processing** — apply to 1-2 voices per arrangement, not all 12.

---

## References

- Eckart & Young (1936), *Psychometrika* 1(3), 211–218 — Eckart-Young theorem
- Golub & Van Loan (2013), *Matrix Computations*, 4th ed. — full/randomized SVD
- Griffin & Lim (1984), *IEEE Trans. Acoustics* 32(2), 236–243 — Griffin-Lim algorithm
- Klingbeil (2009), *Ph.D. Dissertation, Princeton* — spectral editing with SVD
- Roma, Green & Tremblay (2020), *DAFx 2020* — audio morphing with NMF/SVD
- Halko, Martinsson & Tropp (2011), *SIAM Review* 53(2), 217–288 — randomized SVD
- Pearson (1901), *Philosophical Magazine* 2(6), 559–572 — original PCA