# Report 158: Lotka-Volterra Predator-Prey Composition (LVPPC)

**Date:** 2026-12-07
**Agent:** Scheduled cron job (music research)

---

## Summary

| Field | Value |
|---|---|
| Method ID | **158** |
| Method Name | Lotka-Volterra Predator-Prey Composition |
| Acronym | LVPPC |
| Paradigm | **Nature-Led** |
| Layer | **concrete** |
| Primary Elements | Pitch, Rhythm, Harmony, Structure, Texture |
| One-line description | Couples two nonlinear ODEs from ecology — prey (event density) and predator (harmonic tension) — to drive tension-release arcs via neutral cycles; N-species competition matrix governs multi-voice interaction. |

## Summary Table Row (appended)

```
|||| **158** | concrete | Lotka-Volterra Predator-Prey Composition (LVPPC) | **Nature-Led** | Pitch, Rhythm, Harmony, Structure, Texture | Moderate (Fixed-point-guided: HOME = stable equilibrium $x^*=\gamma/\delta$, $y^*=\alpha/\beta$; LIFT = increasing $\alpha$ prey growth, activity boom; TENSE = predator $y$ spike at $\beta x y$ peak, maximal dissonance; TURN = population collapse via high $\gamma$, return to HOME) | Grid-Locked / Continuous (RK4 integration steps quantize to tick grid; continuous $(x(t),y(t))$ state) | Meso / Cycle Period ($T\approx 2\pi/\sqrt{\alpha\gamma}$ sets phrase length; conserved quantity $V$ = closed tension-release arc) | $\mathcal{O}(N \cdot h^{-1})$ (RK4: $N$ events × steps per tick) | Applies Lotka-Volterra predator-prey ODEs from theoretical ecology: coupled prey (event density) and predator (harmonic tension) populations oscillate in neutral cycles. Per-section parameter schedules define macro-form; N-species competition matrix governs multi-voice interaction. Feeds `generators/lotka_volterra.py`. |
```

## Line Count

| Metric | Value |
|---|---|
| Before (methods_db.md) | 34,696 lines |
| After (methods_db.md) | 34,805 lines |
| Delta | +109 lines |
| Standalone file | `method_158_LVPPC.md` — 372 lines |
| Report file | `report_158.md` — this file |

## File Paths

| File | Path |
|---|---|
| Methods DB | `/opt/data/projects/Research/CompositionMethods/methods_db.md` |
| Standalone method | `/opt/data/projects/Research/CompositionMethods/method_158_LVPPC.md` |
| Report | `/opt/data/projects/Research/CompositionMethods/report_158.md` |
| Candidate code path | `generators/lotka_volterra.py` |

## Classification Details

### Layer: concrete

LVPPC generates concrete MusicEvent sequences that fill UnitMatrix cells. The continuous LV population trajectories $(x(t), y(t))$ are integrated via RK4 at sub-beat resolution and decoded into pitch, velocity, duration, and onset values at each beat boundary. This feeds directly into generators/ for UnitMatrix fill.

### Paradigm: Nature-Led

The method is grounded in theoretical ecology — the Lotka-Volterra predator-prey model (1925–1926) and its N-species competitive generalization. It belongs to the Nature-Led family alongside method 037 (FHNS — neural spiking), 038 (KOPS — coupled oscillators), 030 (RDTP — reaction-diffusion), 031 (swarm flocking), 036 (sandpile), 043 (strange attractors), 048 (Brownian motion), 059 (echo state networks), 070 (coupled map lattices), 082 (random Boolean networks), 092 (diffusion-limited aggregation), 093 (percolation), 094 (Apollonian packing), 107 (SDE), 109 (spiking neural networks), 115 (Keplerian orbits), 135 (SIR epidemiology), 141 (Arnold cat map), 150 (Mandelbrot escape), 154 (Schrödinger wavefunction), 157 (stochastic resonance).

### Key mathematical features

1. **Neutrally stable cycles**: The classical 2-species LV system has purely imaginary eigenvalues $\lambda = \pm i\sqrt{\alpha\gamma}$ at the non-trivial fixed point, producing undamped oscillations whose period $T = 2\pi/\sqrt{\alpha\gamma}$ sets the phrase length.

2. **Conserved quantity $V$**: $V = \delta x - \gamma\ln x + \beta y - \alpha\ln y$ is a first integral ($dV/dt = 0$), guaranteeing every trajectory is a closed contour — the piece always returns to its starting tension-activity state.

3. **N-species competition**: The competitive LV model $dN_i/dt = r_i N_i(1 - \sum_j \alpha_{ij} N_j/K_i)$ provides a principled framework for multi-voice interaction where the competition matrix $A = [\alpha_{ij}]$ encodes the ensemble topology (competitive, mutualistic, or mixed).

### Novelty check

LVPPC is **not** present in the existing methods database:
- Method 135 (SIRC) uses the epidemiological SIR model — fundamentally different dynamics (susceptible-infected-recovered with mass-action transmission, no conserved quantity, damped oscillations)
- Method 038 (KOPS) uses Kuramoto phase oscillators — coupled limit-cycle oscillators with phase synchronization, not population dynamics
- No existing method uses ecological predator-prey dynamics or the Lotka-Volterra equations

## Verification

```
$ wc -l /opt/data/projects/Research/CompositionMethods/methods_db.md
34805 /opt/data/projects/Research/CompositionMethods/methods_db.md

$ grep "158" /opt/data/projects/Research/CompositionMethods/methods_db.md | head -3
|||| **158** | concrete | Lotka-Volterra Predator-Prey Composition (LVPPC) | ...
### Method 158: Lotka-Volterra Predator-Prey Composition (LVPPC)
```

## Pitfalls Encountered

1. **LaTeX backslash double-escape**: The patch tool double-escaped `\` to `\\` in LaTeX math expressions. Required a second patch pass to fix `\\\\` back to `\\`.
2. **Pipe count inconsistency**: The summary table has inconsistent leading pipe counts across rows (some have `||`, `|||`, `||||`, `|||||`). The format works for Markdown rendering regardless, so this is cosmetic.
3. **File is very large**: methods_db.md is 34,805 lines / 4.2 MB. Reading with offset/limit is required for all operations.

## Next Free ID

After adding method 158, the next free algorithmic method ID is **159**.