# Pulse Width Modulation Synthesis (PWM) — SP-171

**Method ID:** SP-171
**Layer:** absolute (Sound Production — Synthesis Engines)
**Candidate code path:** `sound/synthesis/pwm_synthesis.py`
**Integration Point:** `workflows.musicom_workflow.produce(method="SP-171")`

---

## 1. One-Line Summary

Pulse Width Modulation (PWM) Synthesis generates audio from a pulse wave whose duty cycle $D$ is continuously varied by an LFO, envelope, or audio-rate source, sweeping the harmonic null pattern across the spectrum to produce a classic animated, chorusing "analog" timbre from a single oscillator.

## 2. Source & Historical Context

- **Gordon Reid (2000)**: "Synth Secrets: Pulse Width Modulation." *Sound on Sound* — the definitive technical treatment, including the two-oscillator equivalence proof.
- **Sequential Circuits Prophet-5 (1978)**: First major polyphonic synth to establish LFO-modulated PWM as a standard synthesis feature.
- **Roland Juno-106 (1984)**: Comparator-based DCO with LFO-automated reference voltage producing analog PWM.
- **Minimoog (1970)**: Offered three fixed pulse widths but no dynamic PWM modulation.
- **Stilson, T. & Smith, J. O. (1996)**: "Alias-Free Digital Synthesis of Classic Analog Waveforms." *ICMC Proceedings*, Stanford CCRMA — the foundational BLEP algorithm enabling bandlimited PWM.
- **Välimäki, V. et al. (2010)**: "Perceptually informed synthesis of bandlimited classical waveforms using integrated polynomial interpolation." *JAES* 58(10), 834–848 — introduced PolyBLEP.
- **Tale (2009)**: PolyBLEP cubic polynomial formulation (KVR forum) — the standard lightweight anti-aliasing for pulse waves.
- **Fourier, J. (1822)**: *Théorie analytique de la chaleur.* The sinc function governing harmonic amplitudes in a pulse wave follows from Fourier's original series.

## 3. Technical Mechanics

### 3.1 Pulse Wave Definition

A pulse wave $p(t)$ with period $T=1/f_0$, amplitude $A$, and duty cycle $D \in [0, 1]$:

$$p(t) = \begin{cases} +A & 0 \le (t \bmod T) < DT \\ -A & DT \le (t \bmod T) < T \end{cases}$$

Duty cycle $D = \tau / T$, where $\tau$ is the high-state duration per period.

### 3.2 Fourier Series

Complex exponential coefficients:

$$c_n = A D \, \text{sinc}(n D) = A \frac{\sin(n\pi D)}{\pi n}, \quad \text{sinc}(x) = \frac{\sin(\pi x)}{\pi x}$$

Real trigonometric form (cosine series):

$$p(t) = A D + \sum_{n=1}^{\infty} \frac{2A}{\pi n} \sin(n\pi D) \cos(2\pi n f_0 t)$$

**Key harmonic properties:**

| Duty Cycle $D$ | Harmonic Pattern | Timbre |
|---|---|---|
| 0.50 (square) | Only odd harmonics (1, 3, 5, 7...) | Hollow, woody |
| 0.33 | Every 3rd harmonic cancels (3, 6, 9...) | Reedy, organ-like |
| 0.25 | Every 4th harmonic cancels (4, 8, 12...) | Bright, thin |
| 0.20 | Every 5th harmonic cancels | Nasal |
| 0.10 | Dense cluster up to 10th, then sparse | Piercing, narrow |
| 0.01 | Nearly silent (very narrow pulse) | Click/impulse |
| 0.66 | Same as 0.33 (complement) | Reedy |
| 0.75 | Same as 0.25 (complement) | Bright |

**Harmonic amplitude envelope**: The $|\text{sinc}|$ function creates zeros at $n = k/D$ for integer $k$. As $D$ varies, these null positions sweep across the harmonic series, selectively cancelling and reintroducing partials — this is the spectral mechanism of PWM.

### 3.3 Two-Oscillator Equivalence (Reid 2000)

A PWM pulse wave is mathematically equivalent to the sum of a constant-frequency sawtooth and a frequency-modulated sawtooth:

$$p_{PWM}(t) \approx s_{saw}(t) + s_{saw}(t + \delta(t))$$

