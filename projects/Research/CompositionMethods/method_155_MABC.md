# Method 155: Multi-Armed Bandit Composition (MABC)

**Layer**: concrete | **Paradigm**: Stochastic

## Extended Write-up

### Mathematical Foundation

The multi-armed bandit (MAB) problem (Robbins 1952) models sequential decision under uncertainty. A composer faces $K$ arms (musical choices) with unknown reward distributions $\nu_a$ for $a \in \{1,\ldots,K\}$. At each time step $t = 1,\ldots,T$, the composer selects an arm $a_t$ and receives a stochastic reward $r_t \sim \nu_{a_t}$.

**Regret.** The performance metric is cumulative regret:

$$\text{Regret}(T) = T \cdot \mu^* - \mathbb{E}\left[\sum_{t=1}^T \mu_{a_t}\right]$$

where $\mu^* = \max_a \mu_a = \max_a \mathbb{E}_{r \sim \nu_a}[r]$ is the best-arm mean reward. Lai & Robbins (1985) proved the fundamental lower bound:

$$\liminf_{T\to\infty} \frac{\text{Regret}(T)}{\log T} \ge \sum_{a: \mu_a < \mu^*} \frac{\mu^* - \mu_a}{\text{KL}(\nu_a, \nu^*)}$$

where $\text{KL}(\nu_a, \nu^*)$ is the Kullback-Leibler divergence between arm $a$'s reward distribution and the optimal arm's distribution. This bound is tight: Thompson sampling and UCB achieve it asymptotically.

**Thompson Sampling (TS).** Maintain a Beta posterior $\text{Beta}(\alpha_a, \beta_a)$ for each Bernoulli arm. At step $t$:

1. Sample $\theta_a \sim \text{Beta}(\alpha_a, \beta_a)$ for all $a$
2. Select $a_t = \arg\max_a \theta_a$
3. Play arm $a_t$, observe reward $r_t \in \{0,1\}$
4. Update $(\alpha_{a_t}, \beta_{a_t}) \gets (\alpha_{a_t} + r_t,\; \beta_{a_t} + 1 - r_t)$

The Beta posterior is conjugate to the Bernoulli likelihood, giving closed-form updates. For non-Bernoulli rewards (e.g., Gaussian), use the appropriate conjugate prior (Normal-Inverse-Gamma) and sample accordingly.

**Upper Confidence Bound (UCB1).** Select:

$$a_t = \arg\max_a \left( \hat{\mu}_a + \sqrt{\frac{2\ln t}{n_a}} \right)$$

where $\hat{\mu}_a$ is the empirical mean reward of arm $a$ and $n_a$ is the number of times $a$ has been pulled. The $\sqrt{2\ln t / n_a}$ term is the "optimism in the face of uncertainty" bonus: arms with few pulls have high uncertainty, so they are explored. UCB1 achieves $\mathcal{O}(\log T)$ regret uniformly over $T$.

**Contextual Bandit (LinUCB).** When arm selection depends on a context vector $x_t \in \mathbb{R}^d$ (e.g., section type, metric position, previous pitch), use linear payoff functions. For each arm $a$, maintain a ridge regression estimate:

$$\hat{\theta}_a = (X_a^\top X_a + I_d)^{-1} X_a^\top y_a$$

where $X_a \in \mathbb{R}^{n_a \times d}$ is the design matrix of past contexts when arm $a$ was selected, and $y_a \in \mathbb{R}^{n_a}$ is the reward vector. The LinUCB selection rule (Li et al. 2010):

$$a_t = \arg\max_a \left( x_t^\top \hat{\theta}_a + \alpha \sqrt{x_t^\top A_a^{-1} x_t} \right)$$

where $A_a = X_a^\top X_a + I_d$ and $\alpha$ controls exploration. The update is $\mathcal{O}(d^2)$ per step via rank-1 Sherman-Morrison.

