# Registration Report — Method 165

## Metadata
| Field | Value |
|---|---|
| Method ID | **165** |
| Method Name | Riemann Zeta Zero Composition |
| Acronym | RZFC |
| Paradigm | **Rules-Based** |
| Layer | **concrete** |
| Date | 2026-12-14 |
| Agent | Hermes cron job |

## One-Line Description
Generates pitch, rhythm, harmony, structure, and texture from the non-trivial zeros $\rho_n = 1/2 + i t_n$ of the Riemann zeta function and its magnitude on the critical line, with Gram-point EDO tuning anchors and explicit-formula prime-power harmonic development.

## Summary Table Row (verbatim)
```
|| **165** | concrete | Riemann Zeta Zero Composition (RZFC) | **Rules-Based** | Pitch, Rhythm, Harmony, Structure, Texture | Moderate (Zero-density guided: HOME = low-index zero / Gram-point EDO anchor, LIFT = climbing zero index / harmonic-sum peak, TENSE = closely spaced zero pair / large $|\zeta(1/2+it)|$ valley, TURN = zero-index reprise or explicit-formula prime power echo) | Continuous / Fluid (zero heights $t_n$ are real numbers; quantized to tick grid) | Macro / Zero-Index Horizon (the full sequence of zeros; section = zero-index band) | $\mathcal{O}(N)$ precomputed lookup | Generates pitch, rhythm, harmony, structure, and texture from the non-trivial zeros $\rho_n = 1/2 + i t_n$ of the Riemann zeta function $\zeta(s)=\sum_{n=1}^{\infty} n^{-s}$ and its magnitude on the critical line. The Gram-point law $g_n$ provides EDO-quality peaks; the explicit formula couples zero positions to prime-number power spectra for harmonic development. GUE random-matrix spacing statistics (Montgomery–Odlyzko law) give level repulsion. Zeta-peak EDOs (5, 12, 19, 22, 31, 41, 53, 72, 99, 171…) provide built-in tuning anchors. Feeds `generators/riemann_zeta_zeros.py`. |
```

## Line Count
| Metric | Value |
|---|---|
| Before (methods_db.md) | 36511 lines |
| After (methods_db.md) | 36576 lines |
| Delta | **+65 lines** (+1 summary row + ~64 lines detailed section) |

## Files Written

| File | Path |
|---|---|
| Standalone method file | `/opt/data/projects/Research/CompositionMethods/method_165_RZFC.md` |
| Report file | `/opt/data/projects/Research/CompositionMethods/report_165.md` |
| Appended to DB | `/opt/data/projects/Research/CompositionMethods/methods_db.md` (lines 175–176 for table row; ~64 lines appended at end) |

## Candidate Code Path
- `generators/riemann_zeta_zeros.py` — main generator module
- Requires: `numpy`, precomputed zero table (Odlyzko or LMFDB)
- Optional: `mpmath` for on-the-fly zero computation, `sympy` for prime enumeration

## Classification Details

### Why Rules-Based (not Stochastic, Nature-Led, or AI-Driven)
- The zeros are a **fixed deterministic mathematical sequence** — every piece seeded with the same zero range produces identical output (unlike 120 RMTC which samples new random matrices each time).
- The creative dials are parameter choices (zero-index offset, EDO size, prime limit), not random sampling or physical simulation.
- No training data, no neural network, no evolutionary optimization.
- Compare: 076 Prouhet–Thue–Morse (Rules-Based), 125 LDSC (Rules-Based), 136 CHC Collatz (Rules-Based).

### Why concrete (not abstract)
- Zero heights $t_n$ are specific numerical values that map directly to concrete pitch, onset, and velocity events.
- The method generates actual note events filling UnitMatrix cells, not abstract pitch-pool designs.
- Feeds `generators/` module directly.

### Musical Elements Framework
| Element | How RZFC Generates It |
|---|---|
| **PITCH** | Zero height $t_n$ modulo EDO size → pitch class; floor($t_n$/12) → register |
| **RHYTHM** | Normalized zero spacings $\delta_n$ scaled by tempo → inter-onset intervals |
| **HARMONY** | Prime limit $L_s$ from explicit-formula prime-power spectrum; Gram-point EDO anchors tuning |
| **STRUCTURE** | Zero-index bands $[a_s, b_s]$ = sections; Gram law period ~4.53 for reprise |
| **TEXTURE** | Voice density per zero-index band; interleaved zeros per voice |

### UnitMatrix Integration
- **Voices**: Interleaved zero indices (voice $v$ takes $t_{v+kV}$) or contiguous bands
- **Sections**: Zero-index interval $[a_s, b_s]$ with parameters $(E_s, L_s, \tau_s)$
- **Cells**: Events from zeros within voice $v$ × section $s$ bounds; cumulative IOI sum = zero-drift terminal landmark

## Quirks and Pitfalls Encountered

### Patch Pitfalls
1. **Double-escaped LaTeX backslashes**: The `patch` tool with `$\\mathcal{O}$` as old_string interpreted `\` as an escape character and doubled it to `\\`. This affected both the existing method 164 row and the new 165 row. Fixed by a follow-up patch that restored single backslashes.
2. **Extra pipe prefix**: The patch tool added an extra leading pipe (`|||` instead of `||`) to rows 163 and 164. Fixed by targeted replacement.
3. **Temp file workflow**: The write_file → cat → rm workflow for appending to methods_db.md worked correctly. The temp file was written to `_temp_method_165.md`, appended via `cat >>`, then removed.

### Method-Specific Pitfalls
1. **Zero computation cost**: Large-index zeros require advanced algorithms (Odlyzko–Schönhage). Solution: precompute from public tables.
2. **RH dependence**: If RH is false, off-line zeros would produce discontinuities. Practically, $10^{13}$ zeros verified on the line.
3. **Microtonal complexity**: Zeta-peak EDOs (53, 171, 612) require microtonal-capable rendering.
4. **Deterministic output**: Same zero range = same output. Creative dials are parameter choices, not the zeros.
5. **Overlap with RMTC (120)**: Both use GUE statistics, but RZFC's zeros are deterministic (RMTC samples random matrices each time) and RZFC additionally provides prime-power harmonic grammar and Gram-point tuning anchors.

## Next Free Method ID
**166**

## Appended Method Section Text
The complete method section (### Source, ### Layer, ### Description, ### Musical Elements Framework, ### UnitMatrix Integration, ### Pitfalls) was appended to `methods_db.md`. See the end of that file for the full text.