# Method 166: Frieze-Wallpaper Symmetry Composition (FWSC)

**Layer:** concrete · **Paradigm:** Rules-Based · **Elements:** Pitch, Rhythm, Harmony, Structure, Texture
**Feeds:** `generators/frieze_wallpaper_symmetry.py` · **Status:** researched, documented

---

## 1. One-line idea

Classify all possible musical motif transformations by the 8 musical isometries (horizontal/vertical translation, horizontal/vertical reflection, 180° rotation, horizontal/vertical glide reflection, combined translation); then compose each section by assigning one of the 7 frieze groups (1D repeating patterns) or 14 musical wallpaper groups (2D repeating patterns) to tile the voice×section grid with transformed copies of a motif.

## 2. Mathematical Foundation

### 2.1 The Musical Plane

The musical plane has two incomparable dimensions: time (horizontal) and pitch (vertical). Unlike the Euclidean plane where the two dimensions are identical, musical space has restricted symmetry — only horizontal and vertical axes of reflection are meaningful. This gives exactly 8 isometric transformations:

| # | Transformation | Musical Name | Geometric Realization | Fixed Points |
|---|---|---|---|---|
| 1 | Horizontal translation | Repetition / Sequence | $(t, p) \mapsto (t + \Delta t, p)$ | None (free action) |
| 2 | Vertical translation | Transposition | $(t, p) \mapsto (t, p + \Delta p)$ | None (free action) |
| 3 | Horizontal reflection | Retrograde | $(t, p) \mapsto (-t, p)$ | $t = 0$ axis |
| 4 | Vertical reflection | Inversion | $(t, p) \mapsto (t, -p)$ | $p = 0$ axis |
| 5 | 180° rotation | Retrograde inversion | $(t, p) \mapsto (-t, -p)$ | Origin $(0, 0)$ |
| 6 | Horizontal glide reflection | Inversion + transposition | $(t, p) \mapsto (t + \Delta t, -p)$ | None |
| 7 | Vertical glide reflection | Retrograde + transposition | $(t, p) \mapsto (-t, p + \Delta p)$ | None |
| 8 | Combined translation | Transposed repetition | $(t, p) \mapsto (t + \Delta t, p + \Delta p)$ | None |

### 2.2 Frieze Groups (1D)

A frieze group is a discrete subgroup of isometries of the Euclidean plane whose translation subgroup is infinite cyclic. There are exactly 7 isomorphism classes (Conway–Coxeter classification):

| Conway | Orbifold | IUC | Generators | Minimal Generating Set | Group Structure |
|---|---|---|---|---|---|
| HOP | ∞∞ | p111 | $\langle T \rangle$ | 1 translation | $\mathbb{Z}$ |
| STEP | ∞× | p1a1 | $\langle G \rangle$ | 1 glide reflection | $\mathbb{Z}$ |
| JUMP | ∞* | p1m1 | $\langle T, V \rangle$ | T + vertical reflection | $\mathbb{Z} \times D_\infty$ |
| SIDLE | *∞× | pm11 | $\langle T, H \rangle$ | T + horizontal reflection | $\mathbb{Z} \times D_\infty$ |
| SPINNING HOP | 22∞ | p112 | $\langle T, R \rangle$ | T + 180° rotation | $\mathbb{Z} \times C_2$ |
| SPINNING JUMP | *22∞ | pmm2 | $\langle T, V, H \rangle$ | T + V + H + R | $D_\infty \times D_\infty$ |
| SPINNING SIDLE | 2*∞ | pma2 | $\langle T, H, G \rangle$ | T + H + glide | $D_\infty \times \mathbb{Z}$ |

Where $T$ = horizontal translation, $V$ = vertical reflection, $H$ = horizontal reflection, $R$ = 180° rotation, $G$ = glide reflection.

### 2.3 Wallpaper Groups (2D)

A wallpaper group is a discrete subgroup of isometries of the Euclidean plane whose translation subgroup is rank 2. There are 17 isomorphism classes (Bieberbach 1910). Due to the incomparable dimensions of the musical plane, only 14 are realizable (Hart 2009), each appearing in a horizontal (H) or vertical (V) orientation where applicable:

