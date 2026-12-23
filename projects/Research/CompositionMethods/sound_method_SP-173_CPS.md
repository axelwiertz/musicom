# Commuted Piano Synthesis (CPS) — SP-173

**Method ID:** SP-173
**Layer:** absolute (Sound Production — Synthesis Engines / Physical Modeling)
**Candidate code path:** `sound/synthesis/commuted_piano.py`
**Integration Point:** `workflows.musicom_workflow.produce(method="SP-173")`

---

## 1. One-Line Summary

Commuted Piano Synthesis (CPS) is a digital waveguide-based physical modeling method (Smith & Van Duyne 1995) that synthesizes piano tones by pre-convolving the soundboard impulse response with a nonlinear velocity-dependent hammer force pulse into an aggregate excitation wavetable, then driving a dispersive lossy digital waveguide string with it.

---

## 2. Core Concept

The acoustic piano decomposes into three linear(-ish) subsystems: string, hammer, and soundboard. Because the string and soundboard are approximately LTI (linear time-invariant), they **commute** — their order in the signal chain can be swapped without changing the output. This is the key insight: the body impulse response can be convolved with the hammer force pulse *once* (offline), producing a single aggregate excitation wavetable per velocity layer. During real-time synthesis, the wavetable is simply "played into" the waveguide string, replacing an expensive high-order body filter with a table lookup.

This reduces a complete two-key piano to real-time operation on a single 25 MHz Motorola DSP56001 (1995 hardware), and on modern hardware supports full 88-key polyphonic piano synthesis.

---

## 3. Technical Mechanics

### 3.1 System Decomposition

```
MIDI Note-On → Velocity Lookup → Aggregate Excitation Table (h_exc)
                                         ↓
                              Digital Waveguide String
                           (bidirectional delay lines)
                                         ↓
                                    Audio Output
```

The commutation works because:
```
Total Transfer = String(s) × Body(s) × Hammer(s, v₀)
               = Hammer(s, v₀) × Body(s) × String(s)   [commuted!]
```

The hammer-body product is pre-computed: $h_{\text{exc}}(n; v_0) = \sum_k h_{\text{body}}(n-k) \cdot f_{\text{hammer}}(k; v_0)$

### 3.2 Nonlinear Hammer Model

The felt hammer is the only significantly nonlinear component. The hammer-string interaction force is:

$$f_h(t) = K \cdot [y_s(t) - y_h(t)]_+^p$$

where:
- $y_s(t)$ = string displacement at the strike point
- $y_h(t)$ = hammer felt compression (position of hammer felt surface)
- $K$ = hammer stiffness constant (depends on felt density and hammer mass)
- $p \approx 2.2\text{--}3.0$ = felt compression exponent (pianissimo ≈ 2.5, fortissimo ≈ 2.2)
- $[\cdot]_+$ = positive part (hammer only pushes, never pulls)

The hammer equation of motion:
$$m_h \ddot{y}_h(t) = -f_h(t)$$
with initial condition $\dot{y}_h(0) = v_0$ (the striking velocity from the MIDI note-on).

For commutation, the force pulse is linearized per velocity layer: the nonlinear ODE is solved once per velocity bin, and the resulting force envelope $f_{\text{hammer}}(t; v_0)$ is stored.

### 3.3 Digital Waveguide String

The string is modeled as bidirectional delay lines:

$$y(n) = y^+(n) + y^-(n)$$
$$y^+(n) = \text{Delay}_L[y^+(n)] \cdot H_{\text{loop}}(z) + \frac{1}{2}h_{\text{exc}}(n; v_0)$$
$$y^-(n) = \text{Delay}_L[y^-(n)] \cdot H_{\text{loop}}(z) + \frac{1}{2}h_{\text{exc}}(n; v_0)$$

where $L = f_s / f_0$ is the delay length in samples (implemented via fractional delay interpolation), and $H_{\text{loop}}(z)$ is the loop filter.

**Loop filter**: $H_{\text{loop}}(z) = g \cdot A(z)$ where:
- $g$ = gain factor $(0 < g < 1)$ controlling frequency-independent loss (decay time T60)
- $A(z)$ = allpass filter cascade (4th–6th order) modeling stiffness dispersion

