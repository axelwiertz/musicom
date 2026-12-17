# Method 168 — Morse Theory Composition (MTC)

## Acronym
MTC

## Paradigm
**Rules-Based** — the composition is determined by the topology of a designed Morse function; all critical points, gradient flows, and handlebody decompositions are deterministic given the function and grid.

## Layer
**abstract** — designs tension curves, critical-point topology, and handlebody decomposition on the pitch×time manifold; does NOT generate concrete MIDI events. Feeds `rules/subset_network.py`.

## One-line description
Generates compositional structure from the critical points and gradient flows of a Morse tension function on the musical manifold, using discrete Morse theory on the UnitMatrix cubical complex.

## Mathematical Foundation

### Smooth Morse Theory (Milnor 1963)

Let $M$ be a smooth $n$-dimensional manifold. A smooth function $f: M \to \mathbb{R}$ is a **Morse function** if all its critical points $p \in \text{Crit}(f)$ are non-degenerate (Hessian $H_f(p)$ invertible). The **index** $\lambda(p)$ of a critical point is the number of negative eigenvalues of $H_f(p)$.

**Morse Lemma**: Near $p$ of index $\lambda$, there exist coordinates such that:

$$f(x) = f(p) - x_1^2 - \cdots - x_\lambda^2 + x_{\lambda+1}^2 + \cdots + x_n^2$$

**Handlebody Decomposition**: As $c$ passes a critical value $f(p)$, the sublevel set $M_c = f^{-1}(-\infty, c]$ changes by attaching a $\lambda$-handle $D^\lambda \times D^{n-\lambda}$:

$$M_{c+\varepsilon} \simeq M_{c-\varepsilon} \cup_{\partial} (D^\lambda \times D^{n-\lambda})$$

**Morse Inequalities**:

$$C_\lambda \ge \beta_\lambda(M), \quad \sum_{\lambda=0}^n (-1)^\lambda C_\lambda = \chi(M)$$

where $C_\lambda$ = number of index-$\lambda$ critical points, $\beta_\lambda$ = Betti numbers, $\chi(M)$ = Euler characteristic.

**Morse-Smale Complex**: Under the Smale transversality condition, the Morse-Smale complex is a chain complex:

$$\partial [p] = \sum_{q: \lambda(q) = \lambda(p)-1} n(p,q) \cdot [q]$$

where $n(p,q)$ counts gradient flow lines from $p$ to $q$.

### Discrete Morse Theory (Forman 1998)

For computational implementation, let $K$ be a regular CW complex (the UnitMatrix cells form a cubical complex). A **discrete Morse function** $f: K \to \mathbb{R}$ assigns values to cells such that for each cell $\sigma$:
- At most one coface (cell containing $\sigma$) has a lower or equal value.
- At most one face (cell contained in $\sigma$) has a higher or equal value.

Cells violating both conditions are **critical**; others are paired into **V-paths** (discrete gradient flow lines). A V-path is a sequence $\sigma_1, \tau_1, \sigma_2, \tau_2, \ldots, \sigma_k$ where each $\sigma_i$ is paired with coface $\tau_i$, and $\tau_i$ shares a face $\sigma_{i+1}$ with lower $f$ value.

## Musical Mapping

| Index | Geometric Type | Musical Role |
|:---:|---|---|
| 0 | Minimum | HOME — tonic resolution, cadence, downbeat |
| 1 | Saddle | LIFT — phrase boundary, modulation pivot |
| 2 | Maximum | TENSE — climax, tension peak |
| 0/1/2 | Persistence pair | Birth-death of structural events |

## Generation Algorithm

```
Input: V voices, S sections, tonic p0, envelope w(t)
1. Build cubical complex K from V × T grid
2. Assign f(p,t) = |p-p0|_chromatic · w(t) + ε(p,t)
3. Compute discrete gradient (Forman's greedy pairing)
4. Extract critical cells (unpaired): 0-cells=HOME, 1-cells=LIFT, 2-cells=TENSE
5. Build Morse-Smale complex: V-paths between critical cells
6. Decompose form: handlebody from critical value ordering
7. Output Morse Complex → abstract PatternNetwork for concrete generator
```

## Python Implementation Sketch

