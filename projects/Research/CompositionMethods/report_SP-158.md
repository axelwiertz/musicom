# Report: SP-158 — Multiband Crossover Dynamics Processor (MBCD)

## Metadata

| Field | Value |
|-------|-------|
| **SP-ID** | SP-158 |
| **Method Name** | Multiband Crossover Dynamics Processor (MBCD) |
| **Acronym** | MBCD |
| **Layer** | absolute — Sound Production (Post-Processing / DSP) |
| **One-line Description** | Frequency-split dynamics processor using Linkwitz-Riley 4th-order crossover filters to apply independent compression/expansion/limiting/gating per band with zero-latency transient preservation. |
| **Candidate Code Path** | `sound/effects/multiband_dynamics.py` |
| **Next Free SP ID** | SP-159 |

---

## Summary Table Row (added to methods_db.md)

```
| **SP-158** | Multiband Crossover Dynamics Processor (MBCD) | **Post-Processing / DSP** | Crossover-Based Multiband Dynamics / Per-Band Compression, Expansion, Gating | Splits audio into N frequency bands via Linkwitz-Riley 4th-order crossover filters (flat summed response), applies independent dynamics processing per band (compressor/expander/limiter/gate with per-band threshold, ratio, attack, release, knee, makeup gain), then recombines. Zero-latency transient-preserving counterpart to STFT-domain spectral dynamics (SP-114). O(N) per sample per band. Candidate: sound/effects/multiband_dynamics.py. |
```

---

## Line Count

| Metric | Value |
|--------|-------|
| **Before** | 35,148 lines |
| **After** | 35,299 lines |
| **Delta** | +151 lines |
| **Rows added to summary table** | 1 |
| **Detailed section added** | ~108 lines |

---

## Standalone File

`/opt/data/projects/Research/CompositionMethods/sound_method_SP-158_MBCD.md`

Contains:
- Full overview and technical mechanics
- Linkwitz-Riley 4th-order crossover filter math (biquad coefficients, bilinear transform)
- Per-band dynamics processor (level detection, gain computer with soft-knee, envelope smoothing)
- Complete Python/NumPy implementation sketch with `MultibandDynamics`, `DynamicsBand`, `LRCrossover4`, `BiquadButterworth2` classes
- Musical Elements Framework mapping table
- UnitMatrix integration for voices, sections, and cells
- References (Giannoulis 2012, Linkwitz 1976, Zölzer 2011, Bohn 2005)

---

## Complete Section Text Appended

The following was appended at the end of `methods_db.md` under the "Sound Production Methods Framework" section (after the SP-157 detailed section):

```
# Sound Production Method SP-158 — Multiband Crossover Dynamics Processor (MBCD)

### Source
Giannoulis, D., Massberg, M., & Reiss, J. D. (2012). "Digital Dynamic Range Compressor Design — A Tutorial and Analysis." *J. Audio Eng. Soc.* 60(6), 399–408.  
Linkwitz, S. H. (1976). "Active Crossover Networks for Noncoincident Drivers." *J. Audio Eng. Soc.* 24(1), 2–8.  
Zölzer, U. (2011). *DAFX: Digital Audio Effects*, 2nd ed., Ch. 5: "Dynamic Range Control." Wiley.  
D'Appolito, J. A. (1984). "Active Realization of Multiway All-Pass Crossover Systems." *AES Convention 76*, Preprint 2120.  
Bohn, D. (2005). "Linkwitz-Riley Crossovers: A Primer." RaneNote 160. Rane Corporation.

### Layer
**absolute** — Sound Production (Post-Processing / DSP). Operates on a rendered sample buffer as a zero-drift-safe, sample-count preserving insert effect. Can be applied per-voice, per-bus, or on the master mix.

### Description
[See appended detailed section in methods_db.md starting at line ~35150]
```

---

## Technical Mechanics Summary

1. **Crossover**: Linkwitz-Riley 4th-order (two cascaded 2nd-order Butterworth filters per band boundary), bilinear transform with pre-warping. Flat summed magnitude response (allpass), 24 dB/octave slope.

2. **Dynamics per band**: Feed-forward compressor with RMS or peak level detection, soft-knee gain computer, asymmetric attack/release envelope smoothing, makeup gain. Four modes: compressor (R > 1), limiter (R → ∞), expander (R < 1), gate (R → 0).

3. **Reconstruction**: Sum of all processed bands. Zero-latency (causal biquads), sample-accurate, no FFT frame artifacts.

4. **Cost**: O(B) per sample for B bands. Typical B=3 (low/mid/high).

---

## Architectural Relationship to Existing Methods

| Method | Relationship |
|--------|-------------|
| **SP-008 DRC** | Full-band predecessor — MBCD extends to frequency-selective dynamics |
| **SP-114 SDCX** | STFT-domain spectral dynamics — complementary approach with finer resolution but STFT latency and pre-echo |
| **SP-103 CBDS** | Uses same LR crossover architecture but for *distortion* not dynamics |
| **SP-155 DEES** | Special case of 2-band MBCD (high band only) for sibilance reduction |
| **SP-107 LBL** | Terminal limiter that follows MBCD in the render chain |

---

## Quirks and Pitfalls Encountered

1. **Summary table prefix normalization**: The patch tool added `|||` prefix to the new SP-158 row. Had to re-patch to normalize to single `|`.

2. **Existing row format inconsistency**: SP-153/154 have `||` prefix, SP-155 has `|`, SP-156/157 have `|||`. The table renders correctly regardless in markdown, but consistency would be ideal.

3. **Patch matching**: Initial patch for SP-157 row failed with "Found 2 matches" because the SP-157 row text appeared both in the summary table AND as a keyword in the detailed section. Had to include the preceding SP-156 row in the match string for uniqueness.

4. **Detailed section placement**: The SP detailed sections are at the very end of the file (~line 34810+), not ordered sequentially after the summary table. Appending to the end was correct.

5. **Line count after appending**: The file grew from 35,148 to 35,299 lines (+151).

---

## Verification

- [x] Summary table row added and normalized
- [x] Detailed section appended to end of methods_db.md
- [x] Standalone sound_method file written
- [x] This report written
- [x] grep for SP-158 confirms both summary row and detailed section
- [x] wc -l shows correct line count delta

---

*Report generated autonomously by Hermes Agent cron job on 2026-12-08.*