**Stiffness dispersion**: Piano strings are stiff, causing frequency-dependent wave speed. The $n$th partial frequency is:
$$f_n \approx n f_0 \sqrt{1 + B n^2}$$
where $B$ is the inharmonicity coefficient (≈ $10^{-4}$ for bass strings, ≈ $10^{-3}$ for treble). The allpass filters in $A(z)$ implement this dispersion, producing the characteristic "stretched octave" tuning of real pianos.

**Fractional delay**: Since $L = f_s / f_0$ is almost never integer, Lagrange-4 or Thiran allpass interpolation is used for the fractional sample delay. This must be inside the loop to prevent pitch drift.

### 3.4 Soundboard/Body Model

The body impulse response $h_{\text{body}}(t)$ can be:
1. **Measured IR**: Recorded from an acoustic grand piano (microphone at listening position, impact hammer at bridge)
2. **Synthesized modal filterbank**: A parallel bank of second-order resonators tuned to the eigenfrequencies of the soundboard
3. **Parametric model**: A simplified model capturing the most prominent resonances (typically 8–16 modes)

### 3.5 Computational Cost

Per-sample cost per voice: $\mathcal{O}(N_{\text{allpass}} + 2)$ multiply-adds, where $N_{\text{allpass}}$ is the allpass order (4–6). Total: approximately 6–8 MACs per sample per voice. For 88 voices at 44.1 kHz: ~31 MFLOPS — trivially real-time on any modern CPU.

---

## 4. Python/NumPy Implementation Sketch

```python
import numpy as np
from scipy.signal import lfilter, freqz

class CommutedPianoVoice:
    """Single piano note voice using Commuted Piano Synthesis."""

    def __init__(self, sample_rate=44100):
        self.fs = sample_rate
        self.active = False
        self.phase = 0.0          # fractional delay phase
        self.delay_line_len = 0
        self.delay_buffer = None  # circular buffer for waveguide
        self.write_idx = 0

        # Allpass dispersion filter coefficients (4th order)
        # These would be designed per note for correct inharmonicity
        self.allpass_coeffs = np.array([0.3, 0.15, 0.08, 0.04])
        self.ap_state = np.zeros(4)  # allpass filter state

        # Excitation wavetable (pre-computed, velocity-indexed)
        self.excitation_tables = {}  # velocity -> array

    def set_pitch(self, midi_note, inharmonicity_B=0.0002):
        """Configure string for a given MIDI note."""
        f0 = 440.0 * (2.0 ** ((midi_note - 69.0) / 12.0))
        self.f0 = f0
        self.delay_line_len = int(self.fs / f0)

        # Design allpass coefficients for correct dispersion
        # (simplified - real design uses pole matching)
        self.design_dispersion_filter(inharmonicity_B)

        # Allocate delay buffer (2x for bidirectional + safety margin)
        buf_len = self.delay_line_len + 8
        self.delay_buffer = np.zeros(buf_len)
        self.write_idx = 0

    def design_dispersion_filter(self, B):
        """Design allpass filter cascade for stiffness dispersion.
        This is a simplified placeholder - real design uses
        pole-zero matching or filter design optimization."""
        pass  # See Smith & Van Duyne 1995 for details

    def note_on(self, velocity, excitation_table):
        """Start a note with given velocity and pre-computed excitation."""
        self.active = True
        self.excitation = excitation_table
        self.exc_idx = 0
        self.delay_buffer.fill(0.0)
        self.ap_state.fill(0.0)

    def note_off(self, release_gain=0.995):
        """Release: increase loop loss for natural decay."""
        self.release_gain = release_gain

    def process_sample(self):
        """Generate one audio sample."""
        if not self.active:
            return 0.0

        # Read from delay line (bidirectional sum)
        right = self.delay_buffer[(self.write_idx + 1) % len(self.delay_buffer)]
        left = self.delay_buffer[(self.write_idx) % len(self.delay_buffer)]

        # Loop filter: gain + allpass dispersion
        left_filtered = self._apply_loop_filter(left)
        right_filtered = self._apply_loop_filter(right)

        # Write back (with loop filter)
        self.delay_buffer[self.write_idx] = left_filtered
        self.delay_buffer[(self.write_idx + 1) % len(self.delay_buffer)] = right_filtered

        # Inject excitation (half into each direction)
        if self.exc_idx < len(self.excitation):
            inj = 0.5 * self.excitation[self.exc_idx]
            self.delay_buffer[self.write_idx] += inj
            self.delay_buffer[(self.write_idx + 1) % len(self.delay_buffer)] += inj
            self.exc_idx += 1

        # Output = sum of traveling waves at pickoff point
        output = left + right

        # Advance write pointer
        self.write_idx = (self.write_idx + 2) % len(self.delay_buffer)

        return output

    def _apply_loop_filter(self, x):
        """Apply gain and allpass dispersion filter."""
        # Simple 1st-order allpass for demonstration
        # Real implementation uses 4th-6th order cascade
        a = self.allpass_coeffs[0]
        y = -a * x + self.ap_state[0]
        self.ap_state[0] = x + a * y
        return y * 0.999  # gain < 1 for decay
```