| Orbifold | IUC | H-orientation | V-orientation | Generators | Musical Realization |
|---|---|---|---|---|---|
| o | p1 | oH | oV | $T_x, T_y$ | Independent repetition in time and pitch |
| ×× | pg | ××H | ××V | $T_x, G_y$ or $G_x, T_y$ | Glide in one axis, translation in other |
| *× | cm | *×H | *×V | $T_x, V_y, G_y$ or $G_x, T_y, H_y$ | Mirror + glide |
| ** | pm | **H | **V | $T_x, V_y, H_y$ or $H_x, T_y, V_x$ | Mirrors in both axes |
| 22* | pgg | 22*H | 22*V | $G_x, G_y$ | Perpendicular glide reflections |
| 2*22 | pmg | 2*22 | — | $T_x, V_y, G_y$ or $G_x, T_y, H_y$ | Mirror + glide + rotation |
| *2222 | pmm | *2222 | — | $T_x, T_y, V, H$ | Full rectangle group |
| 2222 | p2 | 2222H | 2222V | $T_x, T_y, R$ | 180° rotations only |

### 2.4 Lattice and Fundamental Domain

Each group defines a lattice $\Lambda = \{m\mathbf{a} + n\mathbf{b} : m,n \in \mathbb{Z}\}$ where $\mathbf{a}, \mathbf{b}$ are the primitive translation vectors. The fundamental domain $D$ (the motif cell) has area $\text{Area}(D) = |\det(\mathbf{a}, \mathbf{b})|$. The motif placed in $D$ tiles the plane under the group's symmetry operations.

For musical purposes:
- $\mathbf{a}$ = time translation vector (motif duration, typically 1-4 bars)
- $\mathbf{b}$ = pitch translation vector (transposition interval, typically 1-12 semitones)
- The tiling produces events in every cell of the UnitMatrix

## 3. The Algorithm

```
INPUT: motif M = [(t_i, p_i, d_i, v_i)]  (onset, pitch, duration, velocity)
       section_spec S = [(group_id, params)]  per section
       voice_count V, section_count C

FOR each section s in 0..C-1:
    group = S[s].group
    params = S[s].params  (translation vectors, reflection axes, rotation centers)
    
    # Generate all transformed copies of the motif
    copies = []
    FOR each generator g in group.generators:
        FOR k in 0..params.repeats:
            M_k = apply(g^k, M, params)
            copies.append(M_k)
    
    # Assign copies to voices
    FOR v in 0..V-1:
        M_v = copies[v % len(copies)]
        # Transpose copy to voice register
        M_v = transpose(M_v, v * octave_shift)
        # Quantize to tick grid
        M_v = quantize(M_v, ticks_per_beat)
        # Fill cell
        fill(composer, v, s, M_v)

VALIDATE(composer)  # zero-drift check
EXPORT(composer, output_path)
```

## 4. Python Implementation Sketch

