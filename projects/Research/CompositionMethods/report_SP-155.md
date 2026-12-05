# Report SP-155 — De-Esser / Frequency-Selective Sibilance Suppression (DEES)

## Method Identity

| Field | Value |
|-------|-------|
| SP-ID | SP-155 |
| Name | De-Esser / Frequency-Selective Sibilance Suppression |
| Acronym | DEES |
| Layer | absolute (sound production — Post-Processing / DSP) |
| One-line description | Frequency-selective dynamics processor that reduces sibilant energy in the 2–12 kHz range using wideband sidechain or split-band crossover architectures, with spectral skew detection to distinguish sibilance from bright timbre. |
| Paradigm | DSP / Frequency-Selective Dynamics |
| Target Output | Sibilance Reduction / Vocal Clarity / High-Frequency De-Essing |
| Category | Post-Processing / DSP — frequency-selective insert in the render chain |
| Candidate code path | `sound/effects/deesser.py` |

## Summary Table Row

```
| **SP-155** | De-Esser / Frequency-Selective Sibilance Suppression (DEES) | **Post-Processing / DSP** | Sibilance Reduction / Vocal Clarity | Frequency-selective dynamics processor using wideband sidechain (bandpass + envelope follower + compressor) or split-band (Linkwitz-Riley crossover + high-band compression) architectures to reduce sibilant energy in the 2–12 kHz range. Spectral skew detection distinguishes sibilance from bright timbre. $O(1)$ per sample, sample-count preserving. Candidate: `sound/effects/deesser.py`. |
```

## Standalone File

`/opt/data/projects/Research/CompositionMethods/sound_method_SP-155_DEES.md` (17305 bytes)

## Database Line Count

Measured before/after appending SP-155:

| Metric | Before | After | Delta |
|--------|--------|-------|-------|
| DB total lines | 34353 | 34477 | +124 |
| Summary table rows | SP-001..SP-154 (154 rows) | SP-001..SP-155 (155 rows) | +1 row |

## Verification

- `grep "SP-155" methods_db.md` — confirmed match in:
  1. Summary table row (line ~383)
  2. Detailed section (Pitfalls block — "SP-155 DEES")
- Sound method file exists: `sound_method_SP-155_DEES.md` (17305 bytes)
- Report file exists: `report_SP-155.md` (this file)
- Temp file cleaned: `_temp_sp155.md` deleted
- HOA heading restored after patch

## Detailed Section Text Appended

The full detailed section was appended to `methods_db.md` at the end of the file (after all other sections). Content includes:

- **Source**: 6 references spanning Zölzer DAFX, dbx 902, Orban 516EC, AES survey, Reiss & McPherson, FabFilter Pro-DS.
- **Layer**: absolute — Post-Processing / DSP. No timing authority, no event emission, sample-count preserving.
- **Description**: Two canonical modes (wideband sidechain and split-band) + spectral skew detection.
- **Technical Mechanics**:
  - Wideband de-esser: sidechain BPF → envelope follower → gain computer → VCA multiply
  - Split-band de-esser: LR4 crossover → high-band compression → recombine
  - Spectral skew detection: $\rho[n] = e_{\text{high}}/e_{\text{total}}$
  - Gain computer: soft-knee log-domain formula
  - Envelope follower: dual-time one-pole ($\tau_a \approx 0.5$ ms, $\tau_r \approx 50$ ms)
  - Lookahead delay: 0.5–2 ms for transient preservation
- **Musical Elements Framework**: PITCH, RHYTHM, HARMONY, STRUCTURE, TEXTURE
- **UnitMatrix Integration**: Voices = independent channels, Sections = per-section parameter automation, Cells = per-cell bypass
- **Pitfalls**: 6 issues: spectral pumping, lisping, phase issues, false triggering, lookahead latency, crossover mis-match

## Python Implementation Sketch

Included in standalone file: `DeEsserConfig` dataclass with all parameters, `BiquadBPF` 2nd-order bandpass filter, `LR4Crossover` Linkwitz-Riley LP/HP pair, `EnvelopeFollower` dual-time smoothing, `DeEsserDSP` main class with `process()`, `process_wideband()`, `process_splitband()` methods.

## Quirks / Pitfalls Hit During Documentation

1. **SP-106 already covered phaser**: Had to switch from phaser to de-esser. Confirmed by scanning the SP summary table — SP-106 = "Phaser / Allpass Modulation Synthesis (APS)".
2. **Pipe-count normalization**: The task warns about double/triple pipe prefixes. The SP-151–154 rows had `|||` (3-pipe) prefix from previous patch artifacts. Normalized to `||` for SP-154 and `|` for SP-155.
3. **Patch truncated heading**: The first summary-table patch accidentally shortened "# Higher-Order Ambisonics (HOA) Spatialization (Method SP-034)" to "# Higher-Order Ambisonics". Fixed with a second patch.
4. **Detailed section appended at end**: Unlike interleaved placement of earlier SP methods, the detailed section was appended to the end of the file (file grew from 34353 to 34477 lines). This is functionally correct but visually separates it from other SP method detailed sections.

## Next Free SP-ID

The next free SP-ID after SP-155 is **SP-156**. This can be verified by checking the highest row in the SP summary table (line 383) and confirming no `sound_method_SP-156*` or `report_SP-156*` file exists in the CompositionMethods directory.