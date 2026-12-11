# Sound Production Method SP-161 — Vector Synthesis (VS)

**ID:** SP-161 · **Acronym:** VS · **Layer:** absolute (sound production — Synthesis Engines) · **Candidate code path:** `sound/synthesis/vector_synthesis.py`

**Produce dispatch:** `produce(midi_path, method="SP-161", params={"vector_mode": "envelope", "trajectory": [(-1,1,0), (1,1,0.25), (1,-1,0.5), (-1,-1,0.75), (-1,1,1)], "osc_A_wave": "saw", "osc_B_wave": "pulse", "osc_C_wave": "sine", "osc_D_wave": "noise", "osc_A_pitch": 0, "osc_B_pitch": 7, "osc_C_pitch": -12, "osc_D_pitch": 0, "power_mode": "equal_power", "filter_cutoff": 5000, "filter_resonance": 0.3})`

---

## Overview

Vector Synthesis is a crossfade-matrix synthesis method introduced by Sequential Circuits in the Prophet VS (1986). Four independent sound sources (oscillators, wavetables, noise, or PCM samples) are arranged at the corners of a 2D vector plane. A joystick, LFO, envelope generator, or automation curve drives an (X, Y) control point within this plane; the four source levels are computed from the point's coordinates via bilinear interpolation, and the weighted sum produces the output signal.

Continuous movement of the control point creates evolving, animated timbres that morph smoothly between source types — from a saw lead through a pulse pad to a noise wash — without switching artifacts. The Prophet VS used four digital wavetable oscillators (127 waveforms, 32 user) per voice, summed through the vector mixer and then through Curtis CEM3379 analog lowpass filters and VCA. Korg Wavestation (1990) extended the concept by making each source a multi-sample wave sequence.

Vector synthesis sits between wavetable synthesis (one-dimensional table scan) and additive synthesis (arbitrary partial weights). It is a 2D morph between four fixed sources, with the trajectory as the primary creative parameter.

---

## Mathematical Framework

### 1. Vector Plane Parameterization

Let the control point be $(x, y)$ where $x, y \in [-1, 1]$. The four oscillators occupy the corners:

| Oscillator | Position | Waveform | Description |
|---|---|---|---|
| A | $(-1, +1)$ | top-left | Typically saw or wavetable 1 |
| B | $(+1, +1)$ | top-right | Typically pulse or wavetable 2 |
| C | $(-1, -1)$ | bottom-left | Typically sine or noise |
| D | $(+1, -1)$ | bottom-right | Typically PWM or wavetable 3 |

### 2. Bilinear Amplitude Interpolation

The raw (linear) level of each oscillator is the bilinear interpolation weight:

$$L_A = \frac{(1-x)(1+y)}{4}, \quad L_B = \frac{(1+x)(1+y)}{4}$$
$$L_C = \frac{(1-x)(1-y)}{4}, \quad L_D = \frac{(1+x)(1-y)}{4}$$

These satisfy $\sum_i L_i = 1$ for any $(x, y) \in [-1, 1]^2$, so total energy is conserved in the linear amplitude domain. At the origin $(0, 0)$: $L_A = L_B = L_C = L_D = 1/4$ (equal mix). At corner $(-1, +1)$ (osc A): $L_A = 1$, $L_B = L_C = L_D = 0$.

### 3. Equal-Power Crossfade

For constant perceived loudness during crossfades, apply square-root normalization:

$$g_i = \sqrt{L_i}, \quad y[n] = \sum_{i=1}^{4} g_i \cdot s_i[n]$$

This ensures $\sum g_i^2 = 1$ (power conservation). Linear crossfade ($\sum g_i = 1$) produces a $-3$ dB dip at the midpoint of a two-source crossfade; equal-power crossfade is flat. The trade-off: equal-power crossfade produces a slight boost when mixing correlated sources (same waveform at same pitch).

### 4. Oscillator Sources

Each source $s_i[n]$ is a digital oscillator:

$$s_i[n] = \text{osc}_i\big(\phi_i[n]\big), \quad \phi_i[n+1] = \phi_i[n] + \frac{f_i}{f_s} \pmod 1$$

where $f_i$ is the oscillator's frequency:

$$f_i = f_0 \cdot 2^{(p_i + d_i)/1200}$$