**Exploration-exploitation in composition.** The key insight: exploration in MABC corresponds to trying unusual musical ideas (chromatic notes, syncopations, rare chords) to discover their quality; exploitation corresponds to using known-good ideas (scale tones, downbeats, common chords). The optimal exploration rate is provably $1/\sqrt{t}$ for $\varepsilon$-greedy and implicit in Thompson sampling (posterior variance shrinks as $1/n_a$).

### Musical Elements Framework

**PITCH**: Arms = pitch classes (0-11) or scale degrees. Reward function:

$$r_{\text{pitch}} = w_{\text{tonal}} \cdot \mathbb{1}[\text{pitch} \in \text{scale}] + w_{\text{stepwise}} \cdot \mathbb{1}[|\text{interval}| \le 2] + w_{\text{chord}} \cdot \mathbb{1}[\text{pitch} \in \text{chord}]$$

Posterior mean $\alpha_a/(\alpha_a+\beta_a)$ = estimated tonal gravity of each pitch. The Beta prior can encode known tonal hierarchy: $\text{Beta}(5,1)$ for tonic, $\text{Beta}(3,1)$ for dominant, $\text{Beta}(1,3)$ for tritone.

**RHYTHM**: Arms = duration categories (whole=1920 ticks, half=960, quarter=480, eighth=240, sixteenth=120). Reward:

$$r_{\text{rhythm}} = w_{\text{metric}} \cdot \text{metric\_strength(onset)} + w_{\text{variety}} \cdot \text{entropy\_bonus}$$

where metric_strength is 1.0 for downbeat, 0.7 for strong beat, 0.3 for weak beat, 0.0 for offbeat. The bandit learns preferred duration profiles per section.

**HARMONY**: Arms = chord functions (I, ii, iii, IV, V, vi, vii°). Context includes current key and previous chord. Reward from functional progression tables:

$$r_{\text{harmony}} = \text{ProgScore}(\text{prev\_chord} \to \text{current\_chord})$$

Standard scores: V→I=1.0, IV→I=0.8, ii→V=0.9, iii→IV=0.5, vii°→I=0.6, etc. Thompson sampling naturally explores rare progressions.

**STRUCTURE**: Macro-form via section-dependent reward weights. Define weight vectors $w^{(s)}$ per section $s$:

| Section | $w_{\text{tonal}}$ | $w_{\text{stepwise}}$ | $w_{\text{variety}}$ | $w_{\text{metric}}$ | Exploration rate |
|---------|-------|--------|--------|--------|----------|
| Intro   | 0.7   | 0.5    | 0.3    | 0.8    | 0.15     |
| Verse   | 0.8   | 0.7    | 0.4    | 0.7    | 0.10     |
| Chorus  | 0.6   | 0.4    | 0.7    | 0.6    | 0.15     |
| Bridge  | 0.4   | 0.3    | 0.9    | 0.4    | 0.25     |
| Outro   | 0.9   | 0.8    | 0.2    | 0.9    | 0.05     |

The exploration rate decays across the piece: $\varepsilon_t = \varepsilon_0 \cdot \gamma^{\lfloor t/L \rfloor}$ where $L$ is events per section, $\gamma \in (0.9, 0.99)$.

**TEXTURE**: Per-voice independent bandits with cross-coupled reward. For voice $i$ at time $t$:

$$r_i(t) = r_i^{\text{own}}(t) + \lambda \sum_{j \neq i} \text{Consonance}(\text{pitch}_i(t), \text{pitch}_j(t))$$

where $\lambda \in [0, 0.5]$ controls voice coupling. $\lambda=0$ gives independent lines (contrapuntal); $\lambda=0.3$ gives chorale texture; $\lambda=0.5$ gives homophony. The coupling parameter $\lambda$ can be scheduled across sections.

### UnitMatrix Integration

**Voices** (rows): Each voice = independent bandit with its own arm set, posterior, and reward function. Per-voice coupling rewards enforce harmonic coherence.