```python
import numpy as np
from typing import List, Tuple, Optional
from structures import MusicEvent, MusicUnit
from workflows.unitmatrix_composer import UnitMatrixComposer

# The 8 musical isometries
def translate(motif: List[MusicEvent], dt: int, dp: int) -> List[MusicEvent]:
    """Horizontal (dt) and/or vertical (dp) translation."""
    return [MusicEvent(p + dp, v, t + dt, t + dt + d) 
            for (p, v, t, d) in motif]

def retrograde(motif: List[MusicEvent], axis_t: int = 0) -> List[MusicEvent]:
    """Horizontal reflection (time reversal)."""
    max_t = max(e.start_tick for e in motif)
    return [MusicEvent(p, v, axis_t + (max_t - e.start_tick), 
                       axis_t + (max_t - e.start_tick) + e.duration)
            for e in motif]

def invert(motif: List[MusicEvent], axis_p: int = 60) -> List[MusicEvent]:
    """Vertical reflection (pitch inversion about axis_p)."""
    return [MusicEvent(axis_p + (axis_p - e.pitch), e.velocity, 
                       e.start_tick, e.end_tick)
            for e in motif]

def rotate_180(motif: List[MusicEvent], axis_t: int = 0, axis_p: int = 60) -> List[MusicEvent]:
    """180° rotation = retrograde + inversion."""
    return invert(retrograde(motif, axis_t), axis_p)

def glide_horizontal(motif: List[MusicEvent], dt: int, axis_p: int = 60) -> List[MusicEvent]:
    """Horizontal glide = inversion + horizontal translation."""
    return translate(invert(motif, axis_p), dt, 0)

def glide_vertical(motif: List[MusicEvent], dp: int, axis_t: int = 0) -> List[MusicEvent]:
    """Vertical glide = retrograde + vertical translation."""
    return translate(retrograde(motif, axis_t), 0, dp)


# Frieze group generators
def frieze_hop(motif, repeats, dt):
    """HOP (p111): T only."""
    copies = []
    for k in range(repeats):
        copies.append(translate(motif, k * dt, 0))
    return copies

def frieze_step(motif, repeats, dt, axis_p=60):
    """STEP (p1a1): T + glide reflection."""
    copies = []
    for k in range(repeats):
        if k % 2 == 0:
            copies.append(translate(motif, k * dt, 0))
        else:
            copies.append(glide_horizontal(motif, k * dt, axis_p))
    return copies

def frieze_jump(motif, repeats, dt, axis_p=60):
    """JUMP (p1m1): T + vertical mirror (simultaneous)."""
    copies = []
    for k in range(repeats):
        base = translate(motif, k * dt, 0)
        inv = invert(base, axis_p)
        copies.extend([base, inv])  # 2 voices
    return copies

def frieze_sidle(motif, repeats, dt, axis_t=0):
    """SIDLE (pm11): T + horizontal mirror (simultaneous)."""
    copies = []
    for k in range(repeats):
        base = translate(motif, k * dt, 0)
        retro = retrograde(base, axis_t)
        copies.extend([base, retro])
    return copies

def frieze_spinning_hop(motif, repeats, dt, axis_p=60):
    """SPINNING HOP (p112): T + 180° rotation."""
    copies = []
    for k in range(repeats):
        base = translate(motif, k * dt, 0)
        ri = rotate_180(base, axis_t=k*dt, axis_p=axis_p)
        copies.extend([base, ri])
    return copies

def frieze_spinning_jump(motif, repeats, dt, axis_p=60):
    """SPINNING JUMP (pmm2): T + V + H + R (4 voices)."""
    copies = []
    for k in range(repeats):
        base = translate(motif, k * dt, 0)
        inv = invert(base, axis_p)
        retro = retrograde(base)
        ri = rotate_180(base, axis_p=axis_p)
        copies.extend([base, inv, retro, ri])
    return copies

def frieze_spinning_sidle(motif, repeats, dt, axis_p=60, axis_t=0):
    """SPINNING SIDLE (pma2): T + V mirror + glide + 180° rot (4 voices)."""
    copies = []
    for k in range(repeats):
        base = translate(motif, k * dt, 0)
        retro = retrograde(base, axis_t)
        glide = glide_horizontal(motif, k * dt, axis_p)
        ri = rotate_180(base, axis_p=axis_p)
        copies.extend([base, retro, glide, ri])
    return copies


# Main composition function
def compose_fwsc(
    motif: List[MusicEvent],
    section_groups: List[Tuple[str, int, dict]],
    composer: UnitMatrixComposer,
    voice_count: int,
    octave_range: int = 2
) -> UnitMatrixComposer:
    """
    Compose using Frieze-Wallpaper Symmetry Groups.
    
    Args:
        motif: List of MusicEvents forming the fundamental cell
        section_groups: List of (group_name, repeats, params) per section
        composer: Initialized UnitMatrixComposer
        voice_count: Number of voices
        octave_range: Register spread across voices
    
    Returns:
        composer with filled cells
    """
    frieze_map = {
        'hop': frieze_hop,
        'step': frieze_step,
        'jump': frieze_jump,
        'sidle': frieze_sidle,
        'spinning_hop': frieze_spinning_hop,
        'spinning_jump': frieze_spinning_jump,
        'spinning_sidle': frieze_spinning_sidle,
    }
    
    for s_idx, (group_name, repeats, params) in enumerate(section_groups):
        dt = params.get('dt', 1920)  # default 1 bar at 480 tpb, 4/4
        axis_p = params.get('axis_p', 60)
        
        # Generate all motif copies for this section
        copies = frieze_map[group_name](motif, repeats, dt, axis_p)
        
        # Distribute across voices
        for v in range(voice_count):
            if v < len(copies):
                events = copies[v]
                # Transpose to voice register
                events = [MusicEvent(
                    e.pitch + v * 12,  # octave per voice
                    e.velocity,
                    e.start_tick,
                    e.end_tick
                ) for e in events]
                composer.fill_voice_section(
                    f"Voice_{v}", 
                    f"Section_{s_idx}",
                    MusicUnit(events=events)
                )
    
    return composer
```

