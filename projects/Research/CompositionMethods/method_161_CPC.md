# Cox Process Composition (CPC) — Method 161

**Paradigm:** Stochastic
**Acronym:** CPC
**Layer:** concrete
**Classification:** Tonal Gravity = Moderate (Intensity-guided) · Metric Binding = Continuous/Fluid · Memory Depth = Meso/Stochastic Intensity Horizon · Time Complexity = $\mathcal{O}(G + N \log N)$ thinning; LGCP $\mathcal{O}(G^3)$ GP + $\mathcal{O}(G + N \log N)$ thinning; MMCP $\mathcal{O}(S^2 + N \log N)$

---

## 1. Overview

Cox Process Composition (CPC) generates musical event sequences from a **Cox (doubly stochastic Poisson) process** (Cox 1955): a point process where the intensity function $\Lambda(t) \ge 0$ is itself a stochastic process. This two-level randomness separates **texture/density planning** (the intensity path) from **individual event placement** (the Poisson conditional on that path). The intensity path creates textural arcs, phrase boundaries, and density climaxes before individual events are sampled.

**Key distinction**: Unlike a standard Poisson process (where events occur independently at a fixed rate) or an inhomogeneous Poisson process (where the rate is a deterministic function of time), the Cox process allows the rate to evolve stochastically — the randomness has TWO layers. This produces **overdispersion**: $\mathrm{Var}[N(t)] > \mathrm{E}[N(t)]$, which manifests musically as **clustered/contrasting textures** (bursts of notes separated by silences) — a hallmark of real music.

CPC is the stochastic-process counterpart to 045 HPSEC (self-exciting Hawkes, deterministic given history) and 053 LFC (step-length distribution, not event-rate). It is the intensity-domain sibling of 061 GPC (which models pitch as a GP — CPC models event density as a stochastic process).

---

## 2. Mathematical Foundation

### 2.1 Definition

Let $\xi$ be a random measure (the driving stochastic intensity). A random measure $\eta$ is a **Cox process directed by $\xi$** if:

$$\mathcal{L}(\eta \mid \xi = \mu) \text{ is a Poisson process with intensity measure } \mu$$

In simpler terms:
1. Draw a realization $\Lambda(t)$ from a stochastic process.
2. Conditional on $\Lambda(t)$, events follow a Poisson process with that intensity.

### 2.2 Key Properties

- **Mean count**: $\mathrm{E}[N(t)] = \int_0^t \mathrm{E}[\Lambda(s)] \, ds$
- **Variance count**: $\mathrm{Var}[N(t)] = \int_0^t \mathrm{E}[\Lambda(s)] \, ds + \iint_{[0,t]^2} \mathrm{Cov}[\Lambda(u), \Lambda(v)] \, du\,dv$
- **Fano factor**: $F(t) = \mathrm{Var}[N(t)] / \mathrm{E}[N(t)] \ge 1$ (strictly > 1 for any stochastic $\Lambda$)

The Fano factor $F$ is the primary tension/density dial: $F = 1$ recovers a Poisson process (steady, undifferentiated); $F \gg 1$ produces bursty, clustered textures.

### 2.3 Generation Algorithm (Thinning)

```
1.  Sample intensity path Λ(t) on [0, T] at resolution Δt.
2.  Let Λ_max = max_t Λ(t).
3.  Draw candidate homogeneous Poisson process with rate Λ_max:
    N_cand ~ Poisson(Λ_max · T)
    t_i ~ Uniform[0, T], sorted
4.  Accept each candidate with probability Λ(t_i) / Λ_max.
5.  Assign marks (pitch, velocity, duration) from Λ-conditioned distributions.
6.  Quantize to tick grid: onset = round(t_i / tick_dur) · tick_dur.
```

---

## 3. Variants

### 3.1 Log-Gaussian Cox Process (LGCP)

