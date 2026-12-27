# Report: SP-177 — Granular Synthesis Framework (GSF)

## Method Overview

| Field | Value |
|-------|-------|
| **SP-ID** | SP-177 |
| **Name** | Granular Synthesis Framework (GSF) |
| **Layer** | absolute |
| **Paradigm** | Synthesis Engine / Time-Frequency Resampling |
| **Code Path** | `sound/synthesis/granular_synthesis.py` |
| **Short Description** | Decomposes audio into short overlapping grains (1–100 ms) with synchronous (pitched), quasi-synchronous (evolving), or asynchronous (Poisson cloud) scheduling. Per-grain resampling enables decoupled pitch/time control; grain density automates texture from sparse clicks to fused masses. |
| **Next Free SP ID** | 178 |

## Summary Table Row (inserted)

```
| **SP-177** | Granular Synthesis Framework (GSF) | **Synthesis Engines** | Grain-Cloud Texture / Time-Stretch & Pitch-Shift | Decomposes audio into short overlapping grains (1–100 ms) with synchronous (pitched), quasi-synchronous (evolving), or asynchronous (Poisson cloud) scheduling. Per-grain resampling enables decoupled pitch/time control; grain density automates texture from sparse clicks to fused masses. $\mathcal{O}(N \cdot \rho \cdot L_g / f_s)$. Candidate: `sound/synthesis/granular_synthesis.py`. |
```

## Line Count

- **Before**: 40389 lines (from initial read)
- **After**: 40583 lines
- **Delta**: +194 lines
- **Components**: +1 summary row + 1 separator + ~192 lines detailed section

## Files Created

| File | Path |
|------|------|
| Standalone method | `sound_method_SP-177_GSF.md` |
| This report | `report_SP-177.md` |
| Appended to DB | `methods_db.md` (detailed section at line 40391) |

## Technical Mechanics Summary

GSF implements the canonical granular synthesis pipeline:

1. **Grain definition**: Each grain is a tuple $(t_s, L_g, r, A, p, w, \phi)$ — source position, length, pitch ratio, amplitude, pan, window, phase.

2. **Grain extraction**: $x_g[n] = S[t_s + n]$ from source buffer $S$, windowed by envelope $w[n]$ (Hann, Hamming, Blackman, Gaussian, trapezoidal, Welch).

3. **Pitch shifting via resampling**: $y_g[n] = x_g(n/r)$ with bandlimited interpolation (sinc/Lagrange). Combined with overlap-add spacing, this enables decoupled pitch and time control.

4. **Three scheduling modes**:
   - **Synchronous**: Fixed rate $R_g$ Hz → pitched output at $f_0 = R_g$ when $R_g > 20$ Hz
   - **Quasi-synchronous**: Nominal rate + jitter → evolving textures
   - **Asynchronous**: Poisson process with density $\rho$ → grain clouds: $P(\tau) = \rho e^{-\rho\tau}$

5. **Overlap-add resynthesis**: $y[n] = \sum_k y_{g_k}[n - n_k]$. Hann + 50% overlap → perfect reconstruction (flat sum).

6. **Complexity**: $\mathcal{O}(N \cdot \rho \cdot L_g / f_s)$ for dense clouds, typically $< 10\times$ real-time.

## Musical Elements Framework

| Element | Control |
|---------|---------|
| **PITCH** | Grain resampling ratio $r$ + synchronous rate $R_g$; pitch randomization width controls spectral diffusion |
| **RHYTHM** | Grain onset schedule — synchronous = pulse stream, Poisson = stochastic rhythm; density controls event-per-second |
| **HARMONY** | Pitch distribution histogram = harmonic signature; multi-cloud pitch centers = chord aggregates |
| **STRUCTURE** | Parameter trajectory over sections — density/pitch/duration sweeps define macro-form |
| **TEXTURE** | Primary output: density → pointillistic→fused, duration → gritty→smooth, spatial spread → width |

## UnitMatrix Integration

| Component | Mapping |
|-----------|---------|
| **Voices (rows)** | Independent grain streams/clouds per voice with per-voice parameters |
| **Sections (columns)** | Per-section parameter automation (density, pitch centroid, duration, spatial width) |
| **Cells** | Parameter sets for grain generation — no explicit events, grains generated algorithmically |
| **Hybridization** | Wraps any SP-001–SP-176 as source; pairs with SP-028 (chaotic modulation), SP-120 (particle percussion), SP-142 (WSOLA), SP-021 (spatialization) |

## Quirks and Pitfalls Hit

1. **Summary table format confusion**: The SP summary table uses 5 columns (ID, Name, Layer, Target Output, Description) while the composition methods table uses 10 columns. Both are in the same markdown file but separate tables with different headers. Verified the SP table header at line 343.

2. **Leading pipe count artifact**: The number of leading `|` characters varies per row (2–6) in the SP summary table — a markdown rendering artifact, not semantically meaningful. The patch preserved this pattern.

3. **LaTeX backslash escaping**: The database uses `\\` for LaTeX delimiters (e.g., `$\\mathcal{O}$`). The patch's `old_string` needed `\\mathcal{O}` to match the file. Verified correct.

4. **File path resolution**: `write_file` resolved `/opt/data/projects/Research/CompositionMethods/` to the symlink target `/opt/data/repos/musicom/projects/Research/CompositionMethods/`. Both paths access the same file.

5. **No duplication with SP-028 CMCG**: SP-028 is a *specific* variant using chaotic maps for grain parameter modulation. SP-177 is the *general* framework (synchronous/async/QSGS modes) that CMCG builds upon. GSF's parameter randomization uses arbitrary probability distributions, not just chaotic maps.

## References

- Roads, C. (2001). *Microsound*. MIT Press.
- Roads, C. (1978). "Automated granular synthesis of sound." *Computer Music Journal* 2(2), 61–62.
- Xenakis, I. (1971). *Formalized Music*. Indiana University Press.
- Truax, B. (1988). "Real-time granular synthesis with a digital signal processor." *Computer Music Journal* 12(2), 14–26.
- Roads, C., Kilgore, J., & DuPlessis, R. (2021). "Architecture for real-time granular synthesis with per-grain processing: EmissionControl2." *Computer Music Journal* 45(3), 20–38.