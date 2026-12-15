# Glass Harmonica / Friction-Driven Bowl Physical Modeling (GH-FDB) — SP-165

**Layer:** absolute (sound production — Synthesis Engines)
**Candidate code path:** `sound/synthesis/glass_harmonica.py`

**Summary-table row:**
`|| **SP-165** | Glass Harmonica / Friction-Driven Bowl Physical Modeling (GH-FDB) | **Synthesis Engines** | Friction-Driven Bowl Timbre / Stick-Slip Sustained Tones | Models a glass harmonica (Franklin's armonica, 1761) as a friction idiophone: each bowl is a thin spherical-shell modal resonator whose (2,0) azimuthal mode is self-excited by a Stribeck stick-slip friction model. Asymmetry-induced mode splitting (Δf ≈ 4–8 Hz) produces the characteristic beating. Nearly pure-tone spectrum (few overtones) with ethereal, flute-like sustain. $\mathcal{O}(N_{\text{modes}})$ per sample. Candidate: `sound/synthesis/glass_harmonica.py`. |`

---

## Extended Write-Up

### Source

- Rossing, T. D. (2004). "Acoustics of Glass Harmonicas." *147th ASA Meeting*, New York, NY. Lay Language Paper 4pMU11.
- French, A. P. (1983). "In Vino Veritas: A study of wineglass acoustics." *American Journal of Physics* 51(8), 688–694. doi:10.1119/1.13148.
- Jundt, G. et al. (2006). "Vibrational modes of partly filled wine glasses." *Journal of the Acoustical Society of America* 119(6), 3673–3682.
- Serafin, S., Wilkerson, C., & Smith, J. O. (2002). "Modeling Bowl Resonators Using Circular Waveguide Networks." *Proc. DAFx-02*, Hamburg, Germany.
- Wilkerson, C., Serafin, S., & Ng, C. (2002). "Physical Model Synthesis and Performance Mappings of Bowl Resonators." *Proc. ICMC 2002*, Göteborg, Sweden.
- Inácio, O. et al. (2006). "The dynamics of Tibetan singing bowls." *Acta Acustica united with Acustica* 92(4), 637–653.
- Efimovskaya, A. et al. (2018). "On Ordering of Fundamental Wineglass Modes in Toroidal Ring Vibratory Gyroscopes." *Sensors and Actuators A: Physical* 279, 587–598.
- Smith, J. O. (2010). *Physical Audio Signal Processing.* W3K Publishing.

### Description