---

## 5. Musical Elements Framework

**PITCH**: Pitch = delay length $L = f_s/f_0$ in the waveguide. Fractional delay interpolation provides continuous detuning (for unison ensembles). Inharmonicity $B$ from the allpass dispersion filter shifts partials upward — the authentic "piano stretch" is automatic.

**RHYTHM**: MIDI-driven: note-on velocity selects the excitation table. Attack transient duration is velocity-dependent (harder = shorter, brighter). Decay envelope is exponential, set by the loop filter gain $g$.

**HARMONY**: Polyphonic: each note spawns an independent waveguide instance. Sympathetic resonance (damper pedal) modeled by injecting residual energy from active strings into silent strings via a coupling matrix. Multiple strings per note (2–3 unison strings in acoustic pianos) modeled by summing slightly detuned waveguide outputs.

**STRUCTURE**: Macro-form is MIDI-defined. The body IR gives a consistent acoustic space across the piece. Section transitions may switch body IR (e.g., open lid → closed lid) affecting only new note-ons.

**TEXTURE**: Number of simultaneously active waveguide voices (polyphony bound only by CPU). Pedal-controlled sympathetic resonance adds diffuse texture. Velocity-dependent hammer hardness provides dynamic timbral contrast.

---

## 6. UnitMatrix Integration (Voices & Sections)

**Voices**: Each UnitMatrix voice maps to an independent `CommutedPianoVoice` instance with its own delay length $L_v$, loop filter $H_{\text{loop},v}$, and excitation table $h_{\text{exc},v}(n; \text{velocity})$.

**Sections**: Sections define pitch range and velocity profile. A section transition may switch body IR (e.g., grand → upright). The IR switch only affects new note-ons (the commuted excitation bakes in the IR).

**Cell filling**: For each cell (voice $v$, section $m$):
1. Pre-compute velocity-indexed excitation tables for the section's body IR
2. At each MIDI note-on in the cell: look up table by velocity, inject into waveguide
3. Run waveguide update for the note's duration
4. Sum traveling waves at output pickoff → audio samples
5. Note-off: either mute instantly or increase loop loss for natural ring

---

## 7. References

- Smith, J. O. III & Van Duyne, S. A. (1995). "Commuted Piano Synthesis." *Proc. ICMC 1995*, Banff, pp. 335–342.
- Smith, J. O. III (2010). "Physical Audio Signal Processing." W3K Publishing. https://ccrma.stanford.edu/~jos/pasp/
- Smith, J. O. III (2024). "MUS420 Lecture: Piano Synthesis." https://ccrma.stanford.edu/~jos/Piano/
- Van Duyne, S. A. & Smith, J. O. III (1995). "Developments for the Commuted Piano." *Proc. ICMC 1995*.
- Suzuki, H. (1987). "Model Analysis of a Hammer-String Interaction." *J. Acoust. Soc. Amer.* 82(4), 1145–1151.