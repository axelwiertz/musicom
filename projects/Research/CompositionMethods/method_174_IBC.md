# Method 174 — Information Bottleneck Composition (IBC)

## Overview

**Paradigm**: AI-Driven
**Layer**: concrete
**Acronym**: IBC

**One-line description**: Applies the information bottleneck principle (Tishby, Pereira & Bialek 1999) to find the optimal compressed representation of musical source material that preserves maximal information about a relevance target, controlled by a single trade-off parameter $\beta$.

## Summary Table Row

||| **174** | concrete | Information Bottleneck Composition (IBC) | **AI-Driven** | Pitch, Rhythm, Harmony, Structure, Texture | Variable (IB-curve-guided, HOME = low-$\beta$ compression to tonic code, LIFT = $\beta$ increase / codebook expansion, TENSE = $D_{\text{KL}}$ spike at code merger, TURN = $\beta$ return with different prior) | Grid-Locked / Continuous (IB codes decoded to discrete tokens; VIB continuous) | Macro / IB Curve ($\beta$ schedule = form arc; IB curve knee = tension peak) | $\mathcal{O}(N \cdot |X|^2)$ Blahut-Arimoto; $\mathcal{O}(N \cdot d)$ VIB | Applies the information bottleneck principle (Tishby 1999): finds the optimal compressed representation $\tilde X$ of musical source $X$ that preserves maximal information about relevance target $Y$, controlled by trade-off parameter $\beta$. $\beta$ schedule = macro-form; per-voice $\beta_v$ = texture; IB curve = formal tension arc. Feeds generators/information_bottleneck.py. |

## Extended Mathematical Description

### The Information Bottleneck Principle

The Information Bottleneck (IB) method (Tishby, Pereira & Bialek, 1999) addresses the following problem: given a joint distribution $p(x,y)$ over a source variable $X$ and a relevance variable $Y$, find a compressed representation $\tilde X$ of $X$ that preserves as much information about $Y$ as possible. This is formalized as the IB Lagrangian:

$$\mathcal{L} = I(X; \tilde X) - \beta I(Y; \tilde X)$$

where:
- $I(X; \tilde X)$ is the mutual information between source and compressed representation — the **compression** term (bits saved).
- $I(Y; \tilde X)$ is the mutual information between relevance and compressed representation — the **prediction** term (bits preserved).
- $\beta \in [0, \infty)$ is the trade-off parameter.

For $\beta \to 0$, we maximize compression (minimize $I(X; \tilde X)$) regardless of prediction — $\tilde X$ becomes a constant. For $\beta \to \infty$, we maximize prediction (maximize $I(Y; \tilde X)$) regardless of compression — $\tilde X = X$. The interesting regime is intermediate $\beta$, where the solution achieves the optimal trade-off.

### Self-Consistent Equations (Blahut-Arimoto for IB)

For discrete $X, Y, \tilde X$, the optimal solution satisfies the following self-consistent equations:

$$p(\tilde x | x) = \frac{p(\tilde x)}{Z(x;\beta)} \exp\left(-\beta D_{\text{KL}}[p(y|x) \,\|\, p(y|\tilde x)]\right)$$

$$p(\tilde x) = \sum_x p(x) p(\tilde x | x)$$

$$p(y|\tilde x) = \frac{1}{p(\tilde x)} \sum_x p(x) p(\tilde x | x) p(y|x)$$

where $Z(x;\beta) = \sum_{\tilde x} p(\tilde x) \exp(-\beta D_{\text{KL}}[p(y|x) \,\|\, p(y|\tilde x)])$ is the normalization.

These equations are iterated until convergence (the Blahut-Arimoto algorithm). The solution is guaranteed to converge to a (local) optimum of the IB Lagrangian.

### The IB Curve

The optimal trade-off forms a concave curve in the $(I(X; \tilde X), I(Y; \tilde X))$ plane. Key properties:

1. **Monotonicity**: Both $I(X; \tilde X)$ and $I(Y; \tilde X)$ increase with $\beta$.
2. **Concavity**: The slope of the curve at any point equals $\beta^{-1}$.
3. **Knee point**: The region of maximal curvature — where $dI(Y; \tilde X)/dI(X; \tilde X)$ drops sharply — identifies the "natural" number of clusters/codes for the data. This is the compositional sweet spot: maximal relevance per bit of complexity.
4. **Bottleneck**: The curve plateaus when $I(Y; \tilde X)$ approaches $I(X; Y)$ (the maximum achievable relevance).

