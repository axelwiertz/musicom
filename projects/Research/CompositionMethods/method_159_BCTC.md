# Bézier Curve Trajectory Composition (BCTC)

**Method ID:** 159  
**Layer:** concrete  
**Paradigm:** Rules-Based  
**Candidate code path:** `generators/bezier_trajectory.py`  
**References:** Battey (2004), Farin (2002), de Casteljau (1963)

---

## Overview

Bézier Curve Trajectory Composition (BCTC) generates pitch, rhythm, harmony, structure, and texture from parametric Bézier curves. The composer places control points that encode anchor pitches, ornamentation directions, rhythmic density targets, and harmonic waypoints. The de Casteljau algorithm evaluates the curve deterministically; curve subdivision provides hierarchical self-similar macro-form; parametric speed controls event density; multi-axis curves drive independent musical parameters simultaneously.

## Mathematical Foundation

### Bézier Curve

A degree-$n$ Bézier curve is defined by $n+1$ control points $\mathbf{P}_0, \mathbf{P}_1, \ldots, \mathbf{P}_n \in \mathbb{R}^d$:

$$
\mathbf{B}(t) = \sum_{i=0}^{n} \binom{n}{i} t^i (1-t)^{n-i} \mathbf{P}_i, \quad t \in [0,1]
$$

**Cubic Bézier (degree 3)** — the standard musical choice with four control points:

$$
\mathbf{B}(t) = (1-t)^3\mathbf{P}_0 + 3(1-t)^2 t \mathbf{P}_1 + 3(1-t) t^2 \mathbf{P}_2 + t^3 \mathbf{P}_3
$$

### De Casteljau's Algorithm

Recursive linear interpolation for stable evaluation:

$$
\mathbf{P}_i^{(r)} = (1-t) \mathbf{P}_i^{(r-1)} + t \mathbf{P}_{i+1}^{(r-1)}, \quad r = 1,\ldots,n,\; i = 0,\ldots,n-r
$$

with $\mathbf{P}_i^{(0)} = \mathbf{P}_i$. Then $\mathbf{B}(t) = \mathbf{P}_0^{(n)}$.

**Subdivision property:** De Casteljau's algorithm simultaneously splits the curve at parameter $t$ into two Bézier sub-curves with control points $\{\mathbf{P}_0^{(0)}, \mathbf{P}_0^{(1)}, \ldots, \mathbf{P}_0^{(n)}\}$ (left half) and $\{\mathbf{P}_0^{(n)}, \mathbf{P}_1^{(n-1)}, \ldots, \mathbf{P}_n^{(0)}\}$ (right half). This enables recursive self-similar form generation.

### Tangent (Velocity) and Curvature (Acceleration)

- **First derivative** (velocity/approach direction): $\mathbf{B}'(t) = n \sum_{i=0}^{n-1} B_{i,n-1}(t) (\mathbf{P}_{i+1} - \mathbf{P}_i)$
- **At endpoints**: $\mathbf{B}'(0) = n(\mathbf{P}_1 - \mathbf{P}_0)$, $\mathbf{B}'(1) = n(\mathbf{P}_n - \mathbf{P}_{n-1})$
- **Arc length**: $L(t) = \int_0^t |\mathbf{B}'(\tau)| d\tau$ — for equal-parametric-speed sampling

### Spline Continuity

- **$C^0$** (position continuity): $\mathbf{P}_3^{(k)} = \mathbf{P}_0^{(k+1)}$
- **$C^1$** (tangent continuity): $\mathbf{P}_3^{(k)} - \mathbf{P}_2^{(k)} = \mathbf{P}_1^{(k+1)} - \mathbf{P}_0^{(k+1)}$

## Musical Parameter Axes

Each Bézier segment operates in a $d$-dimensional space where axes are:

| Axis | Parameter | Control Point Meaning |
|------|-----------|----------------------|
| 0 | Pitch (MIDI) | P0=start pitch, P3=end pitch, P1/P2=ornamentation direction |
| 1 | Onset time (normalized) | P0=0, P3=1 (linear = even rhythm, clustered = accelerando) |
| 2 | Velocity (1-127) | P0=start dynamics, P3=end dynamics, P1/P2=dynamic envelope |
| 3 | Harmonic centroid (pc-space) | P0=start chord root, P3=target chord, P1/P2=passing harmony |
| 4 | Texture density (0 to V) | P0=start active voices, P3=end voices, P1/P2=textural arc |

## Python Implementation Sketch