where $\delta(t)$ is the time-varying pulse-width-induced delay. This explains why a single PWM oscillator sounds like two detuned oscillators beating: the auditory system interprets the sweeping harmonic nulls as two asynchronous pitch sources.

### 3.4 Modulation Sources

| Source | Range | Effect |
|---|---|---|
| **LFO (triangle)** | 0.1–10 Hz, depth $\pm$0.05–0.45 | Classic PWM animation. Slow = gentle chorus, fast = wobble/tremolo |
| **Envelope (ADSR)** | Per-note | Expressive attack morph (narrow→wide or wide→narrow) |
| **Manual/fixed** | Static $D$ | Selectable pulse width timbre (no animation) |
| **Audio-rate VCO** | $f_m > 20$ Hz | Equivalent to cross-modulation. Sum/difference sidebands, formant generation, chaotic spectra |

### 3.5 Anti-Aliasing (PolyBLEP)

A naive digital pulse wave (phase accumulator vs threshold) has instantaneous transitions that generate infinite harmonics. The PolyBLEP correction removes aliasing by applying a polynomial bandlimited step at each discontinuity.

**Pulse wave requires TWO PolyBLEP corrections per cycle**: one at the rising edge ($\phi=0$) and one at the falling edge ($\phi=D$).

Corrected sample:

$$y[n] = p_{\text{naive}}[n] + \text{blep}(\phi[n]) - \text{blep}((\phi[n] - D) \bmod 1)$$

where $\phi[n] \in [0, 1)$ is the normalized phase and $\Delta = f_0/f_s$ is the phase increment per sample.

The cubic PolyBLEP correction (Tale 2009):

$$\text{blep}(t) = \begin{cases}
2(t/\Delta) - (t/\Delta)^2 - 1 & 0 \le t < \Delta \\
(t/\Delta - 1)^2 + 2(t/\Delta - 1) + 1 & 1-\Delta < t < 1 \\
0 & \text{otherwise}
\end{cases}$$

### 3.6 Computational Complexity

$\mathcal{O}(1)$ per sample per voice: one phase accumulation + one comparison + two cubic polynomial evaluations. Zero memory beyond the phase state. Deterministic per seed, sample-count preserving, zero-drift safe.

### 3.7 Python/NumPy Implementation Sketch

```python
import numpy as np
from typing import Optional

class PulseWidthModulationOscillator:
    """PolyBLEP-antialiased pulse wave oscillator with dynamic PWM."""

    def __init__(self, sample_rate: int = 48000):
        self.sample_rate = sample_rate
        self.phase = 0.0

    @staticmethod
    def _poly_blep(t: float, dt: float) -> float:
        """PolyBLEP correction (Tale cubic). t in [0,1), dt = phase increment."""
        if t < dt:
            t /= dt
            return t + t - t*t - 1.0
        elif t > 1.0 - dt:
            t = (t - 1.0) / dt
            return t*t + t + t + 1.0
        return 0.0

    def render(self, frequency: float, duration: float,
               duty_cycle: float = 0.5,
               modulation: Optional[np.ndarray] = None) -> np.ndarray:
        """Render PWM waveform.

        Args:
            frequency: Fundamental frequency in Hz.
            duration: Render duration in seconds.
            duty_cycle: Base duty cycle (0.05-0.95). 0.5 = square.
            modulation: Optional modulation signal added to duty_cycle.
                       Shape (num_samples,) values in [-0.45, 0.45].
                       If None, static duty_cycle is used.

        Returns:
            np.ndarray of shape (num_samples,)
        """
        num_samples = int(self.sample_rate * duration)
        out = np.zeros(num_samples)
        dt = frequency / self.sample_rate  # phase increment per sample

        for n in range(num_samples):
            # Current duty cycle with modulation
            d = duty_cycle
            if modulation is not None:
                d = np.clip(duty_cycle + modulation[n], 0.01, 0.99)

            # Naive pulse wave
            value = 1.0 if self.phase < d else -1.0

            # PolyBLEP at rising edge (phase = 0)
            value += self._poly_blep(self.phase, dt)

            # PolyBLEP at falling edge (phase = d)
            fall_phase = (self.phase - d) % 1.0
            value -= self._poly_blep(fall_phase, dt)

            out[n] = value

            # Advance phase
            self.phase += dt
            if self.phase >= 1.0:
                self.phase -= 1.0

        return out

    def render_lfo_modulated(self, frequency: float, duration: float,
                              base_duty: float = 0.5,
                              lfo_rate: float = 2.0,
                              lfo_depth: float = 0.25) -> np.ndarray:
        """Render PWM with LFO modulation (triangle wave)."""
        t = np.arange(int(self.sample_rate * duration)) / self.sample_rate
        # Triangle LFO
        lfo = 2.0 * np.abs(2.0 * (t * lfo_rate - np.floor(t * lfo_rate + 0.5))) - 1.0
        lfo = lfo * lfo_depth
        return self.render(frequency, duration, base_duty, lfo)


# Usage example
if __name__ == "__main__":
    import sounddevice as sd

    osc = PulseWidthModulationOscillator(sample_rate=48000)

    # Classic LFO PWM (A4, 4 sec, triangle LFO at 3 Hz, +/-25% depth)
    pwm = osc.render_lfo_modulated(440.0, 4.0, base_duty=0.5,
                                    lfo_rate=3.0, lfo_depth=0.25)
    pwm = pwm / np.max(np.abs(pwm))

    sd.play(pwm, samplerate=48000)
    sd.wait()
```

