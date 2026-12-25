# Method 176 — Catastrophe Theory / Bifurcation Analysis Composition (CTBAC)

## Classification

| Property | Value |
|---|---|
| **Method ID** | 176 |
| **Paradigm** | Nature-Led |
| **Layer** | concrete |
| **Primary Elements** | Pitch, Rhythm, Harmony, Structure, Texture |
| **Tonal Gravity** | Strong (Bifurcation-defined: HOME = single minimum / stable branch inside cusp, LIFT = control drift to cusp boundary, TENSE = bistable region / near-fold critical slowing / catastrophe jump, TURN = hysteresis return loop crossing bifurcation set back) |
| **Metric Binding** | Continuous / Fluid (continuous potential surface; equilibrium trajectories; grid quantization optional) |
| **Memory Depth** | Macro / Form (control-parameter path across sections; catastrophe events = section seams; hysteresis period = reprise) |
| **Time Complexity** | $\mathcal{O}(N)$ (closed-form equilibrium via cubic root; bifurcation detection $\mathcal{O}(1)$ per step) |
| **Code Path** | `generators/catastrophe_bifurcation.py` |

## Extended Mathematical Description

### Thom's Elementary Catastrophes

René Thom's classification theorem (1972) states that for dynamical systems defined by a gradient flow $\dot{x} = -\nabla V(x)$ on a potential $V$, there are exactly seven "elementary catastrophes" for systems with up to 2 state variables and 4 control parameters. Each is a universal unfolding of a degenerate critical point (a germ), and each has a canonical normal form.

#### 1. Fold Catastrophe (Codimension 1)

$$V(x) = x^3 + ax$$

Equilibrium condition: $V'(x) = 3x^2 + a = 0 \implies x = \pm\sqrt{-a/3}$ for $a < 0$

Bifurcation set: $B = \{a = 0\}$ — the fold point where the minimum and maximum annihilate.

Music use: The fold models a **one-time irreversible transition**. As $a$ increases from negative through zero, the stable equilibrium disappears — the system must jump to a different branch (a cadential resolution or a section end). Used for binary form (A→B) where the jump is the formal seam.

#### 2. Cusp Catastrophe (Codimension 2) — PRIMARY WORKHORSE

$$V(x) = x^4 + ax^2 + bx$$

Equilibrium surface $M$: $V'(x) = 4x^3 + 2ax + b = 0$

Bifurcation set $B$: $\Delta = 8a^3 + 27b^2 = 0$ (discriminant of the cubic)

The bifurcation set is a cusp in the $(a,b)$ control plane:
- Outside the cusp ($a > 0$ or $a < 0$ but $8a^3 + 27b^2 > 0$): one real root (one equilibrium — monostable)
- Inside the cusp ($a < 0$ and $8a^3 + 27b^2 < 0$): three real roots (two stable minima separated by one unstable maximum — bistable)
- On the cusp ($8a^3 + 27b^2 = 0$): the fold curves where minima annihilate

**Hysteresis loop**: If $a$ sweeps negative → positive → negative while $b$ oscillates, the system follows one stable branch out, jumps at the fold, and returns on the other branch — the canonical ABA form with a tension arc.

#### 3. Swallowtail Catastrophe (Codimension 3)

$$V(x) = x^5 + ax^3 + bx^2 + cx$$

Bifurcation set: defined by the simultaneous vanishing of the discriminant of $V'(x) = 5x^4 + 3ax^2 + 2bx + c = 0$ and its derivative. The bifurcation set in $(a,b,c)$ space is a swallowtail-shaped surface.

Music use: Four critical points (two minima, two maxima) give four distinct stable states — models through-composed arcs with up to four climax/section regions.

#### 4. Butterfly Catastrophe (Codimension 4)

$$V(x) = x^6 + ax^4 + bx^3 + cx^2 + dx$$

The butterfly point $(a=b=c=d=0)$ is the organizing centre where three fold surfaces meet. The extra parameter $c$ controls the depth of the middle "pocket" (the indentation between the two outer minima).

Music use: Ternary ABA form with an optional development section. The middle indentation corresponds to the B section's depth; $c$ controls how deep the development goes. Three minima = three sections (A-B-A).

#### 5. Umbilic Catastrophes (Codimensions 3 and 4)

Two state variables $(x,y)$:

**Hyperbolic Umbilic** (codim 3):
$$V(x,y) = x^3 + y^3 + axy + bx + cy$$

**Elliptic Umbilic** (codim 3):
$$V(x,y) = x^3 - xy^2 + a(x^2+y^2) + bx + cy$$

**Parabolic Umbilic** (codim 4):
$$V(x,y) = x^2y + y^4 + ax^2 + by^2 + cx + dy$$

Music use: Two-state-variable catastrophes model **two-voice interactions** directly — $x$ = voice 1 pitch, $y$ = voice 2 pitch. The umbilic point is the organizing centre where the two voices interact nonlinearly.

### Implementation Sketch

