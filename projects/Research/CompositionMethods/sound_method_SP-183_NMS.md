# Sound Production Method SP-183 — Nonlinear Modal Synthesis (NMS)

**Layer:** absolute (sound production — Synthesis Engines)
**Candidate code path:** `sound/synthesis/nonlinear_modal.py`

## Overview

Nonlinear Modal Synthesis (NMS) extends classical linear modal synthesis (SP-003) by modeling the nonlinear interactions that occur in real acoustic systems at large vibration amplitudes. While linear modal synthesis assumes independent, non-interacting modes whose responses superpose linearly, NMS captures three critical physical phenomena that produce the rich, evolving timbres of real instruments:

1. **Mode coupling** — energy transfers between modes, producing delayed tonal components and spectral enrichment (gong "shimmer," cymbal crash evolution)
2. **Tension modulation** (Kirchhoff-Carrier) — string stretching at large amplitudes increases effective tension, raising pitch momentarily; pitch then glides downward as energy decays
3. **Collision nonlinearity** — one-sided contact forces produce non-harmonic spectral content and energy-dependent brightness

## Architecture

```
Excitation (impulse/noise/burst)
       │
       ▼
┌─────────────────────────────┐
│  Linear Mode Bank (×N)      │  ← fixed frequencies ω_i, dampings α_i
│  [2nd-order IIR resonators]  │
└──────────┬──────────────────┘
           │
           ▼
┌─────────────────────────────┐
│  Coupling Matrix C_ij        │  ← energy transfer between modes
│  Poirot-Bilbao Filter Bank   │
└──────────┬──────────────────┘
           │
           ▼
┌─────────────────────────────┐
│  Tension Modulation β        │  ← frequency shift ∝ energy
│  Kirchhoff-Carrier Model     │
└──────────┬──────────────────┘
           │
           ▼
┌─────────────────────────────┐
│  Collision Nonlinearity      │  ← F = K[η]₊^α
│  Power-Law Contact Model     │
└──────────┬──────────────────┘
           │
           ▼
      Output audio
```

## Technical Mechanics

### 1. Linear Modal Backbone (Second-Order IIR Bank)

Each mode $i$ is a second-order resonator:

$$H_i(z) = \frac{g_i}{1 - 2R_i\cos(\theta_i)z^{-1} + R_i^2 z^{-2}}$$

where:
- $R_i = e^{-\alpha_i / f_s}$ — damping factor (decay time $\tau_i = 1/\alpha_i$)
- $\theta_i = 2\pi f_i / f_s$ — normalized resonant frequency
- $g_i$ — mode amplitude contribution

Linear superposition: $y_{\text{linear}}[n] = \sum_{i=1}^N (h_i * x)[n]$

### 2. Poirot-Bilbao Coupled Filter Model (2024)

Each mode's state is a complex phasor $z_i(n) = x_i(n) + jy_i(n)$ with instantaneous power $P_i(n) = |z_i(n)|^2 / 2$.

**Power update with coupling:**

$$P_i(n+1) = \big[P_i(n) + T_i(n)\big] \cdot e^{-2\alpha_i / f_s}$$

where the net power transferred into mode $i$ is:

$$T_i(n) = \sum_{j \neq i} C_{ij} \cdot \big(P_j(n) - P_i(n)\big)$$

**State update:**

$$z_i(n+1) = \begin{cases}
\sqrt{2 T_i(n)} \cdot Z_i + u_i(n) & \text{if } z_i(n) = 0 \\[4pt]
\sqrt{1 + \frac{2 T_i(n)}{|z_i(n)|^2}} \cdot Z_i \cdot z_i(n) + u_i(n) & \text{else}
\end{cases}$$

where $Z_i = e^{-\alpha_i/f_s} e^{j\omega_i/f_s}$ and $u_i(n)$ is external excitation.

**Energy conservation constraint:** $\sum_i C_{ij} = \sum_j C_{ij} = 0$

### 3. Tension Modulation (Kirchhoff-Carrier)

Time-varying frequency shift proportional to total modal energy:

$$f_i(n) = f_{0,i} \cdot \left(1 + \beta \cdot \sum_{j \in \text{string}} \frac{P_j(n)}{P_{\text{ref}}}\right)$$

$\beta \in [0.001, 0.05]$ controls modulation depth. Filter coefficients $\theta_i(n)$ updated per sample with phase-continuous interpolation.

### 4. Collision Nonlinearity (Power-Law Contact)

When displacement exceeds threshold:

$$F_{\text{collision}} = K \cdot [\eta]_{+}^{\alpha}$$

- $\eta = d(n) - d_{\text{threshold}}$ — penetration depth
- $K$ — contact stiffness
- $\alpha$ — nonlinear exponent (1.5 Hertzian, 2.0–3.5 piano felt)

