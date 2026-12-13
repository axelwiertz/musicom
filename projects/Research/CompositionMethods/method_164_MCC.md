# Method 164 — Maximum Caliber Composition (MCC)

**Paradigm:** Stochastic
**Layer:** concrete
**Acronym:** MCC

---

## Overview

Maximum Caliber Composition (MCC) generates musical event sequences by maximizing the Shannon entropy over **trajectories (paths)** rather than over static states. It is the dynamical (non-equilibrium) generalization of Jaynes' Maximum Entropy principle, proposed by Jaynes (1980) as the **Maximum Caliber** (MaxCal) principle and formalized by Pressé, Ghosh, Lee & Dill (2013). Where MaxEnt constrains time-averaged properties (histograms, co-occurrence frequencies), MaxCal constrains **dynamical path functionals** — transition counts, directional fluxes, first-passage times, and $n$-step correlation functions — and yields the least-biased distribution over entire event sequences consistent with those constraints.

## Mathematical Formulation

### Path Entropy (Caliber)

Let $\Gamma$ be the set of all possible trajectories $\gamma = (s_0, t_0, s_1, t_1, \ldots, s_N, t_N)$ of length $N$ through a musical state space $S$ (pitch classes, scale degrees, chord symbols, rest tokens) with transitions at times $t_i$. The **caliber** $C$ is:

$$C[P] = -\sum_{\gamma \in \Gamma} P[\gamma] \ln P[\gamma]$$

Maximize $C$ subject to dynamical constraints:

$$\sum_{\gamma} P[\gamma] \, f_k(\gamma) = \langle f_k \rangle_{\text{obs}}, \qquad \sum_{\gamma} P[\gamma] = 1$$

where $f_k$ are path functionals. The unique MaxCal distribution is:

$$P[\gamma] = \frac{1}{Z} \exp\left(-\sum_{k} \lambda_k f_k(\gamma)\right), \qquad
Z = \sum_{\gamma} \exp\left(-\sum_{k} \lambda_k f_k(\gamma)\right)$$

The Lagrange multipliers $\lambda_k$ are the **creative dials** of the method, each controlling a specific dynamical property.

### Path Functionals for Music

| Functional $f_k$ | Meaning | Musical Parameter Controlled |
|---|---|---|
| $N_{a \to b}(\gamma) = \sum_{i=1}^{N} \mathbb{1}[s_{i-1}=a, s_i=b]$ | Transition counts | Tonal gravity, melodic interval grammar |
| $J_{ab}(\gamma) = N_{a\to b} - N_{b\to a}$ | Net directional flux | Irreversibility, tension direction, cadence force |
| $\tau_{a \to b}(\gamma) = \min\{t_i - t_j : s_j=a, s_i=b, i>j\}$ | First-passage time | Phrase length, cadence timing |
| $C_n(\gamma) = \frac{1}{N-n} \sum_{i=0}^{N-n} s_i s_{i+n}$ | $n$-step correlation | Long-range periodicity, rondo returns |
| $D(\gamma) = \sum_i (t_i - t_{i-1})$ | Total duration | Section length, movement length |

### Effective Markov Dynamics

For the special case where constraints involve only single-step path functionals (transition counts, fluxes), the MaxCal distribution induces a **closed-form effective Markov process**. The renormalized transition rates from state $a$ to state $b$ are:

$$k_{ab}^{\text{eff}} = k_{ab}^{(0)} \, e^{-\sum_k \lambda_k \Delta f_k(a \to b)}$$

where $k_{ab}^{(0)}$ is the prior/base transition rate (e.g., uniform) and $\Delta f_k(a \to b)$ is the incremental change in functional $f_k$ for a single $a \to b$ step. This yields a tractable, non-iterative generative dynamics: simply run the effective Markov chain.

The stationary distribution $p_a$ of the effective chain satisfies:

$$\sum_a p_a k_{ab}^{\text{eff}} = \sum_a p_b k_{ba}^{\text{eff}} \quad \text{(flux balance)}$$

and in general $p_a k_{ab}^{\text{eff}} \neq p_b k_{ba}^{\text{eff}}$ — i.e., the dynamics are **non-reversible** if $\lambda_{\text{flux}} \neq 0$, which is precisely what gives MaxCal the ability to model directional harmonic progressions (ii→V→I) that MaxEnt cannot capture.

### Relationship to MaxEnt (097)

In the static limit (constraining only single-time marginals), MaxCal reduces to MaxEnt. But for dynamical constraints, MaxCal is strictly more expressive. For a two-state system with states $A, B$:

| Constraint | MaxEnt (097) | MaxCal (164) |
|---|---|---|
| Equilibrium populations | $p_A, p_B$ (binomial) | $p_A, p_B$ (same) |
| Transition rates | Not specified | $k_{AB}, k_{BA}$ (MaxCal fixes both) |
| Flux $J = p_A k_{AB} - p_B k_{BA}$ | Always 0 (reversible) | Non-zero (irreversible) |
| Autocorrelation $\langle s_t s_{t+1}\rangle$ | Determined by $p_A, p_B$ | Independently specified |
| Path probability $P(AB)$ | $p_A p_B$ (statistically independent) | $p_A k_{AB}$ (correct) |

### Path-Integral Monte Carlo

For high-dimensional state spaces or long-range constraints (e.g., $n$-step correlations with $n \gg 1$), the effective-Markov closed form does not apply. In this regime, MCC uses **path-integral Monte Carlo** (PIMC):

1. Propose a local move: flip one event's pitch/duration, insert/delete an event, swap two events.
2. Accept with probability $A(\gamma \to \gamma') = \min\left(1, \frac{P[\gamma']}{P[\gamma]} \cdot \frac{q(\gamma|\gamma')}{q(\gamma'|\gamma)}\right)$.
3. The Metropolis ratio uses the MaxCal weight $P[\gamma] = \frac{1}{Z} e^{-\sum \lambda_k f_k(\gamma)}$.

PIMC converges to the MaxCal path ensemble without enumerating the full trajectory space.

## Constraint Design — The Lagrange Multipliers as Creative Dials

| Multiplier | Effect | Musical Meaning |
|---|---|---|
| $\lambda_{\text{trans}}$ (tensor) | Weight each transition count | Strong $a \to b$ Lagrange = tonal center at $b$ reached from dominant $a$ |
| $\lambda_{\text{flux}}$ (scalar per pair) | Penalize forward/reverse asymmetry | Positive $\lambda_{\text{flux}}$ for ii→V→I, negative for retrograde |
| $\lambda_{\text{FP}}$ (scalar per pair) | Penalize/shorten first-passage times | Large $\lambda$ = fast cadence, small $\lambda$ = delayed resolution |
| $\lambda_{\text{corr}}^{(n)}$ (scalar per $n$) | Enforce autocorrelation at lag $n$ | Positive = periodic return at $n$ bars, negative = anti-correlation |
| $\lambda_{\text{ent}}$ (scalar) | Penalize path entropy rate $\frac{1}{N} H[P]$ | Large = deterministic (repetitive), small = random (varied) |

### Macro-Form via Multiplier Schedule

Each section $s$ has its own multiplier vector $\lambda^{(s)}$, and the piece is a sequence:

$$\lambda^{(s)} = \lambda^{\text{base}} + \Delta\lambda(s)$$

Example schedule for a pop song:
- INTRO ($s=1$): high $\lambda_{\text{corr}}^{(1)}$ (repetitive intro riff), moderate $\lambda_{\text{trans}}$, no flux
- VERSE ($s=2$): moderate $\lambda_{\text{corr}}^{(4)}$ (4-bar phrase return), increasing $\lambda_{\text{flux}}$
- CHORUS ($s=3$): low $\lambda_{\text{corr}}$, high $\lambda_{\text{ent}}$, peak $\lambda_{\text{flux}}$
- BRIDGE ($s=4$): high $\lambda_{\text{FP}}$ (longer phrases), shifted $\lambda_{\text{trans}}$ (new key area), negative $\lambda_{\text{flux}}$ for some pairs
- OUTRO ($s=5$): decreasing $\lambda_{\text{ent}}$, increasing $\lambda_{\text{corr}}$, $\lambda_{\text{flux}} \to 0$

## Musical Elements Framework

### Pitch

The state space $S$ includes pitch classes (0–11) or scale degrees (1–7). The transition-count tensor $N_{a \to b}$ and its Lagrange multipliers $\lambda_{ab}$ completely define the melodic interval vocabulary:

$$k_{ab}^{\text{eff}} \propto k_{ab}^{(0)} \exp\left(-\lambda_{ab}\right)$$

Setting $\lambda_{ab} = 0$ for all $a,b$ yields uniform transitions (chromatic random walk). Large positive $\lambda_{ab}$ suppresses interval $a \to b$; large negative $\lambda_{ab}$ forces it. A diatonic scale grammar is: $\lambda_{ab} \ll 0$ for $b = a\pm1, a\pm2$ (stepwise/skip), $\lambda_{ab} \gg 0$ for $b = a\pm6$ (tritone).

The stationary distribution $p_a$ of the effective Markov chain quantifies tonal gravity — $p_0$ (tonic) should be highest, $p_7$ (dominant) second, etc.

### Rhythm

Inter-onset intervals (IOIs) are state duration times. The path functional:

$$f_{\text{dur}}(d) = \sum_{i=1}^{N} \mathbb{1}[t_i - t_{i-1} = d_{\text{quantized}}]$$

constrains the duration distribution. The Lagrange multiplier $\lambda_{\text{dur}}(d)$ biases toward (negative) or away from (positive) duration $d$.

The flux constraint $J_{ab}$ encodes durational direction: $J_{\text{short} \to \text{long}} > 0$ gives an accelerando-feel profile (each note shorter than the last); $J_{\text{long} \to \text{short}} > 0$ gives a rallentando profile.

### Harmony

Harmony is treated at two levels:
1. **Chord states**: each chord is a state in $S$, and transition constraints $N_{\text{ii} \to \text{V}}$ and $N_{\text{V} \to \text{I}}$ encode functional harmony.
2. **Factorized states**: pitch classes are independent but coupled via interaction terms in a product-state MaxCal (like a coupled lattice).

The flux functional $J_{\text{chord}}$ captures the directional grammar of chord progressions — essential for distinguishing functional (ii→V→I) from retrograde (I→V→ii).

### Structure

Macro-form emerges from:
1. **Section multiplier schedule** $\lambda^{(s)}$ — each section type has its characteristic dynamical fingerprint
2. **Seam constraints** — common-tone transition counts $N_{s_j^-, s_k^+}$ across section boundaries enforce smooth joins
3. **Correlation constraints** $C_n$ with $n$ equal to section length — these enforce the periodic return of material (rondo, verse-chorus)
4. **Hierarchical factorization** — the global partition function $Z$ factors by section: $Z = \prod_s Z_s$, with coupling terms for seam constraints

### Texture

Multi-voice texture is modeled as a **joint path ensemble** over the product space $S_1 \times \cdots \times S_V$:

$$P[\gamma^{(1)},\ldots,\gamma^{(V)}] \propto \exp\left(-\sum_{v=1}^V \sum_k \lambda^{(v)}_k f_k(\gamma^{(v)}) - \sum_{v<w} \sum_c \kappa^{(vw)}_c g_c(\gamma^{(v)},\gamma^{(w)})\right)$$

where $g_c$ are cross-voice path functionals:
- $g_1$ = vertical consonance count (harmonic quality)
- $g_2$ = parallel-motion flag (parallel fifths penalty)
- $g_3$ = overlapping-pitch count (voice crossing penalty)

The coupling strengths $\kappa^{(vw)}_c$ dial the strictness of voice-leading rules.

## UnitMatrix Integration

### Voices (Rows)

1. Define per-voice Lagrange multipliers $\lambda^{(v)}$ from the voice's role (lead, bass, pad, percussion).
2. Define cross-voice coupling constants $\kappa^{(vw)}$ from the voice-leading rules.
3. Sample the joint path ensemble to fill all voice rows simultaneously.
4. Decode each path segment $\gamma^{(v)}_s$ into a `MusicUnit` containing `MusicEvent` objects.

### Sections (Columns)

1. Define a multiplier schedule $\lambda^{(s)}$ and coupling schedule $\kappa^{(s)}$ for each section.
2. Condition each section's path ensemble on the seam state $x_s$ from the previous section's final state.
3. The seam condition is a two-time constraint: $\langle s_{t^-} s_{t^+} \rangle = \text{common-tone target}$.

### Cells

Each cell $c_{vs}$ is a short path segment $\gamma^{(v)}_s$ of length $L_s$ ticks, sampled from the conditioned MaxCal distribution for voice $v$ in section $s$, then decoded to `MusicEvent` objects.

## Python Implementation Sketch

