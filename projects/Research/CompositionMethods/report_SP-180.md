# Report: Sound Production Method SP-180 — Klatt Cascade/Parallel Formant Synthesizer (KCFS)

## Identification

| Field | Value |
|-------|-------|
| **SP-ID** | SP-180 |
| **Method Name** | Klatt Cascade/Parallel Formant Synthesizer (KCFS) |
| **Layer** | absolute (sound production — Synthesis Engines) |
| **Candidate Code Path** | `sound/synthesis/klatt_synth.py` |
| **One-line Description** | Source-filter parametric speech/vocal synthesizer: Rosenberg/LF glottal pulse drives cascade of 6 IIR resonators for vowels + parallel amplitude-controlled bank for fricatives/plosives, with nasal pole/zero, aspiration, and radiation filter. |

## Summary Table Row

Added to the Sound Production Methods Framework table at line 512:

```
| **SP-180** | Klatt Cascade/Parallel Formant Synthesizer (KCFS) | **Synthesis Engines** | Parametric Vocal / Formant Timbres | Source-filter parametric speech/vocal synthesizer: Rosenberg/LF glottal pulse (or two-mass physical folds via SP-131) excites a cascade of 6 second-order IIR resonators for vowels plus a parallel bank of 6 independent amplitude-controlled resonators for fricatives/plosives, with nasal pole/zero, aspiration, and radiation filters. Per-formant $F_k$ and $B_k$ are independent knobs; formant frequencies map to vowel targets; open quotient $O_q$ controls glottal pressed/breathy quality; $AF/AH/AV$ balance morphs voiced↔whispered↔fricated. $\mathcal{O}(1)$ per sample per voice. Candidate: `sound/synthesis/klatt_synth.py`. |
```

## Line Count

| Before | After | Delta |
|--------|-------|-------|
| 40754 | 41045 | **+291** |

## Standalone File

`/opt/data/projects/Research/CompositionMethods/sound_method_SP-180_KCFS.md`

## Report File

`/opt/data/projects/Research/CompositionMethods/report_SP-180.md` (this file)

## Next Free SP-ID

**SP-181** is the next free ID (max SP in the sound production summary table is SP-180; max SP in the composition methods summary table is SP-179).

## Detailed Section Location

The detailed section was appended to the end of `methods_db.md` under the "Sound Production Methods Framework" section (line 40756+). It is preceded by the SP-179 ERWC section end.

## Verification

- `grep -c 'SP-180' methods_db.md` = 2 (summary table row + detailed section)
- Summary table row at line 512 verified
- Detailed section at end of file verified
- LaTeX backslash double-escape fixed on line 512
- Standalone file at `sound_method_SP-180_KCFS.md` written

## Technical Mechanics Summary

The Klatt synthesizer implements Fant's source-filter theory of speech production:

1. **Cascade branch** (vowels): Rosenberg or LF glottal pulse model → 6 series-connected second-order IIR resonators (formants F1–F6) → nasal pole/zero pair → radiation filter (+6 dB/oct first difference). Each resonator's coefficients are derived from formant frequency $F_k$ and bandwidth $B_k$.

2. **Parallel branch** (fricatives/plosives): White noise source → 6 parallel second-order IIR resonators with independent amplitude controls $A_1$–$A_6\) + bypass amplitude $AB$ for flat-spectrum fricatives.

3. **Aspiration path**: White noise modulated by voicing amplitude $AV$ → same cascade chain (breathy voice /h/).

4. **Glottal source models**: Rosenberg pulse (1971) with open quotient $O_q$ control, or LF model (Fant–Liljencrants–Lin 1985) with 4-parameter control $(R_g, R_k, R_a)$.

Key equations:
- Resonator: $y[n] = A x[n] + B y[n-1] + C y[n-2]$
- Coefficients: $C = -\exp(-2\pi B_k/f_s)$, $B = 2\exp(-\pi B_k/f_s)\cos(2\pi F_k/f_s)$
- Cost: $\mathcal{O}(1)$ per sample per voice (~50 mul/add for full dual-branch)

## Quirks/Pitfalls Hit

1. **Patch tool double-escapes LaTeX backslashes**: The `patch` tool converted `$\mathcal{O}$` to `$\\mathcal{O}$` (double backslash). Had to fix with `sed` targeting the specific line.

2. **Summary table row format**: The Sound Production Methods summary table uses the format `| **SP-NNN** | Name | Layer | Target Output | Description |` — distinct from the Composition Methods summary table which has different columns. Ensured correct column alignment.

3. **Duplicate check**: Confirmed KCFS is distinct from existing formant/vocal methods (SP-015 formant filter, SP-025 FOF, SP-028 LPC, SP-038 VOSIM, SP-046 channel vocoder, SP-067 KLAT, SP-093 PAF, SP-131 TMVF).

4. **Backslash in sed**: Fixing double backslashes with sed required careful escaping: `sed -i '512s/\\\\mathcal{O}/\\mathcal{O}/'`.

## Hybridization Partners

KCFS pairs with:
- SP-131 (TMVF) — physical two-mass vocal fold model as glottal source replacement
- SP-067 (KLAT) — Kelly-Lochbaum scattering vocal tract as resonator replacement
- SP-028 (LPC) — formant extraction from speech → KCFS copy synthesis
- SP-015 (Formant Filter) — simplified single-branch version
- SP-046 (Channel Vocoder) — filter-bank alternative
- SP-093 (PAF) — phase-aligned formant alternative