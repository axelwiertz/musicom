# Optimal Transport Spectral Morphing (OTSM) — SP-166

**Layer:** absolute (sound production — Post-Processing / DSP)
**Candidate code path:** `sound/effects/spectral_morph.py`

**Summary-table row:**
`|| **SP-166** | Optimal Transport Spectral Morphing (OTSM) | **Post-Processing / DSP** | Spectral Morph / Timbre Interpolation | Morphs between two audio spectra via Wasserstein-2 optimal transport, producing smooth timbral interpolation without crossfade artifacts. NMF decomposition extracts spectral bases; optimal transport (Sinkhorn algorithm) pairs them; displacement interpolation (McCann 1997) slides spectral mass from source to target frequencies along the Wasserstein geodesic. HPSS pre-processing splits harmonic/percussive components for independent morph control. Phase reconstructed via PGHI or Griffin-Lim. $\mathcal{O}(I \cdot K \cdot F \cdot T)$ NMF + $\mathcal{O}(K^2)$ Sinkhorn per sound pair. Candidate: `sound/effects/spectral_morph.py`. |`

---

## Extended Write-Up

### Source

- Roma, G., Green, O., & Tremblay, P. A. (2020). "Audio morphing using matrix decomposition and optimal transport." *Proc. DAFx-20*, Vienna, Austria.
- Bonneel, N., Van De Panne, M., Paris, S., & Heidrich, W. (2011). "Displacement interpolation using Lagrangian mass transport." *ACM Transactions on Graphics* 30(4), 1–12.
- Peyré, G., & Cuturi, M. (2019). "Computational optimal transport: With applications to data science." *Foundations and Trends in Machine Learning* 11(5–6), 355–607.
- McCann, R. J. (1997). "A convexity principle for interacting gases." *Advances in Mathematics* 128(1), 153–179.
- Kazazis, S., Depalle, P., & McAdams, S. (2016). "Sound morphing by audio descriptors and parameter interpolation." *Proc. DAFx-16*, Brno, Czech Republic.
- Slaney, M., Covell, M., & Lassiter, B. (1996). "Automatic Audio Morphing." *Proc. ICASSP*, Atlanta, GA.
- Villani, C. (2009). *Optimal Transport: Old and New*. Grundlehren der mathematischen Wissenschaften, Vol. 338. Springer.
- Flamary, R., & Courty, N. (2017). "POT: Python Optimal Transport library." *Journal of Machine Learning Research* 18, 1–5.

### Description