$$\log \Lambda(t) \sim \mathcal{GP}\big(m(t),\, k(t, t')\big)$$

The log-intensity is a Gaussian Process with kernel $k$. The GP correlation lengthscale $\ell$ sets the characteristic timescale of textural arcs:
- $\ell \approx 1$ beat: rapid, nervous texture alternation
- $\ell \approx 8$ bars: slow, epic density swells

Kernel choices:
- **Matérn(3/2)**: moderate smoothness — the default for musical arcs
- **RBF/SE**: infinitely smooth — for very gradual crescendi/diminuendi
- **Periodic**: repeating density patterns — ostinato/chord-pulse intensity
- **Rational Quadratic**: multi-scale texture variation

Mean function $m(t)$ encodes macro-form: e.g., $m(t) = 2e^{-(t-\mu)^2/(2\sigma^2)}$ for a single climax arc.

### 3.2 Shot-Noise Cox Process (SNCP)

$$\Lambda(t) = \mu + \sum_{i: t_i < t} h(t - t_i) \cdot \Gamma_i$$

Each "primary" event at $t_i$ spawns a random-magnitude intensity bump that decays exponentially: $h(u) = e^{-u/\tau}$. The $\Gamma_i \sim \mathrm{Exp}(\theta)$ are independent magnitudes. This produces **burst clusters**: each primary creates a short-lived window of elevated event probability.

- $\mu$ = baseline density (quiet)
- $\tau$ = cluster duration (short $\tau$ = tight rhythmic cells, long $\tau$ = extended textural clouds)
- $\theta$ = magnitude dispersion (low $\theta$ = homogeneous clusters, high $\theta$ = wide-ranging burst sizes)

### 3.3 Markov-Modulated Cox Process (MMCP)

$$\Lambda(t) = \lambda_{S(t)}$$

where $S(t)$ is a continuous-time Markov chain with $K$ states and generator matrix $Q$. Each state $j$ has:
- $\lambda_j$ = event rate (density regime)
- $H_j$ = harmonic vocabulary (scale, chord progression)
- $R_j$ = register range

State sojourn times follow $\mathrm{Exp}(-Q_{jj})$, setting expected section length $E[\tau_j] = -1/Q_{jj}$. The chain defines section boundaries and their probabilistic durations.

---

## 4. Musical Elements Framework

| Element | CPC Role |
|---------|----------|
| **PITCH** | Not generated by the Cox process (which governs timing). Pitch is attached as a mark correlated with $\Lambda(t)$: high intensity → narrow pitch range (dense clusters); low intensity → wide pitch range (spread, sparse). Independent LGCP/MMCP per voice, or coupled via multi-output GP. |
| **RHYTHM** | THE primary target. The Cox process generates all onset times. IOIs are conditionally independent exponential given $\Lambda(t)$. The Fano factor $F$ controls burstiness ($F \approx 1$ = metronomic, $F \gg 1$ = clustered/grouped). The correlation lengthscale $\ell$ (LGCP) or decay $\tau$ (SNCP) controls the timescale of density variation. |
| **HARMONY** | Indirect. In MMCP, each Markov state $j$ has a harmonic vocabulary. In LGCP, chord changes can trigger when $\Lambda(t)$ crosses a threshold. Per-voice coupled intensities provide harmonic synchronisation. |
| **STRUCTURE** | Macro-form = the intensity schedule across sections: per-section $m_s(t)$, $\ell_s$ (LGCP); $\mu_s$, $\tau_s$ (SNCP); $Q$ matrix, $\lambda$-vector (MMCP). The Fano profile $F(t)$ is the tension curve. The MMCP $Q$ matrix encodes a probabilistic section graph (Intro→Verse→Chorus→Bridge→Outro). |
| **TEXTURE** | Texture = the intensity path itself. High $\Lambda(t)$ = dense, tutti; low $\Lambda(t)$ = sparse, soloistic. The kernel lengthscale $\ell$ controls texture variation speed. Multi-voice correlation (shared GP / cluster centres) creates coordinated tutti/divisi textures at controllable coherences. |

---

## 5. UnitMatrix Integration

- **Voices = rows**: Each voice $v$ gets its own Cox process with independent intensity $\Lambda_v(t)$ or, for harmonic coherence, voices share an intensity process and differ only in mark distributions. Cross-voice correlation $\rho_{vw}$ in the GP kernel (LGCP) or shared shot-noise cluster centres sets the ensemble texture blend.

- **Sections = columns**: Section $s$ has parameter set $\theta_s$ controlling the intensity process. Section seams at time $T_s$: for LGCP, the GP sample continues smoothly ($C^0$ continuity at the seam). For MMCP, the seam is the Markov jump instant.

- **Cells = MusicUnit**: Cell $(v,s)$ receives events from voice $v$'s Cox process restricted to window $[T_s, T_{s+1})$. Expected event count $E[N_{vs}] = \int_{T_s}^{T_{s+1}} \Lambda_v(t) dt$. Marks sampled from per-cell distributions. Zero-drift invariant maintained by fixing cell end time $T_{s+1}$: overflow events are truncated, deficits leave rests.

- **Candidate code path**: `generators/cox_process.py`

---

## 6. Python Implementation Sketch

```python
import numpy as np
from scipy.spatial.distance import cdist

class CoxProcessGenerator:
    """Generate event sequences from a Cox (doubly stochastic Poisson) process."""
    
    def __init__(self, tick_rate=480, ticks_per_beat=480):
        self.tick_rate = tick_rate
        self.ticks_per_beat = ticks_per_beat
        
    def sample_lgcp(self, T, lengthscale=4.0, mean_func=None, seed=None):
        """Sample log-intensity from a GP (LGCP variant)."""
        if seed is not None:
            np.random.seed(seed)
        n_grid = int(T * self.tick_rate / 16)  # coarse grid for GP
        t_grid = np.linspace(0, T, n_grid)
        # Matérn(3/2) kernel
        dists = cdist(t_grid.reshape(-1,1), t_grid.reshape(-1,1))
        K = (1 + np.sqrt(3)*dists/lengthscale) * np.exp(-np.sqrt(3)*dists/lengthscale)
        K += 1e-6 * np.eye(n_grid)  # jitter
        f = np.random.multivariate_normal(np.zeros(n_grid), K)
        if mean_func is not None:
            f += mean_func(t_grid)
        Lambda = np.exp(f)
        return t_grid, Lambda
    
    def thin(self, Lambda, t_grid, T):
        """Thinning: generate events from intensity path."""
        Lambda_max = np.max(Lambda)
        n_cand = np.random.poisson(Lambda_max * T)
        t_cand = np.sort(np.random.uniform(0, T, size=n_cand))
        # Interpolate intensity at candidate times
        idx = np.searchsorted(t_grid, t_cand) - 1
        idx = np.clip(idx, 0, len(t_grid)-1)
        rates = Lambda[idx]
        accept = np.random.uniform(size=n_cand) < (rates / Lambda_max)
        events = t_cand[accept]
        return events
    
    def generate_lgcp(self, T, lengthscale=4.0, mean_func=None, seed=None):
        """Full LGCP generation pipeline."""
        t_grid, Lambda = self.sample_lgcp(T, lengthscale, mean_func, seed)
        events = self.thin(Lambda, t_grid, T)
        return events, Lambda, t_grid
    
    def assign_marks(self, events, Lambda, t_grid, pitch_pool, scale_func=None):
        """Assign pitch/velocity/duration marks based on local intensity."""
        idx = np.searchsorted(t_grid, events) - 1
        idx = np.clip(idx, 0, len(t_grid)-1)
        local_intensity = Lambda[idx]
        pitches = []
        velocities = []
        durations = []
        for i, (t, lam) in enumerate(zip(events, local_intensity)):
            # Higher intensity = higher velocity, shorter notes, narrower register
            vel = int(64 + 60 * (lam / np.max(Lambda)))
            dur = max(120, int(960 - 840 * (lam / np.max(Lambda))))
            # Pitch: higher density = more clustered around tonic
            spread = max(2, int(12 - 10 * (lam / np.max(Lambda))))
            if scale_func:
                pitch = scale_func(t, lam)
            else:
                pc = pitch_pool[np.random.randint(len(pitch_pool))]
                octave = 5 + np.random.randint(-spread//12, spread//12+1)
                pitch = octave * 12 + pc
            pitches.append(pitch)
            velocities.append(min(127, max(20, vel)))
            durations.append(max(60, dur))
        return pitches, velocities, durations
```

---

## 7. References

- Cox, D. R. (1955). "Some Statistical Methods Connected with Series of Events." *Journal of the Royal Statistical Society* 17(2), 129–164.
- Møller, J., Syversveen, A. R. & Waagepetersen, R. P. (1998). "Log Gaussian Cox processes." *Scandinavian Journal of Statistics* 25(3), 1–33.
- Cox, D. R. & Isham, V. (1980). *Point Processes*. London: Chapman & Hall.
- Grandell, J. (1976). *Doubly Stochastic Poisson Processes*. Lecture Notes in Mathematics 529, Springer.
- Brix, A. (1999). "Markov-modulated Cox processes." *Adv. Appl. Prob.* 31(3), 263–282.
- Lewis, P. A. W. & Shedler, G. S. (1979). "Simulation of non-homogeneous Poisson processes by thinning." *Naval Research Logistics Quarterly* 26(2), 403–413.