### Variational Information Bottleneck (VIB)

For continuous or high-dimensional musical parameters, the variational IB (Alemi et al. 2017) replaces the exact IB with a tractable variational bound:

$$\mathcal{L}_{\text{VIB}} = \mathbb{E}_{(x,y) \sim p_{\text{data}}} \left[ \mathbb{E}_{\tilde x \sim q_\phi(\tilde x|x)} [-\log p_\theta(y|\tilde x)] + \beta \cdot D_{\text{KL}}[q_\phi(\tilde x|x) \,\|\, r(\tilde x)] \right]$$

where:
- $q_\phi(\tilde x|x)$ is a learned encoder (neural network parameterized by $\phi$).
- $p_\theta(y|\tilde x)$ is a learned decoder (neural network parameterized by $\theta$).
- $r(\tilde x)$ is the prior over latent codes (typically $\mathcal{N}(0, I)$).
- The KL term enforces compression: codes close to the prior carry little information about $X$.
- The log-loss term enforces prediction: codes must be informative about $Y$.

The VIB objective is a lower bound on the IB Lagrangian. It is optimized via stochastic gradient descent using the reparameterization trick for the Gaussian encoder.

### Musical Interpretation

The IB framework maps naturally onto musical concepts:

| IB Quantity | Musical Interpretation |
|---|---|
| $X$ (source) | Motif vocabulary, pitch-class distribution, duration alphabet, chord set |
| $Y$ (relevance) | Tonal function, metric strength, formal role, listener expectation |
| $\tilde X$ (compressed) | The composed musical material — a compressed code for each cell |
| $\beta$ (trade-off) | Creativity/novelty dial — low $\beta$ = repetitive, high $\beta$ = varied |
| $I(X; \tilde X)$ | Complexity: bits of musical information in the composition |
| $I(Y; \tilde X)$ | Relevance: how well the composition fulfills its structural role |
| IB curve slope | Musical "value per bit": relevance gained per unit complexity |
| Knee point | Optimal complexity level for the given musical context |
| $D_{\text{KL}}[p(y|x) \,\|\, p(y|\tilde x)]$ | Tension: information lost when merging source symbols into one code |

## Musical Elements Framework

### PITCH

$X$ = pitch-class distribution of a corpus or motif (12 pitch classes with empirical frequencies). $Y$ = tonal function (tonic, dominant, subdominant, chromatic passing, leading tone). The IB encoder compresses the 12 pitch classes into a smaller codebook where codes correspond to functional categories:

- At low $\beta$ ($\beta < 0.5$): all pitch classes collapse to 1–2 codes (e.g., "consonant" vs "dissonant"). The composition uses only tonic and dominant — maximally stable, minimally interesting.
- At moderate $\beta$ ($\beta \approx 1$–5): the classical functional categories emerge naturally — 3–5 codes corresponding to Tonic, Dominant, Subdominant, and chromatic functions. This is the "sweet spot" where tonal harmony is information-theoretically optimal.
- At high $\beta$ ($\beta > 10$): each pitch class gets its own code. No functional compression — every chromatic nuance preserved.

The $D_{\text{KL}}$ between $p(y|x)$ and $p(y|\tilde x)$ when two pitch classes merge into one code is a formal measure of harmonic tension: merging tonic and dominant into one code costs high KL (the ear expects them to behave differently), while merging two chromatic passing tones costs low KL.

### RHYTHM

$X$ = duration vocabulary (e.g., $\{32\text{nd}, 16\text{th}, 8\text{th}, 8\text{th}., q, q., h, w\}$ with corpus frequencies). $Y$ = metric strength (downbeat, strong upbeat, weak upbeat, offbeat, rest). IB finds the optimal duration codebook:

- Low $\beta$: all durations collapse to one code (uniform rhythm — every note the same duration).
- Moderate $\beta$: codes correspond to metric levels — a "long" code (downbeat durations), a "medium" code (offbeat durations), a "short" code (ornamental durations).
- High $\beta$: every distinct duration preserved.

