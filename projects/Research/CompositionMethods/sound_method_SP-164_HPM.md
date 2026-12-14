# Handpan Modal Synthesis (HPM) — SP-164

**Layer:** absolute (sound production — Synthesis Engines)
**Candidate code path:** `sound/synthesis/handpan_modal.py`

**Summary-table row:**
`|| **SP-164** | Handpan Modal Synthesis (HPM) | **Synthesis Engines** | Physical Handpan / Struck Elliptical-Plate Modal Timbre | Models a handpan (hang drum) via modal synthesis: each note-field is a bank of 3 parallel biquad resonators tuned to $f_0, 2f_0, 3f_0$ (1:2:3 harmonic ratio) with frequency-dependent damping, plus a Helmholtz cavity resonance at ~82 Hz and cross-note sympathetic coupling. Strike-position controls per-mode amplitude (center = fundamental, node lines = octave/twelfth). $\mathcal{O}(N_{\text{notes}} \cdot M)$ per sample. Candidate: `sound/synthesis/handpan_modal.py`. |`

---

## Extended Write-Up

### Source

- Schärer, S. & Rohner, F. (2007). "Acoustics of the Hang: A hand-played steel instrument." *International Symposium on Musical Acoustics*, Barcelona.
- Rossing, T. D. et al. (2008). "The extraordinary sound of the hang." *Physics Today* 61(3), 60–61. doi:10.1063/1.2896089.
- Hansen, U. et al. (2008). "Acoustics of the Hang." *Archives of Acoustics* 33(1), 69–75.
- Dziwak, M. (2024). "Sound of the handpan: analysis and synthesis." *MSc Acoustics*, University of Salford.
- Alon, A. (2021). "Analysis and Synthesis of the Handpan Sound." MUMT 307 final project, McGill University.
- Reddy, J. N. (2007). *Theory and Analysis of Elastic Plates and Shells.* 2nd ed. CRC Press.
- Smith, J. O. (2010). *Physical Audio Signal Processing.* W3K Publishing.

### Description

Handpan Modal Synthesis (HPM) generates the acoustic timbre of a handpan (hang drum) — a nitrided-steel idiophone with elliptically shaped note-fields arranged around a central dome (Ding) on a Helmholtz-resonant hemispherical shell. When a note-field is struck, three vibrational modes resonate at the harmonic ratio 1:2:3 (fundamental, octave, compound perfect fifth), giving the instrument its characteristic bell-like but warm, pitched timbre.

The instrument originated as the Hang (PANArt, Switzerland, 2000), evolving from the Caribbean steelpan. Unlike steelpan's 55-gallon oil-drum construction, the handpan uses two drawn-steel hemispheres welded together, with tuned note-fields created by precision hammering that introduces compressive in-plane stresses. These stresses (buckling) align the eigenfrequencies of the elliptical note-fields to the exact 1:2:3 ratio.

The Helmholtz cavity resonance (~82 Hz, E2) couples all note-fields, adding depth and cross-note sympathy. Striking position selects which harmonics are emphasized: center strike excites the fundamental; striking along the $(1,1)a$ nodal line emphasizes the octave; striking along the $(1,1)b$ nodal line emphasizes the twelfth.

The synthesis model uses a bank of parallel second-order IIR biquad resonators per note, excited by a shaped impulse (finger/palm contact) with frequency-dependent exponential decay, plus a brief noise burst for the attack transient. This modal synthesis approach is computationally efficient ($\mathcal{O}(N_{\text{notes}} \cdot M)$ per sample) and physically accurate, as the handpan has a relatively small number of strongly decaying modes.

### Technical Mechanics

**Modal synthesis architecture.** Each note-field is modeled as a lightly-damped 2D elliptical plate with three tuned eigenmodes:

$$y(t) = \sum_{m=1}^{M} a_m(t) \cdot \sin(2\pi f_m t + \phi_m)$$

where $M=3$ (optionally 4–5 for higher partials), $f_m$ are mode frequencies, and $a_m(t)$ is the time-varying amplitude envelope.