- $f_0$ = fundamental pitch (from MIDI note)
- $p_i$ = semitone offset (e.g., 0, +7 for P5, +12 for octave)
- $d_i$ = fine detune in cents (e.g., +3 cents for chorus thickness)

**Waveform types** (per oscillator, independently selectable):
- **Wavetable**: single-cycle waveform table with linear/cubic phase interpolation
- **Bandlimited saw**: PolyBLEP sawtooth (SP-029)
- **Pulse/PWM**: PolyBLEP pulse wave with variable duty cycle (SP-110)
- **Sine**: sinusoidal oscillator
- **Noise**: white, pink, or colored noise (SP-130)
- **PCM sample**: looped or one-shot sample playback
- **External**: audio-rate modulation input

### 5. Vector Trajectory Generation

The control point $(x[n], y[n])$ evolves over time via one of:

**a) Envelope mode (Prophet VS style)**
A 2D multi-breakpoint envelope: $(x_k, y_k, t_k)$ waypoints with linear interpolation between them. Typically 4–8 stages. Time $t_k$ is normalized to [0, 1] of the note duration or section length.

$$x(t) = \text{lerp}(x_k, x_{k+1}, (t - t_k)/(t_{k+1} - t_k)), \quad t_k \le t \le t_{k+1}$$

**b) LFO mode**
Independent LFOs on $x$ and $y$ axes:

$$x[n] = A_x \cdot \text{LFO}(\omega_x n / f_s + \theta_x)$$
$$y[n] = A_y \cdot \text{LFO}(\omega_y n / f_s + \theta_y)$$

Supported LFO waveforms: sine, triangle, square, sawtooth, random S&H. Rate can be tempo-synced.

**c) Automation curve mode**
Per-section trajectory defined as a parametric curve $(\gamma_x(s), \gamma_y(s))$ where $s \in [0, 1]$ maps linearly to the section duration.

**d) Random walk mode**
Stochastic drift:

$$x[n+1] = \text{clamp}(x[n] + \Delta x_n, -1, 1), \quad \Delta x_n \sim \mathcal{N}(0, \sigma^2)$$

### 6. Post-Mix Processing

After vector mixing, the summed signal $y[n]$ passes through:

- **Resonant lowpass filter** (Prophet VS: Curtis CEM3379, 12/24 dB/oct)
  $$y_f[n] = \text{lpf}(y[n], f_c, Q)$$
- **VCA** with ADSR amplitude envelope
- **Chorus/ensemble** effect (optional): stereo width from detuned vector motion

### 7. Complexity

- $O(N)$ per sample per voice ($N=4$ oscillators)
- Bilinear weights: $O(1)$ per sample (8 multiplies, 4 adds)
- Trajectory generation: $O(1)$ per sample
- Total: $\sim 30$ FLOPs per sample per voice
- Deterministic per seed, sample-count preserving (zero-drift safe)

---

## Python / NumPy Implementation Sketch