Syncopation = a duration whose IB code predicts a different metric function than its actual position. The KL divergence between the predicted and actual metric function is a formal syncopation measure.

### HARMONY

$X$ = chord vocabulary (I, ii, iii, IV, V, vi, vii°). $Y$ = harmonic function (Tonic, Pre-Dominant, Dominant). The IB solution at moderate $\beta$ reproduces the classical T/PD/D trichotomy — a formal derivation of harmonic function from information theory:

- I and vi merge into Tonic code (both are stable).
- IV and ii merge into Pre-Dominant code (both lead to dominant).
- V and vii° merge into Dominant code (both create tension).

At the knee point of the IB curve, the optimal number of harmonic codes is exactly 3 for diatonic music — the IB principle predicts the number of functional categories from first principles.

### STRUCTURE

$X$ = section labels (A, B, C, bridge, coda). $Y$ = formal function (statement, contrast, development, return, transition). The IB encoder compresses the piece's section vocabulary into formal archetypes:

- The $\beta$ schedule across sections defines macro-form: intro = low $\beta$ (compressed, skeletal), development = high $\beta$ (expanded, detailed), recapitulation = return to intro's $\beta$ with different prior.
- Self-similar structure (rondo, theme-and-variations) corresponds to section codes that re-appear at multiple timescales — a form of hierarchical IB compression.
- The IB curve's curvature quantifies how much compression each section can tolerate before losing structural coherence — a formal measure of section complexity.

### TEXTURE

$X$ = per-voice density, registral spread, and onset patterns. $Y$ = textural category (homophony, polyphony, monophony, heterophony). Multi-voice texture emerges from coupled IB problems:

- One IB problem per voice, with per-voice $\beta_v$.
- $\beta_v$ uniform across voices → homophony (all voices compress to same functional code).
- $\beta_v$ divergent → polyphony (each voice preserves its own detail).
- A shared relevance variable $Y_{\text{ensemble}}$ couples the voices and enforces harmonic coherence.
- The ensemble coupling strength $\lambda$ controls how tightly voices must agree on the global harmonic function.

## UnitMatrix Integration (Voices & Sections)

### Voices

Each voice $v$ defines its own IB problem $(X_v, Y_v, \beta_v)$:

- **Melody voice**: $X$ = pitch-class vocabulary of motivic gestures; $Y$ = tonal function + contour direction; $\beta$ = high (preserves detail).
- **Bass voice**: $X$ = root-note vocabulary; $Y$ = harmonic function; $\beta$ = moderate (compresses to root motion).
- **Accompaniment voice**: $X$ = chord-voicing vocabulary; $Y$ = chord quality; $\beta$ = moderate-low (compresses to chord type).
- **Percussion voice**: $X$ = groove-pattern vocabulary; $Y$ = metric level; $\beta$ = low (maximally compressed to basic groove).

Cross-voice coupling: a shared relevance variable $Y_{\text{ensemble}}$ = global chord function. Each voice's decoder $p(y_v|\tilde x_v)$ must predict both its own role-specific $Y_v$ AND the ensemble $Y_{\text{ensemble}}$. The coupling strength $\lambda$ controls the trade-off between voice independence and harmonic coherence.

### Sections

Each section $m$ defines its own IB parameters:

- Source prior $p_m(x)$: the motif/gesture distribution for that section.
- Relevance mapping $p_m(y|x)$: how source tokens relate to target functions in this section.
- Trade-off parameter $\beta_m$: the compression budget for this section.

The $\beta$ schedule $\beta_1, \beta_2, \ldots, \beta_M$ defines the macro-form:

- **Intro**: $\beta \approx 0.5$ — highly compressed, skeletal, repetitive.
- **Verse**: $\beta \approx 2$ — moderate compression, clear functional categories.
- **Chorus**: $\beta \approx 3$ — fuller expression, more detail preserved.
- **Bridge/Development**: $\beta \approx 5$–10 — low compression, high variety, developmental.
- **Solo**: $\beta \approx 1$ per instrument — moderate compression, individual voice expression.
- **Outro/Recapitulation**: return to intro's $\beta$ with different prior $p_m(x)$.

Section transitions use a continuous $\beta$ ramp: $\beta(t) = \beta_m + (\beta_{m+1} - \beta_m) \cdot t/T$ for $t = 0..T$ ticks.

### Cell Filling