**Mode frequencies (1:2:3 ratio).** The three tuned modes:

$$f_1 = f_0, \quad f_2 = 2f_0, \quad f_3 = 3f_0$$

For an untuned elliptical plate, eigenfrequencies before compressive tuning:

$$f_{mn} \approx \frac{\lambda_{mn}^2}{2\pi a^2} \sqrt{\frac{D}{\rho h}}$$

where $\lambda_{mn}$ = frequency parameter, $a$ = ellipse semi-major axis, $D = Eh^3/[12(1-\nu^2)]$ = plate flexural rigidity.

**Helmholtz cavity resonance:**

$$f_H = \frac{c}{2\pi} \sqrt{\frac{S}{V L_{\text{eff}}}}$$

where $c = 343$ m/s, $S$ = port area, $V$ = cavity volume, $L_{\text{eff}}$ = effective neck length. For a typical handpan, $f_H \approx 82$ Hz (E2).

**Per-note biquad resonator.** Each mode is a second-order IIR biquad:

$$H_m(z) = \frac{b_0}{1 + a_1 z^{-1} + a_2 z^{-2}}$$

with $b_0 = 1 - r_m$, $a_1 = -2 r_m \cos(2\pi f_m / f_s)$, $a_2 = r_m^2$, $r_m = e^{-\pi f_m / (Q_m f_s)}$.

**Strike-position control.** Per-mode gains $g_m(u,v)$ derived from mode shape $\psi_m(u,v)$:

- Center strike: $g_1 \gg g_2, g_3$ (fundamental dominant)
- Node line $(1,1)a$: $g_2 \gg g_1, g_3$ (octave dominant)
- Node line $(1,1)b$: $g_3 \gg g_1, g_2$ (twelfth dominant)

**Python/NumPy implementation sketch:**

```python
import numpy as np

class HandpanNote:
    """One note-field of a handpan with 3 tuned modes."""
    def __init__(self, f0, fs=44100, Q=(800, 600, 400), 
                 strike_pos=(0.0, 0.0), amp=1.0):
        self.fs = fs
        self.freqs = np.array([f0, 2*f0, 3*f0])
        self.Q = np.array(Q)
        self.amp = amp
        self.gains = self._position_gains(strike_pos)
        self.biquad_states = np.zeros((3, 2))
        self._init_coeffs()
    
    def _position_gains(self, pos):
        u, v = pos
        g1 = np.exp(-5 * (u**2 + v**2))
        g2 = np.exp(-5 * ((u-0.3)**2 + v**2))
        g3 = np.exp(-5 * ((u+0.3)**2 + v**2))
        return np.array([g1, g2, g3]) / (g1 + g2 + g3 + 1e-10)
    
    def _init_coeffs(self):
        self.b0 = np.zeros(3)
        self.a1 = np.zeros(3)
        self.a2 = np.zeros(3)
        for m in range(3):
            r = np.exp(-np.pi * self.freqs[m] / (self.Q[m] * self.fs))
            self.b0[m] = 1 - r
            self.a1[m] = -2 * r * np.cos(2 * np.pi * self.freqs[m] / self.fs)
            self.a2[m] = r**2
    
    def process(self, excitation):
        output = np.zeros_like(excitation)
        for m in range(3):
            s1, s2 = self.biquad_states[m]
            for n in range(len(excitation)):
                y = self.b0[m] * excitation[n] - self.a1[m] * s1 - self.a2[m] * s2
                s2, s1 = s1, y
                output[n] += self.gains[m] * y
            self.biquad_states[m] = (s1, s2)
        return output * self.amp


class HandpanModel:
    """Full handpan model with N note-fields + Helmholtz cavity."""
    def __init__(self, note_freqs, fs=44100, cavity_freq=82.0, 
                 cavity_Q=20, coupling=0.1):
        self.fs = fs
        self.notes = [HandpanNote(f, fs) for f in note_freqs]
        self.n_notes = len(note_freqs)
        r_c = np.exp(-np.pi * cavity_freq / (cavity_Q * fs))
        self.cav_b0 = 1 - r_c
        self.cav_a1 = -2 * r_c * np.cos(2 * np.pi * cavity_freq / fs)
        self.cav_a2 = r_c**2
        self.cav_state = (0.0, 0.0)
        self.coupling = coupling * np.ones((self.n_notes, self.n_notes))
        np.fill_diagonal(self.coupling, 0)
    
    def strike(self, note_idx, velocity=0.8, strike_pos=(0, 0)):
        n_contact = int(0.002 * self.fs)
        n_samples = int(2.0 * self.fs)
        t = np.arange(n_contact) / n_contact
        excitation = velocity * np.sin(np.pi * t)**2
        exc_full = np.zeros(n_samples)
        exc_full[:n_contact] = excitation
        noise_amp = 0.05 * velocity
        exc_full[:int(0.003 * self.fs)] += noise_amp * np.random.randn(
            int(0.003 * self.fs))
        audio = self.notes[note_idx].process(exc_full)
        return audio
```

