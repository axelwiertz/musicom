# Method 180: Spiral Array Center-of-Effect Composition (SACEC)

**ID**: 180
**Layer**: abstract
**Paradigm**: Rules-Based
**Acronym**: SACEC

## Classification

| Attribute | Value |
|-----------|-------|
| Primary Elements | Pitch, Harmony, Structure, Texture |
| Tonal Gravity | Strong (CEG-centroid-guided: HOME = key-spiral anchor region, LIFT = spiral traversal upward in fifths, TENSE = centroid displacement from target key, TURN = return to key-spiral anchor) |
| Metric Binding | Grid-Agnostic (abstract, tick-free; the spiral-array geometry is continuous; concrete instantiation is Grid-Locked) |
| Memory Depth | Meso / CEG Trajectory (per-section key-spiral waypoints; CEG real-time centroid tracking) |
| Time Complexity | $\mathcal{O}(N)$ per CEG step, $\mathcal{O}(N \cdot K)$ full composition |
| Code Path | `rules/spiral_array_ceg.py` → `rules/subset_network.py` |

## Source

[1] Chew, E. (2000). *Towards a Mathematical Model of Tonality*. PhD thesis, Massachusetts Institute of Technology. hdl:1721.1/9139.

[2] Chew, E. (2014). *Mathematical and Computational Modeling of Tonality: Theory and Applications*. International Series on Operations Research and Management Science, Vol. 204. Springer. ISBN 978-1-4614-9474-4.

[3] Herremans, D. & Chew, E. (2017). "MorpheuS: Generating Structured Music with Constrained Patterns and Tension." *IEEE Transactions on Affective Computing* 10(4): 510–523. doi:10.1109/TAFFC.2017.2737984.

[4] Chuan, C.-H. & Chew, E. (2005). "Polyphonic Audio Key Finding Using the Spiral Array CEG Algorithm." *IEEE ICME*, Amsterdam, 21–24. doi:10.1109/ICME.2005.1521350.

[5] Chew, E. & Chen, Y.-C. (2005). "Real-Time Pitch Spelling Using the Spiral Array." *Computer Music Journal* 29(2): 61–76. doi:10.1162/0148926054094378.

[6] Krumhansl, C. L. (1990). *Cognitive Foundations of Musical Pitch*. Oxford University Press.

## Layer

**abstract** — SACEC operates at the composition-plan layer: it designs tonally coherent pitch pools (key-constrained subsets of $\mathbb{Z}_{12}$), chord progressions (paths through chord-space points in the spiral array), and key-area trajectories (per-section key-spiral waypoints with CEG verification). It does NOT generate concrete pitch/rhythm events — those are filled by a downstream concrete generator (e.g., 001 Skeleton-First for form realization, or 012 Euclidean for rhythmic scaffolding). It feeds `rules/subset_network.py` (the abstract-layer PatternNetwork that chains into concrete generators).

## Description

**Spiral Array Center-of-Effect Composition (SACEC)** applies Elaine Chew's Spiral Array model (2000) — a 3D geometric representation of tonality with nested helices for pitch classes, chords, and keys — to design tonally coherent pitch pools, chord progressions, and key-area trajectories for the UnitMatrix. The model's key innovation is representing higher-level tonal structures as **convex combinations** (centers of effect) of lower-level components, so that distances in the model correspond to perceived tonal distances. The Center of Effect Generator (CEG) algorithm computes the real-time tonal centroid of a set of pitches, enabling closed-loop tonality verification during composition.

### Mathematical Foundation

**Pitch class helix** $P$: Each pitch class $k$ (where $k$ is the integer distance from C along the line of fifths: C=0, G=1, D=2, ..., F=-1, Bb=-2, ...) is represented as a point on a 3D helix:

$$P(k) = \begin{bmatrix} r\sin(k \cdot \pi/2) \\ r\cos(k \cdot \pi/2) \\ k \cdot h \end{bmatrix}$$

where $r$ is the spiral radius and $h$ is the vertical rise per pitch class. Neighbors along the helix are a perfect fifth apart ($\pi/2$ rotation); vertical neighbors are a major third apart.

**Major chord helix** $C_M$: A major chord rooted at pitch class $k$ is the convex combination of its three constituent pitches:

$$C_M(k) = w_1 \cdot P(k) + w_2 \cdot P(k+1) + w_3 \cdot P(k+4)$$

where $w_1 \ge w_2 \ge w_3 > 0$ and $\sum w_i = 1$. Default values: $w_1 = 0.5$, $w_2 = 0.3$, $w_3 = 0.2$.

**Minor chord helix** $C_m$: A minor chord rooted at pitch class $k$:

$$C_m(k) = u_1 \cdot P(k) + u_2 \cdot P(k+1) + u_3 \cdot P(k-3)$$

where $u_1 \ge u_2 \ge u_3 > 0$ and $\sum u_i = 1$. Default values: $u_1 = 0.5$, $u_2 = 0.3$, $u_3 = 0.2$.

