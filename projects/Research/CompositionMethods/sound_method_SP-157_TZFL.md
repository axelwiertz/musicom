# Sound Production Method SP-157 — Through-Zero Flanging / Barberpole Flanging (TZFL)

**Layer:** absolute (Post-Processing / DSP)  
**Candidate code path:** `sound/effects/through_zero_flanger.py`

---

## Overview

Through-Zero Flanging (TZFL), also called **Barberpole Flanging**, creates an infinite ascending or descending sweep of spectral notches — the Shepard-Risset illusion applied to comb filtering. Two synchronized delay lines with crossfade switching produce a seamless, unidirectional notch motion that never reverses. The effect is analogous to the "barberpole" barber shop sign (a stripe climbing endlessly), hence the name.

Three implementation architectures exist, with the synchronized dual flanger being the primary:

1. **Synchronized Dual Flanger** (Esqueda–Välimäki 2015, DAFx-15): Two delay lines with 90°-phase-offset LFOs, crossfaded at wrap-around to hide resets.
2. **Cascaded Parametric Notch Filter Network** (Shepard-Risset phaser): M notch filters spaced one octave apart with raised-cosine gain envelope, cyclically reset.
3. **SSB Modulation + Delay** (Harald Bode 1960s): Frequency-shifted signal mixed with original through delay line; spectral delay (allpass chain) for octave-spaced warping.

---

## Technical Mechanics

### 1. Synchronized Dual Flanger Architecture

The basic flanger (feedforward comb filter):

$$y[n] = x[n] + g \\cdot x[n - d(n)]$$

where $d(n)$ is the time-varying delay in samples and $g \\in (0,1]$ is the depth. The comb magnitude response:

$$|H(\\omega, n)| = \\sqrt{1 + g^2 + 2g \\cos(\\omega d(n))}$$

Notch frequencies: $$f_k = \\frac{(2k+1) f_s}{2 d(n)}, \\quad k = 0, 1, 2, \\dots$$

**Sawtooth LFO** (ascending, modulo counter):

$$s(n) = (D_{\\max} - D_{\\min})\\,[(n\\Delta) \\bmod 1] + D_{\\min}$$

where $\\Delta = \\rho / f_s$ and $\\rho$ is the sweep rate in Hz.

**Descending sweep** uses the horizontal flip:

$$s'(n) = (D_{\\max} + D_{\\min}) - s(n)$$

**Dual delay crossfade**: Two delay lines with 90°-phase-shifted LFOs. Gains follow:

$$g_1(t) = \\cos^2(\\pi t / 2), \\quad g_2(t) = \\sin^2(\\pi t / 2)$$

where $t = (n\\Delta) \\bmod 1$ is the intra-cycle phase. The crossfade sums to unity: $g_1^2(t) + g_2^2(t) = 1$ (equal-power).

**Fractional delay interpolation** (3rd-order Lagrange):

$$y[n] = \\sum_{k=-1}^{2} L_k(\\delta)\\,x[n - \\lfloor d_f \\rfloor + k]$$

where $\\delta = d_f - \\lfloor d_f \\rfloor$ is the fractional part and $L_k$ are Lagrange basis polynomials:

$$L_{-1} = -\\frac{\\delta(\\delta-1)(\\delta-2)}{6}, \\quad
L_0 = \\frac{(\\delta+1)(\\delta-1)(\\delta-2)}{2}, \\quad
L_1 = -\\frac{(\\delta+1)\\delta(\\delta-2)}{2}, \\quad
L_2 = \\frac{(\\delta+1)\\delta(\\delta-1)}{6}$$

### 2. Cascaded Notch Filter Phaser

A network of $M$ parametric EQ notch filters with center frequencies one octave apart:

$$f_c(m,k) = f_0 \\, 2^{[K(m-1) + k - 1]/K}, \\quad K = \\lfloor f_s / \\rho \\rfloor$$

Gain envelope (inverted raised-cosine):

$$L_c(m,k) = L_{\\min} + \\frac{(L_{\\max} - L_{\\min})(1 - \\cos[\\theta(m,k)])}{2}$$

$$\\theta(m,k) = 2\\pi \\frac{(m-1)K + k - 1}{MK}$$

Parametric EQ (cut mode) transfer function:

$$H(z) = \\frac{\\frac{1+G\\beta}{1+\\beta} - 2\\frac{\\cos(2\\pi f_c/f_s)}{1+\\beta}z^{-1} + \\frac{1-G\\beta}{1+\\beta}z^{-2}}
               {1 - 2\\frac{\\cos(2\\pi f_c/f_s)}{1+\\beta}z^{-1} + \\frac{1-\\beta}{1+\\beta}z^{-2}}$$

where $G = 10^{L_c/20}$, $\\beta = \\sqrt{\\frac{G_B^2-1}{G^2-G_B^2}}\\tan\\left(\\frac{\\Delta\\omega}{2}\\right)$, constant Q is $Q = \\frac{2\\pi f_c}{\\Delta\\omega f_s}$, and $G_B^2 = (1+G^2)/2$.

Filter resets require state-variable forwarding (Välimäki–Laakso transient cancellation) to prevent clicks.

### 3. SSB Modulation + Delay

Combined amplitude of original and frequency-shifted signal through delay $\\tau$:

$$A(t) = \\sqrt{2 + 2\\cos(\\omega_o t - \\omega_o \\tau - \\omega \\tau)}$$

Notch spacing is linear with a plain delay. Spectral delay using first-order allpass:

