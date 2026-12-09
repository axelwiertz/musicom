# Method 160 — Self-Avoiding Walk Composition (SAWC)

## Overview

| Field | Value |
|-------|-------|
| **Method ID** | 160 |
| **Name** | Self-Avoiding Walk Composition |
| **Acronym** | SAWC |
| **Paradigm** | Stochastic |
| **Layer** | concrete |
| **Primary Elements** | Pitch, Rhythm, Harmony, Structure, Texture |
| **Tonal Gravity** | Weak (Lattice-boundary-guided) |
| **Metric Binding** | Grid-Locked / Continuous |
| **Memory Depth** | Local / Walk Length (full-history) |
| **Time Complexity** | $\mathcal{O}(N \cdot D)$ generation; $\mathcal{O}(N)$ amortized pivot |
| **Candidate Code Path** | `generators/self_avoiding_walk.py` |

## Mathematical Foundation

### Self-Avoiding Walk (SAW)

A self-avoiding walk of length $N$ on a lattice $L \subset \mathbb{Z}^2$ is a sequence of distinct sites $\omega_0, \omega_1, \ldots, \omega_N \in L$ such that $|\omega_{i+1} - \omega_i| = 1$ (nearest-neighbor adjacency) and $\omega_i \neq \omega_j$ for all $i \neq j$.

**Connective constant.** The number of $N$-step SAWs on the square lattice grows as:

$$c_N \sim \mu^N N^{\gamma-1}$$

where $\mu = \sqrt{2+\sqrt{2}} \approx 2.638$ (Nienhuis 1982) is the **connective constant** — the effective branching ratio — and $\gamma = 43/32 \approx 1.34375$.

**Flory exponent.** The root-mean-square end-to-end distance scales as:

$$R_N \sim N^{\nu}, \quad \nu = \frac{3}{4} \text{ (in 2D)}$$

This means the walk's spatial span grows faster than a simple random walk ($\nu = 1/2$) but slower than a straight line ($\nu = 1$).

### Lattice Topologies

| Lattice | Coordination $z$ | $\mu$ (approx) | Character |
|---------|:--:|:--:|---|
| Square $\mathbb{Z}^2$ | 4 | 2.638 | Balanced, default |
| Hexagonal (honeycomb) | 3 | 1.847 | Sparse, chant-like |
| Triangular | 6 | 4.150 | Dense, chromatic |
| Kagome | 4 | 2.560 | Hocket-like |
| Square + diagonals | 8 | 5.2 | Hyper-dense |

### Generation Algorithms

#### 1. Simple Sequential (backtracking)

```
def simple_saw(N, lattice):
    ω = [(0, 0)]  # start at origin
    visited = set(ω)
    for step in range(N):
        neighbors = lattice.neighbors(ω[-1])
        free = [n for n in neighbors if n not in visited]
        if not free:
            return None  # trapped — restart
        next_site = random.choice(free)
        ω.append(next_site)
        visited.add(next_site)
    return ω
```

Survival probability: $P(N) = c_N / (z \cdot D^N) \sim \mu^N / (z D^N)$. For square lattice, $P(100) \sim 10^{-22}$ — impractical beyond $N \approx 60$.

#### 2. Pivot Algorithm (Madras & Sokal 1988)

Efficient for $N$ up to $10^6$:

```
def pivot_saw(ω):
    k = random.randint(1, len(ω)-2)  # pivot site
    op = random.choice([ROT90, REFLECT, INVERT])
    ω_new = ω[:k+1] + [op(p - ω[k]) + ω[k] for p in ω[k+1:]]
    if not intersects(ω[:k+1], ω_new[k+1:]):
        return ω_new  # accept
    return ω  # reject, retry
```

$\mathcal{O}(1)$ amortized per pivot, $\mathcal{O}(N)$ to generate an independent sample.

#### 3. Loop-Erased Random Walk (LERW, Lawler 1980)

Generates uniformly random SAW between two fixed endpoints:

```
def lerw(start, target, lattice):
    ω = [start]
    while ω[-1] != target:
        step = random.choice(lattice.neighbors(ω[-1]))
        if step in ω:
            idx = ω.index(step)
            ω = ω[:idx+1]  # erase loop
        else:
            ω.append(step)
    return ω
```

Connects to Uniform Spanning Tree (UST) and Schramm–Loewner Evolution (SLE$_2$).

