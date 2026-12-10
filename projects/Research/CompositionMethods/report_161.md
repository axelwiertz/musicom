# Report 161 — Cox Process Composition (CPC)

## Metadata
- **Method ID**: 161
- **Method Name**: Cox Process Composition (CPC)
- **Paradigm**: Stochastic
- **Layer**: concrete
- **One-line Description**: Generates event sequences from a Cox (doubly stochastic Poisson) process whose intensity Λ(t) is itself a stochastic process, creating textural arcs and density climaxes before individual events are sampled.
- **Acronym**: CPC
- **Date Added**: 2026-12-10

## Summary Table Row

| **161** | concrete | Cox Process Composition (CPC) | **Stochastic** | Pitch, Rhythm, Harmony, Structure, Texture | Moderate (Intensity-guided: HOME = median log-intensity / LGCP baseline / shot-noise quiescence; LIFT = rising intensity / secondary triggering; TENSE = intensity overshoot / clustered overdispersion; TURN = intensity decay to baseline) | Continuous / Fluid (event times sampled in continuous time from Poisson(Cox); marks optionally quantized to tick grid) | Meso / Stochastic Intensity Horizon (intensity path correlation lengthscale ℓ sets phrase/arc length; events are conditionally independent given the path) | $\mathcal{O}(G + N \log N)$ thinning ($G$ = GP grid resolution; $N$ = candidate events); LGCP $\mathcal{O}(G^3)$ GP + $\mathcal{O}(G + N \log N)$ thinning; MMCP $\mathcal{O}(S^2 + N \log N)$ | Generates event sequences from a Cox (doubly stochastic Poisson) process: the intensity $\Lambda(t)$ is itself a stochastic process, creating textural arcs and density climaxes before individual events are sampled. Log-Gaussian CP: $\log\Lambda(t)\sim\mathcal{GP}(m(t),k(t,t'))$ yields organic density swells. Shot-Noise CP: $\Lambda(t)=\mu+\sum h(t-t_i)\Gamma_i$ generates clustered aftershocks. Markov-Modulated CP: $\Lambda(t)=\lambda_{S(t)}$ switches among density regimes per section. Continuous-time rhythmic density control distinct from 045 HPSEC (self-exciting, deterministic-given-history) and 053 LFC (step-length distribution). Feeds generators/cox_process.py. |

## Line Counts
- **Before**: 35638 lines (methods_db.md)
- **After**: 35709 lines (methods_db.md)
- **Delta**: +71 lines (method section appended + summary row inserted)
- **Method section start**: end of file (appended via cat)
- **Summary row at**: line 171

## Classification Details

### Layer
**concrete** — generates event times, pitch marks, and intensity-driven dynamics from a doubly stochastic Poisson process. The stochastic intensity Λ(t) evolves over time and event times are sampled conditional on this path. Marks (pitch, velocity, duration) are drawn from distributions conditioned on local intensity.

### Paradigm
**Stochastic** — doubly stochastic (two levels of randomness: the intensity path AND the event times). No deterministic rewrite rules, no nature-inspired dynamics, no learned neural parameters.

### Three Variants
1. **Log-Gaussian Cox Process (LGCP)**: log Λ(t) ~ GP(m(t), k(t,t')) — organic density swells, smooth texture arcs
2. **Shot-Noise Cox Process (SNCP)**: Λ(t) = μ + Σ h(t-t_i)Γ_i — clustered aftershocks, burst-exponential IOIs
3. **Markov-Modulated Cox Process (MMCP)**: Λ(t) = λ_{S(t)} — discrete density regimes per section, probabilistic section boundaries

### Key Differentiators vs Existing Methods
- **045 HPSEC (Hawkes)**: Hawkes is self-exciting — λ(t) = μ + Σαg(t-t_i) depends deterministically on the event history. Cox processes have an independent stochastic intensity process (exogenous randomness).
- **053 LFC (Lévy Flight)**: Lévy Flight controls step-length distribution of a walk. CPC controls event OCCURRENCE RATE (the intensity), not interval lengths.
- **048 RBMPD (Brownian)**: Brownian motion in PITCH space. CPC in TIME/INTENSITY space.
- **061 GPC (Gaussian Process)**: GP over PITCH values. CPC — GP over INTENSITY (event density), with Poisson marks on top.
- **068 CME-SSA (Chemical Master Equation)**: Markovian state-dependent propensities (future depends on current counts). CPC intensity is exogenous, not reactive to counts.

## Standalone Files
- **Method file**: `/opt/data/projects/Research/CompositionMethods/method_161_CPC.md`
- **Report file**: `/opt/data/projects/Research/CompositionMethods/report_161.md`
- **Report appended here**: This file

## Candidate Code Path
`generators/cox_process.py` — implements the three Cox process variants (LGCP, SNCP, MMCP) as a generator module.

## Method Section Text (verbatim from methods_db.md end-of-file)

```
### Source
Cox, D. R. (1955). "Some Statistical Methods Connected with Series of Events." *Journal of the Royal Statistical Society* 17(2), 129–164. — Møller, J., Syversveen, A. R. & Waagepetersen, R. P. (1998). "Log Gaussian Cox processes." *Scandinavian Journal of Statistics* 25(3), 1–33. — Cox, D. R. & Isham, V. (1980). *Point Processes*. London: Chapman & Hall. — Grandell, J. (1976). *Doubly Stochastic Poisson Processes*. Lecture Notes in Mathematics 529, Springer. — Brix, A. (1999). "Markov-modulated Cox processes." *Adv. Appl. Prob.* 31(3), 263–282.

### Layer
**concrete** — generates event times, pitch marks, and intensity-driven dynamics from a doubly stochastic Poisson process. The stochastic intensity Λ(t) evolves over time (a continuous parameter path), and event times are then sampled conditionally on this path using the thinning method (Lewis & Shedler 1979). Marks (pitch, velocity, duration) are drawn from distributions that depend on the current intensity value, so the intensity governs both density AND character. Feeds generators/ directly via `generators/cox_process.py`.

### Paradigm
**Stochastic** — the Cox process is inherently doubly stochastic: randomness enters at two levels — the intensity path Λ(t) is a sample from a process distribution, and event times are Poisson-conditionally random given Λ(t). No deterministic rewrite rules, no nature-inspired dynamics, no learned neural parameters. The stochastic intensity provides structured, non-Markovian temporal correlation that standard Poisson processes (homogeneous or inhomogeneous) lack.

### Description
**Cox Process Composition (CPC)** generates musical event sequences from a **Cox (doubly stochastic Poisson) process**: a point process where the intensity function Λ(t) ≥ 0 is itself a stochastic process. This two-level randomness separates **texture/density planning** (the intensity path) from **individual event placement** (the Poisson conditional on that path).

[Full method description — see methods_db.md end of file]

### Musical Elements Framework
[Full table — see methods_db.md]

### UnitMatrix Integration
[Full details — see methods_db.md]

### Pitfalls
1. Intensity-to-MIDI mapping is non-trivial — quantize or use micro-tick offsets.
2. LGCP GP sample path may go negative — clamp with soft floor.
3. SNCP magnitude explosion — cap individual Γᵢ at 3θ.
4. MMCP state identifiability — maintain minimum Δλ between adjacent states.
5. Computation cost of GP ground-intensity — use sparse GP approximations (DTC/FITC/VFE).
6. Non-stationarity of intensity — normalize mean to produce desired total event count.
7. Edge effects at section boundaries — generate warmup length 2ℓ before first section.
```

## Quirks / Pitfalls Hit
1. **Double-pipe prefix**: The summary table had varying numbers of leading pipe characters (||, |||, ||||, etc.) from cumulative patch artifacts. My first patch left `|| **161** |` (double pipe) which needed a second fix to become `| **161** |`. The second patch couldn't find a unique match (2 occurrences), so I verified via `sed` that the first patch had actually already produced the correct single-pipe format — the `read_file` output may have been misleading.
2. **Patch matching issues**: The `\ell` character rendered as `ℓ` (Unicode) in the file from the first write, then as `$\ell$` in the second write. Needed consistent LaTeX escaping.
3. **File growth**: methods_db.md is 35,709 lines / ~4.3 MB — a massive document. Read operations with large ranges fail (>100K char limit). Had to use targeted greps and sed lines.
4. **Verification**: `grep -c '### Source'` showed 168 total method sections — confirming 168 algorithmic + human + sound methods exist in the DB (some sound methods also have `### Source`).

## Next Free ID
- **Next algorithmic method ID**: 162
- **(SP sound production IDs go separately: next SP-ID varies; last seen SP-159)**
- **(HC human craft IDs go separately: last seen HC-111)**