**Major key helix** $T_M$: A major key is the center of effect of its I, IV, and V chords:

$$T_M(k) = \omega_1 \cdot C_M(k) + \omega_2 \cdot C_M(k+1) + \omega_3 \cdot C_M(k-1)$$

Default values: $\omega_1 = 0.5$, $\omega_2 = 0.3$, $\omega_3 = 0.2$.

**Center of Effect Generator (CEG)**: Given a multiset of pitch events $(p_1, p_2, \dots, p_N)$ with weights $a_i$:

$$CE = \frac{\sum_{i=1}^N a_i \cdot P(p_i)}{\sum_{i=1}^N a_i}$$

The distance $d(CE, T_K)$ from the CEG to a target key $T_K$ measures tonal coherence.

**Tension Model** (Herremans & Chew 2017): Harmonic tension between successive chords:

$$\tau(s_t, s_{t+1}) = \frac{\|C(s_t) - C(s_{t+1})\|}{d_\text{max}}$$

## Python Implementation Sketch

```python
import numpy as np

class SpiralArray:
    """Chew's Spiral Array model — geometric tonality representation."""

    def __init__(self, r: float = 1.0, h: float = 1.0):
        self.r = r  # spiral radius
        self.h = h  # vertical rise per pitch class

    def pitch(self, k: int) -> np.ndarray:
        """Pitch class k on the line of fifths → 3D coordinate."""
        return np.array([
            self.r * np.sin(k * np.pi / 2),
            self.r * np.cos(k * np.pi / 2),
            k * self.h
        ])

    def major_chord(self, k: int, w=(0.5, 0.3, 0.2)) -> np.ndarray:
        """Major chord rooted at pitch class k."""
        w1, w2, w3 = w
        return (w1 * self.pitch(k) + w2 * self.pitch(k + 1)
                + w3 * self.pitch(k + 4))

    def minor_chord(self, k: int, u=(0.5, 0.3, 0.2)) -> np.ndarray:
        """Minor chord rooted at pitch class k."""
        u1, u2, u3 = u
        return (u1 * self.pitch(k) + u2 * self.pitch(k + 1)
                + u3 * self.pitch(k - 3))

    def major_key(self, k: int, omega=(0.5, 0.3, 0.2)) -> np.ndarray:
        """Major key centered on pitch class k."""
        o1, o2, o3 = omega
        return (o1 * self.major_chord(k) + o2 * self.major_chord(k + 1)
                + o3 * self.major_chord(k - 1))

    def ceg(self, pitches: list[tuple[int, float]]) -> np.ndarray:
        """Center of Effect Generator.
        
        Args:
            pitches: list of (pitch_class, weight) pairs
        Returns:
            3D coordinate of the tonal centroid
        """
        total_weight = sum(w for _, w in pitches)
        if total_weight == 0:
            return np.zeros(3)
        return sum(w * self.pitch(pc) for pc, w in pitches) / total_weight

    def ceg_distance(self, pitches: list[tuple[int, float]],
                     key_center: np.ndarray) -> float:
        """Distance from CEG to target key center (tonal coherence)."""
        return np.linalg.norm(self.ceg(pitches) - key_center)


def compose_key_trajectory(
    spiral: SpiralArray,
    section_keys: list[int],
    chords_per_section: list[list[int]],
    tension_target: list[float] | None = None
) -> dict:
    """Design an abstract composition plan using the Spiral Array.
    
    Args:
        spiral: SpiralArray instance
        section_keys: key-spiral index per section [k_1, ..., k_S]
        chords_per_section: chord degree indices per section
        tension_target: optional target tension per section
    
    Returns:
        dict with per-section key centers, pitch pools, chord progressions,
        CEG distances, and tension trajectory
    """
    plan = {}
    plan['key_centers'] = [spiral.major_key(k) for k in section_keys]
    plan['pitch_pools'] = []
    plan['chord_sequences'] = []
    plan['ceg_distances'] = []
    plan['tension'] = []

    for s, (k, chord_degs) in enumerate(zip(section_keys, chords_per_section)):
        # Pitch pool: diatonic scale of key k
        # On the line of fifths, C major = {0, 2, 4, -1, 1, 3, 5}
        diatonic = {k + offset for offset in [0, 2, 4, -1, 1, 3, 5]}
        plan['pitch_pools'].append(diatonic)

        # Chord sequence for this section
        chords = []
        for deg in chord_degs:
            if deg >= 0:  # major chord
                chord = spiral.major_chord(k + deg)
            else:  # minor chord
                chord = spiral.minor_chord(k + deg)
            chords.append(chord)
        plan['chord_sequences'].append(chords)

        # CEG verification
        if chords:
            chord_pitches = []
            for deg in chord_degs:
                base = k + deg
                if deg >= 0:
                    chord_pitches.extend([base, base + 1, base + 4])
                else:
                    chord_pitches.extend([base, base + 1, base - 3])
            weighted = [(pc, 1.0) for pc in set(pc % 12 for pc in chord_pitches)]
            ceg_dist = spiral.ceg_distance(weighted, plan['key_centers'][s])
            plan['ceg_distances'].append(ceg_dist)

    # Tension trajectory between section key centers
    for s in range(len(section_keys) - 1):
        tension = np.linalg.norm(
            plan['key_centers'][s] - plan['key_centers'][s + 1])
        plan['tension'].append(tension)

    return plan
```