## 5. Musical Examples

### Example 1: HOP (Simple Ostinato)
Motif: C-D-E-F (quarter notes, 1 bar)
Section: HOP × 4 repeats
→ C-D-E-F | C-D-E-F | C-D-E-F | C-D-E-F (4 bars of ostinato)

### Example 2: SIDLE (Retrograde Canon)
Motif: C-D-E-F (quarter notes, 1 bar)
Section: SIDLE × 4 repeats
→ Voice 1: C-D-E-F | C-D-E-F | C-D-E-F | C-D-E-F
→ Voice 2: F-E-D-C | F-E-D-C | F-E-D-C | F-E-D-C

### Example 3: SPINNING JUMP (4-voice canon)
Motif: C-D-E-F (quarter notes, 1 bar)
Section: SPINNING JUMP × 4 repeats, axis_p = 60
→ Voice 1 (O): C-D-E-F | C-D-E-F | C-D-E-F | C-D-E-F
→ Voice 2 (I): C-Bb-Ab-Gb | C-Bb-Ab-Gb | C-Bb-Ab-Gb | C-Bb-Ab-Gb
→ Voice 3 (R): F-E-D-C | F-E-D-C | F-E-D-C | F-E-D-C
→ Voice 4 (RI): Gb-Ab-Bb-C | Gb-Ab-Bb-C | Gb-Ab-Bb-C | Gb-Ab-Bb-C

## 6. Relation to Existing Methods

| Method | Relationship | Distinction |
|---|---|---|
| 013 Inversion/Retrograde | Uses same 4 row forms (O, R, I, RI) | FWSC classifies ALL 8 isometries and ALL 7+14 groups, not just 4 row forms |
| 026 DPSM (Phase-Shift) | Uses phase offsets of identical loops | DPSM is a special case of HOP (translation only); FWSC generalizes to all groups |
| 065 TTSMC (12-Tone Serial) | Uses P, R, I, RI row forms | TTSMC is restricted to 12-tone aggregates; FWSC works with arbitrary motifs |
| 089 CRCM (Change-Ringing) | Permutes voice orderings | CRCM is restricted to adjacent swaps; FWSC uses full isometry group |
| 091 CCFPC (Coxeter Frieze) | Uses SL2(Z) frieze patterns | CCFPC is specific to cluster algebras; FWSC covers all 7 frieze groups |
| 034 PCFG (Grammar) | Generates hierarchical form | PCFG is generative grammar; FWSC is symmetry-group based |

## References

- Hart, V. (2009). "Symmetry and Transformations in the Musical Plane." *Bridges Banff: Mathematics, Music, Art, Architecture, Culture*, pp. 169–176.
- Conway, J. H., Burgiel, H. & Goodman-Strauss, C. (2008). *The Symmetries of Things.* A K Peters.
- Hodges, W. (2003). "The geometry of music." In *Music and Mathematics: From Pythagoras to Fractals,* Oxford University Press, pp. 91–111.
- Johnson, R. (2014). "Frieze patterns in music." In *Mathematics and Music,* University of Huddersfield Press, pp. 75–96.
- Gallian, J. A. (2013). "Frieze Groups and Crystallographic Groups." In *Contemporary Abstract Algebra,* 8th ed., Chapter 28, Brooks/Cole.
- Bieberbach, L. (1910). "Über die Bewegungsgruppen der Euklidischen Räume." *Mathematische Annalen* 70(3), 297–336.
