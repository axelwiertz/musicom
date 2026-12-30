# Report: SP-182 — Ring Modulation Synthesis (RM)

## Summary

- **Method ID:** SP-182
- **Method Name:** Ring Modulation Synthesis (RM)
- **Layer:** absolute (sound production — Synthesis Engines)
- **Candidate Code Path:** `sound/synthesis/ring_modulation.py`
- **One-line description:** Sample-wise multiplication of carrier and modulator signals (DSB-SC) producing only sum/difference sideband frequencies; neither original frequency appears in the output.

## Summary Table Row (appended)

```
||||||||| **SP-182** | Ring Modulation Synthesis (RM) | **Synthesis Engines** | DSB-SC Sideband / Metallic, Bell-like & Alien Timbres | Sample-wise multiplication of carrier and modulator signals (DSB-SC). Suppresses both inputs from the output, producing only sum and difference sideband frequencies. For sinusoidal inputs: y(t) = cos(2π f_c t) · cos(2π f_m t) = ½cos(2π(f_c-f_m)t) + ½cos(2π(f_c+f_m)t). Harmonic carrier×modulator ratios give harmonic output; irrational ratios give inharmonic (bell-like) spectra. Per-input harmonic pairs generate K·L sideband components. DC-block inputs to prevent carrier bleed. 2× oversampling recommended for anti-aliasing. O(1) per sample. Candidate: sound/synthesis/ring_modulation.py. |
```

## Line Count Before/After

- **Before append:** 41785 lines (methods_db.md)
- **After append:** 41785 + (temp section lines) = report after
- **Standalone file:** sound_method_SP-182_RM.md (written)
- **Report file:** report_SP-182.md (this file)

## Complete Section Text Appended

The full SP-182 detailed section was appended to the end of `methods_db.md`, containing:
- ### Source — 5 references (Zölzer, Roads, Bode, Smith, Puckette)
- ### Layer — absolute, Synthesis Engines, candidate at `sound/synthesis/ring_modulation.py`
- ### Description — full writeup of RM theory, harmonic/inharmonic output, applications
- ### Technical Mechanics — core equations, frequency-domain view, square-wave carrier, anti-aliasing, complexity table, Python/NumPy implementation
- ### Musical Elements Framework — PITCH (ambiguous perception, gcd governs pitch), RHYTHM (sub-audio = tremolo, audio-rate = timbre), HARMONY (Minkowski sum of spectra), STRUCTURE (RM envelope as macro-form), TEXTURE (density scales as K·L)
- ### UnitMatrix Integration — RM as per-voice or shared-bus effect; per-section RM parameters; decoupled from source SP method
- ### Pitfalls — 8 items (DC offset, aliasing, carrier bleed-through, volume sensitivity, distinction from AM/FSHT/FM, not standalone)

## Technical Mechanics Summary

- **Operation:** $y[n] = c[n] \cdot m[n]$ (sample-wise multiplication)
- **Spectrum:** Each harmonic pair $(k, l)$ → two sidebands at $a_k f_c \pm b_l f_m$
- **Total sidebands:** $K \cdot L$ (product of harmonic counts)
- **Harmonic condition:** $f_c / f_m \in \mathbb{Q}$ → output harmonics of $\gcd(f_c, f_m)$
- **Inharmonic condition:** $f_c / f_m \notin \mathbb{Q}$ → bell-like metallic timbre
- **Anti-aliasing:** Output bandwidth = $B_c + B_m$, requires $f_s/4$ bandlimiting or 2× oversampling
- **Complexity:** $\mathcal{O}(1)$ per sample (core), $\mathcal{O}(N)$ with anti-aliasing filter

## Quirks/Pitfalls Hit

1. **Summary table pipe alignment**: The existing summary table uses varying numbers of pipe characters (`|`) as prefix to indicate nesting. SP-180/SP-181 use `|||||||||` (9 pipes). My new row was inserted with the same 9-pipe prefix to match.

2. **LaTeX escaping**: Markdown tables with math expressions require careful backslash handling. The patch tool may double-escape LaTeX backslashes — verified the diff output shows correct single backslashes.

3. **File size**: methods_db.md is ~5 MB / 41785 lines. Appending at the end is the simplest insertion method; reading/writing the middle of such a large file requires offset-based tools.

4. **Distinctness verification**: Verified RM is NOT a duplicate of:
   - SP-102 AMS (AM preserves carrier, RM suppresses it)
   - SP-055 FSHT (FSHT = single sideband via Hilbert; RM = double sideband)
   - SP-010/SP-017 FM (FM modulates frequency with Bessel sidebands; RM modulates amplitude with two sidebands per pair)
   - SP-019 Waveshaping (nonlinear transfer function vs. bilinear multiplication)

## Next Free SP ID

SP-183 (max existing = SP-182, newly assigned).