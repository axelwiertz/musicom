# Method 158: Lotka-Volterra Predator-Prey Composition (LVPPC)

**Layer:** concrete · **Paradigm:** Nature-Led · **Elements:** Pitch, Rhythm, Harmony, Structure, Texture
**Feeds:** `generators/lotka_volterra.py`

---

## 1. One-line idea

Couple two nonlinear ODEs from ecology — prey (event density) and predator (harmonic tension) — and let their neutral cycles drive the entire musical tension-release arc, macro-form, and voice interaction through a competition matrix.

---

## 2. Mathematical Foundation

### 2.1 The classical two-species Lotka-Volterra system

The canonical predator-prey model (Lotka 1925; Volterra 1926) is a pair of first-order nonlinear ODEs:

$$
\frac{dx}{dt} = \alpha x - \beta x y
$$

$$
\frac{dy}{dt} = \delta x y - \gamma y
$$

where:
- $x(t)$ = prey population size (musical: event density / activity rate)
- $y(t)$ = predator population size (musical: harmonic tension / dissonance level)
- $\alpha$ = prey intrinsic growth rate (musical: baseline event generation)
- $\beta$ = predation rate (musical: tension build-up per active event)
- $\delta$ = predator growth efficiency (musical: tension amplification)
- $\gamma$ = predator death rate (musical: tension decay / relaxation)

All parameters are positive: $\alpha, \beta, \gamma, \delta > 0$.

### 2.2 Fixed points and stability

The system has two fixed points:

1. **Trivial**: $(x^*, y^*) = (0, 0)$ — a saddle point (unstable).
2. **Non-trivial**: $(x^*, y^*) = (\gamma/\delta,\; \alpha/\beta)$ — a **center**.

The Jacobian at the non-trivial fixed point is:

$$
J = \begin{pmatrix}
\alpha - \beta y^* & -\beta x^* \\
\delta y^* & \delta x^* - \gamma
\end{pmatrix}
= \begin{pmatrix}
0 & -\beta\gamma/\delta \\
\delta\alpha/\beta & 0
\end{pmatrix}
$$

Eigenvalues: $\lambda = \pm i\sqrt{\alpha\gamma}$ — purely imaginary, confirming **neutrally stable cycles**. The period of small oscillations:

$$
T = \frac{2\pi}{\sqrt{\alpha\gamma}}
$$

### 2.3 The conserved quantity (first integral)

$$
V = \delta x - \gamma\ln x + \beta y - \alpha\ln y
$$

Proof that $dV/dt = 0$:

$$
\frac{dV}{dt} = \delta\frac{dx}{dt} - \frac{\gamma}{x}\frac{dx}{dt} + \beta\frac{dy}{dt} - \frac{\alpha}{y}\frac{dy}{dt}
$$

Substituting $dx/dt$ and $dy/dt$:

$$
= \delta(\alpha x - \beta xy) - \frac{\gamma}{x}(\alpha x - \beta xy) + \beta(\delta xy - \gamma y) - \frac{\alpha}{y}(\delta xy - \gamma y)
$$

$$
= \delta\alpha x - \delta\beta xy - \gamma\alpha + \gamma\beta y + \beta\delta xy - \beta\gamma y - \alpha\delta x + \alpha\gamma
$$

$$
= (\delta\alpha x - \alpha\delta x) + (-\delta\beta xy + \beta\delta xy) + (\gamma\beta y - \beta\gamma y) + (-\gamma\alpha + \alpha\gamma) = 0
$$

This conserved quantity means every trajectory is a **closed contour** in $(x,y)$ phase space — the composition always returns to its starting tension-activity state, guaranteeing a closed musical form.

### 2.4 Linearization and phase portrait

For small deviations $(\xi, \eta) = (x - x^*, y - y^*)$ around the fixed point:

$$
\frac{d\xi}{dt} = -\frac{\beta\gamma}{\delta}\eta, \quad \frac{d\eta}{dt} = \frac{\delta\alpha}{\beta}\xi
$$

which gives the simple harmonic oscillator:

$$
\frac{d^2\xi}{dt^2} + \alpha\gamma\,\xi = 0
$$

with solution:

$$
\xi(t) = A\cos(\sqrt{\alpha\gamma}\,t + \phi), \quad \eta(t) = -\frac{\delta A}{\beta}\sqrt{\frac{\alpha}{\gamma}}\sin(\sqrt{\alpha\gamma}\,t + \phi)
$$

The amplitude $A$ is determined by the initial conditions $(x_0, y_0)$ via the conserved quantity $V$.