Distributed to modes via mode shape: $u_i^{\text{collision}} = \phi_i(x_c) \cdot F_{\text{collision}}$

### 5. Von Kármán Plate Nonlinearity (Ducceschi & Touzé 2015)

$$\ddot{q}_i(t) + 2\alpha_i \dot{q}_i(t) + \omega_i^2 q_i(t) + \sum_{j,k,\ell} \Gamma_{ijk\ell} \, q_j(t) q_k(t) q_\ell(t) = f_i(t)$$

Offline-computed quartic coupling coefficients $\Gamma_{ijk\ell}$ enable real-time performance via energy quadratisation (SAV/IEQ methods, Bilbao et al. 2023).

## Python/NumPy Implementation Sketch

```python
import numpy as np
from scipy import signal

class NonlinearModalSynth:
    """Nonlinear Modal Synthesis engine with coupled filter bank."""

    def __init__(self, sample_rate=44100):
        self.fs = sample_rate
        self.modes = []         # list of dicts: f, alpha, g, state_x, state_y
        self.C = None           # coupling matrix (N x N)
        self.beta = 0.0         # tension modulation coefficient
        self.P_ref = 1.0        # reference power for tension normalization

    def add_mode(self, freq, decay_time, gain=1.0):
        """Add a linear mode: frequency (Hz), decay time (seconds), gain."""
        alpha = 1.0 / decay_time if decay_time > 0 else 0.0
        R = np.exp(-alpha / self.fs)
        theta = 2 * np.pi * freq / self.fs
        self.modes.append({
            'f0': freq, 'alpha': alpha, 'g': gain,
            'R': R, 'theta': theta,
            'x': 0.0, 'y': 0.0,       # state (complex phasor)
            'x_prev': 0.0, 'y_prev': 0.0,
        })

    def set_coupling_matrix(self, C, density=0.3, strength=0.05):
        """Set coupling matrix. Normalizes columns to sum to zero."""
        N = len(self.modes)
        if C is None:
            # Generate random sparse coupling
            C = np.random.randn(N, N) * strength
            mask = np.random.rand(N, N) < density
            C = C * mask
            np.fill_diagonal(C, 0.0)  # no self-coupling
            # Normalize columns to sum to zero (energy conservation)
            C = C - C.mean(axis=0, keepdims=True)
        self.C = C

    def set_tension_modulation(self, beta):
        """Set tension modulation coefficient beta."""
        self.beta = beta

    def process(self, excitation, collision_params=None):
        """Render N samples through the nonlinear modal bank.

        Args:
            excitation: (N,) array of excitation samples
            collision_params: dict with 'K', 'alpha', 'threshold', or None

        Returns:
            (N,) array of output audio samples
        """
        N = len(excitation)
        output = np.zeros(N)
        M = len(self.modes)

        for n in range(N):
            # --- Coupling step (Poirot-Bilbao) ---
            if self.C is not None:
                powers = np.array([(m['x']**2 + m['y']**2) / 2.0
                                   for m in self.modes])
                T = self.C @ powers  # net power transfer to each mode
            else:
                T = np.zeros(M)

            # --- Tension modulation ---
            if self.beta > 0 and M > 0:
                total_power = sum((m['x']**2 + m['y']**2) / 2.0
                                  for m in self.modes)
                freq_shift = 1.0 + self.beta * total_power / self.P_ref
            else:
                freq_shift = 1.0

            # --- Collision ---
            collision_force = 0.0
            if collision_params is not None:
                # Simplified: use sum of mode displacements as proxy
                displacement = sum(m['x'] for m in self.modes)
                eta = displacement - collision_params['threshold']
                if eta > 0:
                    collision_force = (collision_params['K']
                                       * eta ** collision_params['alpha'])

            # --- Update each mode ---
            sample = 0.0
            for i, m in enumerate(self.modes):
                # Apply coupling
                if np.abs(m['x']) > 1e-12 or np.abs(m['y']) > 1e-12:
                    pwr = m['x']**2 + m['y']**2
                    scale = np.sqrt(1.0 + 2.0 * T[i] / pwr)
                else:
                    scale = 0.0
                    if T[i] > 0:
                        scale = np.sqrt(2.0 * T[i])

                # Tension-modulated frequency
                theta = m['theta'] * freq_shift

                # Propagate phasor: z_new = scale * R * e^{j*theta} * z + excitation
                Z_real = m['R'] * np.cos(theta)
                Z_imag = m['R'] * np.sin(theta)

                x_old = m['x']
                y_old = m['y']

                m['x'] = scale * (Z_real * x_old - Z_imag * y_old) + excitation[n]
                m['y'] = scale * (Z_imag * x_old + Z_real * y_old)

                # Add collision force
                if collision_params is not None:
                    m['x'] += collision_force * 0.1  # simplified distribution

                sample += m['g'] * m['x']

            output[n] = sample

        return output

    def trigger_note(self, pitch_midi, velocity, duration_samples,
                     collision_params=None):
        """Render a single note.

        Args:
            pitch_midi: MIDI pitch (0-127)
            velocity: MIDI velocity (0-127)
            duration_samples: number of output samples
            collision_params: dict or None

        Returns:
            (duration_samples,) audio buffer
        """
        # Scale all mode frequencies by pitch factor
        pitch_factor = 2.0 ** ((pitch_midi - 69) / 12.0)
        for m in self.modes:
            m['theta'] = 2 * np.pi * m['f0'] * pitch_factor / self.fs
            m['x'] = 0.0
            m['y'] = 0.0

        # Excitation: impulse scaled by velocity
        excitation = np.zeros(duration_samples)
        excitation[0] = velocity / 127.0

        return self.process(excitation, collision_params)
```

