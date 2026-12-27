# Report: Method 178 — Wang Tile Aperiodic Tiling Composition (WTATC)

## Metadata

| Field | Value |
|---|---|
| Method ID | **178** |
| Name | Wang Tile Aperiodic Tiling Composition |
| Acronym | WTATC |
| Paradigm | **Rules-Based** |
| Layer | **concrete** |
| Date | 2026-12-27 |

## One-Line Description

Composes music by tiling the UnitMatrix (voices × sections) with Wang tiles — unit squares with colored edges that must match at adjacent boundaries — encoding musical cells whose edge colors enforce harmonic, melodic, and rhythmic compatibility constraints, with aperiodic tile sets (Jeandel–Rao 11-tile) guaranteeing non-repeating through-composed form.

## Summary Table Row

```
|| **178** | concrete | Wang Tile Aperiodic Tiling Composition (WTATC) | **Rules-Based** | Pitch, Rhythm, Harmony, Structure, Texture | Moderate (Edge-color-constrained: HOME = tile-set equilibrium/seed tile, LIFT = tile-type expansion, TENSE = forced-color mismatch/tile-set exhaustion, TURN = periodic return via tile-set closure) | Grid-Locked (tiles align to grid cells; tile dimensions = section bar count) | Macro / Tiling Schedule (full tiling plan; section = tile row) | O(|T| · C²) tile-set build, O(R·C·|T|) tiling | Composes from a Wang tile set: each tile = a musical cell with colored-edge constraints encoding harmonic/melodic/rhythmic compatibility. Tiling the voice×section plane enforces local voice-leading and global aperiodic structure. Aperiodic tile sets (Jeandel-Rao 11-tile) guarantee non-repeating form. Feeds generators/wang_tile.py. |
```

## Classification Details

### Why Rules-Based
Wang tile tiling is a deterministic constraint-satisfaction problem: tiles are placed according to fixed edge-matching rules with no stochastic sampling, no nature-inspired dynamics, and no learned neural parameters. Even the "stochastic greedy" variant (Cohen 2003) is a random choice among valid tiles, not a stochastic generative model.

### Why Concrete Layer
The method generates concrete pitch/rhythm events that fill UnitMatrix cells. Each tile contains precomputed or on-the-fly generated MusicEvents (pitch, onset, duration, velocity). The tiling plan maps directly to the UnitMatrix grid. It feeds `generators/wang_tile.py`.

### Tonal Gravity: Moderate
Edge colors encode harmonic intervals (consonant/dissonant categories), so tonal gravity emerges from the tile set's interval constraints rather than from an explicit tonal function. The tile set can be designed to favor tonic-oriented intervals (colors mapping to consonant intervals like P1, P5, M3) giving moderate tonal pull, but the method does not enforce a functional harmonic grammar.

## Line Count Verification

Before: methods_db.md had 40311 lines.
After: methods_db.md has 40389 lines (78 lines added: 1 summary row + 77 detailed section lines).

## Standalone File

`/opt/data/repos/musicom/projects/Research/CompositionMethods/method_178_WTATC.md` — 15225 bytes, full write-up with mathematical foundation, Python implementation sketch, complexity analysis, comparison table, and pitfalls.

## Candidate Code Path

- `generators/wang_tile.py` — `WangTile`, `WangTileSet`, `wang_tile_compose()`, `grid_to_unitmatrix()`
- `rules/wang_tile_sets.py` — predefined tile sets (Jeandel-Rao 11-tile, Culik 13-tile, Cohen stochastic 8-tile)

## Method Section (Appended Text)

The following section was appended to `methods_db.md`:

```
### Source
Wang, H. (1961). "Proving theorems by pattern recognition II." *Bell System Technical Journal* 40(1), 1–41. — Berger, R. (1966). "The undecidability of the domino problem." *Memoirs of the American Mathematical Society* 66, 1–72. — Jeandel, E. & Rao, M. (2015/2021). "An aperiodic set of 11 Wang tiles." *Advances in Combinatorics* (2021), 18614. arXiv:1506.06492. — Cohen, M. F., Shade, J., Hiller, S. & Deussen, O. (2003). "Wang Tiles for Image and Texture Generation." *ACM Transactions on Graphics (SIGGRAPH 2003)* 22(3), 287–294. — Culik, K. (1996). "An aperiodic set of 13 Wang tiles." *Discrete Mathematics* 160, 245–251. — Stam, J. (1997). "Aperiodic texture mapping." Technical Report R046, European Research Consortium for Informatics and Mathematics (ERCIM).

### Layer
**concrete** — generates concrete pitch, rhythm, and harmonic events that fill UnitMatrix cells. The tile set defines per-cell musical content; edge colors encode compatibility constraints that govern voice-leading, harmonic progression, and textural continuity across adjacent cells. The tiling plan maps directly to the UnitMatrix grid (voices × sections). Feeds generators/wang_tile.py.

### Description
**Wang Tile Aperiodic Tiling Composition (WTATC)** composes music by tiling the UnitMatrix (voices = rows, sections = columns) with Wang tiles — unit squares whose edges carry colors that must match adjacent tiles.

[... full description as written in the method section ...]

### Musical Elements Framework

[... PITCH, RHYTHM, HARMONY, STRUCTURE, TEXTURE ...]

### UnitMatrix Integration (Voices & Sections)

[... as written ...]

### Pitfalls

1. **Tiling algorithm termination**...
2. **Musical coherence vs. edge-matching determinism**...
3. **Tile-set design complexity**...
4. **Grid size constraints**...
5. **Aperiodicity vs. form repetition**...
6. **Computational cost for real-time use**...
```

## Quirks and Pitfalls Encountered

1. **Shell LaTeX corruption**: When inserting the summary table row via `sed`, the `$` signs and `\cdot` in LaTeX math (`$\mathcal{O}(|T| \cdot C^2)$`) were mangled by the shell. Fixed by using a Python script to rewrite the line with proper escaping.
2. **Patch tool loop**: The `patch` tool failed repeatedly due to missing `path` parameter even when provided. This appears to be a parameter-passing issue with the tool invocation. Workaround: used `sed` for the insertion and `python3` for the LaTeX fix.
3. **File path resolution**: The `write_file` tool resolved paths through the symlink (`/opt/data/projects/` → `/opt/data/repos/musicom/projects/`), which is expected per the ONE-ENV/ONE-TREE contract.
4. **Method uniqueness verification**: Searched the DB for "Wang tile", "edge matching", "domino problem" — zero composition-method hits confirmed novelty. (SP-111 Duffing oscillator is a sound-production method in the SP table, not a composition method.)

## Next Free ID

The next free method ID after 178 is **179**.