## Musical Elements Framework

### PITCH
Each pitch class has a unique 3D coordinate on the helix; distances between pitch coordinates correlate with perceived tonal distance (Krumhansl 1990). The pitch pool for each section is the diatonic set derived from the section's key-spiral waypoint $T(k_s)$. Non-diatonic pitches are represented by their spiral coordinates and their distance from the key center measures their "tension contribution." The CEG provides real-time pitch centroid tracking.

### RHYTHM
Rhythm is not intrinsic to the Spiral Array model. SACEC delegates rhythm to downstream concrete generators. The CEG operates over a time-weighted window: longer-duration pitches contribute more to the tonal centroid, so rhythmic weighting influences tonality perception indirectly.

### HARMONY
Harmony is SACEC's primary domain. The spiral array models chords as convex combinations of pitch coordinates, and keys as convex combinations of chord coordinates. The composition method designs chord progressions by walking paths through chord-space points:
- **HOME**: Stay near the tonic chord $C_M(k_s)$ within key center $T(k_s)$.
- **LIFT**: Move to dominant $C_M(k_s+1)$ or subdominant $C_M(k_s-1)$.
- **TENSE**: Move to chromatic chords farther from the key center.
- **TURN**: Return to tonic through a cadential progression.

The CEG verifies harmonic coherence in real time.

### STRUCTURE
Macro-form is the sequence of key-spiral waypoints $(k_1, k_2, \dots, k_S)$ across sections. The tension trajectory $\tau(s) = \|T(k_s) - T(k_{s+1})\|$ between successive key centers IS the formal tension arc:
- Exposition: $\tau$ small = HOME
- Development: $\tau$ large = LIFT/TENSE
- Recapitulation: $\tau \to 0$ = TURN

### TEXTURE
The CEG's spread (variance of pitch coordinates around the centroid) provides a texture metric. Tight cluster = homophonic texture. Wide spread = polyphonic texture.

## UnitMatrix Integration

### Voices (rows)
SACEC operates at the abstract layer and does not assign specific voices. It outputs per-section chord vocabulary and pitch pool; the concrete layer resolves these into per-voice pitch trajectories.

### Sections (columns)
Each section $s$ has:
- Key-spiral index $k_s$
- Key center $T(k_s)$ (3D coordinate)
- Pitch pool $P_s$ (diatonic set)
- Chord progression $(C_1, \dots, C_m)$
- CEG verification distance $d_s$
- Section duration (passed to concrete layer)

Section boundaries are key-change points.

### Cells (MusicUnit)
Each cell $(v, s)$ receives:
- The pitch pool $P_s$
- Section harmonic function
- Target chord at temporal position
- CEG-verified tonal centroid constraint

## Pitfalls

1. **Enharmonic equivalence not assumed**: The spiral array does NOT collapse enharmonic equivalents. Requires pitch spelling logic (Chew & Chen 2005).

2. **Key profile vs. spiral distance correlation**: Spiral array distances correlate with but are not identical to Krumhansl probe-tone profiles. Blend with K-K profile weighting for psychologically valid hierarchies.

3. **Weight sensitivity**: Convex weights significantly affect chord/key positions. Defaults reflect Western common-practice tonality; adjust for other styles.

4. **CEG window size**: Too short a window (< 2 chords) produces noisy centroids; too long (> 16 bars) blurs modulations. Use adaptive windowing.

5. **Abstract-to-concrete gap**: Downstream concrete generators must respect spiral-derived constraints. Implement CEG as real-time validation check.

6. **Distinction from 011 Voice-Leading Graph Search**: 011 operates on discrete Neo-Riemannian triadic graph. SACEC uses continuous 3D space modeling ALL levels (pitch, chord, key) with closed-loop CEG feedback.

7. **Distinction from 066 GTTM-HC**: GTTM-HC uses prolongational trees. SACEC uses geometric distances. Complementary: GTTM-HC for elaboration rules, SACEC for geometric verification.

8. **Distinction from 104 PSSC**: PSSC uses set-theoretic subset relations. SACEC uses continuous geometric space with CEG feedback.

9. **Distinction from 113 PCFSC**: PCFSC uses DFT over $\mathbb{Z}_{12}$. SACEC uses 3D spiral coordinates. PCFSC for symmetric spaces, SACEC for functional tonal spaces.

10. **Computational cost**: CEG is $\mathcal{O}(N)$ per step. Full plan for $S=8$, $M=16$, $N=48$ is ~6K operations — negligible.
