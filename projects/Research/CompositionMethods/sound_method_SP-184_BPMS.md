# Sound Production Method SP-184 — Brass Physical Modeling Synthesis (BPMS)

**Layer:** absolute (sound production — Synthesis Engines)
**Candidate code path:** `sound/synthesis/brass_physical.py`
**Acronym:** BPMS — Brass Physical Modeling Synthesis

## Overview

Brass Physical Modeling Synthesis (BPMS) models the sound production mechanism of lip-reed brass instruments (trumpet, trombone, French horn, tuba, cornet, flugelhorn) as a coupled nonlinear oscillator–waveguide system. The player's lips vibrate as a relaxation oscillator (a second-order mass-spring-damper system) under steady mouth pressure, and the instrument bore shapes the acoustic spectrum via its resonant modes. The nonlinear Bernoulli flow through the lip aperture provides the essential nonlinearity that sustains oscillation.

BPMS is the brass-specific application of the McIntyre–Schumacher–Woodhouse (1983) source-filter decomposition, first implemented in waveguide form by Cook (1991). It is the brass counterpart to SP-023 (single-reed woodwind waveguide) and SP-024 (bowed string waveguide), completing the set of sustained-tone physical models in the Musicom synthesis engine.

## Architecture

```
Mouth Pressure p_m (DC) ─────┐
                              ▼
┌─────────────────────────────────┐
│  Lip-Reed Oscillator             │
│  m·ẍ + r·ẋ + k·x = A_l·(p_m-p_b) │  ← second-order mass-spring-damper
│  Lip aperture: A_lip = α·max(x,0)│
└───────────┬─────────────────────┘
            │ A_lip(t), p_b(t)
            ▼
┌─────────────────────────────────┐
│  Bernoulli Flow Coupling         │
│  U = A_lip·√(2|Δp|/ρ)·sgn(Δp)   │  ← nonlinear pressure-flow relation
│  p_b = p⁺ + p⁻, U = (p⁺-p⁻)/Z₀  │  ← wave variable transformation
└───────────┬─────────────────────┘
            │ p⁻ (outgoing wave)
            ▼
┌─────────────────────────────────┐
│  Digital Waveguide Bore          │
│  Bidirectional delay line (L/c)  │  ← cylindrical/conical bore
│  Bell-end reflection filter      │  ← R_bell(f) ≈ low-shelf
│  Bore loss filter (lumped)       │  ← H_loss(z) = g·(1-a)/(1-a·z⁻¹)
│  Valve/slide length modulation   │  ← crossfaded delay change
└───────────┬─────────────────────┘
            │ p_out = p⁺_bell + p⁻_bell
            ▼
      Audio Output
```

## Source

[1] Cook, P. R. (1991). "A Meta-Wind-Instrument Physical Model." *Ph.D. Thesis, Stanford University / CCRMA*.

[2] Cook, P. R. (1992). "A Meta-Wind-Instrument Physical Model and a Meta-Controller for Real-Time Performance." *Proceedings of the 1992 ICMC*, San Jose, pp. 273–276.

[3] McIntyre, M. E., Schumacher, R. T., & Woodhouse, J. (1983). "On the oscillations of musical instruments." *JASA* 74(5), 1325–1345.

[4] Smith, J. O. (2010). *Physical Audio Signal Processing*. W3K Publishing.

[5] Lopes, N. & Hélie, T. (2016). "Port-Hamiltonian modeling of the lip-reed mechanism in brass instruments." *DAFx-16*, Brno.

[6] Bilbao, S. & Chick, J. (2013). "Finite difference time domain simulation of the brass instrument bore." *DAFx-13*, Maynooth.

[7] Harrison, R. L., Bilbao, S., Perry, J., & Wishart, T. (2015). "An Environment for Physical Modeling of Articulated Brass Instruments." *CMJ* 39(5), 80–95.

## Technical Mechanics

### 1. Lip-Reed Dynamics

The lip is modeled as a single-degree-of-freedom damped harmonic oscillator (Cook 1991):

$$m \ddot{x}(t) + r \dot{x}(t) + k x(t) = A_l \cdot (p_m - p_b(t))$$

**Parameters:**
- $x(t)$: lip displacement (positive = open), meters
- $m$: effective lip mass, kg (≈ $10^{-3}$ kg)
- $r$: lip damping coefficient, N·s/m (≈ 0.1–0.5 N·s/m)
- $k$: lip stiffness, N/m (≈ 100–1000 N/m, controlled by embouchure)
- $A_l$: effective lip area acted on by pressure, m² (≈ $10^{-4}$ m²)
- $p_m$: steady mouth pressure, Pa (≈ 1000–10000 Pa)
- $p_b(t)$: bore pressure at mouthpiece, Pa