```python
import numpy as np
from dataclasses import dataclass, field
from typing import List, Tuple, Optional

@dataclass
class CriticalCell:
    """A critical cell in the discrete Morse complex."""
    index: int           # 0=vertex, 1=edge, 2=face
    pitch: int           # MIDI pitch coordinate
    time: int            # tick coordinate
    morse_index: int     # 0=minimum, 1=saddle, 2=maximum
    critical_value: float
    persistence: float = 0.0
    paired_with: Optional['CriticalCell'] = None

@dataclass
class VPath:
    """A discrete gradient flow line between critical cells."""
    source: CriticalCell
    target: CriticalCell
    cells: List[Tuple[int, int]]  # (pitch, time) coordinates along path

@dataclass
class MorseComplex:
    """The full Morse complex for a composition."""
    critical_cells: List[CriticalCell]
    v_paths: List[VPath]
    handlebody_decomposition: List[List[CriticalCell]]  # per section

def build_cubical_complex(n_pitches: int, n_ticks: int):
    """Build a cubical complex from a pitch×time grid.
    
    0-cells (vertices): (p, t) for each pitch p and tick t
    1-cells (edges): horizontal (p,t)-(p+1,t) and vertical (p,t)-(p,t+1)
    2-cells (faces): (p,t)-(p+1,t)-(p,t+1)-(p+1,t+1)
    """
    vertices = [(p, t) for p in range(n_pitches) for t in range(n_ticks)]
    h_edges = [((p, t), (p+1, t)) for p in range(n_pitches-1) for t in range(n_ticks)]
    v_edges = [((p, t), (p, t+1)) for p in range(n_pitches) for t in range(n_ticks-1)]
    faces = [((p, t), (p+1, t), (p, t+1), (p+1, t+1))
             for p in range(n_pitches-1) for t in range(n_ticks-1)]
    return vertices, h_edges + v_edges, faces

def tension_function(pitch: int, time: int, tonic: int,
                     envelope: np.ndarray, seed: int = 42) -> float:
    """Define a Morse tension function on the pitch×time grid.
    
    f(p,t) = chromatic_distance(p, tonic) * w(t) + ε(p,t)
    where w(t) is a temporal envelope and ε is a small random perturbation.
    """
    rng = np.random.RandomState(seed * pitch + time)
    chrom_dist = min((pitch - tonic) % 12, (tonic - pitch) % 12)
    env_val = envelope[time] if time < len(envelope) else envelope[-1]
    perturbation = rng.uniform(-0.001, 0.001)  # break degeneracies
    return chrom_dist * env_val + perturbation

def compute_discrete_gradient(values: np.ndarray, n_pitches: int, n_ticks: int):
    """Forman's greedy pairing algorithm for discrete Morse gradient.
    
    Pairs cells (σ < τ) where f(σ) ≥ f(τ) in increasing f order.
    Unpaired cells are critical.
    """
    # Build cell list with (f_value, dim, coordinates)
    cells = []
    # 0-cells (vertices)
    for p in range(n_pitches):
        for t in range(n_ticks):
            cells.append((values[p, t], 0, (p, t)))
    # 1-cells (edges)
    for p in range(n_pitches-1):
        for t in range(n_ticks):
            cells.append((max(values[p, t], values[p+1, t]), 1, ('h', p, t)))
    for p in range(n_pitches):
        for t in range(n_ticks-1):
            cells.append((max(values[p, t], values[p, t+1]), 1, ('v', p, t)))
    # 2-cells (faces)
    for p in range(n_pitches-1):
        for t in range(n_ticks-1):
            v = max(values[p, t], values[p+1, t], values[p, t+1], values[p+1, t+1])
            cells.append((v, 2, ('f', p, t)))
    
    # Sort by f value
    cells.sort(key=lambda x: x[0])
    
    paired = set()
    critical = []
    
    for val, dim, coord in cells:
        if (dim, coord) in paired:
            continue
        # Try to find an unpaired coface (dim+1 cell containing this cell)
        found_pair = False
        for other_val, other_dim, other_coord in cells:
            if other_dim != dim + 1:
                continue
            if (other_dim, other_coord) in paired:
                continue
            if _contains(other_dim, other_coord, dim, coord):
                if val >= other_val:  # gradient direction: high→low
                    paired.add((dim, coord))
                    paired.add((other_dim, other_coord))
                    found_pair = True
                    break
        if not found_pair:
            critical.append((val, dim, coord))
    
    return critical

def _contains(dim_outer, coord_outer, dim_inner, coord_inner):
    """Check if cell (dim_outer, coord_outer) contains cell (dim_inner, coord_inner)."""
    if dim_outer == 2:  # face contains edges and vertices
        fp, ft = coord_outer[1], coord_outer[2]
        if dim_inner == 1:
            etype, ep, et = coord_inner
            if etype == 'h':
                return ep in (fp, fp+1) and et == ft
            else:  # vertical
                return ep == fp and et in (ft, ft+1)
        elif dim_inner == 0:
            p, t = coord_inner
            return p in (fp, fp+1) and t in (ft, ft+1)
    elif dim_outer == 1:  # edge contains vertices
        etype, ep, et = coord_outer
        if dim_inner == 0:
            p, t = coord_inner
            if etype == 'h':
                return p in (ep, ep+1) and t == et
            else:
                return p == ep and t in (et, et+1)
    return False

def decompose_handlebody(critical_cells: List[CriticalCell]):
    """Decompose the Morse complex into handles (sections).
    
    Sort critical cells by critical value. Each new critical value
    corresponds to a handle attachment. Group cells into sections
    by handle index.
    """
    sorted_cells = sorted(critical_cells, key=lambda c: c.critical_value)
    sections = []
    current_section = []
    for cell in sorted_cells:
        # Each index-0 cell starts a new section (0-handle)
        # Each index-1 cell adds a transition within current section
        # Each index-2 cell adds a climax within current section
        if cell.morse_index == 0 and current_section:
            sections.append(current_section)
            current_section = []
        current_section.append(cell)
    if current_section:
        sections.append(current_section)
    return sections

def compose_mtc(n_pitches=12, n_ticks=128, tonic=60,
                envelope='arch', seed=42) -> MorseComplex:
    """Full MTC composition pipeline.
    
    Returns a MorseComplex ready for concrete generator consumption.
    """
    # Build temporal envelope
    if envelope == 'arch':
        w = np.concatenate([
            np.linspace(0, 1, n_ticks//3),
            np.ones(n_ticks//3),
            np.linspace(1, 0, n_ticks - 2*(n_ticks//3))
        ])
    elif envelope == 'sonata':
        w = np.concatenate([
            np.linspace(0, 0.3, n_ticks//4),      # exposition
            np.linspace(0.3, 1.0, n_ticks//4),    # development rise
            np.linspace(1.0, 0.8, n_ticks//4),    # development peak
            np.linspace(0.8, 0.0, n_ticks//4)     # recapitulation
        ])
    else:
        w = np.ones(n_ticks)
    
    # Build tension values
    values = np.zeros((n_pitches, n_ticks))
    for p in range(n_pitches):
        for t in range(n_ticks):
            values[p, t] = tension_function(p + tonic, t, tonic, w, seed)
    
    # Compute discrete gradient and extract critical cells
    critical_raw = compute_discrete_gradient(values, n_pitches, n_ticks)
    
    # Convert to CriticalCell objects
    critical_cells = []
    for val, dim, coord in critical_raw:
        if dim == 0:
            p, t = coord
            cc = CriticalCell(index=0, pitch=p+tonic, time=t,
                              morse_index=0, critical_value=val)
        elif dim == 1:
            etype, ep, et = coord
            cc = CriticalCell(index=1, pitch=ep+tonic, time=et,
                              morse_index=1, critical_value=val)
        else:  # dim == 2
            fp, ft = coord[1], coord[2]
            cc = CriticalCell(index=2, pitch=fp+tonic, time=ft,
                              morse_index=2, critical_value=val)
        critical_cells.append(cc)
    
    # Compute handlebody decomposition
    sections = decompose_handlebody(critical_cells)
    
    return MorseComplex(
        critical_cells=critical_cells,
        v_paths=[],  # V-path computation omitted for brevity
        handlebody_decomposition=sections
    )

# Example usage
if __name__ == '__main__':
    mc = compose_mtc(n_pitches=12, n_ticks=64, tonic=60,
                     envelope='sonata', seed=42)
    print(f"Critical cells: {len(mc.critical_cells)}")
    print(f"Sections: {len(mc.handlebody_decomposition)}")
    for i, sec in enumerate(mc.handlebody_decomposition):
        print(f"  Section {i}: {len(sec)} critical cells")
```