Optimal Transport Spectral Morphing (OTSM) generates a continuous, perceptually smooth timbral interpolation between two audio signals — a **source** sound and a **target** sound — by treating their spectral energy distributions as probability measures and computing the minimal-cost transport plan (Wasserstein distance / Earth Mover's Distance) that warps one spectrum into the other.

The morph parameter $\alpha \in [0,1]$ controls the interpolation: $\alpha = 0$ yields the source, $\alpha = 1$ yields the target, and intermediate values produce hybrid timbres that smoothly blend spectral features without the phase cancellation, spectral hole-punching, or "flanging" artifacts of direct crossfading or linear STFT magnitude interpolation.

Two primary architectures:

1. **NMF-Component Morphing** (Roma et al. 2020): Both source and target magnitude spectrograms are decomposed via NMF into spectral basis matrices $W^s, W^t$ and activation matrices $H^s, H^t$. The spectral bases are paired via optimal transport: a cost matrix $C_{ij} = d(w_i^s, w_j^t)$ (Euclidean or symmetrized KL divergence), and the Wasserstein-2 transport plan $\Gamma^*$ is found. Interpolated bases $\tilde{W}(\lambda) = (1-\lambda)W^s + \lambda\Gamma^*(W^t)$ drive the source activations $H^s$, producing the morphed spectrogram $\tilde{V} = \tilde{W}(\lambda) H^s$. Phase reconstructed via PGHI or Griffin-Lim.

2. **Frame-Level Wasserstein Barycenter** (Bonneel et al. 2011): Each STFT frame's magnitude spectrum is normalized to a probability distribution. The 2-Wasserstein barycenter between source and target frame distributions is computed per time step, yielding displacement-interpolated spectra. Phase propagated via instantaneous frequency (IF) from the source. Handles arbitrary sound pairs without NMF pre-processing.

The key insight: **Wasserstein distance provides a geodesic in probability space** — linear interpolation in Wasserstein space (McCann's displacement interpolation) corresponds to physically meaningful "sliding" of spectral mass from source frequencies to target frequencies, not the "fading" of direct magnitude interpolation.

### Technical Mechanics

**Wasserstein-2 distance** between probability measures $\mu, \nu$ on $\mathbb{R}^d$:

$$W_2(\mu, \nu) = \left( \inf_{\pi \in \Pi(\mu,\nu)} \int_{\mathbb{R}^d \times \mathbb{R}^d} \|x - y\|^2 \, d\pi(x,y) \right)^{1/2}$$

**Discrete Kantorovich problem** for spectral histograms with $n$ frequency bins:

$$W_2(\mu, \nu)^2 = \min_{\Gamma \in \mathbb{R}_+^{n \times n}} \sum_{i=1}^n \sum_{j=1}^n C_{ij} \Gamma_{ij}$$

subject to $\sum_j \Gamma_{ij} = \mu_i$, $\sum_i \Gamma_{ij} = \nu_j$, $\Gamma_{ij} \ge 0$ with $C_{ij} = \|f_i - f_j\|^2$.

**Displacement interpolation** (McCann 1997) for morph factor $\lambda$:

$$\mu_\lambda = \left( \sum_i \sum_j \Gamma_{ij}^* \, \delta_{(1-\lambda)x_i + \lambda y_j} \right) / Z$$

For 1D distributions (single spectral frame), this reduces to **quantile interpolation**:

$$\mu_\lambda = ((1-\lambda)F_\mu^{-1} + \lambda F_\nu^{-1})\# \mathcal{U}[0,1]$$

computable in $\mathcal{O}(n \log n)$ by sorting.

**NMF cross-synthesis with optimal transport**:

1. Decompose source: $V^s \approx W^s H^s$ (KL-NMF, rank $K$)
2. Decompose target: $V^t \approx W^t H^t$ (KL-NMF, rank $K$)
3. Cost matrix: $C_{ij} = \|w_i^s - w_j^t\|_2^2$
4. Solve OT: $\Gamma^* = \text{Sinkhorn}(C, \mathbf{1}/K, \mathbf{1}/K, \varepsilon)$
5. Interpolate bases: $\tilde{w}_i(\lambda) = (1-\lambda) w_i^s + \lambda \sum_j \Gamma_{ij}^* w_j^t$
6. Reconstruct: $\tilde{V}(\lambda) = \tilde{W}(\lambda) H^s$
7. Synthesize audio: $y = \text{PGHI}(\tilde{V}(\lambda), \text{source phase})$ or Griffin-Lim

**Phase reconstruction**:
- **PGHI** (Průša & Søndergaard 2016): Phase gradient heap integration — real-time, non-iterative
- **Griffin-Lim** (Griffin & Lim 1984): Iterative STFT→waveform→STFT projection, 50–100 iterations

**HPSS pre-processing** (optional): Decompose both sounds into harmonic + percussive components via median-filtering, morph independently with two knobs $\lambda_h$ and $\lambda_p$.

### Python/NumPy Implementation Sketch

```python
import numpy as np
from scipy.signal import stft, istft
from scipy.optimize import linear_sum_assignment

def ot_spectral_morph(source_audio, target_audio, alpha=0.5, fs=44100,
                      nperseg=2048, noverlap=1536):
    """
    Frame-level Wasserstein-2 spectral morph between two audio signals.
    
    Parameters
    ----------
    source_audio : np.ndarray (N_s,)
    target_audio : np.ndarray (N_t,)
    alpha : float in [0,1], morph factor (0=source, 1=target)
    fs : int, sample rate
    nperseg : int, STFT window length
    noverlap : int, STFT overlap
    
    Returns
    -------
    morphed : np.ndarray (N_s,) — same length as source
    """
    # STFT: magnitude + phase
    f, t_s, Zxx_s = stft(source_audio, fs, nperseg=nperseg, noverlap=noverlap)
    f, t_t, Zxx_t = stft(target_audio, fs, nperseg=nperseg, noverlap=noverlap)
    
    mag_s = np.abs(Zxx_s)   # (F, T_s)
    mag_t = np.abs(Zxx_t)   # (F, T_t)
    phase_s = np.angle(Zxx_s)
    
    # Frequency bin centers for cost matrix
    freq_bins = f  # (F,)
    
    # Build cost matrix: squared distance between frequency bins
    C = (freq_bins[:, None] - freq_bins[None, :]) ** 2  # (F, F)
    
    # For each frame, compute 1D Wasserstein-2 barycenter
    F, T = mag_s.shape
    morphed_mag = np.zeros_like(mag_s)
    
    # Frequency grid for cumulative distribution
    # For 1D, Wasserstein-2 barycenter = quantile interpolation
    # Sort frequencies by bin index (they already are)
    freqs = freq_bins  # (F,)
    
    for t in range(T):
        # Normalize to probability distributions
        p_s = mag_s[:, t] / (mag_s[:, t].sum() + 1e-10)
        
        # Find nearest target frame (or use DTW alignment)
        t_idx = min(t, mag_t.shape[1] - 1)
        p_t = mag_t[:, t_idx] / (mag_t[:, t_idx].sum() + 1e-10)
        
        # Cumulative distribution functions
        cdf_s = np.cumsum(p_s)
        cdf_t = np.cumsum(p_t)
        
        # Quantile functions (inverse CDF)
        # For 1D, the Wasserstein-2 barycenter's quantile function
        # is the linear interpolation of the two quantile functions
        # Evaluate at uniform grid
        u = np.linspace(0, 1, F)
        
        # Quantile functions: map probability → frequency
        q_s = np.interp(u, cdf_s, freqs)
        q_t = np.interp(u, cdf_t, freqs)
        
        # Interpolated quantile
        q_alpha = (1 - alpha) * q_s + alpha * q_t
        
        # Map back to density via histogram
        hist, _ = np.histogram(q_alpha, bins=np.concatenate([freqs, [freqs[-1]+1]]), 
                               density=True)
        morphed_mag[:, t] = hist * (freqs[-1] - freqs[0]) / F
    
    # Reconstruct with source phase
    Zxx_morph = morphed_mag * np.exp(1j * phase_s)
    
    # ISTFT
    _, morphed = istft(Zxx_morph, fs, nperseg=nperseg, noverlap=noverlap)
    
    return morphed


# NMF-based architecture (higher quality, offline)
from sklearn.decomposition import NMF

def nmf_ot_morph(source_audio, target_audio, alpha=0.5, fs=44100,
                 n_components=16, nperseg=2048, noverlap=1536, 
                 n_iter_griffin_lim=50):
    """
    NMF + optimal transport spectral morph.
    """
    f, t_s, Zxx_s = stft(source_audio, fs, nperseg=nperseg, noverlap=noverlap)
    f, t_t, Zxx_t = stft(target_audio, fs, nperseg=nperseg, noverlap=noverlap)
    
    mag_s = np.abs(Zxx_s)
    mag_t = np.abs(Zxx_t)
    
    # NMF decomposition
    nmf = NMF(n_components=n_components, init='random', random_state=0)
    W_s = nmf.fit_transform(mag_s)       # (F, K)
    H_s = nmf.components_                # (K, T_s)
    
    nmf2 = NMF(n_components=n_components, init='random', random_state=1)
    W_t = nmf2.fit_transform(mag_t)
    
    # Cost matrix between spectral bases
    C = np.zeros((n_components, n_components))
    for i in range(n_components):
        for j in range(n_components):
            C[i, j] = np.sum((W_s[:, i] - W_t[:, j]) ** 2)
    
    # Hungarian algorithm for optimal assignment (exact OT for equal masses)
    row_ind, col_ind = linear_sum_assignment(C)
    
    # Interpolated basis
    W_alpha = np.zeros_like(W_s)
    for i, j in zip(row_ind, col_ind):
        W_alpha[:, i] = (1 - alpha) * W_s[:, i] + alpha * W_t[:, j]
    
    # Reconstruct
    mag_morph = W_alpha @ H_s
    
    # Griffin-Lim phase reconstruction
    Zxx_morph = mag_morph * np.exp(1j * 2 * np.pi * np.random.rand(*mag_morph.shape))
    for _ in range(n_iter_griffin_lim):
        _, x = istft(Zxx_morph, fs, nperseg=nperseg, noverlap=noverlap)
        _, Zxx_new = stft(x, fs, nperseg=nperseg, noverlap=noverlap)
        Zxx_morph = mag_morph * np.exp(1j * np.angle(Zxx_new))
    
    _, morphed = istft(Zxx_morph, fs, nperseg=nperseg, noverlap=noverlap)
    return morphed
```

### Musical Elements Framework

**PITCH**: Pitch encoded in spectral basis vectors $W$ (NMF architecture). OT pairing maps source pitch structures to target pitch structures. For frame-level morphing, pitch interpolation is implicit: spectral mass slides from source formant/partial frequencies to target frequencies along the Wasserstein geodesic.

**RHYTHM**: Rhythm carried by activation matrix $H^s$ (NMF architecture) — source temporal structure preserved. In frame-level morphing, DTW pre-warping aligns source and target temporal structures.

**HARMONY**: Harmonic content handled by spectral distributions. OT displacement interpolation preserves spectral envelope shape while smoothly shifting formant/partial energies. HPSS pre-processing allows independent harmonic-content and percussive-content morphing.

**STRUCTURE**: Macro-form is a trajectory $\lambda(t)$ in morph space:
- Linear morph: $\lambda(t) = t/T$ — gradual source→target
- Cyclic morph: $\lambda(t) = 0.5 + 0.5\sin(2\pi t/P)$ — periodic timbral oscillation
- Multi-target morph: $\lambda(t)$ visits a sequence of targets
- Reverse morph: $\lambda(t) = 1 - t/T$ — target back to source

**TEXTURE**: NMF rank $K$ controls texture granularity:
- Low $K$ (2–4): coarse spectral morph
- Medium $K$ (8–16): good balance for most sounds
- High $K$ (32–64): fine-grained, but phase artifacts increase

### UnitMatrix Integration

**Voices (rows)**: Each voice is an independent OTSM channel with its own source-target pair and $\lambda$ trajectory. Shared $\lambda(t)$ coordinates morph across voices.

**Sections (columns)**: Each section defines $\lambda_s$ and optional target index. Section boundaries align with morph parameter changes.

**Cells (MusicUnit)**: Pre-rendered audio at morph parameter $\lambda_s$, sample-count exact (zero-drift safe).

### Pitfalls

1. **Computational cost**: NMF $\mathcal{O}(I \cdot K \cdot F \cdot T)$ + Sinkhorn $\mathcal{O}(K^2)$ per sound pair. Pre-compute offline, cache $W$ and $H$.
2. **Phase reconstruction**: PGHI fast but pre-echo on transients; Griffin-Lim higher quality but slower.
3. **NMF rank sensitivity**: Too low $K$ loses detail; too high $K$ overfits. Rule: $K=8$ monophonic, $K=16$ polyphonic, $K=32$ complex.
4. **NMF initialization**: Random seeds produce different morphs. Use SVD-based deterministic init.
5. **Duration mismatch**: NMF architecture uses source activations $H^s$ only, discarding $H^t$ — preserves source rhythm but loses target temporal structure.
6. **Spectral basis pairing ambiguity**: Very different sounds (sine vs. noise) produce diffuse transport plans. Use symmetrized KL divergence instead of Euclidean cost.
7. **Distinction from SP-026 (Phase Vocoder)**: SP-026 uses STFT with phase unwrapping for morphing; OTSM uses optimal transport for geodesic spectral interpolation.
8. **Distinction from SP-031 (Spectral Cross-Synthesis)**: SP-031 applies one spectral envelope to another source; OTSM interpolates full spectral distributions via OT.
9. **Distinction from SP-123 (Dynamic Convolution)**: SP-123 convolves with time-varying IR; OTSM morphs spectra via transport of probability mass.
10. **Distinction from SP-151 (SVD Subspace)**: SP-151 decomposes single spectrogram into eigenmodes; OTSM uses OT between two separate sounds.