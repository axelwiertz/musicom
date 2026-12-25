# SP-175 Report — Warped Spectral Processing (WSP)

## Method Identity

| Field | Value |
|-------|-------|
| **Method ID** | SP-175 |
| **Name** | Warped Spectral Processing (WSP) |
| **Layer** | absolute |
| **Paradigm** | Post-Processing / DSP |
| **Code path** | `sound/effects/warped_spectral.py` |
| **Candidates** | `sound/effects/warped_spectral.py` |
| **Summary table row** | `||| **SP-175** | Warped Spectral Processing (WSP) | **Post-Processing / DSP** | Allpass-Based Spectral Warping / Perceptual-Scale Resynthesis | Replaces unit delays with first-order allpass filters $A(z)=(z^{-1}-\lambda)/(1-\lambda z^{-1})$ to nonlinearly warp the frequency axis. Enables warped FIR/IIR filtering, warped linear prediction (WLP) with Bark-scale formant resolution, psychoacoustic filter banks, warped reverb with frequency-dependent echo density, and spectral envelope morphing. The warping parameter $\lambda$ controls perceptual vs. linear resolution. $\mathcal{O}(M)$ per sample for an $M$-tap warped FIR; $\mathcal{O}(N \cdot p + p^2)$ for WLP. Candidate: `sound/effects/warped_spectral.py`. |` |

## Database Changes

| Metric | Value |
|--------|-------|
| Lines before | 39,968 |
| Lines after | 40,069 |
| Delta | +101 |
| Summary row location | Line 421 |
| Detailed section location | Line 39,970 |

## Files Created

| File | Description |
|------|-------------|
| `sound_method_SP-175_WSP.md` | Full standalone write-up with extended math, Python/NumPy implementation sketch, and references |
| `report_SP-175.md` | This report — primary record of the SP-175 addition |

## Detailed Section Text (appended to methods_db.md)

The complete detailed section under the Sound Production Methods Framework includes:

- **Source**: Härmä & Karjalainen (2000), Smith & Abel (1999), Strube (1980), Karjalainen et al. (1997)
- **Layer**: absolute
- **Description**: Framework for nonlinear frequency-axis remapping via allpass delay replacement
- **Technical Mechanics**: Allpass equation, frequency mapping, group delay, Bark/ERB optimal $\lambda$, tapped allpass chain (warped FIR), warped linear prediction (WLP)
- **Musical Elements Framework**: PITCH (preserved, formant shifts via inverse warp), RHYTHM (frequency-dependent echo density), HARMONY (Bark-scale critical-band analysis), STRUCTURE (per-section $\lambda$ schedule), TEXTURE ($\lambda$, filter order $M$, domain selection)
- **UnitMatrix Integration**: Per-voice $\lambda_v$, per-section $\lambda_s$, cell-by-cell stateful processing, zero-drift safe
- **Pitfalls**: Stability ($|\lambda|<1$), phase distortion, state continuity on $\lambda$ changes, sequential cost (no FFT), not a standalone generator, inverse warp accuracy, Bark/ERB approximation error (~20%/60%)

## Technical Mechanics Summary

The core operation is replacing unit delays $z^{-1}$ with first-order allpass filters $A(z) = (z^{-1} - \lambda)/(1 - \lambda z^{-1})$, which maps linear frequency $\omega$ to warped frequency $\tilde{\omega}$ via a bilinear conformal map. The group delay $\tau(\omega) = (1-\lambda^2)/(1+\lambda^2-2\lambda\cos\omega)$ is frequency-dependent, stretching low frequencies and compressing high frequencies for $\lambda > 0$.

Key equations:
- Frequency mapping: $\tilde{\omega} = \omega + 2\arctan(\lambda\sin\omega/(1-\lambda\cos\omega))$
- Tapped allpass chain: $w_{k+1}[n] = \lambda(w_k[n] - w_{k+1}[n-1]) + w_k[n-1]$
- Bark-scale $\lambda$: $\lambda_{\text{Bark}}(f_s) = 0.8517 \cdot \arctan(0.06583 f_s/1000)^{-0.5}$
- WLP replaces standard autocorrelation $R(k)$ with warped $R_w(k) = \sum_n x[n] w_k[n]$

## Quirks and Pitfalls Hit

1. **LaTeX backslash doubling**: The `patch` tool double-escaped all `\` to `\\` in the summary row. Fixed by re-patching with the correct single-backslash LaTeX. This is a known pitfall documented in the task instructions.
2. **Symlink resolution**: The write path `/opt/data/projects/Research/CompositionMethods/` resolves to `/opt/data/repos/musicom/projects/Research/CompositionMethods/`. The symlink is transparent but the resolved path appears in tool output.
3. **Line count verification**: The grep confirmed both the summary row (line 421) and the detailed section (line 39970) are present in the database.

## Next Free SP ID

The next available Sound Production ID is **SP-176**.