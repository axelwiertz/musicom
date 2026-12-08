# Method 159 — Bézier Curve Trajectory Composition (BCTC) — Registration Report

**Date:** 2026-12-08  
**Agent:** Hermes Research Agent (cron job)  

---

## Summary

| Field | Value |
|-------|-------|
| **Method ID** | 159 |
| **Name** | Bézier Curve Trajectory Composition (BCTC) |
| **Paradigm** | Rules-Based |
| **Layer** | concrete |
| **One-line description** | Generates pitch, rhythm, harmony, structure, and texture from parametric Bézier curves whose control points encode anchor pitches, ornamentation directions, rhythmic density targets, and harmonic waypoints, evaluated deterministically via de Casteljau's algorithm. |
| **Primary Elements** | Pitch, Rhythm, Harmony, Structure, Texture |
| **Tonal Gravity** | Strong (Control-point anchored: HOME = P0/P3 endpoints on tonic/dominant; LIFT = P1 pull toward leading tone; TENSE = P2 overshoot beyond cadence; TURN = endpoint return to tonic) |
| **Metric Binding** | Continuous / Fluid (parametric $t \in [0,1]$ maps to continuous time; grid quantization optional) |
| **Memory Depth** | Meso / Curve Segment (one Bézier segment = one phrase; full spline = macro-form) |
| **Time Complexity** | $\mathcal{O}(S \cdot V \cdot M)$ (de Casteljau: $\mathcal{O}(n^2)$ per sample for degree $n$, fixed small $n \le 3$; $S$ = samples per curve, $V$ = voices, $M$ = segments) |
| **Candidate code path** | `generators/bezier_trajectory.py` |
| **Standalone file** | `/opt/data/projects/Research/CompositionMethods/method_159_BCTC.md` |
| **Report file** | `/opt/data/projects/Research/CompositionMethods/report_159.md` |

---

## Summary Table Row

```
| **159** | concrete | Bézier Curve Trajectory Composition (BCTC) | **Rules-Based** | Pitch, Rhythm, Harmony, Structure, Texture | Strong (Control-point anchored: HOME = P0/P3 endpoints on tonic/dominant; LIFT = P1 pull toward leading tone; TENSE = P2 overshoot beyond cadence; TURN = endpoint return to tonic) | Continuous / Fluid (parametric $t \in [0,1]$ maps to continuous time; grid quantization optional) | Meso / Curve Segment (one Bézier segment = one phrase; full spline = macro-form) | $\mathcal{O}(S \cdot V \cdot M)$ (de Casteljau: $\mathcal{O}(n^2)$ per sample for degree $n$, fixed small $n \le 3$; $S$ = samples per curve, $V$ = voices, $M$ = segments) | Generates pitch, rhythm, harmony, structure, and texture from parametric Bézier curves whose control points encode anchor pitches, ornamentation directions, rhythmic density targets, and harmonic waypoints. The de Casteljau algorithm evaluates curves deterministically; curve subdivision provides hierarchical self-similar macro-form; parametric speed controls event density; multi-axis curves drive independent musical parameters simultaneously. Feeds `generators/bezier_trajectory.py`. |
```

---

## Line Count

| Metric | Value |
|--------|-------|
| Lines before insertion | ~35024 (original) |
| Lines after insertion | 35148 |
| Delta | +124 lines (method section) + ~1 line (summary row) |
| wc -l output | 35148 |

---

## Files Created / Modified

| File | Action |
|------|--------|
| `methods_db.md` | Appended detailed method section + inserted summary table row |
| `method_159_BCTC.md` | Created standalone method write-up |
| `report_159.md` | This file |

---

## Classification Details

### Paradigm: Rules-Based
The Bézier curve and de Casteljau algorithm are purely deterministic geometric constructions. Control point placement follows musical rules (anchor on chord tones, P1 offset for ornamentation direction, P2 overshoot for tension). No randomness, no stochastic sampling, no neural parameters, no nature-inspired dynamics.

### Layer: concrete
Generates actual pitch, onset, and velocity events that fill UnitMatrix cells. The curve evaluation produces concrete numerical values (MIDI pitch numbers, tick durations, velocity levels) that map directly to `MusicEvent` objects.

### Why Not Already Covered
BCTC is distinct from all existing curve/trajectory methods in the DB:

| Method | Difference |
|--------|------------|
| 040 Perlin Noise | Stochastic noise-based organic curves, no explicit control point semantics |
| 043 Strange Attractor | Chaotic ODE trajectories (Lorenz/Rössler), no geometric parameterization |
| 048 RBMPD | Stochastic diffusion (Brownian), reflective barriers, no control points |
| 053 Lévy Flight | Heavy-tailed random walk (power-law steps), no curve semantics |
| 061 Gaussian Process | Bayesian nonparametric interpolation, posterior sampling, not geometric |
| 122 Hilbert Curve | Space-filling curve on a discrete grid, fixed walk, no control handles |
| 125 Low-Discrepancy Sequence | Number-theoretic equidistribution (van der Corput/Halton), no curve |
| 137 Tropical Algebra | Max-plus event scheduling, no pitch curve |
| 145 Dyck Path | Ballot-constrained lattice steps, no parametric curve |
| 019 L-System | Rewrite-rule fractal, no direct geometric control |
| 049 IFSMG | Iterated function system attractor, chaos game, no Bézier handles |