### Musical Elements Framework

| Element | HPM Realization |
|---|---|
| **PITCH** | Each note-field has tuned fundamental $f_0$ with harmonics at $2f_0$ and $3f_0$. Pitch determined by note-field geometry and compressive pre-stress. Helmholtz cavity adds fixed low drone at ~82 Hz. |
| **RHYTHM** | Handpan is a struck idiophone — rhythm comes from concrete-layer strike events. Decay time ($T_{60} \approx 1$–$3$ s) controls note overlap and density. |
| **HARMONY** | The 1:2:3 ratio gives every note a built-in octave-fifth chord. Cross-note cavity coupling creates sympathetic ringing. Pentatonic scale layout avoids dissonance. |
| **STRUCTURE** | Macro-form from strike-velocity/position patterns and note selection. Cavity buildup creates sub-audible tension arc across sections. |
| **TEXTURE** | Primary synthesis output: per-note decay tails, cross-note sympathetic ringing, cavity resonance, and attack noise combine into rich, evolving sound mass. |

### UnitMatrix Integration (Voices & Sections)

**Voices (rows).** Each voice maps to a handpan note-field. MIDI pitch selects which note-field's modal parameters are used. Per-voice: strike_velocity (0–1), strike_position_u (0–1), strike_position_v (0–1), coupling_enable (bool). Channel 9 = body strikes (noise-dominant).

**Sections (columns).** Each section defines: cavity_resonance_gain, coupling_strength, global_damping (scales all $Q_m$), noise_attack_gain. High cavity gain + low damping = handpan wash; dry short-decay = staccato.

**Cells (MusicUnit).** Each cell receives strike events from the concrete layer. Modal engine renders through biquad banks with section's global parameters. Multiple strikes accumulate (state carried across). Buffer length = section length in ticks (zero-drift).

### Pitfalls

1. **Tuning accuracy.** The 1:2:3 ratio is critical. Even a few cents of detuning causes beating. Modal frequencies must be exact integer multiples.
2. **Cavity coupling calibration.** Too little = thin/dry; too much = muddy/boomy. Calibrate from measurements or perceptual tuning.
3. **Attack transient.** Purely sinusoidal excitation sounds synthetic. Short noise burst (2–5 ms) is essential for realism.
4. **Computational cost.** $\mathcal{O}(N_{\text{notes}} \cdot M)$ per sample with modal synthesis. Waveguide shell extension would increase cost with grid resolution.
5. **Frequency-dependent damping.** Higher modes decay faster: $Q_1 > Q_2 > Q_3$. Typical: $Q_1 \approx 800$, $Q_2 \approx 600$, $Q_3 \approx 400$.
6. **Stereo spatialization.** Per-note panning + delay based on note position on shell improves realism.
7. **Distinction from SP-003/SP-040/SP-042.** HPM is a calibrated, instrument-specific model, not a general-purpose framework.