```python
import numpy as np
from structures import MusicUnit, MusicEvent

class CuspCatastropheGenerator:
    """Generate musical events from the cusp catastrophe potential."""
    
    def __init__(self, a_schedule, b_schedule, section_lengths, 
                 pitch_range=(48, 84), scale_degrees=None):
        """
        a_schedule: list of (a, db/dt) per section — harmonic tension
        b_schedule: list of (b_start, b_end) per section — rhythmic density drift
        section_lengths: list of bar counts per section
        """
        self.a = a_schedule
        self.b = b_schedule
        self.section_lengths = section_lengths
        self.pitch_range = pitch_range
        self.scale_degrees = scale_degrees or [0, 2, 4, 5, 7, 9, 11]  # major by default
        
    def equilibrium(self, a, b, branch=0):
        """Find the real root of 4x^3 + 2ax + b = 0 on given branch."""
        # Use Cardano's formula for the cubic
        p = 2 * a / 4  # = a/2
        q = b / 4
        disc = (q/2)**2 + (p/3)**3  # discriminant of reduced cubic
        
        if disc > 0:
            # One real root
            u = np.cbrt(-q/2 + np.sqrt(disc))
            v = np.cbrt(-q/2 - np.sqrt(disc))
            return u + v
        elif disc < 0:
            # Three real roots — select by branch
            r = np.sqrt(-(p/3)**3)
            theta = np.arccos(-q / (2 * r))
            roots = [
                2 * np.cbrt(r) * np.cos(theta / 3),
                2 * np.cbrt(r) * np.cos((theta + 2*np.pi) / 3),
                2 * np.cbrt(r) * np.cos((theta + 4*np.pi) / 3)
            ]
            # Sort: roots[0] < roots[1] < roots[2]
            roots.sort()
            # Branch 0 = lower stable, branch 1 = upper stable, branch 2 = unstable
            return roots[branch] if branch < 2 else roots[2]
        else:
            # disc == 0: on the fold
            return -np.cbrt(4 * q) if branch == 0 else np.cbrt(4 * q)
    
    def bifurcation_crossing(self, a_prev, b_prev, a_curr, b_curr):
        """Check if control path crossed the bifurcation set."""
        def delta(a, b):
            return 8 * a**3 + 27 * b**2
        d_prev = delta(a_prev, b_prev)
        d_curr = delta(a_curr, b_curr)
        # Crossing occurs when sign changes OR a crosses from <0 to >0 inside cusp
        return (d_prev * d_curr < 0) or (a_prev < 0 and a_curr >= 0 and d_prev < 0)
    
    def generate(self, tick_res=480, beats_per_bar=4):
        """Generate MusicUnit for each voice-section cell."""
        units = []
        current_branch = 0  # start on lower branch (HOME)
        a_prev = self.a[0]
        b_prev = self.b[0][0]
        
        for s, ((a_s, db_dt), (b_start, b_end), bars) in enumerate(
            zip(self.a, self.b, self.section_lengths)):
            
            section_ticks = bars * beats_per_bar * tick_res
            n_steps = int(section_ticks / tick_res)  # one sample per beat
            events = []
            
            for step in range(n_steps):
                t = step / n_steps
                a = a_s
                b = b_start + t * (b_end - b_start)
                
                # Check bifurcation crossing
                if self.bifurcation_crossing(a_prev, b_prev, a, b):
                    # Catastrophic jump: switch branch
                    current_branch = 1 - current_branch
                    # Insert a dramatic leap/rest
                
                x = self.equilibrium(a, b, current_branch)
                
                # Map x to pitch (normalize to [0,1], then scale)
                x_norm = (x + 2) / 4  # normalize for typical x range [-2, 2]
                x_norm = np.clip(x_norm, 0, 1)
                pitch_idx = int(x_norm * (len(self.scale_degrees) - 1))
                pitch = self.pitch_range[0] + self.scale_degrees[pitch_idx % 12]
                
                # Duration from |dx/dt| (critical slowing down near fold)
                dx_dt = abs((x - self.equilibrium(a, b_prev, current_branch)) / max(t, 0.01))
                duration_ticks = max(int(tick_res * np.exp(-dx_dt * 2)), tick_res // 4)
                
                # Velocity from Hessian V'' = 12x^2 + 2a (stiffness)
                hessian = 12 * x**2 + 2 * a
                velocity = int(np.clip(40 + hessian * 5, 20, 127))
                
                events.append(MusicEvent(
                    pitch=int(pitch),
                    start_tick=step * tick_res,
                    end_tick=step * tick_res + duration_ticks,
                    volume=velocity
                ))
                
                a_prev, b_prev = a, b
            
            units.append(MusicUnit(events))
        
        return units
```

### References

- Thom, R. (1972). *Structural Stability and Morphogenesis: An Outline of a General Theory of Models*. Reading, MA: Addison-Wesley.
- Zeeman, E. C. (1977). *Catastrophe Theory: Selected Papers 1972–1977*. Reading, MA: Addison-Wesley.
- Kosona, F. & Hadjileontiadis, L. (2011). "Catastrophe Theory: An Enhanced Structural and Ontological Space in Music Composition." In *Mathematics and Computation in Music* (MCM 2011, LNCS 6726), pp. 358–361. Springer.
- Poston, T. & Stewart, I. (1978). *Catastrophe Theory and Its Applications*. London: Pitman.
- Georgescu, C. & Georgescu, M. (1990). "A system approach to music." *Revue Roumaine des Sciences Techniques, Série Électrotechnique et Énergétique* 35(1), 121–132.
- Arnol'd, V. I. (1992). *Catastrophe Theory*, 3rd ed. Berlin: Springer-Verlag.
- Gilmore, R. (1981). *Catastrophe Theory for Scientists and Engineers*. New York: Wiley.