### 3.8 Envelope Integration

For per-note PWM with envelope modulation:

```python
def adsr_envelope(num_samples: int, sample_rate: int,
                  attack_s: float = 0.01, decay_s: float = 0.1,
                  sustain_level: float = 0.7, release_s: float = 0.3,
                  gate_samples: int = None) -> np.ndarray:
    """Generate ADSR envelope (exponential segments)."""
    if gate_samples is None:
        gate_samples = num_samples
    a = int(attack_s * sample_rate)
    d = int(decay_s * sample_rate)
    r = int(release_s * sample_rate)
    env = np.zeros(num_samples)
    # Attack
    env[:a] = np.linspace(0, 1, a, endpoint=False)
    # Decay
    env[a:a+d] = 1.0 - (1.0 - sustain_level) * np.linspace(0, 1, d, endpoint=False)
    # Sustain
    env[a+d:gate_samples] = sustain_level
    # Release
    rel_start = min(gate_samples, num_samples - r)
    env[rel_start:rel_start+r] = sustain_level * np.linspace(1, 0, r, endpoint=False)
    return env
```

## 4. Musical Elements Framework

| Element | Application |
|---|---|
| **PITCH** | Pulse wave fundamental $f_0$ carries pitch. PWM does NOT alter $f_0$ — pitch stability is a defining feature. At extreme modulation depths (audio-rate PWM near $f_m/f_0$ integer ratios), subharmonic sidebands may create the illusion of pitch shift, but the fundamental remains stable. |
| **RHYTHM** | Inherently continuous. Rhythm shaped by amplitude envelopes (ADSR gating the oscillator) and by LFO-rate PWM creating a rhythmic "wobble" or "pulse" at the modulation rate. Slow PWM (0.1–2 Hz) gives textural animation; faster PWM (4–10 Hz) produces a tremolo-like rhythmic pulse. |
| **HARMONY** | Implicit in the spectrum: duty cycle controls which harmonics are present. $D=0.5$ = odd-only (hollow). $D=0.25$ = every 4th harmonic cancels (bright). $D=0.1$ = dense cluster with nasal quality. Multi-voice PWM (stacked detuned oscillators with independent PWM) produces the classic "string machine" chordal texture. |
| **STRUCTURE** | Macro-form via per-section automation of LFO rate, LFO depth, base duty cycle, and modulation source. A section arc: static narrow pulse → square → slow LFO PWM → fast LFO PWM → audio-rate cross-modulation. Modulation source switching (LFO→envelope→manual→audio-rate) defines sections. |
| **TEXTURE** | Primary expressive dimension. LFO rate = animation speed, LFO depth = width of harmonic sweep (subtle vs extreme), base duty cycle = average brightness. Audio-rate PWM = metallic/chaotic texture. Unison detune + independent per-voice PWM = the classic "thick analog" pad texture. |

## 5. UnitMatrix Integration

