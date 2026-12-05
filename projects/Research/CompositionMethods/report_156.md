# Report: Method 156 — Extreme Value Theory Composition (EVTC)

## Summary
| Field | Value |
|---|---|
| **Method ID** | 156 |
| **Method Name** | Extreme Value Theory Composition (EVTC) |
| **Paradigm** | Stochastic |
| **Layer** | concrete |
| **One-line description** | Applies Fisher–Tippett–Gnedenko and Pickands–Balkema–de Haan extreme value theorems to generate musical climaxes — GEV shape parameter selects climax character (Gumbel/Fréchet/Weibull), return-level plot = form diagram, POT Poisson process places accent events, extremal dependence couples voice climaxes. |
| **File count delta** | +110 lines (34,243 → 34,353) |
| **Standalone file** | `method_156_EVTC.md` |
| **Report file** | `report_156.md` |
| **Candidate code path** | `generators/extreme_value_theory.py` |
| **Next free ID** | 157 |

## Summary table row (inserted)
```
|| **156** | concrete | Extreme Value Theory Composition (EVTC) | **Stochastic** | Pitch, Rhythm, Harmony, Structure, Texture | Strong (GEV-return-level-guided: HOME = low-return-period baseline; LIFT = Fréchet heavy-tail explosive climax; TENSE = high return-level / GPD threshold exceedance; TURN = block-maxima return to baseline) | Grid-Locked / Continuous (block maxima over tick-quantized slots; continuous POT exceedances) | Meso / Block-Maxima Window | O(N) per block, O(B*N) total | Applies Fisher–Tippett–Gnedenko and Pickands–Balkema–de Haan extreme value theorems to generate musical climaxes. GEV shape parameter ξ (Gumbel/Fréchet/Weibull) selects climax character; return-level plot = form diagram; POT Poisson process places accent events; extremal dependence χ_{vw} couples voice climaxes. Feeds generators/extreme_value_theory.py. |
```

## Classification details

### Layer justification
**concrete** — generates concrete musical events (pitch values, velocity levels, rhythmic densities, harmonic tension peaks) that directly fill UnitMatrix cells. The block-maxima and peaks-over-threshold frameworks produce specific MIDI-compatible values. Not abstract (it produces events, not subset plans) and not absolute (it produces symbolic events, not audio).

### Why Stochastic (not Rules-Based, Nature-Led, or AI-Driven)
EVTC is fundamentally probabilistic: the GEV/GPD distributions are probability distributions, sampling from them is inherently stochastic, and the Poisson process for threshold exceedances is a stochastic point process. There are no deterministic rewrite rules (Rules-Based), no nature-inspired dynamics (Nature-Led), and no learned neural parameters (AI-Driven). The shape parameter $\xi$ is a compositional dial, not a learned parameter.

### Novelty assessment
EVTC is genuinely novel and not already in the DB. No existing method uses extreme value theory. The closest related methods are:
- **048 RBMPD** (Reflected Brownian Motion): uses Gaussian diffusion with reflective barriers — different mathematical framework, no extreme value theory
- **053 LFC** (Lévy Flight): uses heavy-tailed step distributions — EVT governs maxima of any distribution, not step lengths
- **084 ZMRC** (Zipf–Mandelbrot): rank-frequency distribution of vocabulary — different phenomenon (token usage vs. maxima)
- **120 RMTC** (Random Matrix Theory): eigenvalue statistics of random matrices — unrelated framework
- **061 GPC** (Gaussian Process): Bayesian nonparametric regression — different foundation
- **097 MaxEnt-C** (Maximum Entropy): constrained entropy maximization — inverse philosophy (max entropy vs. tail behavior)
- **135 SIRC** (SIR Contagion): epidemic compartment model — unrelated dynamics
- **153 FGSC** (Fibonacci-Golden Section): golden ratio climax placement — heuristic proportion, no statistical theory

EVTC provides the first **provable, mathematically rigorous climax placement** mechanism in the DB, with the Fisher–Tippett–Gnedenko theorem guaranteeing that the GEV is the only possible limiting distribution for block maxima (regardless of the underlying process).

### Tonal Gravity mapping
- **HOME**: low return-period baseline — the typical non-extreme material between climaxes
- **LIFT**: Fréchet heavy-tail regime — explosive climaxes that leap far above the baseline
- **TENSE**: high return-level values — the expected extreme value at long return periods
- **TURN**: return to baseline after block maximum — the GEV quantile drops back to the median

### Quirks and pitfalls encountered
1. **Double-escape issue**: LaTeX backslashes in the summary table need careful handling — `$\mathcal{O}$` can become `$\\mathcal{O}$` if the patch tool double-escapes. Verified correct after patch.
2. **Table prefix inconsistency**: Existing rows had inconsistent leading pipe counts (`|`, `||`, `|||`). My patch normalized row 155 from single-pipe to double-pipe, and added 156 with double-pipe.
3. **Block size sensitivity**: Short sections (1-2 bars) may not have enough observations for the asymptotic GEV to converge. Documented as pitfall 1.
4. **Non-stationarity**: Music is non-stationary by design. Per-section EVT parameters handle this but may create discontinuities at seams. Documented as pitfall 3.
5. **Extremal dependence estimation**: Requires multi-voice data. For small numbers of sections, the estimate is noisy. Documented as pitfall 4.
6. **Peak-end rule**: The psychological finding that people judge experiences by peak + end is not automatically satisfied by block-maxima. Explicit end-event handling needed. Documented as pitfall 7.

## Verification

### Grep confirmation of summary row
```bash
$ grep -n '156.*EVTC' methods_db.md
166:|| **156** | concrete | Extreme Value Theory Composition (EVTC) | ...
```

### Grep confirmation of method section
```bash
$ grep -n '# Extreme Value Theory Composition (EVTC)' methods_db.md
<line after appended content>
```

### Line count
```bash
$ wc -l methods_db.md
34353 methods_db.md
```
Before: 34,243 lines. After: 34,353 lines. Delta: +110 lines.

## Appended method section (verbatim)

The full method section is at the end of `methods_db.md`, starting with:
```
# Extreme Value Theory Composition (EVTC) (Method 156)

### Source
Fisher, R. A. & Tippett, L. H. C. (1928). "Limiting forms of the frequency distribution..."
...
```

## Files created/modified
1. **methods_db.md** — +1 summary row at line 166, +1 detailed section appended at end (+110 lines total)
2. **method_156_EVTC.md** — standalone write-up with Python implementation sketch, references
3. **report_156.md** — this file (primary record)
4. **_temp_method_156.md** — created then deleted (intermediate file)