**Sections** (columns): Each section = distinct bandit environment: reward weights, exploration rate, context distribution. Section boundaries trigger an optional coupling reset (if voices should re-coordinate at form boundaries).

**Cells** (voice × section): Sequence of arm pulls filling the section's tick budget. The bandit state (posterior) carries over sections, so learning accumulates across the piece.

**Algorithm per cell:**

```
Initialize: Beta(α_a, β_a) for each arm a in voice's arm set
For each event slot until section_tick_budget exhausted:
    Sample θ_a ~ Beta(α_a, β_a) for all a
    Select a* = argmax_a θ_a
    Play arm a* → MusicEvent(pitch, duration, velocity)
    Compute reward r = r_tonal + r_metric + r_harmony + λ·r_consonance
    Update (α_{a*}, β_{a*}) ← (α_{a*} + r, β_{a*} + 1 - r)
```

### Python Implementation Sketch

```python
import numpy as np
from scipy.stats import beta as beta_dist

class BanditArm:
    """A single musical choice with Beta posterior."""
    def __init__(self, arm_id, alpha_prior=1.0, beta_prior=1.0):
        self.id = arm_id
        self.alpha = alpha_prior
        self.beta = beta_prior
    
    def sample(self) -> float:
        """Sample from posterior (Thompson sampling)."""
        return np.random.beta(self.alpha, self.beta)
    
    def update(self, reward: float):
        """Conjugate Beta-Bernoulli update."""
        self.alpha += reward
        self.beta += 1.0 - reward
    
    @property
    def mean(self) -> float:
        return self.alpha / (self.alpha + self.beta)
    
    @property
    def uncertainty(self) -> float:
        """Posterior standard deviation."""
        s = self.alpha + self.beta
        return np.sqrt(self.alpha * self.beta / (s**2 * (s + 1)))


class MABCComposer:
    """Multi-Armed Bandit Composition engine."""
    
    def __init__(self, n_voices=4, n_sections=4, 
                 pitch_arms=list(range(12)), 
                 duration_arms=[120, 240, 480, 960, 1920],
                 chord_arms=['I','ii','iii','IV','V','vi','vii°'],
                 exploration='thompson',  # 'thompson', 'ucb1', 'epsilon_greedy'
                 epsilon=0.1, ucb_constant=0.5):
        
        self.n_voices = n_voices
        self.n_sections = n_sections
        self.pitch_arms = pitch_arms
        self.duration_arms = duration_arms
        self.chord_arms = chord_arms
        self.exploration = exploration
        self.epsilon = epsilon
        self.ucb_c = ucb_constant
        
        # Per-voice bandit state
        self.voices = []
        for v in range(n_voices):
            voice_bandits = {
                'pitch': {a: BanditArm(a, alpha_prior=1.0, beta_prior=1.0) 
                          for a in pitch_arms},
                'duration': {a: BanditArm(a, alpha_prior=1.0, beta_prior=1.0) 
                            for a in duration_arms},
            }
            if v == 0:  # harmony only on first voice
                voice_bandits['chord'] = {a: BanditArm(a, alpha_prior=1.0, beta_prior=1.0) 
                                          for a in chord_arms}
            self.voices.append(voice_bandits)
        
        # Section reward weights
        self.section_weights = {
            'tonal': np.ones(n_sections) * 0.7,
            'stepwise': np.ones(n_sections) * 0.5,
            'variety': np.ones(n_sections) * 0.4,
            'metric': np.ones(n_sections) * 0.7,
        }
    
    def _select_arm_thompson(self, bandit_dict):
        """Thompson sampling: sample from each posterior, pick max."""
        samples = {aid: arm.sample() for aid, arm in bandit_dict.items()}
        return max(samples, key=samples.get)
    
    def _select_arm_ucb1(self, bandit_dict, t):
        """UCB1: empirical mean + exploration bonus."""
        scores = {}
        for aid, arm in bandit_dict.items():
            n = arm.alpha + arm.beta - 2  # number of pulls
            if n == 0:
                scores[aid] = float('inf')  # pull each arm once first
            else:
                scores[aid] = arm.mean + self.ucb_c * np.sqrt(2 * np.log(t) / n)
        return max(scores, key=scores.get)
    
    def _select_arm_epsilon(self, bandit_dict):
        """ε-greedy: exploit with prob 1-ε, explore uniformly with prob ε."""
        if np.random.random() < self.epsilon:
            return np.random.choice(list(bandit_dict.keys()))
        return max(bandit_dict.items(), key=lambda x: x[1].mean)[0]
    
    def generate_section(self, voice_id, section_id, tick_budget=1920):
        """Generate events for one voice × section cell."""
        events = []
        t = 0
        bandits = self.voices[voice_id]
        pull_count = 0
        
        while t < tick_budget:
            pull_count += 1
            
            # Select pitch
            if self.exploration == 'thompson':
                pitch = self._select_arm_thompson(bandits['pitch'])
            elif self.exploration == 'ucb1':
                pitch = self._select_arm_ucb1(bandits['pitch'], pull_count)
            else:
                pitch = self._select_arm_epsilon(bandits['pitch'])
            
            # Select duration
            if self.exploration == 'thompson':
                dur = self._select_arm_thompson(bandits['duration'])
            elif self.exploration == 'ucb1':
                dur = self._select_arm_ucb1(bandits['duration'], pull_count)
            else:
                dur = self._select_arm_epsilon(bandits['duration'])
            
            # Clamp duration to remaining budget
            dur = min(dur, tick_budget - t)
            
            # Compute reward (simplified)
            in_scale = 1.0 if pitch in {0, 2, 4, 5, 7, 9, 11} else 0.0  # C major
            stepwise = 1.0 if len(events) > 0 and abs(pitch - events[-1][0]) <= 2 else 0.5
            reward = (self.section_weights['tonal'][section_id] * in_scale
                     + self.section_weights['stepwise'][section_id] * stepwise)
            
            # Update posteriors
            bandits['pitch'][pitch].update(reward)
            bandits['duration'][dur].update(reward * 0.5)  # weaker reward for rhythm
            
            events.append((pitch, dur, 80))  # (pitch, duration, velocity)
            t += dur
        
        return events
    
    def compose(self):
        """Generate full UnitMatrix."""
        matrix = {}
        for v in range(self.n_voices):
            matrix[v] = {}
            for s in range(self.n_sections):
                matrix[v][s] = self.generate_section(v, s)
        return matrix
```