For each cell (voice $v$, section $m$):

1. Solve the IB problem for the section's parameters $(p_m(x), p_m(y|x), \beta_m)$ via Blahut-Arimoto iteration (discrete) or VIB gradient descent (continuous).
2. Draw source tokens $x \sim p_m(x)$ — the voice's motif/gesture distribution for this section.
3. Encode: compute $\tilde x \sim p(\tilde x|x)$ — the compressed code for each source token.
4. Decode: compute $y \sim p(y|\tilde x)$ — the predicted target (pitch class, duration, velocity).
5. Assemble into `MusicUnit` events: pitch = decoded pitch class + octave from section register; duration = decoded duration class; velocity = decoded dynamic level.
6. Validate: check that the cell's events satisfy section length constraints (zero-drift invariant).

## Python Implementation Sketch

```python
import numpy as np
from scipy.special import softmax
from typing import Tuple, Dict, Optional

class InformationBottleneck:
    """
    Discrete Information Bottleneck solver via Blahut-Arimoto iteration.
    """
    
    def __init__(self, beta: float, n_codes: int, max_iter: int = 1000, tol: float = 1e-6):
        self.beta = beta
        self.n_codes = n_codes
        self.max_iter = max_iter
        self.tol = tol
        
    def fit(self, p_xy: np.ndarray) -> Tuple[np.ndarray, np.ndarray, np.ndarray]:
        """
        Solve IB for joint distribution p(x,y).
        
        Parameters
        ----------
        p_xy : ndarray, shape (n_x, n_y)
            Joint distribution p(x,y).
            
        Returns
        -------
        p_tilde_x : ndarray, shape (n_codes, n_x)
            Encoder p(tilde_x | x).
        p_y_tilde : ndarray, shape (n_codes, n_y)
            Decoder p(y | tilde_x).
        p_tilde : ndarray, shape (n_codes,)
            Marginal p(tilde_x).
        """
        n_x, n_y = p_xy.shape
        p_x = p_xy.sum(axis=1)  # p(x)
        p_y_x = p_xy / p_x[:, np.newaxis]  # p(y|x)
        
        # Initialize randomly
        p_tilde = np.ones(self.n_codes) / self.n_codes
        p_tilde_x = np.random.dirichlet(np.ones(self.n_codes), size=n_x).T  # (n_codes, n_x)
        
        for iteration in range(self.max_iter):
            # Update decoder p(y|tilde)
            p_y_tilde_old = p_y_tilde if iteration > 0 else None
            p_y_tilde = p_tilde_x @ p_xy  # (n_codes, n_y)
            p_y_tilde /= p_y_tilde.sum(axis=1, keepdims=True)  # normalize
            
            # Compute KL divergence D_KL[p(y|x) || p(y|tilde)]
            # p_y_x: (n_x, n_y), p_y_tilde: (n_codes, n_y)
            # kl: (n_codes, n_x)
            kl = np.zeros((self.n_codes, n_x))
            for k in range(self.n_codes):
                # Avoid log(0)
                ratio = p_y_x / (p_y_tilde[k:k+1] + 1e-30)
                kl[k] = np.sum(p_y_x * np.log(ratio + 1e-30), axis=1)
            
            # Update encoder p(tilde|x)
            logits = np.log(p_tilde[:, np.newaxis] + 1e-30) - self.beta * kl
            p_tilde_x = softmax(logits, axis=0)  # (n_codes, n_x)
            
            # Update marginal p(tilde)
            p_tilde_new = p_tilde_x @ p_x  # (n_codes,)
            
            # Check convergence
            if p_y_tilde_old is not None:
                diff = np.max(np.abs(p_y_tilde - p_y_tilde_old))
                if diff < self.tol:
                    break
                    
            p_tilde = p_tilde_new
            
        return p_tilde_x, p_y_tilde, p_tilde
    
    def compute_mutual_informations(self, p_xy: np.ndarray, 
                                     p_tilde_x: np.ndarray,
                                     p_y_tilde: np.ndarray,
                                     p_tilde: np.ndarray) -> Dict[str, float]:
        """Compute I(X;tilde) and I(Y;tilde) for the IB curve."""
        p_x = p_xy.sum(axis=1)
        n_x, n_y = p_xy.shape
        
        # I(X;tilde)
        i_xtilde = 0.0
        for k in range(self.n_codes):
            for i in range(n_x):
                if p_tilde_x[k, i] > 0 and p_tilde[k] > 0 and p_x[i] > 0:
                    i_xtilde += p_x[i] * p_tilde_x[k, i] * np.log(p_tilde_x[k, i] / p_tilde[k])
        
        # I(Y;tilde)
        i_ytilde = 0.0
        p_y = p_xy.sum(axis=0)
        for k in range(self.n_codes):
            for j in range(n_y):
                if p_y_tilde[k, j] > 0 and p_tilde[k] > 0 and p_y[j] > 0:
                    i_ytilde += p_tilde[k] * p_y_tilde[k, j] * np.log(p_y_tilde[k, j] / p_y[j])
        
        return {'I_xtilde': i_xtilde, 'I_ytilde': i_ytilde}


class IBCComposer:
    """
    Information Bottleneck Composition generator.
    Maps IB solutions to UnitMatrix cells.
    """
    
    def __init__(self, bpm: int = 120, ticks_per_beat: int = 480):
        self.bpm = bpm
        self.tpb = ticks_per_beat
        
    def compose_section(self, 
                        voice_prior: np.ndarray,
                        relevance_map: np.ndarray,
                        beta: float,
                        n_codes: int,
                        n_events: int) -> np.ndarray:
        """
        Generate a sequence of musical events for one voice/section.
        
        Parameters
        ----------
        voice_prior : ndarray, shape (n_symbols,)
            p(x) — distribution over source musical symbols.
        relevance_map : ndarray, shape (n_symbols, n_targets)
            p(y|x) — mapping from symbols to target functions.
        beta : float
            IB trade-off parameter.
        n_codes : int
            Number of compressed codes.
        n_events : int
            Number of events to generate.
            
        Returns
        -------
        events : ndarray, shape (n_events, 3)
            Generated events: [pitch_class, duration_class, velocity_class]
        """
        # Solve IB
        ib = InformationBottleneck(beta=beta, n_codes=n_codes)
        p_xy = voice_prior[:, np.newaxis] * relevance_map
        p_xy /= p_xy.sum()  # normalize to joint
        
        p_tilde_x, p_y_tilde, p_tilde = ib.fit(p_xy)
        
        # Generate events
        n_symbols = len(voice_prior)
        events = []
        
        for _ in range(n_events):
            # Sample source symbol
            x = np.random.choice(n_symbols, p=voice_prior)
            
            # Encode to code
            code = np.random.choice(n_codes, p=p_tilde_x[:, x])
            
            # Decode to target
            target = np.random.choice(p_y_tilde.shape[1], p=p_y_tilde[code])
            
            events.append([x % 12, target % 8, (target // 8) % 8])  # pitch, duration, velocity
            
        return np.array(events)
```