```python
import numpy as np

def bernstein_poly(n, i, t):
    """Bernstein basis polynomial B_{i,n}(t)."""
    from scipy.special import comb
    return comb(n, i) * (t ** i) * ((1 - t) ** (n - i))

def bezier_curve(control_points, t):
    """Evaluate Bézier curve at parameter t using Bernstein form.
    
    Args:
        control_points: ndarray of shape (n+1, d) — control points
        t: float in [0, 1]
    Returns:
        ndarray of shape (d,) — point on curve
    """
    n = control_points.shape[0] - 1
    d = control_points.shape[1]
    point = np.zeros(d)
    for i in range(n + 1):
        point += bernstein_poly(n, i, t) * control_points[i]
    return point

def de_casteljau(control_points, t):
    """Evaluate Bézier curve using de Casteljau's algorithm.
    
    Args:
        control_points: ndarray of shape (n+1, d)
        t: float in [0, 1]
    Returns:
        point: ndarray of shape (d,)
        left_sub: control points of left sub-curve [0, t]
        right_sub: control points of right sub-curve [t, 1]
    """
    beta = control_points.copy()
    n = control_points.shape[0] - 1
    # Store the diagonal for subdivision
    left = [beta[0].copy()]
    for r in range(1, n + 1):
        for i in range(n - r + 1):
            beta[i] = (1 - t) * beta[i] + t * beta[i + 1]
        left.append(beta[0].copy())
    # left = [P0^{(0)}, P0^{(1)}, ..., P0^{(n)}]
    # right = [P0^{(n)}, P1^{(n-1)}, ..., Pn^{(0)}]
    right = [beta[0].copy()]
    for i in range(1, n + 1):
        right.append(control_points[i].copy())  # simplified; proper subdivision needs reverse
    # Proper right half: traverse diagonal the other way
    beta = control_points.copy()
    for r in range(1, n + 1):
        for i in range(n - r + 1):
            beta[i] = (1 - t) * beta[i] + t * beta[i + 1]
        if r <= n:
            right[n - r] = beta[r].copy()
    return beta[0], np.array(left), np.array(right)

def bezier_spline(segments, t_global, num_segments):
    """Evaluate a C^0 Bézier spline at global parameter t_global in [0, 1].
    
    Args:
        segments: list of ndarray, each shape (4, d) for cubic
        t_global: float in [0, 1] — position in the full piece
        num_segments: int — number of segments
    Returns:
        point on the spline
    """
    seg_idx = int(t_global * num_segments)
    seg_idx = min(seg_idx, num_segments - 1)
    t_local = (t_global * num_segments) - seg_idx
    return bezier_curve(segments[seg_idx], t_local)

def generate_cell(control_points, num_samples, scale_degrees=None):
    """Generate events from a cubic Bézier curve.
    
    Args:
        control_points: ndarray of shape (4, d) where d >= 2 (pitch, time)
        num_samples: int — number of events to generate
        scale_degrees: list of int, optional — MIDI notes for quantization
    Returns:
        pitches: list of int (MIDI)
        onsets: list of float (normalized 0-1 within section)
        velocities: list of int (0-127)
    """
    d = control_points.shape[1]
    pitches = []
    onsets = []
    velocities = []
    
    for k in range(num_samples):
        t = k / num_samples
        point = bezier_curve(control_points, t)
        
        # Axis 0: pitch (MIDI)
        pitch = point[0]
        if scale_degrees is not None:
            pitch = min(scale_degrees, key=lambda x: abs(x - pitch))
        pitch = int(round(pitch))
        
        # Axis 1: onset time (normalized)
        onset = point[1]
        
        # Axis 2: velocity (if available)
        vel = int(round(point[2])) if d > 2 else 100
        vel = max(1, min(127, vel))
        
        pitches.append(pitch)
        onsets.append(onset)
        velocities.append(vel)
    
    return pitches, onsets, velocities

# Example: C major antecedent phrase (C4 → E4 → G4)
# Control points: P0=C4(60), P1=E4(64), P2=G4(67), P3=G4(67)
cp_pitch = np.array([[60, 0, 100],  # P0: start on C4, onset=0, vel=100
                     [64, 0.3, 110], # P1: pull toward E4, slight accel, louder
                     [67, 0.7, 105], # P2: pull toward G4, slight ritard, softer
                     [67, 1.0, 90]]) # P3: end on G4, vel=90
pitches, onsets, vels = generate_cell(cp_pitch, 16)
```

## UnitMatrix Integration

**Voices:** Each voice $v$ has its own Bézier spline $\mathbf{B}^{(v)}(t)$. Voices are coupled at section seams where all $\mathbf{P}_3$ control points are constrained to form a specific chord.

**Sections:** Each section = one Bézier segment. Section length in ticks = $T_s = \Delta t_s \cdot T_{\text{total}}$.

**Cell filling:** Sample $N_s$ points per cell from the voice's segment, evaluate all axes, assemble into `MusicUnit` events.

## Relationship to Existing Methods

| Method | Key Difference from BCTC |
|--------|--------------------------|
| 040 Perlin Noise | Stochastic organic curves, no control point semantics |
| 043 Strange Attractor | Chaotic ODE trajectories, non-parametric |
| 048 RBMPD | Stochastic diffusion, Brownian motion |
| 053 Lévy Flight | Heavy-tailed random walk, not geometric |
| 061 Gaussian Process | Bayesian nonparametric interpolation |
| 122 Hilbert Curve | Space-filling, fixed grid walk |
| 145 Dyck Path | Ballot-constrained lattice paths |
| 137 Tropical Algebra | Max-plus event scheduling |

BCTC is the only method where control points have direct musical meaning (anchor, handle direction, tension overshoot) and the curve is a deterministic geometric interpolation.

## Pitfalls

1. **Non-trivial control point placement** — use scale-degree constraints
2. **$C^1$ limits harmonic freedom** — use $C^0$ for abrupt shifts
3. **Parametric speed vs rhythm** — use arc-length reparameterization
4. **Dimensionality explosion** — share curves across voices
5. **No built-in scale/chord enforcement** — post-quantize
6. **Event count variation** — fix $N_s$ globally
7. **Computational cost** — stick to degree 3

## References

Battey, B. (2004). "Bézier Spline Modeling of Pitch-Continuous Melodic Expression and Ornamentation." *Computer Music Journal* 28(4): 25–39. doi:10.1162/0148926042728377.

Farin, G. (2002). *Curves and Surfaces for CAGD: A Practical Guide.* 5th ed., Morgan Kaufmann. ISBN 978-1-55860-737-8.

de Casteljau, P. (1963). *Courbes à pôles.* Internal technical report, Citroën.

Piegl, L. & Tiller, W. (1997). *The NURBS Book.* 2nd ed., Springer. ISBN 978-3-540-61545-3.

Nierhaus, G. (2009). *Algorithmic Composition: Paradigms of Automated Music Generation.* Springer.
