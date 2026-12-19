# Report: SP-169 — Multiband Frequency-Dependent Stereo Width Processor (MFDSWP)

## Metadata

| Field | Value |
|---|---|
| **Method ID** | SP-169 |
| **Acronym** | MFDSWP |
| **Full Name** | Multiband Frequency-Dependent Stereo Width Processor |
| **Layer** | absolute (Sound Production — Post-Processing / DSP) |
| **Candidate Code Path** | `sound/effects/stereo_width_processor.py` |
| **Next Free SP ID** | SP-170 |

## Summary Table Row

```
|| **SP-169** | Multiband Frequency-Dependent Stereo Width Processor (MFDSWP) | **Post-Processing / DSP** | Frequency-Dependent Stereo Spatialization / Bass-Mono Wide-Highs Enhancement | Splits stereo audio into $B$ frequency bands via Linkwitz-Riley 4th-order crossover filters, applies independent stereo width per band via Mid/Side gain scaling, and recombines. Canonical "bass mono, wide highs" spatial enhancement. Optional per-band Haas delay for depth layering, transient protection to prevent attack smearing. $\mathcal{O}(B \cdot N)$ per sample, zero-drift safe. Candidate: `sound/effects/stereo_width_processor.py`. |
```

## File Size Change

| Metric | Before | After | Delta |
|---|---|---|---|
| **methods_db.md lines** | 38396 | 38507 | +111 |
| **Summary table row** | SP-168 (last) | SP-169 (added) | +1 row |
| **Detailed section** | — | Full entry appended | ~109 lines |

## Files Created / Modified

1. **`methods_db.md`** — summary table row added at line 408, detailed section appended starting at line 38398
2. **`sound_method_SP-169_MFDSWP.md`** — standalone full write-up with extended math, Python/NumPy implementation sketch, references
3. **`report_SP-169.md`** — this file (primary record)

## Method Description

The Multiband Frequency-Dependent Stereo Width Processor (MFDSWP) is a spatialization DSP method that applies independent stereo width control to different frequency regions of a stereo audio signal. It uses a bank of Linkwitz-Riley 4th-order crossover filters to split the signal into N frequency bands (typically 2–4), encodes each band into Mid/Side, applies per-band width gain, decodes back to L/R, and recombines. Enables the canonical "bass mono, wide highs" mixing technique.

## Technical Mechanics Summary

- **M/S encoding**: $x_M = (x_L + x_R)/\sqrt{2}$, $x_S = (x_L - x_R)/\sqrt{2}$
- **Width control**: Per-band $w_b$ scales the side channel before decoding
- **LR4 crossover**: Cascaded Butterworth B2 filters with power complementarity
- **Haas delay**: Optional inter-channel delay (0–20 ms) on side channel per band
- **Transient protection**: Envelope-follower onset detection bypasses width processing on transients
- **Complexity**: $\mathcal{O}(B \cdot N)$ per sample, zero-drift safe

## Quirks and Pitfalls Hit

1. **Pipe-count shifting in summary table**: The initial patch increased the leading pipe count (e.g., `||||` → `|||||`) because fuzzy matching matched the wrong number of pipes. Fixed in a second patch pass by normalizing all rows to `|| **SP-NNN** |` (2-pipe prefix) — the standard format used by SP-001 through SP-150.
2. **LaTeX backslash escaping**: The initial write used single backslashes in LaTeX math (`\mathcal{O}`) which may get double-escaped in patch operations. The final content was verified to use single backslashes.
3. **File path resolution**: `write_file` resolves `/opt/data/projects/...` symlinks to `/opt/data/repos/musicom/projects/...`. The temp file was created at the resolved path and the `cat` append used the resolved path directly.
4. **File already existed**: The `_temp_sp169.md` file was successfully created, appended, and removed.

## Complete Appended Section

```
# Multiband Frequency-Dependent Stereo Width Processor (MFDSWP) (Method SP-169)

### Source
[Das 2024 DAFx24, Linkwitz 1976, Behrens 2025, Griesinger 2002, Pulkki 2001, Valimaki 2017, Kermit-Canfield & Abel 2016]

### Layer
**absolute** — Sound Production (Post-Processing / DSP — Frequency-Dependent Stereo Spatialization). Candidate: `sound/effects/stereo_width_processor.py`.

### Description
The Multiband Frequency-Dependent Stereo Width Processor (MFDSWP) is a spatialization DSP method that applies independent stereo width control to different frequency regions of a stereo audio signal. [Full description with 3 canonical configurations]

### Technical Mechanics
M/S encoding/decoding, width control equations, LR4 crossover filter theory, per-band Haas delay, transient protection, O(B·N) complexity.

### Musical Elements Framework
PITCH (unaffected), RHYTHM (sample-exact), HARMONY (mid unaffected, side emphasized), STRUCTURE (per-section width schedule), TEXTURE (primary axis).

### UnitMatrix Integration
Rows=voices with independent width profiles, Columns=sections with width automation, Cells=untouched. Stage placement before spatialization.

### Pitfalls
1-6: Mono compatibility, crossover phase artifacts, transient smearing, Haas delay comb filtering, over-widening, crossover frequency choice.
```

## Verification

- `wc -l methods_db.md`: 38396 → 38507 lines (+111)
- `grep 'SP-169' methods_db.md`: 3 matches (1 in summary table, 1 in section header, 1 in produce dispatch)
- Summary table row: line 408 (normalized to `||` prefix)
- Detailed section: starts at line 38398
- Standalone file: `sound_method_SP-169_MFDSWP.md` exists
- Report file: `report_SP-169.md` exists
