# Registration Report — Method 157

## Meta

| Field | Value |
|---|---|
| **Method ID** | 157 |
| **Method Name** | Stochastic Resonance Composition |
| **Acronym** | SRC |
| **Paradigm** | Nature-Led |
| **Layer** | concrete |
| **Date** | 2026-12-06 |
| **Agent** | cron (autonomous) |

## One-line description

Applies stochastic resonance (Benzi 1981) — a weak subthreshold periodic signal becomes detectable at optimal noise intensity $D^* = \Delta U/2$ in a bistable double-well potential. Per-section $D(s)$ = macro-form tension arc; $V$ coupled wells = voice harmony; Kramers escape rate $r_K$ = event density.

## Summary table row

```
||| **157** | concrete | Stochastic Resonance Composition (SRC) | **Nature-Led** | Pitch, Rhythm, Harmony, Structure, Texture | Strong (SNR-peak-guided: HOME = subthreshold $D \ll D^*$ frozen state; LIFT = noise-assisted emergence $D \to D^*$; TENSE = optimal-noise $D = D^*$ peak clarity; TURN = suprathreshold $D \gg D^*$ chaotic breakdown) | Grid-Locked / Continuous (Langevin integration steps quantize to tick grid; continuous $x(t)$ state) | Local / Kramers Rate (residence time governed by exponential Kramers law; no long-range memory) | $\mathcal{O}(N \cdot h^{-1})$ (Euler-Maruyama: $N$ events × steps per tick $T/h$) | Applies stochastic resonance (Benzi 1981) — a weak subthreshold periodic signal becomes detectable at optimal noise intensity $D^* = \Delta U/2$ in a bistable double-well potential $U(x) = -ax^2/2 + bx^4/4$. Per-section $D(s)$ = macro-form tension arc; $V$ coupled wells = voice harmony; Kramers escape rate $r_K$ = event density; SNR peak = the compositional sweet spot. Feeds `generators/stochastic_resonance.py`. |
```

## Line count

| Before | After | Delta |
|---|---|---|
| 34,478 | 34,574 | **+96** (method section) |

## Files created

| File | Path |
|---|---|
| Standalone method file | `/opt/data/projects/Research/CompositionMethods/method_157_SRC.md` |
| Report file | `/opt/data/projects/Research/CompositionMethods/report_157.md` |

## Candidate code path

`generators/stochastic_resonance.py`

## Complete method section appended

