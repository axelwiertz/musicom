# Registration Report — Method 176

## Metadata

| Field | Value |
|---|---|
| **Method ID** | 176 |
| **Method Name** | Catastrophe Theory / Bifurcation Analysis Composition |
| **Acronym** | CTBAC |
| **Paradigm** | Nature-Led |
| **Layer** | concrete |
| **One-line Description** | Applies Thom's elementary catastrophe theory (fold/cusp/swallowtail/butterfly/umbilic) to model musical form as a smooth potential landscape with discontinuous jumps; control parameters = harmonic tension + rhythmic density; catastrophe events = section boundaries, cadences, climaxes. |

## Summary Table Row

```
|| **176** | concrete | Catastrophe Theory / Bifurcation Analysis Composition (CTBAC) | **Nature-Led** | Pitch, Rhythm, Harmony, Structure, Texture | Strong (Bifurcation-defined: HOME = single minimum / stable branch inside cusp, LIFT = control drift to cusp boundary, TENSE = bistable region / near-fold critical slowing / catastrophe jump, TURN = hysteresis return loop crossing bifurcation set back) | Continuous / Fluid (continuous potential surface; equilibrium trajectories; grid quantization optional) | Macro / Form (control-parameter path across sections; catastrophe events = section seams; hysteresis period = reprise) | $\mathcal{O}(N)$ (closed-form equilibrium via cubic root; bifurcation detection $\mathcal{O}(1)$ per step) | Applies Thom's elementary catastrophe theory (fold/cusp/swallowtail/butterfly/umbilic) to model musical form as a smooth potential landscape with discontinuous jumps. Control parameters = harmonic tension + rhythmic density; catastrophe events = section boundaries, cadences, climaxes. Feeds generators/catastrophe_bifurcation.py. |
```

## Line Count

| Metric | Value |
|---|---|
| Before | 39,876 lines |
| After | 39,968 lines |
| Delta | +92 lines (87 method section + 5 summary row/whitespace) |

## Files Created

| File | Path |
|---|---|
| Standalone method | `/opt/data/projects/Research/CompositionMethods/method_176_CTBAC.md` |
| Report | `/opt/data/projects/Research/CompositionMethods/report_176.md` |

## Candidate Code Path

`generators/catastrophe_bifurcation.py` — the cusp catastrophe generator with:
- `CuspCatastropheGenerator(a_schedule, b_schedule, section_lengths)` class
- `equilibrium(a, b, branch)` — Cardano's formula for cubic roots
- `bifurcation_crossing(a_prev, b_prev, a_curr, b_curr)` — sign-change detection
- `generate(tick_res, beats_per_bar)` — returns per-section MusicUnit list
- Extensions: swallowtail/butterfly/umbilic generators, multi-voice coupling, critical slowing down detection

## Complete Method Section Text (appended to methods_db.md)

```
### Method 176 — Catastrophe Theory / Bifurcation Analysis Composition (CTBAC)

### Source
Thom, R. (1972). *Structural Stability and Morphogenesis: An Outline of a General Theory of Models*. Reading, MA: Addison-Wesley. — Zeeman, E. C. (1977). *Catastrophe Theory: Selected Papers 1972–1977*. Reading, MA: Addison-Wesley. — Kosona, F. & Hadjileontiadis, L. (2011). "Catastrophe Theory: An Enhanced Structural and Ontological Space in Music Composition." In *Mathematics and Computation in Music* (MCM 2011, LNCS 6726), pp. 358–361. Springer. — Poston, T. & Stewart, I. (1978). *Catastrophe Theory and Its Applications*. London: Pitman. — Georgescu, C. & Georgescu, M. (1990). "A system approach to music." *Revue Roumaine des Sciences Techniques, Série Électrotechnique et Énergétique* 35(1), 121–132.

### Layer
**concrete** — the catastrophe surface trajectories and bifurcation schedules generate concrete pitch, rhythm, harmony, and texture events that fill UnitMatrix cells. Bifurcation control parameters map directly to per-voice, per-section musical parameters. Feeds generators/catastrophe_bifurcation.py.

### Description
[Full description with 7-catastrophe table, cusp formalism, compositional mapping, workflow, butterfly extension — see methods_db.md or method_176_CTBAC.md]

### Musical Elements Framework
[PITCH, RHYTHM, HARMONY, STRUCTURE, TEXTURE sections — see methods_db.md]

### UnitMatrix Integration (Voices & Sections)
[Voices as separate dynamical systems with coupling, sections as control-parameter regions, cell filling via equilibrium mapping — see methods_db.md]

### Pitfalls
1. Bifurcation set computation
2. Hysteresis vs. reversibility
3. Parameter sensitivity
4. Voice coupling strength
5. Continuous-time discretization
6. Aesthetic artificiality
```

## Classification Details

### Why Nature-Led?
CTBAC is Nature-Led because it applies a mathematical theory of physical dynamical systems (gradient flows on potential landscapes, phase transitions, bifurcations) to generate musical structure. The catastrophes are not stochastic (not Stochastic), not hand-crafted rules (not Rules-Based), and not learned from data (not AI-Driven). They are universal mathematical structures that describe how smooth changes cause discontinuous jumps in physical, biological, and social systems — the canonical Nature-Led paradigm.

### Why concrete?
The method generates concrete pitch, rhythm, harmony, and texture events that fill UnitMatrix cells. The state variable $x$ maps directly to quantized pitch values; $|dx/dt|$ maps to note durations; the Hessian $V''$ maps to velocity; control parameters $a, b$ map to harmonic tension and rhythmic density. This is not an abstract plan (pitch pools, tension curves without concrete events) — it produces actual MusicEvent sequences.

### Novelty
No existing method in the DB uses catastrophe theory or bifurcation analysis. Related methods:
- **043 SATM** (Strange Attractor Trajectory Mapping): uses chaotic attractor trajectories, not potential landscapes with bifurcations
- **070 CML-C** (Coupled Map Lattice): uses spatiotemporal chaos of logistic maps, not gradient dynamics on a potential
- **078 IMEC** (Ising Model Equilibrium): uses statistical mechanics equilibrium, not deterministic dynamical bifurcations
- **107 SDEC** (Stochastic Differential Equation): uses Ito SDEs with noise, not deterministic gradient flow on a potential
- **055 SAMC** (Simulated Annealing): uses energy minimization with temperature schedule, not bifurcation theory

CTBAC's unique contribution: musical form IS the bifurcation diagram. The control-parameter path IS the macro-form. Catastrophe events ARE section boundaries. This is the first method to treat compositional form as a literal dynamical phase transition.

## Quirks and Pitfalls Encountered

1. **Summary table format inconsistency**: The last few rows (151-175) had varying leading pipe counts (`|||` vs `||||` vs `||`). I matched the `|| **176**` format to maintain consistency with row 175.

2. **Insertion point**: Method 175's detailed section was at the very end of the file (right before SP-174), not inline. Had to patch between method 175's last pitfall line and SP-174's header.

3. **No prior CT method**: Confirmed by exhaustive search of all 175 existing methods — no catastrophe theory or bifurcation analysis method existed.

4. **Continuous vs discrete tension**: The catastrophe model is fundamentally continuous-time, but the UnitMatrix is discrete. The bifurcation crossing detection between discrete grid points is the critical implementation challenge.

## Next Free ID

After this registration, the next free algorithmic method ID is **177** (human methods use HC-* prefix, sound production methods use SP-* prefix).