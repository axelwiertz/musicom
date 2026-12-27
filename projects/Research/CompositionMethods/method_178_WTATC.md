# Method 178: Wang Tile Aperiodic Tiling Composition (WTATC)

## Classification

| Field | Value |
|---|---|
| Method ID | **178** |
| Layer | **concrete** |
| Paradigm | **Rules-Based** |
| Acronym | WTATC |
| Primary Elements | Pitch, Rhythm, Harmony, Structure, Texture |

## Source

- Wang, H. (1961). "Proving theorems by pattern recognition II." *Bell System Technical Journal* 40(1), 1–41.
- Berger, R. (1966). "The undecidability of the domino problem." *Memoirs of the American Mathematical Society* 66, 1–72.
- Jeandel, E. & Rao, M. (2015/2021). "An aperiodic set of 11 Wang tiles." *Advances in Combinatorics* (2021), 18614. arXiv:1506.06492.
- Cohen, M. F., Shade, J., Hiller, S. & Deussen, O. (2003). "Wang Tiles for Image and Texture Generation." *ACM Transactions on Graphics (SIGGRAPH 2003)* 22(3), 287–294.
- Culik, K. (1996). "An aperiodic set of 13 Wang tiles." *Discrete Mathematics* 160, 245–251.
- Stam, J. (1997). "Aperiodic texture mapping." Technical Report R046, ERCIM.

## Mathematical Foundation

### Wang Tiles

A **Wang tile** is a unit square with four colored edges $(c_N, c_E, c_S, c_W)$ from a color alphabet $\Sigma$. A **tiling** of an $R \times C$ grid is an assignment $t_{v,s} \in T$ for $v = 1..R$, $s = 1..C$ such that:

$$
\begin{aligned}
c_S(t_{v,s}) &= c_N(t_{v+1,s}) &&\text{(vertical edge match, } v=1..R-1) \\
c_W(t_{v,s}) &= c_E(t_{v,s+1}) &&\text{(horizontal edge match, } s=1..C-1)
\end{aligned}
$$

A **Wang tile set** $T$ is a finite collection of tile types. The **domino problem** (Berger 1966) asks whether a given $T$ can tile the infinite plane — proved undecidable by encoding Turing machines.

An **aperiodic tile set** tiles the plane but only non-periodically — no translation vector leaves the tiling invariant. The minimal known aperiodic Wang tile set (Jeandel–Rao 2015/2021) has 11 tiles with 4 colors.

### Tile-Set Properties

For a tile set $T$ with $|\Sigma| = k$ colors:

- **Tiling density**: the proportion of grid positions for which a valid tile exists given random neighbors. A well-designed set has density 1 (every position is tileable).
- **Color graph**: the directed bipartite graph $(c_W, c_E)$ and $(c_S, c_N)$ pairs. A tile set is complete iff every color pair appears on at least one tile.
- **Aperiodicity forcing**: an aperiodic set has the property that any valid tiling is non-periodic. This is verified by exhaustive search over $k$ and $|T|$ (Jeandel–Rao proved $k \ge 4$ and $|T| \ge 11$ are necessary).
- **Stochastic tile sets** (Cohen 2003): designed so that for every $(c_W, c_S)$ pair there are at least two tiles with those west/south colors and distinct east/north colors — guaranteeing freedom of choice.

### Musical Encoding

Each tile $t \in T$ contains a precomputed musical cell — a set of MusicEvents (pitch, onset, duration, velocity) occupying one UnitMatrix cell. Edge colors encode:

| Edge | Axis | Musical Constraint | Example Color Mapping |
|---|---|---|---|
| South/North | Vertical (inter-voice) | Harmonic interval between voices | 0=unison/octave, 1=3rd/6th, 2=4th/5th, 3=2nd/7th/tritone |
| West/East | Horizontal (inter-section) | Voice-leading interval per voice | 0=common tone, 1=step, 2=leap ≤5th, 3=leap >5th |