$$A^D(z) = \\left(\\frac{a + z^{-1}}{1 + a z^{-1}}\\right)^D, \\quad -1 < a < 1$$

warps notch distribution to logarithmic (octave) spacing. The frequency shift $\\rho = \\omega_o / 2\\pi$ controls sweep direction and rate.

---

## Python/NumPy Implementation Sketch

```python
import numpy as np

class ThroughZeroFlanger:
    """
    Through-Zero Barberpole Flanger — Synchronized Dual Flanger.
    
    Creates an endless ascending or descending comb filter sweep
    by crossfading between two delay lines with 90°-offset LFOs.
    """
    
    def __init__(self, rate_hz=0.1, d_min=44, d_max=66, depth=0.7,
                 feedback=0.0, fs=44100, frac_order=3, direction='ascend'):
        self.rate = rate_hz          # Sweep rate in Hz
        self.d_min = d_min           # Min delay in samples
        self.d_max = d_max           # Max delay in samples
        self.depth = depth           # Wet mix gain (0-1)
        self.feedback = feedback     # Feedback gain (0-<1)
        self.fs = fs                 # Sample rate
        self.frac_order = frac_order # Lagrange interpolation order
        self.direction = direction   # 'ascend' or 'descend'
        
        max_delay = int(d_max) + frac_order + 2
        self.buf1 = np.zeros(max_delay)  # Circular buffer 1
        self.buf2 = np.zeros(max_delay)  # Circular buffer 2
        self.wp = 0                      # Write pointer
        
        self.phase = 0.0                 # LFO phase
        self.delta = rate_hz / fs        # Phase increment per sample
    
    def _lagrange3(self, buf, rp, frac):
        """3rd-order Lagrange fractional delay read."""
        v0 = buf[(rp + 0) % len(buf)]
        v1 = buf[(rp + 1) % len(buf)]
        v2 = buf[(rp + 2) % len(buf)]
        v3 = buf[(rp + 3) % len(buf)]
        c0 = -frac*(frac-1)*(frac-2)/6.0
        c1 = (frac+1)*(frac-1)*(frac-2)/2.0
        c2 = -(frac+1)*frac*(frac-2)/2.0
        c3 = (frac+1)*frac*(frac-1)/6.0
        return c0*v0 + c1*v1 + c2*v2 + c3*v3
    
    def process(self, x):
        y = np.zeros_like(x)
        fb_state = 0.0
        
        for n in range(len(x)):
            # Delay values for lines 1 and 2 (90° offset)
            t1 = self.phase % 1.0
            t2 = (self.phase + 0.25) % 1.0  # 90° = 0.25 cycle
            
            if self.direction == 'ascend':
                d1 = self.d_min + (self.d_max - self.d_min) * t1
                d2 = self.d_min + (self.d_max - self.d_min) * t2
            else:
                d1 = self.d_max - (self.d_max - self.d_min) * t1
                d2 = self.d_max - (self.d_max - self.d_min) * t2
            
            # Crossfade gains (equal-power)
            g1 = np.cos(np.pi * t1 / 2.0)**2
            g2 = np.sin(np.pi * t1 / 2.0)**2
            
            # Write to delay buffers (with feedback)
            self.buf1[self.wp] = x[n] + self.feedback * fb_state
            self.buf2[self.wp] = x[n] + self.feedback * fb_state
            
            # Fractional delay reads
            delayed1 = self._lagrange3(self.buf1, 
                (self.wp - int(d1) - 1) % len(self.buf1), d1 % 1.0)
            delayed2 = self._lagrange3(self.buf2,
                (self.wp - int(d2) - 1) % len(self.buf2), d2 % 1.0)
            
            # Output: dry + crossfaded comb filter
            y[n] = x[n] + self.depth * (g1 * delayed1 + g2 * delayed2)
            
            fb_state = g1 * delayed1 + g2 * delayed2
            self.phase += self.delta
            self.wp = (self.wp + 1) % len(self.buf1)
        
        return y
```

---

## Musical Elements Framework

| Element | TZFL Contribution |
|---|---|
| **PITCH** | Preserved. No pitch shift or harmonic modification. |
| **RHYTHM** | Sweep rate $\\rho$ adds an independent rhythmic macro-pulse. Tempo-sync mode. |
| **HARMONY** | No harmonic transformation, but spectral suppression shifts perceived chord balance. |
| **STRUCTURE** | Per-section parameters automate across UnitMatrix columns. |
| **TEXTURE** | Primary target: adds shimmer, thickness, and moving comb-filter resonance. |

---

## UnitMatrix Integration

- **Voices (rows)**: Each voice gets independent $\\rho$, depth, delay range, feedback, direction.
- **Sections (columns)**: Per-section automation of all parameters. Bypass-per-section.
- **Cells (MusicUnit)**: Sample-count preserving process on rendered voice-section audio.

---

## References

1. Esqueda, F., Välimäki, V., & Parker, J. (2015). "Barberpole Phasing and Flanging Illusions." *Proc. DAFx-15*, Madrid, pp. 1–12.
2. Zölzer, U. (2011). *DAFX: Digital Audio Effects*, 2nd ed. Wiley, Ch. 3.
3. Bode, H. (1960s/2006). "Barberpole Phaser." AES Preprint.
4. Välimäki, J. & Laakso, T. I. (1998). "Suppression of Transients in Variable Recursive Digital Filters." *IEEE Trans. Signal Process.*, 46(12), 3408–3414.
5. Eventide Inc. (1976). *Instant Flanger User Guide.*