## Musical Parameter Mapping

### Pitch
The vertical lattice axis. Each row maps to a MIDI pitch class or scale degree.

$$p(i) = \omega_i^{(y)} \bmod 12 \quad \text{(chromatic)}$$

The Flory exponent $\nu = 3/4$ guarantees pitch range $\sim N^{3/4}$ — optimal balance of exploration and coherence.

### Rhythm
The horizontal axis is **directed** (time moves forward only). Inter-onset interval:

$$\Delta t_i = \omega_{i+1}^{(x)} - \omega_i^{(x)}$$

In the directed SAW (DSAW) model, $\Delta t_i \geq 1$ always. The DSAW connective constant $\mu_{\text{DSAW}} \approx 2.523$ and Flory exponent $\nu_{\text{DSAW}} = 1$ (ballistic in time).

### Harmony
With $V$ simultaneous walks on the same lattice (mutual avoidance):

$$H(t) = \{\omega_t^{(v)} \mid v = 1,\ldots,V\}$$

The chord at time $t$ is the set of pitch coordinates of all walks. Mutual avoidance guarantees no unisons.

### Structure
Three dials control macro-form:
1. **Lattice topology per section** (square → hexagonal → triangular)
2. **Boundary conditions** (absorbing → phrase cadence; reflecting → circling; periodic → ostinato)
3. **Walk reset** (continue = developing variation; reset = contrast)

### Texture
Controlled by number of simultaneous walks $V$, mutual avoidance, walk density, and generation algorithm (LERW = goal-oriented; pivot = wandering).

## Python Implementation Sketch

```python
import random
from structures import MusicEvent, UnitMatrix

class SelfAvoidingWalk:
    """Self-avoiding walk on a pitch-time lattice."""

    # Lattice directions (square)
    SQUARE = [(0, 1), (1, 0), (0, -1), (-1, 0)]

    # Lattice topologies
    TOPOLOGIES = {
        'square': {'dirs': [(0,1),(1,0),(0,-1),(-1,0)], 'mu': 2.638},
        'hexagonal': {'dirs': [(0,1),(1,0),(0,-1),(-1,0),(1,-1),(-1,1)],
                      'mu': 1.847},  # effective
        'triangular': {'dirs': [(0,1),(1,0),(0,-1),(-1,0),(1,1),(-1,-1)],
                       'mu': 4.150},
    }

    def __init__(self, lattice='square', pitch_range=(48, 84),
                 time_slots=64, directed=True):
        self.dirs = self.TOPOLOGIES[lattice]['dirs']
        self.mu = self.TOPOLOGIES[lattice]['mu']
        self.p_min, self.p_max = pitch_range
        self.time_slots = time_slots
        self.directed = directed  # time must increase

    def generate(self, n_steps, seed=None, start=None):
        """Generate a self-avoiding walk of n_steps."""
        if seed is not None:
            random.seed(seed)
        if start is None:
            start = (self.p_min + (self.p_max - self.p_min) // 2, 0)

        walk = [start]
        visited = {start}

        for _ in range(n_steps):
            x, y = walk[-1]
            free = []
            for dx, dy in self.dirs:
                nx, ny = x + dx, y + dy
                if self.directed and ny <= y:
                    continue  # time must increase
                if not (self.p_min <= nx <= self.p_max):
                    continue  # pitch out of range
                if not (0 <= ny < self.time_slots):
                    continue  # time out of range
                if (nx, ny) in visited:
                    continue  # self-avoidance
                free.append((nx, ny))

            if not free:
                return None  # trapped

            # Biased selection: prefer steps that maintain pitch range
            next_site = random.choice(free)
            walk.append(next_site)
            visited.add(next_site)

        return walk

    def pivot(self, walk):
        """Pivot move for efficient long-walk sampling."""
        if len(walk) < 3:
            return walk
        k = random.randint(1, len(walk) - 2)
        px, py = walk[k]

        # Random symmetry operation
        op = random.choice([
            lambda p: (px - (p[1] - py), py + (p[0] - px)),  # ROT90
            lambda p: (px + (p[1] - py), py - (p[0] - px)),  # ROT-90
            lambda p: (px - (p[0] - px), py + (p[1] - py)),  # REFLECT x
            lambda p: (px + (p[0] - px), py - (p[1] - py)),  # REFLECT y
        ])

        # Apply to subwalk
        prefix = walk[:k+1]
        suffix = [(op(p)[0], op(p)[1]) for p in walk[k+1:]]

        # Check no intersection
        prefix_set = set(prefix)
        for p in suffix:
            if p in prefix_set:
                return walk  # reject

        # Check bounds
        for p in suffix:
            if not (self.p_min <= p[0] <= self.p_max):
                return walk
            if not (0 <= p[1] < self.time_slots):
                return walk

        return prefix + suffix

    def walk_to_events(self, walk, ticks_per_slot=120, velocity=80):
        """Convert a SAW to MusicEvent list."""
        events = []
        for i, (pitch, time) in enumerate(walk):
            start_tick = time * ticks_per_slot
            # Duration: gap to next step, or 1 slot if last
            if i < len(walk) - 1:
                end_tick = walk[i+1][1] * ticks_per_slot
            else:
                end_tick = start_tick + ticks_per_slot
            if end_tick <= start_tick:
                end_tick = start_tick + ticks_per_slot

            # Velocity proportional to local entropy
            vel = velocity
            if i < len(walk) - 1:
                n_free = len(self._free_neighbors(walk, i))
                vel = min(127, max(40, velocity + 10 * (n_free - 2)))

            events.append(MusicEvent(
                pitch=int(pitch),
                volume=int(vel),
                start_tick=start_tick,
                end_tick=end_tick
            ))
        return events

    def _free_neighbors(self, walk, idx):
        """Count free neighbors at walk position idx."""
        x, y = walk[idx]
        free = []
        visited = set(walk[:idx+1])
        for dx, dy in self.dirs:
            nx, ny = x + dx, y + dy
            if (nx, ny) not in visited:
                free.append((nx, ny))
        return free
```