### References

1. Thompson, W. R. (1933). "On the likelihood that one unknown probability exceeds another in view of the evidence of two samples." *Biometrika* 25(3-4), 285–294.
2. Lai, T. L. & Robbins, H. (1985). "Asymptotically efficient adaptive allocation rules." *Advances in Applied Mathematics* 6(1), 4–22.
3. Auer, P., Cesa-Bianchi, N. & Fischer, P. (2002). "Finite-time analysis of the multiarmed bandit problem." *Machine Learning* 47(2), 235–256.
4. Li, L., Chu, W., Langford, J. & Schapire, R. E. (2010). "A contextual-bandit approach to personalized news article recommendation." *WWW* 2010.
5. Chapelle, O. & Li, L. (2011). "An empirical evaluation of Thompson sampling." *NeurIPS* 24.
6. Russo, D., Van Roy, B., Kazerouni, A., Osband, I. & Wen, Z. (2018). "A tutorial on Thompson sampling." *Foundations and Trends in Machine Learning* 11(1), 1–96.
7. Robbins, H. (1952). "Some aspects of the sequential design of experiments." *Bulletin of the American Mathematical Society* 58(5), 527–535.
8. Langford, J. & Zhang, T. (2008). "The epoch-greedy algorithm for multi-armed bandits with side information." *NeurIPS* 20.