## Musical Elements Framework

**PITCH**: Dynamic pitch trajectory — initial sharpening from tension modulation, followed by downward glide (bloom). Mode coupling generates delayed pitch components (gong shimmer). Collision can produce pitch glitches (fret buzz). Louder notes have more pitch deviation.

**RHYTHM**: Excitation triggers define onsets. Mode coupling creates delayed "echoes" as energy returns to audible band. Collision chattering creates rapid bursts. Energy cascade time constants set natural recovery rhythm.

**HARMONY**: Mode frequency ratios define harmonic character. Mode coupling creates sum/difference intermodulation frequencies (distributed ring modulation). Harmonic evolution from clear (onset) to complex (sustained) to inharmonic (decay).

**STRUCTURE**: Controlled by excitation envelope, coupling matrix schedule, collision threshold schedule, and tension modulation depth. Sections: A=linear (clear), B=moderate coupling (warm shimmer), C=full coupling+collision (chaotic), D=decay with decreasing coupling.

**TEXTURE**: Spans pure tones (single mode, no coupling) to dense evolving sound masses (all modes coupled). Coupling sparsity controls texture density. Collision adds rattling granular layer. Tension modulation adds frequency wobble (ensemble detuning effect). Texture inherently dynamic — evolves from onset through steady-state to decay.

## UnitMatrix Integration

- **Rows (Voices)**: Each voice is a distinct NMS instrument with its own mode set, coupling matrix, collision params, and tension coefficient. A "coupling bus" voice bridges voices for inter-voice energy transfer.

- **Columns (Sections)**: Each section specifies mode set, coupling matrix (interpolatable between sections for smooth morphs), collision params, tension coefficient, and excitation type.

- **Cells (MusicUnit)**: MusicEvent triggers (MIDI note-on). Velocity maps to excitation energy (higher → more nonlinearity). Pitch scales mode frequencies.

## Pitfalls

1. **Energy divergence** if coupling matrix not column-sum-zero normalized
2. **Computational cost**: $\mathcal{O}(N^2)$ to $\mathcal{O}(N^4)$ — use sparse coupling
3. **Distinct from SP-003** (linear modal): NMS adds coupling/collision/tension
4. **Distinct from SP-014** (waveguide mesh): NMS is modal-domain, not spatial
5. **Distinct from SP-099** (comb filter resonance): NMS uses IIR modes, not delay lines
6. **Collision chattering**: use hysteresis or lowpass on collision force
7. **Tension aliasing**: bandlimit modulation, use phase-continuous interpolation
8. **Parameter sensitivity**: use instrument presets, normalize parameters
9. **Real-time CPU**: coupled filter bank OK for $N \leq 30$; full von Kármán needs GPU or offline
10. **Excitation dependency**: NMS requires external excitation (impulse/noise/burst)

## References

[1] Smith, J. O. (2010). *Physical Audio Signal Processing*. W3K Publishing.
[2] Poirot, S., Bilbao, S., & Kronland-Martinet, R. (2024). "A simplified and controllable model of mode coupling." *EURASIP J. Audio Speech Music Process.*, 2024(38).
[3] Ducceschi, M. & Touzé, C. (2015). "Modal approach for nonlinear vibrations of damped impacted plates." *J. Sound Vib.*, 344, 313–331.
[4] Tolonen, T., Välimäki, V., & Karjalainen, M. (2000). "Modeling of tension modulation nonlinearity in plucked strings." *IEEE Trans. SAP*, 8(3), 300–310.
[5] Bilbao, S. et al. (2015). "Numerical modeling of collisions in musical instruments." *Acta Acustica*, 101(1), 155–173.
[6] Bilbao, S. et al. (2023). "Real-time gong synthesis." *DAFx-23*, Copenhagen.