**Lip resonance frequency and Q:**

$$f_{\text{lip}} = \frac{1}{2\pi} \sqrt{\frac{k}{m}}, \qquad Q_{\text{lip}} = \frac{\sqrt{km}}{r}$$

For oscillation, $f_{\text{lip}}$ must be close to a bore resonance. The player adjusts $k$ (lip tension) to match.

**Discrete-time update** (semi-implicit Euler, $n$ = sample index):

$$x[n+1] = \frac{2m x[n] + (\frac{r}{f_s} - m) x[n-1] + \frac{F_d[n]}{f_s^2}}{m + \frac{r}{f_s}}$$

$$F_d[n] = A_l \cdot (p_m - p_b[n])$$

**Lip aperture area:**

$$A_{\text{lip}}(t) = \begin{cases}
\alpha \cdot x(t) & \text{if } x(t) > 0 \\
0 & \text{if } x(t) \leq 0
\end{cases}$$

where $\alpha$ ≈ 0.1–1.0 is the aperture geometry constant.

### 2. Bernoulli Flow

The quasi-steady Bernoulli equation governs the volume flow through the lip aperture:

$$U(t) = A_{\text{lip}}(t) \cdot \sqrt{\frac{2|\Delta p(t)|}{\rho}} \cdot \text{sgn}(\Delta p(t))$$

where $\Delta p(t) = p_m - p_b(t)$, $\rho \approx 1.2$ kg/m³.

**Wave variable transformation** (characteristic impedance $Z_0 = \rho c / A_{\text{bore}}$):

$$p_b(t) = p^+(t) + p^-(t), \quad U(t) = \frac{p^+(t) - p^-(t)}{Z_0}$$

**MSW reflection function** (implicit equation for $p^-$ given $p^+$):

$$p^-(t) = p^+(t) - Z_0 \cdot A_{\text{lip}}(t) \cdot \sqrt{\frac{2|p_m - p^+(t) - p^-(t)|}{\rho}} \cdot \text{sgn}(p_m - p^+(t) - p^-(t))$$

**Newton-Raphson solve:** Let $F(p^-) = 0$ be the residual:

$$F(p^-) = p^- - p^+ + Z_0 \cdot A_{\text{lip}} \cdot \sqrt{\frac{2|p_m - p^+ - p^-|}{\rho}} \cdot \text{sgn}(p_m - p^+ - p^-)$$

$$F'(p^-) = 1 - \frac{Z_0 \cdot A_{\text{lip}}}{\sqrt{2\rho |p_m - p^+ - p^-|}}$$

Iterate $p^-_{k+1} = p^-_k - F(p^-_k) / F'(p^-_k)$ until $|F| < \epsilon$ (2–3 iterations).

### 3. Digital Waveguide Bore

**Delay line** (cylindrical bore of length $L$):

$$D = \text{round}(f_s \cdot L / c), \quad c \approx 343 \text{ m/s at 20°C}$$

**Bell-end reflection** (open pipe):

$$R_{\text{bell}}(f) = -\frac{Z_{\text{rad}}(f) - Z_0}{Z_{\text{rad}}(f) + Z_0}$$

Approximated as a first-order low-shelf filter with DC gain ≈ +1 (closed-pipe reflection at very low frequencies) and high-frequency gain → -1 (open-end sign inversion).

**Bore loss filter** (lumped at one point, Smith 1992):

$$H_{\text{loss}}(z) = g \cdot \frac{1 - a}{1 - a z^{-1}}$$

where $g \approx 0.999$–$0.9995$ (overall loss), $a \approx 0.75$–$0.95$ (frequency-dependent loss increase).

**Conical bore** (horn, cornetto): Segmented into piecewise-constant cross-section cylinders with scattering junctions at area changes:

$$p^+_{j+1} = \frac{2A_j}{A_j + A_{j+1}} p^+_j + \frac{A_{j+1} - A_j}{A_j + A_{j+1}} p^-_{j+1}$$

$$p^-_j = \frac{2A_{j+1}}{A_j + A_{j+1}} p^-_{j+1} + \frac{A_j - A_{j+1}}{A_j + A_{j+1}} p^+_j$$

### 4. Sample Loop

Per sample $n$:

1. Read incoming wave $p^+[n]$ from bore delay line
2. Compute lip displacement $x[n]$ from mass-spring update (Eq. 3)
3. Compute aperture area $A_{\text{lip}}[n] = \max(\alpha \cdot x[n], 0)$
4. Solve MSW reflection for $p^-[n]$ (Newton-Raphson, 2–3 iterations)
5. Write $p^-[n]$ into bore delay line
6. Advance bore delay line by 1 sample
7. Read bell-end output $p_{\text{out}}[n] = p^+_{\text{bell}}[n] + p^-_{\text{bell}}[n]$
8. Apply bell-end reflection: $p^+_{\text{bell}}[n] = R_{\text{bell}} * p^-_{\text{bell}}[n]$
9. Output $p_{\text{out}}[n]$ as audio

**Complexity:** $O(1)$ per sample per voice (circular buffer delay line + 3 NR iterations).

### 5. Valve/Slide Model

**Valved instrument** (trumpet, horn, tuba): $L_{\text{eff}} = L_{\text{main}} + \sum_{v=1}^V \delta_v \cdot L_{\text{valve},v}$

**Slide instrument** (trombone): $L_{\text{eff}}(t) = L_{\text{min}} + \ell(t)$

Delay line length changes are cross-faded over $N_{\text{fade}} \approx 64$ samples to prevent clicks.

## Python/NumPy Implementation Sketch

```python
import numpy as np

class BrassPhysicalModel:
    """Lip-reed brass physical model: waveguide bore + mass-spring lip."""

    def __init__(self, fs=44100, bore_length=1.4, bore_radius=0.0065,
                 lip_mass=1e-3, lip_damping=0.2, lip_stiffness=500.0,
                 lip_area=1e-4, aperture_alpha=0.5):
        self.fs = fs
        self.c = 343.0
        self.rho = 1.2
        self.Z0 = self.rho * self.c / (np.pi * bore_radius**2)

        # Lip parameters
        self.m = lip_mass
        self.r = lip_damping
        self.k = lip_stiffness
        self.A_l = lip_area
        self.alpha = aperture_alpha

        # Bore delay line
        self.D = int(round(fs * bore_length / self.c))
        self.delay_p = np.zeros(self.D + 1)  # p+ delay line
        self.delay_m = np.zeros(self.D + 1)  # p- delay line
        self.idx = 0  # circular buffer index

        # Lip state
        self.x_n = 0.0   # x[n]
        self.x_n1 = 0.0  # x[n-1]

        # Loss filter state
        self.g = 0.9993
        self.a = 0.85
        self.loss_state = 0.0

    def set_mouth_pressure(self, p_m):
        self.p_m = p_m

    def set_lip_tension(self, k_new):
        self.k = k_new

    def set_bore_length(self, L_new):
        new_D = int(round(self.fs * L_new / self.c))
        if new_D != self.D:
            # Crossfade delay line (simplified: reset)
            self.D = new_D
            self.delay_p = np.zeros(self.D + 1)
            self.delay_m = np.zeros(self.D + 1)

    def render_note(self, duration_s, p_m, k, lip_tension_curve=None,
                    pressure_curve=None):
        """Render one note with given mouth pressure and lip tension."""
        N = int(duration_s * self.fs)
        output = np.zeros(N)

        self.p_m = p_m
        self.k = k
        self.x_n = 1e-8  # seed oscillation
        self.x_n1 = 0.0

        for n in range(N):
            if pressure_curve is not None:
                self.p_m = p_m * pressure_curve[n]
            if lip_tension_curve is not None:
                self.k = k * lip_tension_curve[n]

            # 1. Read incoming bore wave
            p_plus = self.delay_p[self.idx]

            # 2. Lip mass-spring update
            F_d = self.A_l * (self.p_m - (p_plus + self._get_pm()))
            denom = self.m + self.r / self.fs
            x_new = (2 * self.m * self.x_n
                     + (self.r / self.fs - self.m) * self.x_n1
                     + F_d / self.fs**2) / denom
            self.x_n1 = self.x_n
            self.x_n = x_new

            # 3. Lip aperture
            A_lip = self.alpha * max(self.x_n, 0.0)

            # 4. Solve MSW reflection (Newton-Raphson)
            p_minus = self._solve_msw(p_plus, A_lip)

            # 5. Write outgoing wave
            self.delay_m[(self.idx + self.D) % (self.D + 1)] = p_minus

            # 6. Read bell-end output
            p_bell_plus = self.delay_p[(self.idx + self.D) % (self.D + 1)]
            p_bell_minus = self.delay_m[self.idx]
            p_out = p_bell_plus + p_bell_minus

            # 7. Bell reflection (simplified: -1 with loss)
            reflected = -0.995 * p_bell_minus
            self.delay_p[(self.idx + self.D) % (self.D + 1)] = reflected

            # 8. Advance buffer
            self.idx = (self.idx + 1) % (self.D + 1)

            # 9. Output
            output[n] = p_out

        return output

    def _get_pm(self):
        """Get current p- from delay line."""
        return self.delay_m[(self.idx + self.D) % (self.D + 1)]

    def _solve_msw(self, p_plus, A_lip, tol=1e-10, max_iter=5):
        """Newton-Raphson solve of MSW reflection function."""
        p_minus = 0.0  # initial guess
        for _ in range(max_iter):
            dp = self.p_m - p_plus - p_minus
            if A_lip <= 0 or abs(dp) < 1e-12:
                return p_plus  # lips closed: perfect reflection
            sqrt_term = np.sqrt(2.0 * abs(dp) / self.rho)
            F = p_minus - p_plus + self.Z0 * A_lip * sqrt_term * np.sign(dp)
            if abs(F) < tol:
                break
            dF = 1.0 - self.Z0 * A_lip / (np.sqrt(2.0 * self.rho * abs(dp)))
            if abs(dF) < 1e-12:
                break
            p_minus -= F / dF
        return p_minus
```