## UnitMatrix Integration

```python
from workflows.unitmatrix_composer import UnitMatrixComposer, create_note_unit

def fill_with_saw(composer, lattice='square', pitch_range=(48, 84),
                  ticks_per_slot=120, seeds=None):
    """Fill a UnitMatrixComposer with SAW-generated cells."""
    saw = SelfAvoidingWalk(lattice=lattice, pitch_range=pitch_range,
                           time_slots=composer.ticks_per_bar // ticks_per_slot)

    for v, voice in enumerate(composer.voices):
        for s, section in enumerate(composer.sections):
            n_steps = section.bars * composer.beats_per_bar * \
                      (composer.ticks_per_beat // ticks_per_slot)
            seed = (seeds or {}).get((v, s), v * 1000 + s)
            walk = saw.generate(n_steps, seed=seed)

            if walk is None:
                # If trapped, use pivot to extend
                walk = saw.generate(n_steps // 2, seed=seed)
                for _ in range(10):
                    walk = saw.pivot(walk)
                    if walk and len(walk) >= n_steps:
                        break
                if not walk or len(walk) < 2:
                    continue

            events = saw.walk_to_events(walk, ticks_per_slot)
            unit = composer._unit_from_events(
                events, section_len=section.bars * composer.ticks_per_bar)
            composer.set_unit(voice.name, section.name, unit)
```

## References

1. Madras, N. & Slade, G. (1996). *The Self-Avoiding Walk.* Birkhäuser.
2. Nienhuis, B. (1982). "Exact Critical Point and Critical Exponents of $O(n)$ Models in Two Dimensions." *Physical Review Letters* 49(15): 1062–1065.
3. Madras, N. & Sokal, A. D. (1988). "The pivot algorithm." *Journal of Statistical Physics* 50(1–2): 109–186.
4. Lawler, G. F. (1980). "A self-avoiding random walk." *Duke Mathematical Journal* 47(3): 655–693.
5. Hammersley, J. M. & Morton, K. W. (1954). "Poor Man's Monte Carlo." *Journal of the Royal Statistical Society B* 16(1): 23–38.
6. de Gennes, P.-G. (1972). "Exponents for the excluded volume problem." *Physics Letters A* 38(5): 339–340.
7. Slade, G. (2011). "The self-avoiding walk: A brief survey." arXiv:1104.1116.
8. Nierhaus, G. (2009). *Algorithmic Composition: Paradigms of Automated Music Generation.* Springer.
9. Lawler, G. F., Schramm, O. & Werner, W. (2004). "Conformal invariance of planar loop-erased random walks and uniform spanning trees." *Annals of Probability* 32(1B): 939–995.
