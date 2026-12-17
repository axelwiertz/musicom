# Report: Method 168 — Morse Theory Composition (MTC)

## Summary

| Field | Value |
|---|---|
| Method ID | **168** |
| Acronym | MTC |
| Name | Morse Theory Composition |
| Paradigm | **Rules-Based** |
| Layer | **abstract** |
| Paradigm detail | Deterministic: critical points, gradient flows, and handlebody decomposition are fully determined by the designed tension function |
| Previous max ID | 167 (Reed-Solomon Code Composition) |
| Next free ID | 169 |

## One-line Description

Generates compositional structure from the critical points and gradient flows of a Morse tension function on the musical manifold, using discrete Morse theory on the UnitMatrix cubical complex.

## Summary Table Row

```
|| **168** | abstract | Morse Theory Composition (MTC) | **Rules-Based** | Structure, Pitch, Harmony, Texture | Strict (Morse-function-defined: HOME = global minimum / index-0 critical point at tonic; LIFT = ascending gradient flow / crossing index-1 saddles; TENSE = high-index critical points / gradient bifurcations / index-2 saddles; TURN = descending gradient flow back to minimum) | Grid-Agnostic (abstract, tick-free; the gradient-flow topology is continuous; concrete instantiation is Grid-Locked) | Macro / Morse Complex (handlebody decomposition = form; gradient flow lines between critical points = voice-leading paths) | $\mathcal{O}(N \log N)$ (Morse-Smale complex computation via discrete Morse theory on a cubical complex); $O(N^2)$ worst-case for persistence pairing | Composes from Morse theory (Milnor 1963): a smooth tension function $f$ on a 2D manifold (pitch $\times$ time) has critical points (minima, saddles, maxima) whose indices and gradient flow define structural boundaries, cadences, climaxes, and voice-leading topology. The Morse complex (chain complex of critical points connected by gradient flow lines) replaces functional harmony with a topological hierarchy. Sublevel-set filtration gives hierarchical form decomposition. Discrete Morse theory (Forman 1998) on the UnitMatrix cubical complex makes computation tractable. Feeds `rules/subset_network.py`. |
```

## Line Counts

| Before | After | Delta |
|---|---|---|
| 37432 | 37635 | +203 |

## Files Created/Modified

| File | Action |
|---|---|
| `methods_db.md` | Appended method section (lines 37433–37635) + summary table row (line 178) |
| `method_168_MTC.md` | Created — standalone method write-up with Python implementation sketch |
| `report_168.md` | Created — this file |

## Candidate Code Path

`rules/morse_theory.py` → feeds `rules/subset_network.py` (abstract layer)

## Classification Details

### Musical Elements Framework

| Element | How MTC Handles It |
|---|---|
| **PITCH** | Tension function $f(p,t)$ gives pitch "potential energy." Critical point minima = tonic/anchor pitches; saddles = leading tones; maxima = chromatic tension pitches. Gradient flow defines voice-leading direction. |
| **RHYTHM** | Temporal weighting $w(t)$ controls harmonic rhythm speed. Spacing between critical values determines structural phase duration. V-path lengths determine phrase durations. |
| **HARMONY** | Vertical slice of Morse complex at time $t$ = one critical cell per voice = a chord. Boundary operator $\partial$ tracks allowed voice-to-voice connections (Smale transversality = no parallel voice-leading). Morse inequalities bound chord complexity. |
| **STRUCTURE** | Handlebody decomposition = formal section structure. Persistence pairing gives hierarchy: long-persistent = global form, short-persistent = local ornamentation. Elder rule defines grouping structure. |
| **TEXTURE** | Critical cell density + V-path complexity: monophony (few critical cells), homophony (parallel V-paths), polyphony (cross-voice V-paths), pointillism (fragmented V-paths). Betti numbers quantify texture directly. |

### UnitMatrix Integration

| Component | Mapping |
|---|---|
| **Voices (rows)** | Each voice $v$ = slice $M_v = \{v\} \times P \times T$. Global Morse complex couples voices via cross-voice V-paths. Smale transversality prohibits voice crossing unless gradient flow allows it. |
| **Sections (columns)** | Each section = a handle in handlebody decomposition. Section boundaries = critical values. 0-handle = stable/home section; 1-handle = transitional; 2-handle = climax. |
| **Cells (MusicUnit)** | Pitch range from sublevel set; gradient direction = melodic contour; critical cell membership = structural landmark; persistence = structural importance. |

### Pitfalls

1. Degenerate tension functions — fix with small random perturbations
2. Grid resolution vs. expressivity — at least 12 pitch × 16 time slots per section
3. Persistence thresholding — set $\tau$ to filter noise from structure
4. Distinction from 044 PHTDA (analytic vs. generative)
5. Distinction from 066 GTTM-HC (topological vs. linguistic hierarchy)
6. Distinction from 130 SFT-C (smooth vs. discrete topology)
7. Computational cost of persistence pairing — $O(N^2)$ worst-case
8. Abstract layer chaining — MUST be paired with a concrete generator

## Verification

```bash
$ wc -l /opt/data/projects/Research/CompositionMethods/methods_db.md
37635 /opt/data/projects/Research/CompositionMethods/methods_db.md

$ grep -c "168.*Morse" /opt/data/projects/Research/CompositionMethods/methods_db.md
2

$ grep -c "\*\*168\*\*" /opt/data/projects/Research/CompositionMethods/methods_db.md
2
```

## Quirks and Pitfalls Hit During Implementation

1. **LaTeX double-backslash**: The patch tool auto-escapes `\` to `\\` in LaTeX math. Fixed post-hoc by replacing all `\\\\mathcal{O}` → `\\mathcal{O}` and `\\\\log` → `\\log` etc.
2. **Triple-pipe prefix**: The patch introduced `|||` instead of `||` at the start of some table rows. Fixed by targeted replacement with the correct `||` prefix.
3. **replace_all behavior**: Using `replace_all=True` on row 168 fixed the double-backslash in both the summary table AND the detailed section's table, but also slightly altered the detailed section's row description. Verified correct after fix.
4. **Duplicate matching**: When patching, the old_string appeared multiple times in the file (summary table + detailed section table), requiring either `replace_all=True` or unique context. Used `replace_all=True` for the last fix.
5. **Abstract layer**: MTC is one of only a few abstract-layer methods (alongside 095 CTC, 099 SSMC, 104 PSSC, 113 PCFSC, 127 SGNC, 131 TDRPC, 133 ZRNC, 134 CSCC, 139 LSAC, 143 FPBC, 145 DPBC, 146 HHFC, 151 MBEC). Its output is a PatternNetwork, not concrete MIDI events — downstream concrete generators must respect its topological constraints.