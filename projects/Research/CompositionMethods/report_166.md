# Registration Report — Method 166

## Metadata
| Field | Value |
|---|---|
| Method ID | **166** |
| Method Name | Frieze-Wallpaper Symmetry Composition |
| Acronym | FWSC |
| Paradigm | **Rules-Based** |
| Layer | **concrete** |
| Date | 2026-12-15 |
| Agent | Hermes cron job |

## One-Line Description
Generates polyphonic musical textures by applying the 7 frieze groups (1D repeating patterns) and 14 musical wallpaper groups (2D repeating patterns) to a motif in the pitch×time plane, tiling the voice×section grid with symmetry-transformed copies.

## Layer Classification
**concrete** — The symmetry operations (translation, reflection, rotation, glide reflection) are applied to a concrete motif (a set of MusicEvents with pitch, onset, duration, velocity) and produce concrete transformed events that fill UnitMatrix cells. The frieze/wallpaper group plan and motif are the creative inputs; the output is a fully populated voice/section grid.

Rejected alternatives:
- **abstract**: Would require designing pc-subsets/tension curves for subset_network.py; FWSC operates on concrete events, not abstract set classes.
- **absolute**: Sound production is a separate concern (SP methods handle rendering).

## Summary Table Row (verbatim)
```
|| **166** | concrete | Frieze-Wallpaper Symmetry Composition (FWSC) | **Rules-Based** | Pitch, Rhythm, Harmony, Structure, Texture | Weak (Motif-determined: HOME = untransformed motif statement, LIFT = transposition/vertical translation, TENSE = inversion or retrograde transformation, TURN = return to original orientation) | Grid-Locked (translation vectors quantize to tick grid; motif duration sets the period) | Local / Motif Duration (the motif is the fundamental cell; group operations extend it to the full section) | $\mathcal{O}(G \cdot V \cdot T)$ where $G$ = number of group generators, $V$ = voices, $T$ = repeats | Generates polyphonic musical textures by applying the 7 frieze groups and 14 musical wallpaper groups to a motif in the pitch×time plane. Each section is assigned a symmetry group whose operations (translation, reflection, rotation, glide reflection) generate transformed copies of the motif across voices and time slices. The 8 musical isometries (horizontal/vertical translation, horizontal/vertical reflection, 180° rotation, horizontal/vertical glide reflection, combined translation) exhaust all possible motif transformations. Conway footprint groups (Hop, Step, Jump, Sidle, Spinning Hop, Spinning Jump, Spinning Sidle) give 7 canonical frieze textures; the 14 wallpaper groups tile the full voice×section grid. Feeds `generators/frieze_wallpaper_symmetry.py`. |
```

## Line Count
| Metric | Value |
|---|---|
| Before (methods_db.md) | 36803 lines |
| After (methods_db.md) | 36901 lines |
| Delta | **+98 lines** (+1 summary row + ~97 lines detailed section) |

## Files Written
| File | Path |
|---|---|
| Standalone method file | `/opt/data/projects/Research/CompositionMethods/method_166_FWSC.md` |
| Report file | `/opt/data/projects/Research/CompositionMethods/report_166.md` |
| Appended to DB | `/opt/data/projects/Research/CompositionMethods/methods_db.md` (line 176 for table row; ~97 lines appended at end) |

## Candidate Code Path
- `generators/frieze_wallpaper_symmetry.py` — main generator module
- Functions: `translate()`, `retrograde()`, `invert()`, `rotate_180()`, `glide_horizontal()`, `glide_vertical()`
- Frieze group generators: `frieze_hop()`, `frieze_step()`, `frieze_jump()`, `frieze_sidle()`, `frieze_spinning_hop()`, `frieze_spinning_jump()`, `frieze_spinning_sidle()`
- Wallpaper group generators (2D): `wallpaper_p1()`, `wallpaper_pg()`, `wallpaper_cm()`, `wallpaper_pm()`, `wallpaper_pgg()`, `wallpaper_pmg()`, `wallpaper_pmm()`, `wallpaper_p2()`
- Main entry: `compose_fwsc(motif, section_groups, composer, voice_count)`
- Requires: `numpy`, `structures.MusicEvent`, `workflows.unitmatrix_composer.UnitMatrixComposer`

## Classification Details

### Why Rules-Based (not Stochastic, Nature-Led, or AI-Driven)
- The symmetry operations are **deterministic geometric transformations** — given a motif and a group, the output is fully determined (no randomness).
- The creative dials are **group choice, motif design, and translation vectors** — not random sampling, physical simulation, or neural network training.
- The 7 frieze groups and 14 wallpaper groups are a **complete mathematical classification** — no learning or optimization needed.
- Compare: 013 Inversion/Retrograde (Rules-Based), 089 CRCM (Rules-Based), 065 TTSMC (Rules-Based).

### Why concrete (not abstract)
- The method produces concrete MusicEvents with specific pitch, onset-tick, duration, and velocity values.
- These events directly fill UnitMatrix cells — the output is a fully populated voice×section grid.
- Not abstract: does NOT design pc-subsets or tension curves for subset_network.py.

### Musical Elements Framework
| Element | How FWSC Addresses It |
|---|---|
| PITCH | Determined by vertical component of symmetry: vertical translation = transposition, vertical reflection = inversion, combined operations = transposed inversion. |
| RHYTHM | Determined by horizontal component: horizontal translation = repetition period, horizontal reflection = retrograde. |
| HARMONY | Emerges from vertical alignment of transformed copies: simultaneous sonorities are the aggregate of active notes from all voices at each time slice. |
| STRUCTURE | Macro-form = sequence of frieze/wallpaper groups per section. Section transitions are group changes (smooth via shared subgroup or abrupt via orthogonal groups). |
| TEXTURE | Density = number of simultaneous transformed copies (1 for HOP, 4 for SPINNING JUMP, up to 8 for wallpaper groups). |

### UnitMatrix Integration
- **Voices**: Each voice carries a symmetry-distinct copy of the motif (O, I, R, RI, transposed variants). Voice count = number of copies needed to realize the group.
- **Sections**: Each section is assigned a symmetry group and a motif. Section length = repeats × motif duration. Form = sequence of groups.
- **Cells**: Each cell $U_{v,s}$ contains the events from applying the section's group to the motif, restricted to the cell's time window and pitch range.

### Pitfalls
1. Motif length must divide section length for clean tiling.
2. Transposed/inverted copies may exceed playable pitch range — octave-fold.
3. Wallpaper groups can generate many copies — limit repeats or collapse voices.
4. Musical quality depends on motif quality — test in HOP before applying complex groups.
5. Overlaps with 013/026/065/089/091 — see standalone file for distinctions.
6. Complex groups (SPINNING SIDLE, wallpaper groups) can sound disorienting — use sparingly.

## Quirks / Pitfalls Hit During Registration
- The methods_db.md file had duplicate summary row entries for method 165 (one in the summary table, one embedded in the SP section), making `patch` fail with non-unique old_string. Resolved by using `sed` to insert the new row after line 175.
- The LaTeX backslashes in the existing file use `$\\mathcal{O}$` format (double-backslash in the raw file to render as single backslash in LaTeX). The new row follows the same convention.
- The file grew from 36803 to 36901 lines after appending the detailed section and inserting the summary row.