## References

1. Tishby, N., Pereira, F. C., & Bialek, W. (1999). "The information bottleneck method." *Proc. 37th Allerton Conference on Communication, Control and Computing*, 368–377.
2. Alemi, A. A., Fischer, I., Dillon, J. V., & Murphy, K. (2017). "Deep variational information bottleneck." *ICLR 2017*. arXiv:1612.00410.
3. Slonim, N., & Tishby, N. (2000). "Document clustering using word clusters via the information bottleneck method." *SIGIR 2000*, 208–215.
4. Chechik, G., Globerson, A., Tishby, N., & Weiss, Y. (2005). "Information bottleneck for Gaussian variables." *Journal of Machine Learning Research* 6, 165–188.
5. Rose, K. (1998). "Deterministic annealing for clustering, compression, classification, regression, and related optimization problems." *Proceedings of the IEEE* 86(11), 2210–2239.
6. Kingma, D. P., & Welling, M. (2014). "Auto-encoding variational Bayes." *ICLR 2014*. arXiv:1312.6114.
7. Strouse, D. J., & Schwab, D. J. (2017). "The information bottleneck and geometric clustering." *Neural Computation* 31(3), 596–612.
8. Saxe, A. M., Bansal, Y., Dapello, J., Advani, M., Kolchinsky, A., Tracey, B. D., & Cox, D. D. (2019). "On the information bottleneck theory of deep learning." *Journal of Statistical Mechanics* 2019(12), 124020.