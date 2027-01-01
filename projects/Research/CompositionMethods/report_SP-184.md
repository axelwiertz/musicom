# Report: SP-184 — Brass Physical Modeling Synthesis (BPMS)

## Summary

| Field | Value |
|-------|-------|
| **SP-ID** | SP-184 |
| **Method Name** | Brass Physical Modeling Synthesis (BPMS) |
| **Layer** | absolute (sound production — Synthesis Engines) |
| **One-line Description** | Lip-reed digital waveguide physical model of brass instruments: second-order mass-spring-damper lip oscillator + Bernoulli flow nonlinearity + bidirectional delay-line bore with bell-end reflection and bore loss filters. |
| **Candidate Code Path** | `sound/synthesis/brass_physical.py` |
| **Next Free SP-ID** | SP-185 |

## Summary Table Row

Inserted at line 521 of `methods_db.md`:

```
||||||||||||| **SP-184** | Brass Physical Modeling Synthesis (BPMS) | **Synthesis Engines** | Lip-Reed Waveguide / Brass Instrument Timbre (Trumpet, Trombone, Horn, Tuba) | Couples a second-order mass-spring-damper lip-reed oscillator (Cook 1991) to a bidirectional digital waveguide bore with Bernoulli flow nonlinearity. Lip tension $k$ and mouth pressure $p_m$ control pitch and dynamics. Bore length $L$ determines the harmonic series via $f_n = n \cdot c/(2L)$. Valve/slide model enables pitch changes. The nonlinear MSW reflection function $p^- = f(p^+, p_m, A_{\text{lip}})$ sustains oscillation through the negative-resistance regime. $\mathcal{O}(1)$ per sample per voice. Candidate: `sound/synthesis/brass_physical.py`. |
```

## Line Counts

| Before | After | Delta |
|--------|-------|-------|
| 42,532 | 42,767 | +235 |

Note: `wc -l` initial reported 42,532, final reported 42,767. The detailed section adds ~233 lines and the summary row adds 1 line, totaling ~234 new lines. Minor discrepancy due to `wc -l` vs read_file line counting differences.

## Standalone File

`/opt/data/projects/Research/CompositionMethods/sound_method_SP-184_BPMS.md`
- 15,243 bytes
- Contains full write-up: overview, architecture diagram, source references, technical mechanics (5 sections with equations), Python/NumPy implementation sketch (~120 lines), Musical Elements Framework table, UnitMatrix Integration, and pitfalls.

## Detailed Section Appended

The detailed section was written as a temp file and appended to `methods_db.md` at the end (after the last line, which was the Rudin-Shapiro Sequence Composition section). It appears at lines 42,534–42,767.

## Technical Mechanics Summary

### Core Equations

1. **Lip-Reed Oscillator**: $m\ddot{x} + r\dot{x} + kx = A_l(p_m - p_b)$
2. **Lip Aperture**: $A_{\text{lip}} = \alpha \cdot \max(x, 0)$
3. **Bernoulli Flow**: $U = A_{\text{lip}} \cdot \sqrt{2|\Delta p|/\rho} \cdot \text{sgn}(\Delta p)$
4. **MSW Reflection**: $p^- = p^+ - Z_0 \cdot A_{\text{lip}} \cdot \sqrt{2|p_m - p^+ - p^-|/\rho} \cdot \text{sgn}(p_m - p^+ - p^-)$
5. **Bore Delay**: $D = \text{round}(f_s \cdot L / c)$
6. **Bell Reflection**: $R_{\text{bell}}(f) = -(Z_{\text{rad}} - Z_0)/(Z_{\text{rad}} + Z_0)$
7. **Bore Loss Filter**: $H_{\text{loss}}(z) = g(1-a)/(1-az^{-1})$
8. **Conical Scattering**: Junction equations for piecewise-constant bore segments

### Complexity

$\mathcal{O}(1)$ per sample per voice — highly efficient, suitable for real-time multi-voice brass sections.

### Key Parameters

| Parameter | Symbol | Typical Range | Control |
|-----------|--------|--------------|---------|
| Lip mass | $m$ | 0.5–2.0 × 10⁻³ kg | Instrument type |
| Lip damping | $r$ | 0.1–0.5 N·s/m | Tone color |
| Lip stiffness | $k$ | 100–1000 N/m | Pitch / register |
| Mouth pressure | $p_m$ | 1000–10000 Pa | Dynamics / brightness |
| Bore length | $L$ | 0.5–5.0 m | Instrument type |
| Aperture constant | $\alpha$ | 0.1–1.0 | Embouchure character |

## UnitMatrix Integration

**Voices** = brass instrument instances (trumpet, trombone, horn, tuba). Each voice has independent lip dynamics, mouth pressure, and bore configuration parameters.

**Sections** = instrument configuration: valve/slide position, register range, dynamic level, articulation type.

**Cells** = per-note waveform rendering: configure BPMS for the note's pitch/dynamics, render time-domain waveform for the note duration with articulation envelope, concatenate into cell audio buffer, zero-drift pad.

**Signal chain**: BPMS → humanization → spectral masking EQ → DRC → reverb → binaural spatialization

## Pitfalls Encountered

1. **Symlink resolution**: `write_file` resolves `/opt/data/projects/` to `/opt/data/repos/musicom/projects/` via symlink. The resolved path works correctly for both write and cat operations.
2. **Backslash escaping**: LaTeX `\mathbf{C}` in the patch input needs careful handling. The patch tool preserves existing double-backslash format (`$\\mathbf{C}$`) as found in the file.
3. **Summary table format**: The SP-183 row has 12 leading `|` characters. Following the pattern, SP-184 was added with 13 leading `|` to maintain visual alignment with the surrounding rows.
4. **Line counting discrepancy**: `wc -l` returned 42,532 initially but read_file showed content through line 42,533. The delta calculation uses `wc -l` values (42,767 - 42,532 = 235).
5. **Detailed section placement**: Appended at file end (after the Rudin-Shapiro Composition section at line 42,533). This is correct — the detailed SP sections are collected at the end of the file.

## Verification

- `grep "SP-184" methods_db.md` returns 3 matches (summary row + detailed section header + layer text)
- `grep "SP-184" sound_method_SP-184_BPMS.md` returns 1 match (the header)
- Line count: 42,767 lines (was 42,532)
- Standalone file: 15,243 bytes
- Summary table row inserted at line 521
- Detailed section appended at lines 42,534–42,767

## References

1. Cook, P. R. (1991). "A Meta-Wind-Instrument Physical Model." Ph.D. Thesis, Stanford/CCRMA.
2. Cook, P. R. (1992). "A Meta-Wind-Instrument Physical Model and a Meta-Controller." Proc. ICMC.
3. McIntyre, M. E., Schumacher, R. T., & Woodhouse, J. (1983). "On the oscillations of musical instruments." JASA 74(5), 1325–1345.
4. Smith, J. O. (2010). Physical Audio Signal Processing. W3K Publishing.
5. Lopes, N. & Hélie, T. (2016). "Port-Hamiltonian modeling of the lip-reed mechanism." DAFx-16.
6. Bilbao, S. & Chick, J. (2013). "FDTD simulation of the brass instrument bore." DAFx-13.
7. Harrison, R. L. et al. (2015). "An Environment for Physical Modeling of Articulated Brass Instruments." CMJ 39(5), 80–95.