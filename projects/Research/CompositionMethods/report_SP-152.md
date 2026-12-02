# SP-152 Registration Report — Triode Vacuum Tube Preamplifier Modeling (TVTPM)

**Date:** 2026-12-02
**Method ID:** SP-152
**Layer:** absolute (Post-Processing / DSP)
**One-line description:** Models a Class-A common-cathode triode vacuum tube gain stage via the Koren five-parameter nonlinear equations, solved with Newton-Raphson iteration in the plate-load algebraic loop, producing frequency-dependent saturation with dominant 2nd harmonic and program-dependent dynamic compression.
**Candidate code path:** `sound/effects/tube_preamp.py`

---

## Summary Table Row

```
|| **SP-152** | Triode Vacuum Tube Preamplifier Modeling (TVTPM) | **Post-Processing / DSP** | Analog Tube Saturation / Harmonic Enrichment & Dynamic Compression | Models a Class-A common-cathode triode gain stage via the Koren five-parameter equations ($\mu$, $K_p$, $K_{g1}$, $K_{vb}$, $E_x$) solved with Newton-Raphson in the plate-load algebraic loop. Grid conduction, Miller capacitance, cathode bypass, coupling-cap DC block, and power-supply sag give frequency-dependent saturation with dominant 2nd harmonic (4:1 even/odd ratio at moderate drive). Pre-configured tube types (12AX7/12AU7/12AT7/ECC88/6DJ8) per voice; per-section drive, VBB, bias, and sag. $O(N)$ per sample (3-5 NR iterations), requires 2x oversampling. The dedicated tube-circuit sibling of SP-051 (WDF general framework) and the nonlinear overdrive counterpart of SP-029 (subtractive filter saturation). Candidate: `sound/effects/tube_preamp.py`. |
```

---

## Line Count

- **Before:** 33616 lines (methods_db.md)
- **After:** 33817 lines
- **Delta:** +201 lines (1 summary row + 2 blank separator lines + ~198 lines for the detailed section)

---

## Files Created/Modified

| File | Action |
|------|--------|
| `methods_db.md` | Modified — added summary row (line 377) and appended detailed section (starts at line 33620) |
| `sound_method_SP-152_TVTPM.md` | Created — standalone full write-up with extended math, Python implementation sketch, and references |
| `report_SP-152.md` | Created — this registration report |
| `_temp_sp152.md` | Created then removed — temporary section file for append |

---

## Detailed Section (appended to methods_db.md)

*See the section starting at line 33620 in methods_db.md:*
`# Sound Production Method SP-152 — Triode Vacuum Tube Preamplifier Modeling (TVTPM)`

The appended section covers:
- **### Source** — 6 references (Koren 1996, Karjalainen 2006, Pakarinen 2010, Dempwolf 2011, Leach 1995, Yeh 2009)
- **### Layer** — absolute, Post-Processing / DSP, candidate code path, stage position, relationship to SP-051 (WDF) and SP-029 (subtractive saturation)
- **### Description** — intuitive explanation of the common-cathode triode gain stage, the Koren five-parameter model, grid conduction, algebraic loop, reactive components (cathode bypass, Miller capacitance, coupling cap), and power supply sag
- **### Technical Mechanics** — 9 subsections: Koren triode model, grid current, circuit loading/NR loop, frequency-shaping filters, oversampling, complete sample loop, tube parameter table, tube types table
- **### Musical Elements Framework** — PITCH, RHYTHM, HARMONY, STRUCTURE, TEXTURE
- **### UnitMatrix Integration** — Voices as rows (per-voice tube type/parameters), sections as columns (per-section drive, VBB, bias, sag), produce dispatch
- **### Pitfalls** — 9 pitfalls: DC offset, oversampling requirement, NR convergence, latent hiss, low-end roll-off, cascading stages, parameter sensitivity, signal level normalization, cold-bias crossover distortion

---

## Technical Mechanics Summary

1. **Koren triode model** — 5-parameter closed-form plate current equation: $I_p = f(V_p, V_g | \mu, K_p, K_{g1}, K_{vb}, E_x)$, with $\ln(1+e^x)$ smooth cutoff
2. **Grid current** — Dempwolf smooth approximation: $I_g = G_g(1/C_g \ln(1+e^{C_g V_g}))^\xi$
3. **Algebraic loop** — $V_p = V_{BB} - I_p(V_p, V_g)R_L$, solved via Newton-Raphson (3-5 iterations)
4. **Frequency shaping** — cathode bypass shelving filter, Miller capacitance lowpass, coupling capacitor highpass
5. **Power supply sag** — B+ droop under load with RC recovery, creating program-dependent compression
6. **Oversampling** — 2× minimum, 4× for heavy saturation, with linear-phase halfband filtering

---

## Quirks / Pitfalls Hit

1. **Triple-pipe issue in summary table.** The patch tool introduced `|||` (triple pipe) instead of `||` (double pipe) because the old_string had a single `|` at the start. Fixed with `sed`.
2. **Missing trailing newline in source file.** The methods_db.md ended without a trailing newline, so `cat >>` appended the new section header on the same line as the last line of the previous section. Fixed by inserting a newline with `patch`.
3. **LaTeX backslash double-escaping.** The patch tool double-escaped `\Sigma` → `\\Sigma`. Fixed by matching the correct backslash count in a subsequent patch.
4. **Long-line matching failure.** The initial patch attempt failed because the full SP-151 row text was too long. Fixed by using the exact text from the file.
5. **No existing SP-152.** Confirmed zero occurrences before this registration.
6. **File scan authoritative.** The summary table goes up to SP-151 (line 376), and file scan confirms no sound_method or report files above SP-151.

---

## Next Free SP ID

SP-153 is the next free sound production method ID.