## References

- Milnor, J. (1963). *Morse Theory*. Annals of Mathematics Studies 51. Princeton University Press.
- Forman, R. (1998). "Morse Theory for Cell Complexes." *Advances in Mathematics* 134(1): 90–145. doi:10.1006/aima.1997.1650.
- Forman, R. (2002). "A User's Guide to Discrete Morse Theory." *Séminaire Lotharingien de Combinatoire* 48, B48c.
- Edelsbrunner, H. & Harer, J. (2010). *Computational Topology: An Introduction*. American Mathematical Society.
- Bergomi, M. G. (2015). "Dynamical and Topological Tools for (Modern) Music Analysis." PhD thesis, Università degli Studi di Milano. doi:10.13130/BERGOMI-MATTIA-GIUSEPPE_PHD2015-12-10.
- Smale, S. (1961). "On gradient dynamical systems." *Annals of Mathematics* 74(1): 199–206.
- Mischaikow, K. & Nanda, V. (2013). "Morse Theory for Filtrations and Efficient Computation of Persistent Homology." *Discrete & Computational Geometry* 50(2): 330–353.

## Candidate Code Path

`rules/morse_theory.py` — as an abstract-layer method, it feeds `rules/subset_network.py` by producing a `MorseComplex` that gets converted to a `PatternNetwork` for concrete generators.