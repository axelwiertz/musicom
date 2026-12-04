# Report 155: Multi-Armed Bandit Composition (MABC)

## Method Overview

| Field | Value |
|---|---|
| **Method ID** | 155 |
| **Method Name** | Multi-Armed Bandit Composition |
| **Acronym** | MABC |
| **Paradigm** | Stochastic |
| **Layer** | concrete |
| **One-line Description** | Treats composition as a sequential decision problem under uncertainty: Bayesian Thompson sampling or frequentist UCB selects musical choices (arms) to maximize cumulative reward (musical quality), with exploration-exploitation balance as a principled model of creativity. |
| **Candidate Code Path** | `generators/multi_armed_bandit.py` under MUSICOM_ROOT |

## Summary Table Row

```
| **155** | concrete | Multi-Armed Bandit Composition (MABC) | **Stochastic** | Pitch, Rhythm, Harmony, Structure, Texture | Strong (Posterior-guided: HOME = Beta($\alpha$,$\beta$) with high-mean arm; LIFT = exploration burst/high posterior variance; TENSE = low-mean arm pull (exploration); TURN = arm-switch event) | Grid-Locked / Continuous (tick-quantized events; arm pulls at each event slot) | Meso / Full-History Posterior (Beta posterior aggregates all previous pulls of each arm) | $\mathcal{O}(K \cdot d^2)$ per pull (LinUCB), $\mathcal{O}(K)$ per pull (Thompson), $\mathcal{O}(K)$ per pull (UCB1) | Generates per-voice event sequences by sequentially selecting arms (pitches, durations, chords) via Bayesian Thompson sampling or frequentist UCB. Each arm = a musical choice; reward = tonal/metric/harmonic quality; exploration-exploitation balance = principled creativity. Per-section reward schedules = macro-form; per-voice independent posteriors + cross-voice coupling rewards = voice-leading and texture. Feeds `generators/multi_armed_bandit.py`. |
```

## Classification Details

### Paradigm: Stochastic
The core mechanism is posterior sampling (Thompson) or upper-confidence-bound optimization, both fundamentally stochastic. No deterministic rewrite rules, no nature-inspired dynamics, no learned neural weights. The exploration-exploitation trade-off injects controlled randomness calibrated by Bayesian uncertainty.

### Layer: concrete
Generates per-note/event decisions (pitch, onset, duration, velocity) that fill UnitMatrix cells. Each bandit arm corresponds to a specific musical choice; the sequential pulls produce the concrete event stream. Feeds `generators/` directly.

### Novelty vs. Existing Methods
| Existing Method | Key Difference |
|---|---|
| 002 Markov | MAB has no fixed-order Markov assumption; uses full posterior history (Beta aggregates ALL pulls, not just last k states). MAB has provable regret bounds. |
| 048 RBMPD | MAB is discrete-choice (arm selection), not continuous diffusion. No Brownian motion. Exploration is Bayesian, not physical. |
| 053 LFC | LFC is heavy-tailed random walk; MAB is a decision-theoretic framework with reward feedback. |
| 055 SAMC | SA optimizes a global energy function; MAB is sequential per-event decisions with no cooling schedule. |
| 062 RLPOC | RL learns a policy via PPO (function approximation, many episodes); MAB is tabular (each arm = distinct choice), online, episode-free. |
| 063 MCTS-GC | MCTS uses tree search with look-ahead; MAB is 1-step decision with no planning. |
| 086 HMM-C | HMM has latent states with transition/emission matrices; MAB has no latent structure — each arm's reward is independent. |
| 097 MaxEnt-C | MaxEnt fits a Boltzmann-Gibbs distribution from moment constraints; MAB learns sequentially from reward feedback. |
| 102 CEMC | CEM optimizes a parametric distribution over the whole sequence via elite samples; MAB is sequential per-decision. |
| 117 PSOC | PSO is population-based continuous optimization; MAB is single-agent discrete decision. |
| 124 DPPC | DPP samples diverse subsets from a kernel; MAB selects arms sequentially with reward feedback. |

## UnitMatrix Integration

- **Voices** (rows): Each voice = independent bandit with its own arm set, posterior, and reward function. Per-voice coupling rewards enforce harmonic coherence.
- **Sections** (columns): Each section = distinct bandit environment: reward weights, exploration rate, context distribution.
- **Cells** (voice × section): Sequence of arm pulls filling the section's tick budget. Bandit state (posterior) carries over sections.

## File Information

| File | Path |
|---|---|
| Standalone method file | `/opt/data/projects/Research/CompositionMethods/method_155_MABC.md` |
| Report file (this) | `/opt/data/projects/Research/CompositionMethods/report_155.md` |
| Methods DB | `/opt/data/projects/Research/CompositionMethods/methods_db.md` |