Glass Harmonica / Friction-Driven Bowl Physical Modeling (GH-FDB) generates the acoustic timbre of a glass harmonica (Benjamin Franklin's armonica, 1761) — a series of rotating glass bowls of graduated size, sounded by the friction of wet fingers pressed against their rims. The instrument is a friction idiophone: the player's finger acts as a bow, and the stick-slip friction process (Stribeck curve) excites the structural modes of the bowl-shaped glass, producing the instrument's characteristic ethereal, flute-like, sustained tone.

The glass harmonica has two forms: Franklin's armonica (concentric glass bowls on a horizontal rotating axle, driven by a foot treadle) and the glass harp (individual wine glasses arranged on a table, rubbed by hand). In both cases, the fundamental vibrational mode is the (2,0) azimuthal mode (four nodal lines at 90° intervals around the rim), and rubbing tends to excite primarily this mode and its harmonics, while tapping excites higher modes as well. The player's finger rotating around the rim causes the mode patterns to rotate, producing a characteristic beating (4–8 Hz) that gives the instrument its shimmering quality.

Pitch is determined by bowl geometry: larger bowls produce lower pitches, smaller bowls produce higher pitches. Fine tuning is done by grinding the rim (which raises the pitch) or thinning the bowl near the base (which lowers it). The glass harmonica's tone is nearly pure sine-wave-like at the fundamental, with very few strong overtones, making it one of the simplest spectral profiles in the orchestral instrument family.

The synthesis model uses a bank of modal resonators (parallel second-order IIR biquad filters) tuned to the bowl's eigenfrequencies, excited by a stick-slip friction model (Stribeck curve coupled to the resonator velocity). The friction model converts the finger's tangential motion into a driving force that self-oscillates at the bowl's resonant frequencies.

### Technical Mechanics

**Modal decomposition of a thin spherical shell / bowl.** A glass bowl is modeled as a truncated thin spherical shell with eigenmodes described by spherical harmonics. The fundamental vibration is the $(2,0)$ azimuthal mode (four nodal lines, also called the "wineglass mode"), with higher modes at $(3,0)$, $(4,0)$, etc.:

$$f_{n,m} = \frac{\lambda_{n,m}}{2\pi a^2} \sqrt{\frac{D}{\rho h}}$$

where $a$ = bowl radius, $h$ = glass thickness, $D = Eh^3/[12(1-\nu^2)]$ = flexural rigidity, $\rho$ = density, and $\lambda_{n,m}$ = frequency parameter for mode $(n,m)$.

The fundamental $(2,0)$ mode frequency for a typical wine glass:

$$f_{(2,0)} \approx \frac{0.27\,h}{a^2} \sqrt{\frac{E}{\rho(1-\nu^2)}}$$

For a typical glass ($E \approx 70$ GPa, $\rho \approx 2500$ kg/m³, $\nu \approx 0.22$), a bowl of radius $a = 5$ cm and thickness $h = 2$ mm gives $f_{(2,0)} \approx 800$ Hz. Larger bowls (lower notes) follow $f \propto 1/a^2$.

Higher mode ratios (approximate, from French 1983):
$$f_{(3,0)} \approx 2.7\,f_{(2,0)}, \quad f_{(4,0)} \approx 5.0\,f_{(2,0)}$$

**Stick-slip friction excitation (Stribeck model).** The finger-bowl friction follows the Stribeck curve:

$$\mu(v_r) = \mu_k + (\mu_s - \mu_k) \cdot e^{-(|v_r|/v_s)^\delta}$$

where $\mu_s$ = static friction coefficient (~0.3 wet glass), $\mu_k$ = kinetic friction (~0.1), $v_r = v_{\text{finger}} - v_{\text{rim}}$ = relative velocity, $v_s$ = Stribeck velocity (~0.01 m/s), $\delta$ = Stribeck exponent (~0.5–1.0).

The friction force applied to the bowl rim:

$$F_f = \mu(v_r) \cdot F_N \cdot \text{sgn}(v_r)$$

where $F_N$ = normal force (finger pressure). When $v_r \approx 0$ (stick phase), the force resists motion; when $v_r$ exceeds a threshold (slip phase), the force drops, releasing energy into the bowl modes.

**Mode-coupled friction driving.** Each mode's velocity $v_m(t) = \dot{q}_m(t)$ (time derivative of modal displacement $q_m$) contributes to the rim velocity at the contact point. The total rim velocity is the sum of modal contributions weighted by the mode shape at the contact point $\phi_m(\theta)$:

$$v_{\text{rim}}(t) = \sum_m \phi_m(\theta) \cdot v_m(t)$$

The friction force $F_f$ is distributed to each mode according to the mode shape:

$$\ddot{q}_m + 2\zeta_m\omega_m\dot{q}_m + \omega_m^2 q_m = \phi_m(\theta) \cdot F_f(t)$$

where $\omega_m = 2\pi f_m$, $\zeta_m = 1/(2Q_m)$ = damping ratio, $Q_m$ = quality factor.

**Mode splitting and beating.** Due to slight asymmetry in real bowls, each degenerate $(n,0)$ mode splits into a doublet with slightly different frequencies:

$$f_{(n,0)} \rightarrow f_n^+, f_n^- \quad \text{where} \quad \Delta f_n = |f_n^+ - f_n^-|$$

This produces the characteristic beating at $\Delta f_n$ (typically 4–8 Hz for the $(2,0)$ mode), which is the source of the glass harmonica's shimmering quality. The doublet is modeled as two closely-tuned resonators per mode.

**Per-mode biquad resonator.** Each modal component is a second-order IIR biquad:

$$H_m(z) = \frac{b_0}{1 + a_1 z^{-1} + a_2 z^{-2}}$$

with $b_0 = 1 - r_m$, $a_1 = -2 r_m \cos(2\pi f_m / f_s)$, $a_2 = r_m^2$, $r_m = e^{-\pi f_m / (Q_m f_s)}$.

For the split doublet modes, two biquads with $f_m^+$ and $f_m^-$ are summed.

### Python/NumPy Implementation Sketch

```python
import numpy as np

class GlassBowlMode:
    """One vibrational mode of a glass bowl with optional split doublet."""
    def __init__(self, freq, Q=2000, fs=44100, split_hz=0.0):
        self.fs = fs
        self.freq = freq
        self.Q = Q
        self.split = split_hz
        self._init_biquad(freq, Q)
        if split_hz > 0:
            self._init_biquad_split(freq, Q, split_hz)
    
    def _init_biquad(self, f, Q):
        r = np.exp(-np.pi * f / (Q * self.fs))
        self.b0 = 1 - r
        self.a1 = -2 * r * np.cos(2 * np.pi * f / self.fs)
        self.a2 = r**2
        self.state = np.zeros(2)
    
    def _init_biquad_split(self, f, Q, df):
        f2 = f + df
        r = np.exp(-np.pi * f2 / (Q * self.fs))
        self.b0_split = 1 - r
        self.a1_split = -2 * r * np.cos(2 * np.pi * f2 / self.fs)
        self.a2_split = r**2
        self.state_split = np.zeros(2)
    
    def process(self, input_sample):
        y = self.b0 * input_sample - self.a1 * self.state[0] - self.a2 * self.state[1]
        self.state[1], self.state[0] = self.state[0], y
        output = y
        if self.split > 0:
            y2 = self.b0_split * input_sample - self.a1_split * self.state_split[0] - self.a2_split * self.state_split[1]
            self.state_split[1], self.state_split[0] = self.state_split[0], y2
            output += y2
        return output


class GlassHarmonicaModel:
    """Physical model of a glass harmonica bowl with stick-slip friction."""
    def __init__(self, bowl_radius=0.05, glass_thickness=0.002,
                 fs=44100, finger_velocity=0.2, finger_pressure=1.0):
        self.fs = fs
        self.radius = bowl_radius
        self.thickness = glass_thickness
        
        # Compute fundamental (2,0) mode frequency from bowl geometry
        E, rho, nu = 70e9, 2500, 0.22
        self.f0 = (0.27 * glass_thickness / bowl_radius**2) * np.sqrt(E / (rho * (1 - nu**2)))
        
        # Higher modes
        self.mode_freqs = [self.f0, self.f0 * 2.7, self.f0 * 5.0]
        self.mode_Q = [3000, 1500, 800]  # Higher modes more damped
        self.mode_split = [6.0, 12.0, 0.0]  # Hz beating rates
        
        # Build mode resonators
        self.modes = []
        for i in range(len(self.mode_freqs)):
            self.modes.append(GlassBowlMode(
                self.mode_freqs[i], self.mode_Q[i], fs, self.mode_split[i]))
        
        # Friction parameters (Stribeck model)
        self.mu_s = 0.3       # Static friction coefficient
        self.mu_k = 0.1       # Kinetic friction coefficient
        self.v_s = 0.01       # Stribeck velocity (m/s)
        self.delta = 0.7      # Stribeck exponent
        self.F_N = finger_pressure * 0.5  # Normal force (N)
        self.v_finger = finger_velocity   # Finger tangential velocity (m/s)
        
        # Mode shape amplitudes at contact point
        self.phi = [1.0, 0.6, 0.3]
        
        # State
        self.q = np.zeros(len(self.mode_freqs))     # displacement
        self.v = np.zeros(len(self.mode_freqs))     # velocity
    
    def _stribeck_mu(self, v_rel):
        """Stribeck friction coefficient."""
        abs_v = np.abs(v_rel)
        if abs_v < 1e-12:
            return self.mu_s
        mu = self.mu_k + (self.mu_s - self.mu_k) * np.exp(-(abs_v / self.v_s)**self.delta)
        return mu
    
    def process_sample(self):
        """One sample: friction driving + modal response."""
        v_rim = np.dot(self.phi, self.v)
        v_rel = self.v_finger - v_rim
        
        mu = self._stribeck_mu(v_rel)
        F_f = mu * self.F_N * np.sign(v_rel) if abs(v_rel) > 1e-12 else 0.0
        
        dt = 1.0 / self.fs
        for i in range(len(self.modes)):
            w = 2 * np.pi * self.mode_freqs[i]
            zeta = 1.0 / (2 * self.mode_Q[i])
            a_m = -2 * zeta * w * self.v[i] - w**2 * self.q[i] + self.phi[i] * F_f
            self.v[i] += a_m * dt
            self.q[i] += self.v[i] * dt
        
        return np.sum(self.q) * 100.0
    
    def render(self, n_samples):
        audio = np.zeros(n_samples)
        for n in range(n_samples):
            audio[n] = self.process_sample()
        return audio
```

### Musical Elements Framework

| Element | GH-FDB Realization |
|---|---|
| **PITCH** | Pitch determined by bowl geometry: $f_{(2,0)} \propto h/a^2$. Larger bowls = lower pitch. Glass harmonica has graduated bowl sizes spanning C3–C7 (≈131–2093 Hz). Tuning by rim grinding or base thinning. |
| **RHYTHM** | Friction idiophone — rhythm comes from concrete-layer finger contact events. Attack is gradual (stick-slip buildup, ~50–200 ms onset). Sustain is continuous as long as finger moves. Release is immediate on finger lift. Note overlap controlled by foot-treadle rotation speed. |
| **HARMONY** | Each bowl produces a nearly pure tone (dominant (2,0) mode) with very few strong overtones. Multiple bowls can be voiced simultaneously (up to 10 fingers). The pure-tone quality makes chord voicings exceptionally clear. |
| **STRUCTURE** | Macro-form from finger pattern selection (bowl sequence, velocity, pressure). The foot-treadle speed sets rotation tempo. Mode-splitting beating (4–8 Hz) adds sub-audible rhythmic texture. |
| **TEXTURE** | Primary output: sustained, ethereal, nearly pure-tone timbre with slow attack, shimmering beat, and long sustain. Texture ranges from single pure tones to complex multi-bowl chords. The extreme spectral simplicity (few overtones) gives a "floating" quality that blends well with other instruments. |

### UnitMatrix Integration (Voices & Sections)

**Voices (rows).** Each voice maps to one glass bowl with a specific size (radius, thickness, fundamental frequency). Per-voice parameters: finger_velocity (m/s, 0.05–0.5), finger_pressure (0–1.0 maps to $F_N$), bowl_radius (m, determines pitch), glass_thickness (m, determines pitch and brightness). Channel 9 = bowl body taps (impulsive excitation with richer mode content).

**Sections (columns).** Each section defines: global_finger_pressure_scale, foot_treadle_speed (rotates mode patterns, modulates beating rate), water_level (adding water shifts frequency and damping — $f$ drops by up to 5% when filled), mode_split_scale (controls beating depth), bowl_selection (which bowls are active).

**Cells (MusicUnit).** Each cell receives note-on events (finger contact) from the concrete layer. The friction model runs continuously during the note, self-sustaining oscillation as long as finger velocity > 0. Multiple simultaneous bowls accumulate in the output buffer. Buffer length = section length in ticks (zero-drift). The attack portion uses a friction buildup model: the stick-slip oscillation takes ~50–200 ms to reach full amplitude, producing the characteristic ethereal onset.

### Pitfalls

1. **Self-oscillation threshold.** The friction model must have sufficient normal force $F_N$ and finger velocity $v_{\text{finger}}$ to cross the self-oscillation threshold. Below threshold, the bowl rings only briefly (tapped, not rubbed). The Stribeck curve parameters ($\mu_s$, $\mu_k$, $v_s$) must be carefully tuned — too low $\mu_s$ gives no sustain, too high gives screeching.

2. **Mode splitting calibration.** The beating frequency ($\Delta f$ for the split doublet, typically 4–8 Hz) is critical for realism. No splitting = sterile, synthetic tone. Too much splitting = warbling, out-of-tune sound. Real bowls have asymmetry-dependent splitting that varies between instruments.

3. **Finger noise.** Real glass harmonicas have audible finger friction noise (a soft squeak) that accompanies the tone. Purely tonal synthesis without this noise layer sounds artificial. A filtered noise component (bandpass at 2–5 kHz, amplitude proportional to $|v_r|$) is essential.

4. **DC offset from friction.** The stick-slip friction model can produce a DC offset in the modal displacement if the friction force is unbalanced. A DC-blocking filter (first-order highpass at 20 Hz) after the modal summation prevents this.

5. **Computational cost.** The per-sample integration of the friction-coupled modal ODE is $O(N_{\text{modes}})$ per sample, typically 3–6 modes per bowl. For a full harmonica with 37 bowls (C3–C7), parallel rendering is needed. Mode pre-computation (wavetable approach) for each bowl reduces runtime cost.

6. **Numerical stability of modal ODE integration.** Semi-implicit Euler can become unstable for very high $Q$ modes ($Q > 5000$) at low sample rates. Use trapezoidal or RK4 integration for stiff systems, or limit $Q$ to realistic values (1000–3000 for glass bowls).

7. **Water/fill effects.** Adding water to a bowl shifts its frequency (lowers by up to 5%) and increases damping. This is a common performance technique (glass harp players tune with water). Model as an effective added mass $m_{\text{water}}$ coupling to the bowl modes.

8. **Distinction from SP-003/SP-040/SP-042.** GH-FDB is a specific friction-driven bowl instrument model, not a general-purpose plate/shell modal framework. The stick-slip friction driving mechanism and mode-splitting beating are unique to this method. The nearly pure-tone (2,0)-dominant spectrum is distinct from the richer harmonic/modal content of other idiophones.