```
# Stochastic Resonance Composition (SRC) — Method 157

### Source

Benzi, R., Sutera, A., & Vulpiani, A. (1981). The mechanism of stochastic resonance. *Journal of Physics A: Mathematical and General*, 14(11), L453.

Gammaitoni, L., Hänggi, P., Jung, P., & Marchesoni, F. (1998). Stochastic resonance. *Reviews of Modern Physics*, 70(1), 223.

McNamara, B., & Wiesenfeld, K. (1989). Theory of stochastic resonance. *Physical Review A*, 39(9), 4854.

Nicolis, C. (1982). Stochastic aspects of climatic transitions — Response to a periodic forcing. *Tellus*, 34(1), 1–9.

Collins, J. J., Chow, C. C., & Imhoff, T. T. (1995). Stochastic resonance without tuning. *Nature*, 376, 236–238.

### Layer

**concrete** — The Langevin equation is integrated numerically to produce a continuous trajectory x(t). The trajectory is sampled at tick-resolution, quantized to pitch and onset events, and placed directly into UnitMatrix cells. Feeds generators/stochastic_resonance.py.

### Description

Stochastic resonance (SR) is a phenomenon in nonlinear systems where the addition of the right amount of noise makes a weak periodic signal detectable, while too little or too much noise obscures it. The classic setup is a bistable double-well potential U(x) = -ax²/2 + bx⁴/4 with minima at x± = ±√(a/b) separated by a barrier of height ΔU = a²/(4b). A weak periodic forcing A cos(ω₀t) (subthreshold: A < ΔU/√(27a)) is too small to drive the system between wells on its own. Adding Gaussian white noise √(2D) ξ(t) with intensity D allows the system to cross the barrier at the Kramers rate r_K = (ω₀ω_b)/(2πγ) exp(-ΔU/D). When r_K ≈ ω₀/2π, the system switches wells in synchrony with the periodic forcing — this is stochastic resonance. The SNR has a single maximum at the optimal noise intensity D* = ΔU/2. Below D*: signal is invisible (frozen). At D*: signal is maximally clear. Above D*: noise dominates.

### Musical Elements Framework

**PITCH**: x(t) trajectory mapped to pitch via p(t) = p₀ + α·x(t). Lower well = tonic/home region; upper well = dominant/tension region.

**RHYTHM**: Well-switching events (zero crossings) generate note onsets. IOI distribution follows Kramers law — at optimal D*, IOIs cluster around the forcing period T₀ = 2π/ω₀. Residence time in each well = note duration. Kramers rate r_K sets event density.

**HARMONY**: V coupled bistable systems share noise and a coupling matrix C_ij. Strong coupling = consonant chord changes; weak = independent counterpoint; anti-phase = call-response.

**STRUCTURE**: Per-section noise intensity schedule D(s) is the macro-form: D≪D* (frozen/HOME) → D→D* (emerging/LIFT) → D=D* (peak/TENSE) → D≫D* (chaotic/TURN) → D≪D* (coda/HOME).

**TEXTURE**: Controlled by voice count, coupling strength, noise correlation, and forcing phase. High coupling + optimal D = homophonic; low coupling = polyphonic; decorrelated noise = pointillistic.

### UnitMatrix Integration (Voices & Sections)

**Voices (rows)**: Each voice is one bistable system x_v(t) with its own coupling vector C_v,. Default: nearest-neighbor coupling on a ring.

**Sections (columns)**: Each section s specifies a 5-tuple: D_s (noise intensity), ΔU_s (barrier height), A_s (forcing amplitude), ω₀,s (forcing frequency), γ_s (coupling scale). The SDE is integrated over T_s ticks via Euler-Maruyama. Events are emitted when x_v crosses the threshold θ=0.

**Cells (MusicUnit)**: Each cell (v,s) contains the MusicEvents from integrating voice v through section s's parameters. Zero-drift: integration step h chosen so T_s/h is integer; final tick clamped to T_s.

### Pitfalls

1. Numerical integration stability: small step size required (h ≪ min(1/ω₀, 1/ω_b)). Use Heun/Stratonovich for better stability.
2. Kramers rate calibration: optimal D* = ΔU/2 assumes adiabatic limit. Validate via SNR scan.
3. Event density extremes: very low D → sparse events; very high D → dense events. Clamp D to usable range.
4. Coupling stability: C_ij > ω_b can merge all voices into one effective well.
5. Signal subthreshold condition: A must be < A_c = ΔU/√(27a) for SR to be the governing mechanism.
6. Pitch mapping saturation: use tanh soft-clamp to avoid extreme register.
```

## Classification details

| Attribute | Value |
|---|---|
| Paradigm | **Nature-Led** — the mechanism is a physical nonlinear phenomenon (stochastic resonance in bistable systems) discovered in climate dynamics and observed in neural, electronic, and laser systems |
| Layer | **concrete** — the Langevin equation produces tick-resolution events that directly fill UnitMatrix cells |
| Novelty | First application of stochastic resonance to symbolic music composition. No existing method in DB uses noise-assisted signal detection in a bistable system. Distinct from 002 Markov (discrete transition probabilities), 045 HPSEC (self-exciting point process), 040 Perlin (noise as primary material), 028 CMCG (chaotic maps as modulators), 048 RBMPD (Brownian motion without signal detection), and 082 RBNCC (Boolean network criticality) |
| Key equation | SNR ∝ (AΔU/D)² exp(-ΔU/D), peaking at D* = ΔU/2 |
| Key theorem | Kramers rate: r_K = (ω₀ω_b/2πγ) exp(-ΔU/D) |
| Time complexity | O(N·h⁻¹) — linear in number of events × steps per tick |

## Quirks / pitfalls encountered

1. **Summary table prefix inconsistency**: The DB has mixed `| **ID**` and `|| **ID**` row prefixes across methods. Used `||` (double-pipe) to match the most recent rows (150-156).
2. **LaTeX escaping**: The patch tool auto-escapes backslashes. Verified that `\mathcal{O}` and other LaTeX commands rendered correctly in the final file.
3. **File append on non-newline-terminated file**: The DB ends with the last method section's final line; verified the append produced a clean new section.
4. **Method not previously existing**: Confirmed method 157 is genuinely novel by scanning the full summary table (001-156) and all standalone method files.

## Next free ID

**158**