## Line-Count Verification

| Metric | Value |
|---|---|
| Lines before (methods_db.md) | 34,035 |
| Lines after (methods_db.md) | 34,110 |
| Delta | +75 lines (1 summary row + 1 blank + ~73 lines method section) |

**Verified via grep:**
- Summary row `| **155** |` present at line 165
- Method section `# Multi-Armed Bandit Composition (MABC) (Method 155)` present in file

## Next Free ID
The next free algorithmic-method ID is **156** (after method 155).

## Quirks & Pitfalls Encountered

1. **Summary table row format**: Some existing rows have `||` or `|||` pipe prefixes due to patch artifacts. Normalized new row to single `|` prefix matching the header format.
2. **LaTeX backslash escaping**: The DB uses `\\` for LaTeX commands (e.g., `\\mathcal{O}`). The patch tool may double-escape to `\\\\`. Verified single `\` after patch by grep.
3. **Temp file workflow**: Used `write_file` → `cat >>` → `rm` pattern as specified, avoiding heredoc/execute_code.
4. **ID resolution**: Scanned summary table rows 001-154 for numeric IDs, verified no gaps above 154. Confirmed standalone files match (method_154_SEWC.md exists, method_155_* does not). Next ID = 155.

## Appendix: Complete Method Section Text

```
# Multi-Armed Bandit Composition (MABC) (Method 155)

### Source
|Thompson, W. R. (1933). "On the likelihood that one unknown probability exceeds another in view of the evidence of two samples." *Biometrika* 25(3-4), 285–294. — Lai, T. L. & Robbins, H. (1985). "Asymptotically efficient adaptive allocation rules." *Advances in Applied Mathematics* 6(1), 4–22. — Auer, P., Cesa-Bianchi, N. & Fischer, P. (2002). "Finite-time analysis of the multiarmed bandit problem." *Machine Learning* 47(2), 235–256. — Russo, D., Van Roy, B., Kazerouni, A., Osband, I. & Wen, Z. (2018). "A tutorial on Thompson sampling." *Foundations and Trends in Machine Learning* 11(1), 1–96. — Chapelle, O. & Li, L. (2011). "An empirical evaluation of Thompson sampling." *NeurIPS* 24.

### Layer
**concrete** — generates per-note/event decisions (pitch, onset, duration, velocity) that fill UnitMatrix cells. Each bandit arm corresponds to a specific musical choice (a pitch class, a rhythmic cell, a chord voicing, or a combined gesture); the sequential pulls produce the concrete event stream. Feeds `generators/` via bandit-policy sampling (Thompson, UCB, ε-greedy).

### Paradigm
**Stochastic** — the core mechanism is posterior sampling (Thompson) or upper-confidence-bound optimization, both fundamentally stochastic. No deterministic rewrite rules, no nature-inspired dynamics, no learned neural weights — though neural features can provide context. The exploration-exploitation trade-off injects controlled randomness calibrated by Bayesian uncertainty.

### Description
**Multi-Armed Bandit Composition (MABC)** treats the composition of each voice in the UnitMatrix as a sequential decision problem under uncertainty. At each step t = 1, ..., T, the composer selects an arm a_t ∈ {1, ..., K} from a set of musical choices, observes a reward r_t ∼ ν_{a_t} (where ν_a is the unknown reward distribution of arm a), and updates its belief. The cumulative reward Σ r_t is the musical quality of the resulting sequence.

... (see methods_db.md or method_155_MABC.md for full text)

### Musical Elements Framework

**PITCH**: Arms = pitch classes or scale degrees. Thompson sampling posterior Beta(α,β) where α counts "good" occurrences and β counts "bad". Posterior mean = estimated tonal gravity.

**RHYTHM**: Arms = duration categories. Reward = metric coherence score. UCB/Thompson balances metrical stability with rhythmic interest.

**HARMONY**: Arms = chord functions. Context vector includes current key, previous chord. Reward = functional progression score.

**STRUCTURE**: Macro-form via section-dependent reward weights. Different weights per section control tonal/stepwise/variety/metric emphasis.

**TEXTURE**: Per-voice bandits with cross-coupled rewards. Coupling parameter λ controls vertical coherence vs. voice independence.

### UnitMatrix Integration (Voices & Sections)

Each voice = independent bandit. Each section = distinct reward environment. Cell = sequence of arm pulls. Bandit state carries over sections.

### Pitfalls
1. Cold start: seed posteriors with prior knowledge.
2. Exploration-exploitation balance: tune ε or UCB constant.
3. Reward specification: must balance multiple objectives.
4. Context dimensionality: stick to 3-5 features.
5. Stationarity: use non-stationary bandits (discounted TS, sliding-window UCB).
6. Multi-voice coupling instability: keep λ < 0.5.
```