BCTC is the only method where the composer directly places control points as musical intentions, and the curve is a deterministic geometric interpolation between them.

---

## Method Section Text (Appended to methods_db.md)

The following section was appended at the end of `methods_db.md`:

```
### Method 159 — Bézier Curve Trajectory Composition (BCTC)

| Method ID | Layer | Method Name | Paradigm | Primary Elements | Tonal Gravity | Metric Binding | Memory Depth | Time Complexity | Description / UnitMatrix Integration |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **159** | concrete | Bézier Curve Trajectory Composition (BCTC) | **Rules-Based** | Pitch, Rhythm, Harmony, Structure, Texture | Strong (Control-point anchored: HOME = P0/P3 endpoints on tonic/dominant; LIFT = P1 pull toward leading tone; TENSE = P2 overshoot beyond cadence; TURN = endpoint return to tonic) | Continuous / Fluid (parametric $t \in [0,1]$ maps to continuous time; grid quantization optional) | Meso / Curve Segment (one Bézier segment = one phrase; full spline = macro-form) | $\mathcal{O}(S \cdot V \cdot M)$ (de Casteljau: $\mathcal{O}(n^2)$ per sample for degree $n$, fixed small $n \le 3$; $S$ = samples per curve, $V$ = voices, $M$ = segments) | Generates pitch, rhythm, harmony, structure, and texture from parametric Bézier curves whose control points encode anchor pitches, ornamentation directions, rhythmic density targets, and harmonic waypoints. The de Casteljau algorithm evaluates curves deterministically; curve subdivision provides hierarchical self-similar macro-form; parametric speed controls event density; multi-axis curves drive independent musical parameters simultaneously. Feeds `generators/bezier_trajectory.py`. |

### Source

Battey, B. (2004). "Bézier Spline Modeling of Pitch-Continuous Melodic Expression and Ornamentation." *Computer Music Journal* 28(4): 25–39. doi:10.1162/0148926042728377.

Farin, G. (2002). *Curves and Surfaces for CAGD: A Practical Guide.* 5th ed., Morgan Kaufmann. ISBN 978-1-55860-737-8.

de Casteljau, P. (1963). *Courbes à pôles.* Internal technical report, Citroën.

Piegl, L. & Tiller, W. (1997). *The NURBS Book.* 2nd ed., Springer. ISBN 978-3-540-61545-3.

Nierhaus, G. (2009). *Algorithmic Composition: Paradigms of Automated Music Generation.* Springer. — Section on geometric/graphic methods, pp. 177–192.

### Layer

**concrete** — generates actual pitch, onset, and velocity events that fill UnitMatrix cells. The curve evaluation produces concrete numerical values (MIDI pitch numbers, tick durations, velocity levels) that map directly to `MusicEvent` objects. The method sits in the generators/ tree alongside other deterministic generators.

### Paradigm

**Rules-Based** — the Bézier curve and de Casteljau algorithm are purely deterministic geometric constructions. Control point placement follows musical rules (anchor on chord tones, P1 offset for ornamentation direction, P2 overshoot for tension). Given the same control points and sample rate, the curve always produces the same event sequence. No randomness, no stochastic sampling, no neural parameters, no nature-inspired dynamics.

### Description

[Full description with Bézier curve math, de Casteljau algorithm, parameter axes, spline macro-form, subdivision recursion, relation to existing methods...]

### Musical Elements Framework

[PITCH, RHYTHM, HARMONY, STRUCTURE, TEXTURE sections...]

### UnitMatrix Integration (Voices & Sections)

[Voices, Sections, Cell filling sections...]

### Pitfalls

[7 pitfalls with mitigations...]
```

---

## Quirks / Pitfalls Encountered

1. **LaTeX escaping:** The patch tool double-escapes backslashes in LaTeX math. I verified that `$\\mathcal{O}$` and `$\\mathbf{B}$` etc. are correctly rendered in the final file (single backslash in LaTeX, double in the source text for shell safety). After insertion, I re-read the patched area to confirm the LaTeX is correct.

2. **Leading pipe normalization:** The summary table rows have inconsistent leading pipe counts (from `|` to `|||||`). I matched the pattern of the surrounding rows (2 leading pipes for the 159 row, as seen in row 158's area).

3. **Unique method check:** Scanned the entire summary table (001–158) and all 111 `method_*.md` files. No Bézier/spline/parametric-curve method exists in the DB.

4. **Line count:** Original file was ~35024 lines; after appending the method section and inserting the summary row, the file is 35148 lines (+124 lines for the section + 1 for the summary row, minus some whitespace normalization).

---

## Next Free ID

The next free algorithmic method ID is **160**.

---

## Verification

- [x] Summary table row inserted at correct position
- [x] Detailed method section appended at end of file
- [x] Standalone method file written
- [x] Report file written
- [x] Line count verified (35148 lines)
- [x] No duplicate method exists in DB
- [x] All classification columns populated
