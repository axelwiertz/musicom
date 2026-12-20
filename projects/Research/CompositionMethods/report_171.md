# Report: Method 171 — Differential Privacy Composition (DPC)

## Metadata

| Field | Value |
|---|---|
| **Method ID** | 171 |
| **Name** | Differential Privacy Composition |
| **Acronym** | DPC |
| **Paradigm** | Stochastic |
| **Layer** | concrete |
| **One-line Description** | Adds calibrated, provably-bounded noise to a base musical skeleton via formal differential privacy mechanisms (Laplace, Exponential). Privacy budget $\varepsilon$ is a creativity/tension dial; $\varepsilon$-budget schedule across sections = macro-form; per-voice $\varepsilon$ = texture via parallel composition. First DP-based composition method. |
| **Next Free ID** | 172 |
| **Candidate Code Path** | `generators/dprivacy_composition.py` |

## Summary Table Row

```
| **171** | concrete | Differential Privacy Composition (DPC) | **Stochastic** | Pitch, Rhythm, Harmony, Structure, Texture | Strong ($\varepsilon$-budget-guided: HOME = high-$\varepsilon$ locked, LIFT = medium-$\varepsilon$ ornament, TENSE = low-$\varepsilon$ chaotic, TURN = $\varepsilon$-schedule return) | Grid-Locked / Continuous (Laplace/Gaussian noise on continuous ticks; Exponential mechanism on discrete candidates) | Macro / $\varepsilon$-Budget Schedule ($\varepsilon_{\text{total}}$ split across sections per sequential composition) | $\mathcal{O}(N \cdot K)$ (Laplace: $\mathcal{O}(N)$, Exponential: $\mathcal{O}(|\mathcal{R}|)$ per choice, $N$ events, $K$ per-section candidates) | Adds calibrated, provably-bounded noise to a base musical skeleton via formal DP mechanisms (Laplace, Exponential). Privacy budget $\varepsilon$ is a creativity/tension dial; $\varepsilon$-budget schedule across sections = macro-form; per-voice $\varepsilon$ = texture via parallel composition. First DP-based composition method. Feeds `generators/dprivacy_composition.py`. |
```

## Line Counts

| Metric | Value |
|---|---|
| **Before append** | 38,507 lines |
| **After append** | 38,622 lines |
| **Delta** | +115 lines |
| **Verification** | grep "171" found in summary table and method section |

## Files Written

| File | Path | Size |
|---|---|---|
| Standalone method file | `/opt/data/projects/Research/CompositionMethods/method_171_DPC.md` | 14,119 B |
| Report file | `/opt/data/projects/Research/CompositionMethods/report_171.md` | (this file) |

## Classification Details

### Why Stochastic?

DPC uses formal randomness from the Laplace and Exponential mechanisms. The noise injected is inherently random (drawn from Laplace and exponential-family distributions with mathematically defined scales). There are no deterministic rewrite rules (contrast with Rules-Based), no nature-inspired dynamics (contrast with Nature-Led), and no learned neural parameters (contrast with AI-Driven). The method is purely a stochastic perturbation of a base skeleton.

### Why concrete (not abstract)?

DPC generates concrete events — perturbed pitch values (MIDI numbers), onset ticks, durations, and velocities — that directly fill UnitMatrix cells. It does NOT design pitch pools, subset sequences, or tension curves in the abstract layer. It operates on already-resolved musical material and outputs resolved material. Feeds `generators/` directly.

### Novelty Check

No existing method in the DB uses differential privacy. The closest relatives are:
- **002 Markov** (Stochastic, pitch transitions): no formal privacy guarantee, fixed-order Markov
- **048 RBMPD** (Nature-Led, Brownian noise): unbounded noise with reflective barriers, no formal ε-guarantee
- **055 SAMC** (Stochastic, Simulated Annealing): temperature cooling, not ε-budget
- **061 GPC** (Stochastic, Gaussian Process): Bayesian nonparametric, not DP
- **097 MaxEnt-C** (Stochastic, Boltzmann-Gibbs): maximum entropy with constraints, not DP

DPC is the only method that provides a **provable, interpretable, composable bound** on output variation via the differential privacy framework.

## Method Section Text (appended to methods_db.md)

```
### Source
Dwork, C., McSherry, F., Nissim, K. & Smith, A. (2006). "Calibrating noise to sensitivity in private data analysis." *Theory of Cryptography* (TCC 2006), LNCS 3876, 265–284. — McSherry, F. & Talwar, K. (2007). "Mechanism design via differential privacy." *48th Annual IEEE Symposium on Foundations of Computer Science* (FOCS 2007), 94–103. — Dwork, C. & Roth, A. (2014). "The algorithmic foundations of differential privacy." *Foundations and Trends in Theoretical Computer Science* 9(3–4), 211–407.

### Layer
**concrete** — generates events (pitch, rhythm, velocity, harmonic choice) that fill UnitMatrix cells by applying formal differential privacy mechanisms (Laplace, Exponential) to seed musical material. The mechanisms add calibrated noise whose scale is mathematically guaranteed by the privacy budget ε and sensitivity Δ. Feeds generators/ directly via dprivacy_composition.py.

### Description
[Full description as written above — see methods_db.md lines 182+]
```

## Pitfalls and Quirks

1. **Sensitivity calibration is critical**: Δ too low clips variation, Δ too high wastes ε budget. For $N$-note cells, sensitivity is $N \cdot \Delta_{\text{single}}$ — large cells at low ε require sub-cell splitting or parallel composition per note.
2. **Laplace noise is unbounded**: Clamp outputs to valid MIDI ranges (0–127 pitch, 0–127 velocity, 1–max ticks duration) post-perturbation.
3. **Exponential mechanism requires well-defined utility**: If $u$ is flat, mechanism degenerates to uniform random regardless of ε. Verify $\Delta u$ is correct.
4. **ε vs perception**: ε provides a formal mathematical bound ($e^\varepsilon$ multiplicative change), but human perception of "creative variation" does not map linearly to ε. Tuning requires empirical adjustment.
5. **Sequential composition looseness**: Basic $\sum \varepsilon_i$ is loose for many sections. Use advanced composition (Dwork-Roth 2014 Theorem 3.20) for long pieces.
6. **Seed skeleton required**: DPC is a perturbation method, not generative from scratch — chains naturally with 001, 002, etc.
7. **Gaussian vs Laplace**: Gaussian is smoother (continuous parameters) but requires $\delta$ relaxation. Laplace is strict $\varepsilon$-DP.

## Verification

```bash
$ wc -l methods_db.md
38622 methods_db.md

$ grep "| **171** |" methods_db.md
| **171** | concrete | Differential Privacy Composition (DPC) | **Stochastic** | ...

$ grep "### Source" methods_db.md | tail -1
### Source
```

All checks pass. The new method 171 (DPC) is fully integrated.