### 2.5 N-species competitive Lotka-Volterra model

For multi-voice composition, the generalized competitive LV model (May 1973):

$$
\frac{dN_i}{dt} = r_i N_i\left(1 - \sum_{j=1}^n \alpha_{ij} \frac{N_j}{K_i}\right)
$$

where:
- $N_i$ = density of voice $i$
- $r_i$ = intrinsic growth rate of voice $i$ (event generation speed)
- $K_i$ = carrying capacity of voice $i$ (maximum sustainable density)
- $\alpha_{ij}$ = competition coefficient (how voice $j$ inhibits voice $i$)
- $\alpha_{ii} = 1$ (self-limitation)

**Feasibility condition**: The system has a unique positive equilibrium $N^* = K\cdot A^{-1}\cdot\mathbf{1}$ where $A = [\alpha_{ij}]$ and $K = \text{diag}(K_i)$, provided $A$ is an M-matrix (all principal minors positive, off-diagonals non-positive).

**Local stability**: The equilibrium is locally stable if all eigenvalues of $D = \text{diag}(-r_i N_i^*/K_i) \cdot A$ have negative real parts. For symmetric $A$, stability is guaranteed if $A$ is positive definite.

**Dynamical regimes**:
- $A$ diagonal-dominant with $\alpha_{ij} > 0$: **competitive exclusion** — voices take turns, one dominates at a time
- $A$ with $\alpha_{ij} < 0$ for some pairs: **mutualism** — voices reinforce each other
- $A$ with mixed signs: **predator-prey cycles** in higher dimensions

### 2.6 Diffusively coupled LV pairs

An alternative multi-voice extension: each voice $i$ has its own prey-predator pair $(x_i, y_i)$ with diffusive coupling:

$$
\frac{dx_i}{dt} = \alpha_i x_i - \beta_i x_i y_i + \sum_j c_{ij}(x_j - x_i)
$$

$$
\frac{dy_i}{dt} = \delta_i x_i y_i - \gamma_i y_i + \sum_j d_{ij}(y_j - y_i)
$$

The coupling matrices $C = [c_{ij}]$ and $D = [d_{ij}]$ synchronize or desynchronize voices:
- $c_{ij}, d_{ij} > 0$: synchronizing (voices converge to same density/tension)
- $c_{ij}, d_{ij} < 0$: anti-synchronizing (voices diverge)
- Row sums zero ($\sum_j c_{ij} = 0$): conservation of total coupling

---

## 3. Musical Mapping

### 3.1 Core mapping

| Ecological Quantity | Musical Parameter | Interpretation |
|---|---|---|
| $x(t)$ prey | Event density | Notes per beat, onset frequency |
| $y(t)$ predator | Harmonic tension | Dissonance interval count, chromaticism |
| $dx/dt > 0$ | Accelerando | Increasing rhythmic activity |
| $dy/dt > 0$ | Crescendo tension | Chromatic accumulation, leading tones |
| $x(t)$ peak | Tutti / climax | Maximal density, full voicing |
| $y(t)$ peak | Harmonic crisis | Cluster chords, atonal density |
| $x(t) \to 0$ | Sparse texture | Rests, solo voice, silence |
| $y(t) \to 0$ | Resolution | Consonance, cadence, tonic return |
| $T = 2\pi/\sqrt{\alpha\gamma}$ | Phrase length | Period of tension-release cycle |
| $V$ conserved | Closed form | Guaranteed return to initial state |

### 3.2 HOME/LIFT/TENSE/TURN mapping

- **HOME** = $(x, y) \approx (x^*, y^*)$ — stable equilibrium near the fixed point; consonant, moderate activity
- **LIFT** = increasing $\alpha$, decreasing $\gamma$ — prey growth accelerates, activity booms
- **TENSE** = high $\beta$ (predation rate) — predator $y$ spikes, maximal dissonance
- **TURN** = collapse — set high $\gamma$ (predator death) and low $\alpha$ (prey growth), both populations crash back to HOME

### 3.3 Per-section parameter schedule

Each section $s$ of the UnitMatrix gets:

$$
\Theta_s = (\alpha_s, \beta_s, \gamma_s, \delta_s, x_0^{(s)}, y_0^{(s)})
$$

Integrated for the section's duration $D_s$ (in ticks). Section boundaries are seams where parameters change discontinuously, but the state $(x(t), y(t))$ is continuous across seams unless a hard reset is desired.

Macro-form as parameter schedule:

| Section | Role | $\alpha$ | $\beta$ | $\gamma$ | $\delta$ | Effect |
|---|---|---|---|---|---|---|
| Intro | HOME | low | low | high | low | Sparse, stable |
| Verse 1 | LIFT | medium | low | medium | medium | Building activity |
| Chorus 1 | TENSE | high | high | low | high | Dense, tense |
| Bridge | TURN | low | medium | high | low | Collapse, sparse |
| Verse 2 | LIFT | medium | low | medium | medium | Rebuild |
| Chorus 2 | TENSE | high | high | low | high | Max tension |
| Outro | HOME | low | low | high | low | Return to rest |

---

## 4. Algorithm and Implementation

### 4.1 Numerical integration (RK4)

For each section $s$ with duration $D_s$ ticks and integration step $h$:

```python
def lotka_volterra_step(x, y, alpha, beta, gamma, delta, h):
    """One RK4 step for the 2-species LV system."""
    def f(state):
        x, y = state
        dx = alpha * x - beta * x * y
        dy = delta * x * y - gamma * y
        return dx, dy

    k1x, k1y = f((x, y))
    k2x, k2y = f((x + 0.5*h*k1x, y + 0.5*h*k1y))
    k3x, k3y = f((x + 0.5*h*k2x, y + 0.5*h*k2y))
    k4x, k4y = f((x + h*k3x, y + h*k3y))

    x_new = x + (h/6.0) * (k1x + 2*k2x + 2*k3x + k4x)
    y_new = y + (h/6.0) * (k1y + 2*k2y + 2*k3y + k4y)

    # Clamp to avoid negative populations
    x_new = max(x_new, 1e-6)
    y_new = max(y_new, 1e-6)

    return x_new, y_new
```

### 4.2 N-species RK4

```python
def n_species_lv_step(N, r, K, A, h):
    """One RK4 step for N-species competitive LV."""
    n = len(N)

    def f(state):
        dN = np.zeros(n)
        for i in range(n):
            interaction = sum(A[i][j] * state[j] / K[i] for j in range(n))
            dN[i] = r[i] * state[i] * (1 - interaction)
        return dN

    k1 = f(N)
    k2 = f(N + 0.5*h*np.array(k1))
    k3 = f(N + 0.5*h*np.array(k2))
    k4 = f(N + h*np.array(k3))

    N_new = np.array(N) + (h/6.0) * (np.array(k1) + 2*np.array(k2) + 2*np.array(k3) + np.array(k4))
    return np.maximum(N_new, 1e-6).tolist()
```

### 4.3 Event generation from population state

```python
def state_to_events(x, y, scale_degrees, tick_position, tick_duration, max_events=8):
    """
    Convert (x, y) population state to a set of MusicEvents.

    Args:
        x: prey population (event density)
        y: predator population (harmonic tension)
        scale_degrees: list of (pitch, weight) tuples
        tick_position: current tick
        tick_duration: duration of this time step
        max_events: maximum events per step

    Returns:
        list of (pitch, velocity, duration) tuples
    """
    # Event count proportional to prey population
    n_events = min(int(x * max_events), max_events)

    # Velocity proportional to predator (tension)
    velocity = int(min(y * 64 + 32, 127))

    # Duration inversely proportional to density
    base_duration = tick_duration // max(n_events, 1)

    # Pitch: select from scale, with chromatic deviation proportional to y
    chromatic_prob = min(y / (y + 1.0), 0.5)  # cap at 50% chromatic
    events = []
    for i in range(n_events):
        if random.random() < chromatic_prob:
            # Chromatic deviation: pick outside scale
            pitch = random.choice(range(60, 84))
        else:
            # Diatonic: pick from weighted scale degrees
            pitch = weighted_choice(scale_degrees)

        vel = velocity + random.randint(-10, 10)
        vel = max(1, min(127, vel))
        dur = base_duration + random.randint(-base_duration//4, base_duration//4)
        dur = max(120, dur)

        events.append((pitch, vel, dur))

    return events
```

### 4.4 Parameter estimation

To design a phrase of length $L$ beats with $b$ bpm and $T$ ticks/beat:

1. Desired period: $T_{\text{phrase}} = L \cdot 60/b$ seconds
2. Set $\alpha\gamma \approx (2\pi/T_{\text{phrase}})^2$
3. Choose $\alpha = \gamma \approx 2\pi/T_{\text{phrase}}$ for balanced cycles
4. Set $\beta$ and $\delta$ to control amplitude: $x^* = \gamma/\delta$, $y^* = \alpha/\beta$
5. Set initial conditions $(x_0, y_0)$ to achieve desired amplitude via $V$ conservation

---

## 5. UnitMatrix Integration