```python
import numpy as np
from scipy.optimize import minimize

class MaximumCaliber:
    """
    Maximum Caliber Composition engine.
    
    Generates event sequences by maximizing path entropy subject to 
    dynamical constraints (transition counts, fluxes, first-passage times).
    """
    
    def __init__(self, n_states=12, base_rate=1.0):
        self.n_states = n_states      # e.g., 12 pitch classes, 7 scale degrees
        self.base_rate = base_rate    # prior transition rate k^{(0)}_{ab}
        self.lambdas = {}             # Lagrange multipliers {name: value/array}
        self.effective_k = None       # effective transition matrix
        
    def set_constraint(self, name, value, functional='transition'):
        """
        Set a dynamical constraint and its Lagrange multiplier.
        
        Parameters
        ----------
        name : str  — constraint identifier ('flux_ii-V', 'corr_4bar')
        value : float — the Lagrange multiplier value
        functional : str — 'transition', 'flux', 'first_passage', 'correlation'
        """
        self.lambdas[name] = {'value': value, 'type': functional}
        
    def compute_effective_rates(self):
        """Compute effective transition rates from Lagrange multipliers."""
        k = np.ones((self.n_states, self.n_states)) * self.base_rate
        
        for name, constraint in self.lambdas.items():
            if constraint['type'] == 'transition':
                # Apply transition constraint
                a, b = self._parse_state_pair(name)
                k[a, b] *= np.exp(-constraint['value'])
            elif constraint['type'] == 'flux':
                # Asymmetric flux
                a, b = self._parse_state_pair(name)
                k[a, b] *= np.exp(-constraint['value'])
                k[b, a] *= np.exp(constraint['value'])  # reverse gets opposite
                
        # Normalize to get proper rates
        self.effective_k = k / k.sum(axis=1, keepdims=True)
        return self.effective_k
    
    def stationary_distribution(self):
        """Compute stationary distribution of the effective chain."""
        if self.effective_k is None:
            self.compute_effective_rates()
        # Power iteration for stochastic matrix
        p = np.ones(self.n_states) / self.n_states
        for _ in range(1000):
            p_new = p @ self.effective_k
            if np.allclose(p, p_new):
                break
            p = p_new
        return p
    
    def generate_sequence(self, length, initial_state=0, seed=None):
        """
        Generate a musical event sequence from the MaxCal path ensemble.
        
        Uses the effective-Markov closed form for efficiency.
        Falls back to path-integral MC if long-range constraints are set.
        """
        if seed is not None:
            np.random.seed(seed)
            
        if self.effective_k is None:
            self.compute_effective_rates()
            
        has_long_range = any(c['type'] == 'correlation' 
                            for c in self.lambdas.values())
                            
        if not has_long_range:
            return self._markov_generate(length, initial_state)
        else:
            return self._path_integral_mc(length, initial_state)
    
    def _markov_generate(self, length, initial_state):
        """Generate using effective Markov chain (closed-form MaxCal)."""
        states = [initial_state]
        for i in range(length - 1):
            states.append(np.random.choice(
                self.n_states, p=self.effective_k[states[-1]]))
        return np.array(states)
    
    def _path_integral_mc(self, length, initial_state, steps=10000):
        """Path-integral Monte Carlo for long-range constraints."""
        # Initialize with Markov path
        path = self._markov_generate(length, initial_state)
        best_path = path.copy()
        best_weight = self._path_weight(path)
        
        for step in range(steps):
            # Propose local move: flip one state
            i = np.random.randint(1, length)
            old_s = path[i].copy() if isinstance(path[i], np.ndarray) else path[i]
            path[i] = np.random.randint(self.n_states)
            
            new_weight = self._path_weight(path)
            
            # Metropolis acceptance
            if np.random.random() < np.exp(new_weight - best_weight):
                best_weight = new_weight
                best_path = path.copy()
            else:
                path[i] = old_s  # revert
                
        return best_path
    
    def _path_weight(self, path):
        """Compute log-weight of a path in the MaxCal ensemble."""
        weight = 0.0
        for i in range(1, len(path)):
            a, b = path[i-1], path[i]
            for name, constraint in self.lambdas.items():
                if constraint['type'] == 'transition':
                    if self._matches_pair(name, a, b):
                        weight -= constraint['value']
                elif constraint['type'] == 'flux':
                    if self._matches_pair(name, a, b):
                        weight -= constraint['value']
        return weight
    
    def _parse_state_pair(self, name):
        """Parse 'ii-V' -> (2, 5), etc."""
        parts = name.split('_')[-1].split('-')
        return int(parts[0]), int(parts[1])
    
    def _matches_pair(self, name, a, b):
        """Check if (a,b) matches a named constraint."""
        target_a, target_b = self._parse_state_pair(name)
        return a == target_a and b == target_b
```

## References

1. Jaynes, E. T. (1980). "The Minimum Entropy Production Principle." *Annual Review of Physical Chemistry* 31, 579–601.
2. Pressé, S., Ghosh, K., Lee, J. & Dill, K. A. (2013). "Principles of Maximum Entropy and Maximum Caliber in Statistical Physics." *Reviews of Modern Physics* 85(3), 1115–1141.
3. Dixit, P. D., Wagoner, J., Weistuch, C., Pressé, S., Ghosh, K. & Dill, K. A. (2018). "Maximum caliber is a general variational principle for dynamical processes." *The Journal of Chemical Physics* 148(1), 010901.
4. Shore, J. E. & Johnson, R. W. (1980). "Axiomatic derivation of the principle of maximum entropy and the principle of minimum cross-entropy." *IEEE Transactions on Information Theory* 26(1), 26–37.
5. Stock, G., Ghosh, K. & Dill, K. A. (2008). "Maximum Caliber: A Variational Approach Applied to Two-State Dynamics." *The Journal of Chemical Physics* 128(22), 224102.