## Musical Elements Framework

### PITCH
Each tile's pitch content is determined by its type:
- **Monophonic tiles**: a single pitch (scale-degree mapped from the section's key)
- **Chord tiles**: multiple simultaneous pitches (the vertical stack from north-south chain)
- **Melodic tiles**: a short sequence of pitches within the cell (arpeggiated chord or motif fragment)

Pitch mapping: tile content → quantized to section's scale/key via the standard scale-map function. Edge colors enforce interval constraints at seams.

### RHYTHM
Each tile carries a rhythmic profile:
- **Attack count**: number of onsets within the cell
- **Duration pattern**: inter-onset intervals (IOIs) and note durations
- **Density encoding**: edge colors encode rhythmic density for cross-voice coordination

The rhythmic tile content fills the cell's duration (typically 1 bar = 1920 ticks at 480 TPQN, 4/4). Multi-bar tiles (2, 4 bars) allow longer phrases.

### HARMONY
Harmony emerges from the vertical (north-south) edge-matching chain:
- For a section $s$ with $V$ voices, the chord is the vertical stack of $V$ tiles whose north-south edge colors form a valid chain
- The color sequence $(c_S(t_{1,s}), c_S(t_{2,s}), \ldots, c_S(t_{V-1,s}))$ defines the harmonic interval stack
- Chord quality (major, minor, dim, aug) is determined by the interval stack
- Horizontal edge matching governs chord-to-chord progression (voice-leading)

### STRUCTURE
The tiling plan IS the macro-form:
- Grid dimensions $V \times S$ = form template
- Aperiodic tile sets → through-composed (no literal repetition)
- Periodic tile sets → strophic/cyclic forms
- Tile-set size $|T|$ → vocabulary richness
- Tiling algorithm choice (backtracking vs stochastic greedy) → deterministic vs. aleatoric form
- Dead-end positions → structural seams (forced cadences or cuts)

### TEXTURE
Texture is controlled by:
- **Tile content density**: number of events per cell (sparse → thin, dense → thick)
- **Vertical constraint tightness**: tightly constrained colors → homophony; loose → polyphony
- **Active voice count**: number of non-silent tile rows (silent tiles with null color allow voice entries/exits)
- **Cross-voice rhythm coordination**: color-encoded simultaneity (same rhythm, hocket, independent)

## UnitMatrix Integration

### Voices
- Each voice = one row in the tiling grid
- Voice $v$'s material = sequence of tiles $t_{v,1}, t_{v,2}, \ldots, t_{v,C}$
- Vertical edge matching (south-north) enforces harmonic intervals between voices at each section
- Independent voices use separate tile placement with coupling via vertical constraints
- Percussion voice uses rhythm-only tiles (no pitch, just onset/duration events)
- Voice count = number of grid rows ($V$)

### Sections
- Each section = one column in the tiling grid
- Section $s$'s chord = vertical stack of all voice tile contents at column $s$
- Horizontal edge matching (west-east) enforces voice-leading continuity across section boundaries
- Section length = tile duration (typically 1 bar; multi-bar tiles for longer sections)
- Section count = number of grid columns ($C$)

### Cell Filling
- Cell $(v,s)$ contains the decoded MusicEvents from tile $t_{v,s}$
- Standard `UnitMatrixComposer` fills cells: `fill_voice_section(voice, section, music_unit)`
- Zero-drift passes by construction (each cell occupies exactly one tile slot of fixed duration)
- Tile content precomputed: for each tile type, store a list of (pitch, onset_offset, duration, velocity) relative to the cell start

## Algorithm Sketch (Python)

```python
from typing import List, Tuple, Dict
from dataclasses import dataclass
from structures import MusicEvent, UnitMatrix
import random

# Edge color = integer 0..k-1
Color = int

@dataclass
class WangTile:
    """A Wang tile with colored edges and musical content."""
    tile_id: int
    north: Color
    east: Color
    south: Color
    west: Color
    events: List[MusicEvent]  # relative to cell start

class WangTileSet:
    """A set of Wang tiles with compatibility checking."""
    
    def __init__(self, tiles: List[WangTile], k: int):
        self.tiles = tiles
        self.k = k  # number of colors
        # Build compatibility tables
        self._build_tables()
    
    def _build_tables(self):
        """Precompute valid east/west and south/north tile transitions."""
        # Horizontal: tile t1 (east) → tile t2 (west)
        self.horiz_compat = {(t1, t2): (t1.east == t2.west) 
                             for t1 in self.tiles for t2 in self.tiles}
        # Vertical: tile t1 (south) → tile t2 (north)
        self.vert_compat = {(t1, t2): (t1.south == t2.north)
                            for t1 in self.tiles for t2 in self.tiles}
    
    def valid_tiles(self, west_color: Color = None, south_color: Color = None) -> List[WangTile]:
        """Return tiles matching given west and/or south edge constraints."""
        candidates = self.tiles
        if west_color is not None:
            candidates = [t for t in candidates if t.west == west_color]
        if south_color is not None:
            candidates = [t for t in candidates if t.south == south_color]
        return candidates


def wang_tile_compose(tile_set: WangTileSet, voices: int, sections: int,
                      seed: int = None, tile_content_fn: callable = None,
                      algorithm: str = "stochastic") -> List[List[WangTile]]:
    """
    Tile the V×S grid with Wang tiles.
    
    Args:
        tile_set: the Wang tile set
        voices: number of voice rows (V)
        sections: number of section columns (S)
        seed: random seed for reproducibility
        tile_content_fn: function to generate tile content (pitch/rhythm)
        algorithm: "stochastic" (Cohen greedy) or "backtracking"
    
    Returns:
        grid: V×S list of lists of placed WangTile instances
    """
    if seed is not None:
        random.seed(seed)
    
    grid = [[None for _ in range(sections)] for _ in range(voices)]
    
    if algorithm == "stochastic":
        for v in range(voices):
            for s in range(sections):
                west_color = grid[v][s-1].east if s > 0 else None
                south_color = grid[v-1][s].north if v > 0 else None
                candidates = tile_set.valid_tiles(west_color, south_color)
                if not candidates:
                    raise ValueError(f"No tile at ({v},{s})")
                grid[v][s] = random.choice(candidates)
    
    elif algorithm == "backtracking":
        # Simple backtracking with forward checking
        def backtrack(v, s):
            if v == voices:
                return True  # all rows filled
            next_v = v + (s + 1) // sections
            next_s = (s + 1) % sections
            
            west_color = grid[v][s-1].east if s > 0 else None
            south_color = grid[v-1][s].north if v > 0 else None
            candidates = tile_set.valid_tiles(west_color, south_color)
            random.shuffle(candidates)
            
            for tile in candidates:
                grid[v][s] = tile
                if backtrack(next_v, next_s):
                    return True
                grid[v][s] = None
            return False
        
        if not backtrack(0, 0):
            raise ValueError("No valid tiling found")
    
    return grid


def grid_to_unitmatrix(grid: List[List[WangTile]], 
                       composer,
                       section_length_ticks: int = 1920) -> bool:
    """
    Fill a UnitMatrixComposer from a Wang tile grid.
    
    Args:
        grid: V×S tile placement
        composer: UnitMatrixComposer instance (already set up with voices & sections)
        section_length_ticks: ticks per section
    
    Returns:
        True if validation passes
    """
    voices = len(grid)
    sections = len(grid[0])
    
    for v in range(voices):
        voice_name = composer.voice_names[v]
        for s in range(sections):
            tile = grid[v][s]
            # Convert tile events to MusicUnit
            events = []
            for e in tile.events:
                # Offset events by section start
                ev = MusicEvent(
                    pitch=e.pitch,
                    volume=e.volume,
                    start_tick=e.start_tick + s * section_length_ticks,
                    end_tick=e.end_tick + s * section_length_ticks
                )
                events.append(ev)
            
            from workflows.unitmatrix_composer import create_note_unit
            # Create a unit from the events
            # (simplified - actual implementation would batch events)
            unit = create_note_unit(
                tile.events[0].pitch if tile.events else 60,
                section_length_ticks
            )
            composer.fill_voice_section(voice_name, f"Section{s}", unit)
    
    ok, msg = composer.validate()
    return ok
```

## Complexity Analysis

| Operation | Complexity | Notes |
|---|---|---|
| Tile-set compatibility build | $\mathcal{O}(|T|^2)$ | One-time precomputation |
| Stochastic greedy tiling | $\mathcal{O}(V \cdot C \cdot |T|)$ | Linear in grid size × tile-set size |
| Backtracking tiling | $\mathcal{O}(|T|^{V \cdot C})$ worst-case | Exponential but practical for small grids with dense tile sets |
| Cell content decode | $\mathcal{O}(E)$ per cell | $E$ = events per tile |
| Total generation | $\mathcal{O}(V \cdot C \cdot (|T| + E))$ | Dominated by tiling + content decode |

## Comparison with Related Methods

| Method | Similarity | Difference |
|---|---|---|
| 083 QTSC (Quasicrystal Tiling) | Both use aperiodic tilings | QTSC uses Penrose substitution tilings; WTATC uses Wang edge-matching tiles. QTSC builds from inflation rules; WTATC from finite tile sets with color constraints. |
| 077 DBUC (De Bruijn Cycles) | Both use combinatorial constraints | DBUC is 1D symbol sequences; WTATC is 2D edge-matching. DBUC exhausts $k$-windows; WTATC enforces pairwise adjacency. |
| 088 VTEP (Voronoi Tessellation) | Both partition the grid | VTEP is a continuous geometry; WTATC is discrete combinatorial. VTEP has no edge-matching rules. |
| 094 ACPC (Apollonian Packing) | Both geometric | ACPC is circle packing with Descartes theorem; WTATC is square tiling with edge colors. |
| 021 CA (Cellular Automata) | Both use local rules | CA updates cell state from neighbor states; WTATC selects tiles to match neighbor edge colors. CA is generative (state evolves); WTATC is constructive (tiles placed). |
| 033 WFCGS (Wave Function Collapse) | Both use constraint satisfaction on a grid | WFC collapses superpositions per adjacency rules; WTATC places tiles from a finite set with exact edge matching. WFC uses entropy minimization; WTATC uses color matching. |

## Pitfalls

1. **Tiling algorithm termination**: Backtracking can be exponential. Mitigation: use Cohen's stochastic greedy algorithm with a tile set that guarantees at least one valid tile per position.

2. **Musical coherence**: Edge-valid tiles may produce musically dull content. Each tile must encode musically meaningful material.

3. **Tile-set design complexity**: Creating a tile set with consistent color→interval semantics is nontrivial. Start small, verify edge-match consistency with automated audits.

4. **Grid rigidity**: The $V \times C$ grid must be predetermined. Use silent tiles for voice entries/exits.

5. **Aperiodicity vs. repetition**: Aperiodic sets forbid literal repetition. Use hybrid periodic/aperiodic sets for strophic forms.

6. **Real-time performance**: Backtracking is too slow for live use. The stochastic greedy algorithm is $\mathcal{O}(V \cdot C \cdot |T|)$ and suitable for real-time.

## Candidate Code Path

- `generators/wang_tile.py` — `WangTile`, `WangTileSet`, `wang_tile_compose()`, `grid_to_unitmatrix()`
- `rules/wang_tile_sets.py` — predefined tile sets (Jeandel-Rao 11-tile, Culik 13-tile, Cohen stochastic 8-tile)