### 5.1 Voices (rows)

**Option A: N-species competition** (recommended for 3+ voices)

Each voice $i$ is a species $N_i$ in the competitive LV model. The competition matrix $A = [\alpha_{ij}]$ encodes the interaction topology:

- **Lead** (voice 0): high $r_0$, moderate $K_0$, low $\alpha_{0j}$ (independent)
- **Harmony** (voice 1): moderate $r_1$, moderate $K_1$, moderate $\alpha_{1j}$ (responsive)
- **Bass** (voice 2): low $r_2$, high $K_2$, high $\alpha_{2j}$ (stable, competitive)
- **Percussion** (voice 3): uses separate 2-species LV pair for rhythm density only

**Option B: Coupled LV pairs** (recommended for 2 voices)

Each voice $i$ has its own $(x_i, y_i)$ with diffusive coupling $c_{ij}, d_{ij}$.

### 5.2 Sections (columns)

Each section $s$ gets parameter vector $\Theta_s$ and initial state $(x_0^{(s)}, y_0^{(s)})$. The LV system is integrated for $D_s$ ticks at sub-step $h = \text{TPB}/16$.

At each beat boundary:
1. Sample $(x(t), y(t))$ from the RK4 trajectory
2. Decode to events via `state_to_events()`
3. Place events in the UnitMatrix cell for voice $i$, section $s$

### 5.3 Fill procedure

```python
def fill_lvppc(composer, params):
    """
    params = {
        'sections': [
            {'alpha': a, 'beta': b, 'gamma': g, 'delta': d,
             'x0': x0, 'y0': y0, 'bars': n_bars},
            ...
        ],
        'voices': ['Lead', 'Harmony', 'Bass'],
        'scale': [...],
        'bpm': 120,
        'competition_matrix': [[1, 0.3, 0.1], [0.5, 1, 0.2], [0.3, 0.4, 1]],
        'carrying_capacities': [1.0, 0.8, 0.6],
        'growth_rates': [0.8, 0.5, 0.3],
    }
    """
    # ... integration and event generation ...
    pass
```

---

## 6. Extensions and Variations

### 6.1 Logistic damping

Add $- \epsilon x^2$ to the prey equation to convert neutral cycles to stable limit cycles:

$$
\frac{dx}{dt} = \alpha x - \beta xy - \epsilon x^2
$$

The equilibrium shifts to $x^* = \gamma/\delta$, $y^* = (\alpha - \epsilon x^*)/\beta$, and the eigenvalues gain a negative real part, making the limit cycle globally attractive.

### 6.2 Delay differential equation variant

Introduce gestation delay $\tau$ in the predator equation (Hutchinson's model):

$$
\frac{dy}{dt} = \delta x(t-\tau) y(t-\tau) - \gamma y(t)
$$

Delay can produce oscillations with longer periods and more complex dynamics (including chaos for large $\tau$).

### 6.3 Stochastic LV (demographic noise)

Add multiplicative noise to both equations (Itô SDE):

$$
dx = (\alpha x - \beta xy)dt + \sigma_x x \, dW_x
$$

$$
dy = (\delta xy - \gamma y)dt + \sigma_y y \, dW_y
$$

Noise adds micro-variation to the deterministic cycle, producing organic, non-repeating trajectories.

### 6.3 Three-species food chain

Extend to a three-level trophic chain (plant → herbivore → predator):

$$
\frac{dx}{dt} = \alpha x - \beta_1 xy
$$

$$
\frac{dy}{dt} = \delta_1 xy - \gamma_1 y - \beta_2 yz
$$

$$
\frac{dz}{dt} = \delta_2 yz - \gamma_2 z
$$

This can produce chaos for certain parameter ranges, giving the richest dynamics.

---

## 7. References

- Lotka, A. J. (1925). *Elements of Physical Biology*. Williams & Wilkins.
- Volterra, V. (1926). "Fluctuations in the abundance of a species considered mathematically." *Nature* 118, 558–560.
- May, R. M. (1973). *Stability and Complexity in Model Ecosystems*. Princeton University Press.
- Murray, J. D. (2002). *Mathematical Biology I: An Introduction* (3rd ed.). Springer.
- Fontana, F. (2012). "Interactive sound synthesis by the Lotka-Volterra population model." *XIX Colloquium on Musical Informatics*, Rome.
- Takeuchi, Y. (1996). *Global Dynamical Properties of Lotka-Volterra Systems*. World Scientific.
- Hofbauer, J. & Sigmund, K. (1998). *Evolutionary Games and Population Dynamics*. Cambridge University Press.