```python
import numpy as np

class VectorSynthesizer:
    """Four-oscillator vector synthesis engine."""
    
    def __init__(self, sample_rate=44100):
        self.fs = sample_rate
        self.oscillators = [None] * 4  # per-oscillator state
        
    def _bilinear_weights(self, x, y):
        """Compute four oscillator levels from (x,y) in [-1,1]."""
        L_A = (1 - x) * (1 + y) / 4.0
        L_B = (1 + x) * (1 + y) / 4.0
        L_C = (1 - x) * (1 - y) / 4.0
        L_D = (1 + x) * (1 - y) / 4.0
        return np.array([L_A, L_B, L_C, L_D])
    
    def _equal_power_weights(self, linear_weights):
        """Square-root for constant perceived loudness."""
        return np.sqrt(np.maximum(linear_weights, 0.0))
    
    def _oscillator(self, osc_idx, phase, waveform, pitch_cents=0):
        """Generate one sample from an oscillator."""
        # Simplified: actual implementation uses PolyBLEP/wavetable
        if waveform == 'saw':
            return 2.0 * phase - 1.0
        elif waveform == 'sine':
            return np.sin(2.0 * np.pi * phase)
        elif waveform == 'pulse':
            duty = 0.5  # or per-oscillator parameter
            return 1.0 if phase < duty else -1.0
        elif waveform == 'noise':
            return np.random.uniform(-1.0, 1.0)
        else:
            return 0.0
    
    def render_note(self, pitch_midi, velocity, duration_sec, 
                    trajectory_func, waveforms, pitches_cents,
                    power_mode='equal_power', filter_cutoff=5000):
        """Render one note through the vector synthesizer."""
        n_samples = int(duration_sec * self.fs)
        output = np.zeros(n_samples)
        
        # Initialize oscillator phases
        phases = np.random.uniform(0.0, 1.0, 4)
        freqs = [440.0 * 2**((pitch_midi - 69 + pc) / 12.0) 
                 for pc in pitches_cents]
        
        for n in range(n_samples):
            t = n / self.fs
            # Get vector position from trajectory function
            x, y = trajectory_func(t / duration_sec)
            
            # Compute oscillator weights
            lin_w = self._bilinear_weights(x, y)
            if power_mode == 'equal_power':
                gains = self._equal_power_weights(lin_w)
            else:
                gains = lin_w
            
            # Mix oscillators
            sample = 0.0
            for i in range(4):
                # Update phase
                phases[i] = (phases[i] + freqs[i] / self.fs) % 1.0
                # Generate and add weighted sample
                s = self._oscillator(i, phases[i], waveforms[i])
                sample += gains[i] * s
            
            output[n] = sample * (velocity / 127.0)
        
        # Apply resonant lowpass filter (simplified)
        # output = self._lpf(output, filter_cutoff, 0.7)
        
        return output
```

---

## Musical Elements Framework

- **PITCH**: Each oscillator has independent pitch offset (semitones + cents). Vector crossfade morphs between pitch registers without glissando. Diagonal sweep from (root + P5) to (M3 + octave) = literal chord morph.
- **RHYTHM**: LFO-rate vector motion (0.1–20 Hz) produces cyclic timbre animation. Audio-rate vector motion (>20 Hz) creates sideband/AM textures. Envelope-triggered sweeps create percussive timbre changes per note.
- **HARMONY**: Four oscillators can play different intervals (root, P5, M3, octave). The vector crossfade blends these intervals into evolving chord voicings from a single note.
- **STRUCTURE**: Per-section vector trajectory IS the macro-form. Section A = slow LFO circle (ambient pad), Section B = fast envelope stab (lead), Section C = random walk (texture).
- **TEXTURE**: Source type choice defines textural palette: clean (single oscillator at corner), blended (center), noisy (noise corner), layered (multi-axis mix).

---

## UnitMatrix Integration

- **Rows (Voices)**: Each voice has its own vector synthesis engine. Voice 0 = Prophet VS pad (wavetable A-D), Voice 1 = lead (saw/pulse/saw/pulse), Voice 2 = noise texture (noise/PCM/noise/PCM).
- **Columns (Sections)**: Sections define vector trajectory type, per-oscillator waveform/pitch, power mode, and post-mix filter parameters.
- **Cells (MusicUnit)**: Each cell carries note events, per-cell vector start/end position, per-oscillator detune/waveform overrides, and LFO parameters.
- **Pipeline placement**: Synthesis engine (source stage). Feeds per-voice filter/effects, then spatialization, then bus dynamics, then loudness/dither.

---

## Pitfalls

1. **Aliasing in wavetable oscillators**: The original Prophet VS had audible aliasing (its "signature sound"). Use PolyBLEP antialiasing or bandlimited wavetable updates per pitch.

2. **Equal-power vs linear confusion**: Linear crossfade produces $-3$ dB dip at midpoint. Equal-power eliminates dip but boosts correlated sources. Default: equal-power for uncorrelated sources, linear for correlated.

3. **Per-oscillator phase coherence**: Free-running oscillators beat at difference frequencies (desirable for ensemble thickness). Phase-lock on note-on for deterministic morphs.

4. **Vector trajectory quantization**: Quantized vector steps create "stepped" timbre morphs. Use linear/cubic trajectory interpolation for smooth changes.

5. **DC offset**: Naive sawtooth oscillators have DC content. Use DC-free PolyBLEP saws or subtract the mean from wavetables.

6. **Computational cost**: $4 \times V$ oscillator evaluations per sample. At 16 voices, 48 kHz: 3.07 million oscillator calls/second. Optimize with precomputed wavetables and SIMD-able weight calculation.