PWM operates at the **Absolute layer** (sound production — Synthesis Engines), accepting MIDI note-on/note-off events and generating audio sample-by-sample.

**Voices (rows)**: Each voice has its own oscillator with independent base duty cycle $D_v$, modulation source (LFO/envelope/audio-rate), LFO rate, LFO depth, and modulation waveform shape. Per-voice unison stacks (2–7 detuned oscillators, each with independent PWM phase) produce thick ensemble textures. The classic "supersaw" effect can be approximated by stacking detuned PWM oscillators instead of sawtooths.

**Sections (columns)**: Each section defines the modulation parameters: LFO rate $r_s$, LFO depth $d_s$, base duty cycle $D_s$, modulation waveform (triangle/sine/saw/square/S&H), and audio-rate cross-modulation enable. Section transitions can interpolate modulation parameters (smooth morph) or switch abruptly (contrast). The section's duration in bars determines how many LFO cycles occur.

**Cells (MusicUnit)**: Each cell receives MIDI note → $f_0$, velocity → initial duty cycle offset or LFO depth scaling, duration → output envelope gate. Multi-note cells stack multiple oscillator instances (polyphonic PWM).

**Stage placement in the render chain:**
```
per-row PWM (SP-171) → per-row filter (SP-029/SP-020) → per-row EQ (SP-007) → stereo width (SP-169) → spatialize (SP-021/SP-053) → room tail (SP-009/SP-032/SP-140/SP-148) → bus dynamics (SP-008/SP-107) → loudness (SP-126) → dither (SP-122)
```

**Produce dispatch:**
```python
produce(midi_path, method="SP-171", params={
    "rows": {
        "lead": {
            "oscillator": "pulse",
            "base_duty": 0.5,
            "modulation": {
                "source": "lfo",
                "waveform": "triangle",
                "rate_hz": 3.0,
                "depth": 0.25
            },
            "unison": {"voices": 3, "detune_cents": 7, "pwm_phase_spread": 0.33}
        },
        "pad": {
            "oscillator": "pulse",
            "base_duty": 0.35,
            "modulation": {
                "source": "lfo",
                "waveform": "triangle",
                "rate_hz": 1.5,
                "depth": 0.30
            },
            "unison": {"voices": 5, "detune_cents": 12, "pwm_phase_spread": 0.5}
        },
        "bass": {
            "oscillator": "pulse",
            "base_duty": 0.5,
            "modulation": {
                "source": "envelope",
                "attack_duty": 0.7,
                "decay_duty": 0.3,
                "sustain_duty": 0.4
            }
        }
    },
    "columns": {
        "intro": {"lfo_rate": 0.5, "lfo_depth": 0.1, "base_duty": 0.5},
        "verse": {"lfo_rate": 2.0, "lfo_depth": 0.2, "base_duty": 0.4},
        "chorus": {"lfo_rate": 4.0, "lfo_depth": 0.35, "base_duty": 0.5},
        "bridge": {"lfo_rate": 0.3, "lfo_depth": 0.05, "base_duty": 0.25},
        "outro": {"lfo_rate": 0.5, "lfo_depth": 0.1, "base_duty": 0.5}
    }
})
```

## 6. Comparison to Related Methods

| Method | Relationship |
|---|---|
| **SP-029 Subtractive Synthesis** | PWM is a modulation technique applied to a pulse wave oscillator, which is then typically fed through a subtractive filter chain. SP-171 provides the pulse wave source; SP-029 provides the filter/amplifier shaping. |
| **SP-010/SP-017 FM Synthesis** | Both modulate a waveform parameter at audio rate. FM modulates frequency (producing sidebands); PWM modulates pulse width (producing harmonic null sweeping). FM changes pitch; PWM keeps pitch stable. Complementary: FM = bell/brass, PWM = pad/string/ensemble. |
| **SP-019 Waveshaping** | Both shape a waveform's harmonic content. Waveshaping applies a non-linear function to the amplitude; PWM changes the duty cycle of a binary waveform. Waveshaping can produce any spectrum; PWM produces only sinc-envelope spectra. |
| **SP-030 Phase Distortion** | Both warp a waveform's temporal structure. Phase distortion warps the phase accumulator; PWM changes the comparison threshold. Casio CZ phase distortion is cousin to PWM in implementation (comparator-based). |
| **SP-070 FBAM** | Both use feedback modulation. FBAM feeds back the output to modulate amplitude; PWM uses an external source to modulate duty cycle. Both are $\mathcal{O}(1)$ per sample. |
| **SP-096 Hard Sync** | Both create animated analog timbres. Hard sync resets the phase (spectral formant from master/slave ratio); PWM sweeps the duty cycle (spectral null sweeping). Can be combined: a sync'd pulse oscillator with PWM produces complex evolving spectra. |

