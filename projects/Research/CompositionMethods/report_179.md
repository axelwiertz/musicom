# Method 179 Registration Report — Elephant Random Walk Composition (ERWC)

## Overview

| Field | Value |
|---|---|
| Method ID | **179** |
| Method Name | Elephant Random Walk Composition |
| Acronym | ERWC |
| Paradigm | **Stochastic** |
| Layer | **concrete** |
| One-line description | Non-Markovian random walk with infinite memory — each step copies or reverses a uniformly sampled past step, producing a sharp diffusive-to-superdiffusive phase transition at p=3/4 that maps to compositional tension arcs |
| Candidate code path | `generators/elephant_walk.py` |
| Summary table row added | Yes (line 189) |
| Section appended | Yes (after existing method sections) |

## Summary Table Row

```
||| **179** | concrete | Elephant Random Walk Composition (ERWC) | **Stochastic** | Pitch, Rhythm, Harmony, Structure, Texture | Moderate (Memory-phase-guided: HOME = low-p/high-history-concentration equilibrium, LIFT = p → 3/4− critical slowdown / correlation-length growth, TENSE = p > 3/4 superdiffusive exploration / volatility, TURN = p-drop return to diffusive regime) | Continuous / Fluid (continuous-time random walk; step intervals quantize to tick grid; phase transitions emerge from p without explicit grid) | Macro / Full History (infinite memory — each step depends on the ENTIRE past walk; section = memory phase with fixed p) | O(N) generation (one step per event, uniform sampling from history); O(N^2) naive history-scan; O(N) with reservoir sampling | Generates pitch sequences and rhythmic intervals from the Elephant Random Walk (Schütz & Trimper 2004): a non-Markovian walk with infinite memory. Each step copies a random past step with probability p (repeat) or reverses it with probability 1-p (explore). The memory phase parameter p ∈ [0,1] controls the diffusive-to-superdiffusive phase transition at p_c = 3/4, mapping to compositional tension: low p = stable/conjunct (diffusive), p ≈ 3/4 = critical/correlated (motivic development), high p = volatile/wide (climax/exploration). Multiple ERWs = voices with optional history-sharing coupling. Feeds generators/elephant_walk.py. |
```

## Line Count

| Measure | Value |
|---|---|
| Before (methods_db.md) | 40,583 lines |
| After (methods_db.md) | 40,768 lines |
| Delta | +185 lines (1 summary row + 184 method section lines) |

## Standalone File

**Path:** `/opt/data/projects/Research/CompositionMethods/method_179_ERWC.md`
**Size:** 10,479 bytes

## Report File

**Path:** `/opt/data/projects/Research/CompositionMethods/report_179.md`

## Next Free ID

**180** (method 179 is the highest registered algorithmic method)

## Classification Details

### Why Stochastic?

The ERW is fundamentally stochastic: each step direction is a random variable whose distribution depends on the past history via a random choice (uniform sampling of a past step). There is no deterministic rule (like an L-system or cellular automaton), no nature-inspired physical model (like reaction-diffusion or flocking), and no learned AI model. The core mechanism is probabilistic with a single control parameter p.

### Why concrete (not abstract)?

The ERW generates actual MIDI pitch values (integers) and onset times (ticks) that fill UnitMatrix cells. It does not generate abstract subset sequences, tension curves, or pattern networks — those would be the abstract layer. The walk position maps directly to MIDI note numbers, making it concrete.

### Why not absolute?

The ERW generates symbolic musical events (pitch, onset, duration), not audio samples. Sound production (rendering to WAV/OGG) is handled by SP methods downstream.

## Novelty Check

Confirmed zero hits for ERW-related terms in the existing DB:
- `elephant walk` = 0
- `elephant random` = 0
- `schutz.*trimper` = 0
- `memory phase` (in this sense) = 0
- `infinite memory walk` = 0

Adjacent methods and why they differ:
- **002** Markov Probabilistic Transitions: first-order, no memory beyond state-1
- **048** Reflected Brownian Motion Pitch Diffusion: Gaussian increments, no discrete step memory
- **053** Lévy Flight Composition: heavy-tailed step distribution, no history dependence
- **045** Hawkes Process Self-Exciting Composition: self-exciting intensity via kernel, not step-direction memory
- **052** Quantum Walk Composition: unitary evolution, quantum interference, no classical history sampling

## Quirks and Pitfalls Encountered

1. **Summary table format inconsistency**: The table rows use varying numbers of leading pipes (`||`, `|||`, `||||`) — probably a Markdown rendering artifact from table column merges. Matched the format of the last row (178) which uses `|||`.
2. **File size of methods_db.md**: 4.8 MB, 40K+ lines. Reading and patching required careful offset/limit management.
3. **LaTeX backslash escaping**: The patch tool correctly preserved LaTeX `\mathcal{O}` and `\langle\rangle` without double-escaping, but verification needed.
4. **Temp file cleanup**: Appended the method section via `cat >>` then `rm`, per the specified workflow.