## Musical Elements Framework

| Element | BPMS Mapping |
|---------|-------------|
| **PITCH** | Bore resonance frequencies $f_n = n \cdot c / (2L_{\text{eff}})$. Player selects register via lip tension $k$. Pitch bend via continuous $k$ or slide position $\ell(t)$. |
| **RHYTHM** | Note onsets/offsets via mouth pressure envelope $p_m(t)$. Tongue articulation = rapid $p_m$ rise. Legato = smooth $p_m$ transition between notes. |
| **HARMONY** | Monophonic per voice. Harmony emerges from multi-voice brass section in UnitMatrix. Each instrument plays one note of the chord. |
| **STRUCTURE** | Section = instrument config (valves, register, dynamics). Section transitions = valve changes, slide glissandi, or breath pauses. Register break (2nd→3rd harmonic transition) = timbral contrast. |
| **TEXTURE** | Single-note texture controlled by $p_m$ (low = mellow, few harmonics; high = brassy, rich harmonics). Multi-voice texture = brass choir density. |

## UnitMatrix Integration

**Voices:** Each UnitMatrix voice = one brass instrument instance with independent parameters:
- `lip_mass`, `lip_tension`, `lip_damping` — lip dynamics
- `mouth_pressure` — dynamics and brightness
- `bore_length`, `bore_profile` — instrument type (trumpet/trombone/horn/tuba)

**Sections:** Each section specifies instrument type, valve/slide config, register range, dynamic level, and articulation type.

**Cell filling:** For each note event in a cell: configure BPMS instance, render waveform for note duration with articulation envelope, concatenate into cell buffer, apply zero-drift padding.

**Signal chain:** `BPMS → SP-006 humanization → SP-007 spectral masking EQ → SP-008 DRC → SP-009 reverb → SP-021 binaural`

## Pitfalls

1. **Distinction from SP-023 (single-reed)**: Outward-striking lip reed vs. inward-striking single reed. Opposite pressure-flow characteristic. Brass = quarter-wave resonator; woodwind = half-wave resonator.
2. **Distinction from SP-024 (bowed string)**: Bernoulli flow (normal stress) vs. friction (shear stress). Different physics, different control parameters.
3. **Oscillation startup**: Requires finite perturbation. Seed with small $x(0) = 10^{-8}$ or add noise burst.
4. **Aliasing from NR solve**: 3 iterations minimum, double precision.
5. **Brassiness threshold**: Shock formation at high $p_m$ requires separate nonlinear propagation model for pronounced effect.
6. **Parameter coupling**: $k$ and $p_m$ interact nonlinearly — pre-calibrate $(k, p_m)$ pairs per instrument.
7. **Single-mass limitation**: Misses vertical lip motion and asymmetry. Two-mass model (Lopes & Hélie 2016) at 2× cost for higher realism.
8. **Plane-wave assumption**: Valid below first transverse mode cutoff (≈ 4–6 kHz for brass). Above cutoff, higher modes not modeled.