## 7. Pitfalls

1. **Aliasing**: Naive pulse wave (phase-comparison) generates infinite harmonics. Without PolyBLEP/minBLEP anti-aliasing, audible aliasing appears above ~2 kHz. PolyBLEP cubic correction is adequate for most pitches but leaves small artifacts above 8 kHz at extreme $D$. MinBLEP or 2× oversampling recommended for critical high-frequency content.

2. **DC offset**: Duty cycles $D \neq 0.5$ produce a DC offset proportional to $D-0.5$. In analog synths this is blocked by coupling capacitors; in digital, a DC blocker (one-pole HPF at ~20 Hz) or AC coupling is essential. Failure to DC-block causes audible thumps when modulating $D$ rapidly.

3. **Extreme duty cycle clipping**: At $D < 0.02$ or $D > 0.98$, the pulse becomes so narrow that the waveform is nearly silent (very short high pulse). Analog synths typically clamp $D$ to 5–95%; digital implementations must clamp or limit modulation depth to prevent signal collapse.

4. **Phase discontinuity on note start**: The phase accumulator starts at 0, meaning the first sample is always at the rising edge (high state). If the envelope opens at this instant, a click can occur. Mitigation: short ramp-in (0.5–2 ms) or phase randomization per note-on.

5. **PolyBLEP edge interaction at extreme $D$**: When $D$ is very small (or very close to 1), the rising and falling edges are less than $2\Delta$ apart, causing the PolyBLEP correction kernels to overlap and interfere. At extreme $D$, the correction is no longer independent per edge. Mitigation: clamp $D$ to $[\Delta, 1-\Delta]$ where $\Delta = f_0/f_s$.

6. **Modulation depth vs. harmonic clarity**: Deep PWM (depth > 0.35) sweeps through many harmonic nulls, producing a "swishing" or "tearing" sound that can be musically distracting. Subtle PWM (depth 0.05–0.15) produces a gentle ensemble/chorus effect without drawing attention to the modulation.

7. **Audio-rate PWM pitch ambiguity**: When $D(t)$ is modulated at audio rate ($f_m > 20$ Hz), the spectrum becomes complex with sum/difference sidebands. At $f_m/f_0$ ratios that are not small integers, the output can sound dissonant or chaotic. This is musically useful for effects but not for pitched material — use with intention.

8. **Comparison to FM (SP-010/SP-017)**: PWM and FM both modulate a waveform parameter at audio rate, but PWM modulates the *pulse width* (keeping pitch stable), while FM modulates the *frequency* (changing pitch). PWM produces harmonic null sweeping; FM produces sideband generation. PWM is more suited to pad/string/ensemble textures; FM excels at bell/brass/bass timbres.

## 8. References

- Reid, G. (2000). "Synth Secrets: Pulse Width Modulation." *Sound on Sound.*
- Stilson, T. & Smith, J. O. (1996). "Alias-Free Digital Synthesis of Classic Analog Waveforms." *ICMC Proceedings*, Stanford CCRMA.
- Välimäki, V. et al. (2010). "Perceptually informed synthesis of bandlimited classical waveforms using integrated polynomial interpolation." *Journal of the Audio Engineering Society* 58(10), 834–848.
- Brandt, E. (2001). "Hard Sync Without Aliasing." *ICMC Proceedings.*
- Tale (2009). "PolyBLEP cubic polynomial." KVR Audio forum thread.
- Roads, C. (1996). *The Computer Music Tutorial.* MIT Press.
- Smith, J. O. (2010). *Physical Audio Signal Processing.* W3K Publishing.
- Fourier, J. (1822). *Théorie analytique de la chaleur.*
- Bristow-Johnson, R. (1996). "Wavetable Synthesis 101: A Fundamental Perspective." *AES Convention* 101.
