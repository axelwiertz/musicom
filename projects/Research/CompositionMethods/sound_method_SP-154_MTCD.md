# Sound Production Method SP-154 — Multi-Tap Cross-Feedback Delay Synthesis (MTCD)

## Overview

- **SP-ID**: SP-154
- **Name**: Multi-Tap Cross-Feedback Delay Synthesis (MTCD)
- **Acronym**: MTCD
- **Layer**: absolute — sound production (Post-Processing / DSP)
- **One-line**: Reads N independent taps from a shared delay buffer with per-tap gain, pan, filter, feedback, and cross-feedback routing (L→R ping-pong) for rhythmic echo patterns and spatial effects.
- **Candidate code path**: `sound/effects/multitap_delay.py`

## Source

- Zölzer, U. (2002/2011). *DAFX — Digital Audio Effects*. Wiley. §2 "Delays", §9 "Audio Effects". Multi-tap delay lines as FIR/IIR comb filters with multiple read heads.
- Eventide H90/H9000 UltraTap / MultiTap algorithm (2018–2024): N independent delay taps from a shared buffer, feedback routing with cross-feed, per-tap level/pan/filter, tempo sync, and diffusion.
- Databroth (2022). "Multi-Tap Delays." *databroth.com* — design patterns for N-tap rhythmic delay architectures.
- Smyth, T. (2019). "Multi-Tap Delay Line." *Music 206: Introduction to Delay and Filters II*, UC San Diego. Difference equation: $y[n] = \sum_{k=0}^{K-1} b_k x[n - M_k]$.
- DATTORRO, J. (2000). "The Dattorro Dimension-Effect Design." *Stanford CCRMA* — allpass diffusion networks in delay feedback paths.
- Audient (2024). "Delay Types Explained." — ping-pong delay as cross-coupled stereo delay lines with L→R cross-feedback.

## Layer

**absolute** — sound production (Post-Processing / DSP). Per LAYER_ARCHITECTURE.md every SP method is absolute (symbolic MIDI → rendered WAV/OGG). MTCD consumes rendered per-voice or per-bus audio buffers and emits stereo audio of identical length; it holds no timing authority, emits no events, and decides nothing about composition.

## Description

**Multi-Tap Cross-Feedback Delay Synthesis (MTCD)** generates complex rhythmic echo patterns and spatial effects by reading multiple independently-configurable taps from a shared delay buffer (or stereo buffer pair). Each tap has its own delay time, gain, panning, lowpass/highpass filtering, and optional feedback routing — including cross-feedback between left and right channels for classic ping-pong delay. The method generalises the single-output comb filter (SP-013) and the modulated delay line (SP-059) into a universal time-domain delay architecture.

### Six canonical modes

1. **Multi-Tap Delay** — N taps at different delays, each with independent level gain, creating N discrete echoes from one input hit. Tap spacing can be rhythmic (eighth notes, dotted values) or free. No feedback per tap (feed-forward only).

2. **Multi-Tap with Feedback** — Each tap's output is written back to the delay buffer at its tap position, creating repeating echo trails with independent decay rates per tap. Feedback gain per tap $g_{fb,i}$ controls the number of repeats per stream.

3. **Ping-Pong / Cross-Feedback Delay** — Stereo mode: the left output feeds into the right delay line input, and vice versa. A mono input bounces alternatingly L→R→L→R (ping-pong). Feedback gain and per-channel filtering shape the stereo decay.

4. **Filtered Multi-Tap** — Each tap's output is routed through a one-pole lowpass/highpass or peaking filter before output and feedback. High-frequency damping per tap darkens later repeats independent of other taps.

5. **Tempo-Synced Pattern Delay** — Tap times snap to note-value grid: quarter, dotted-eighth, eighth, triplet. A pattern of N taps at specific note values creates a rhythmic motif that repeats and decays over the bar.

6. **Diffused / Smeared Delay** — The delay buffer output passes through a small allpass diffusion network (2-4 cascade allpasses, coefficient $g_a \approx 0.5$–$0.7$) before or after the taps, smearing discrete echoes into a wash/ambience.

## Technical Mechanics

### Core difference equation (feed-forward, K taps)

$$y[n] = b_0 x[n] + \sum_{i=1}^{K} b_i \, x[n - M_i]$$

$M_i = \text{round}(\tau_i f_s)$ (delay in samples), $\tau_i$ = delay time (s), $b_i$ = tap gain (linear), $b_0$ = dry gain.

### With per-tap feedback (IIR comb per tap)

$$x[n + M_i] \mathrel{+}= g_{fb,i} \cdot y_i[n]$$

where $y_i[n] = b_i \cdot x[n - M_i]$, $g_{fb,i} \in [0, 0.99]$.

Decay time: $$T_{60,i} = \frac{-3 M_i / f_s}{\log_{10} |g_{fb,i}|} \quad \text{s}$$

### Per-tap filtering

$$y_{f,i}[n] = \alpha_i \, y_{f,i}[n-1] + (1 - \alpha_i) \, y_i[n]$$

$$\alpha_i = \exp\!\big(-2\pi f_{c,i} / f_s\big), \quad f_{c,i} = \text{cutoff (Hz)}$$

### Ping-pong / cross-feedback (stereo)

$$x_L[n + M_{L\to R}] \mathrel{+}= g_{\text{cross}} \cdot y_{R}[n]$$
$$x_R[n + M_{R\to L}] \mathrel{+}= g_{\text{cross}} \cdot y_{L}[n]$$

### Per-tap panning (stereo output)

$$y_L[n] = \sum_{i=1}^{K} \sqrt{1 - p_i} \cdot y_{f,i}[n], \quad y_R[n] = \sum_{i=1}^{K} \sqrt{p_i} \cdot y_{f,i}[n]$$

$p_i \in [0, 1]$ (pan position).

### Tempo sync

$$\tau_i = \frac{60}{\text{BPM}} \cdot r_i$$

$r_i$ = note value ratio (1 = quarter, 0.5 = eighth, 1.5 = dotted-quarter, $\frac13$ = triplet-eighth).

### Allpass diffusion in feedback path

Cascade of $J$ first-order allpass filters:

$$y_d[n] = -g_a \, y[n] + y[n - \Delta] + g_a \, y_d[n - \Delta]$$

$g_a \in [0, 0.9]$, $\Delta \approx 5$–$30$ ms.

### Ducking feedback

$$g_{fb,i}[n] = g_{fb,i}^0 \cdot \big(1 - \text{duc}_i \cdot e_{\text{env}}[n]\big)$$

$e_{\text{env}}[n]$ = input envelope (0–1), one-pole smoothed.

## Python / NumPy Implementation Sketch

```python
import numpy as np
from dataclasses import dataclass

@dataclass
class TapConfig:
    delay_samples: int      # M_i
    gain: float             # b_i (linear)
    feedback: float         # g_fb,i
    pan: float              # p_i ∈ [0,1]
    cutoff_hz: float = 20000.0  # f_c,i
    duck: float = 0.0       # ducking depth

class MultitapDelayDSP:
    """Multi-tap cross-feedback stereo delay engine."""
    
    def __init__(self, max_delay_sec=4.0, sr=48000, max_taps=16):
        self.sr = sr
        self.buf_len = int(max_delay_sec * sr)
        self.buf_L = np.zeros(self.buf_len)
        self.buf_R = np.zeros(self.buf_len)
        self.wp = 0
        self.taps: list[TapConfig] = []
        self.alpha_vals = np.zeros(max_taps)  # per-tap LP coeffs
        self.filt_state_L = np.zeros(max_taps)
        self.filt_state_R = np.zeros(max_taps)
        self.env = 0.0  # ducking envelope follower state
        
    def set_taps(self, taps: list[TapConfig]):
        self.taps = taps
        for i, t in enumerate(taps):
            self.alpha_vals[i] = np.exp(-2 * np.pi * t.cutoff_hz / self.sr) \
                if t.cutoff_hz < self.sr / 2 else 0.0
            
    def process(self, x_L: np.ndarray, x_R: np.ndarray = None) -> tuple:
        """Process stereo input, return (y_L, y_R) of same length."""
        N = len(x_L)
        y_L = np.zeros(N)
        y_R = np.zeros(N)
        
        if x_R is None:
            x_R = x_L
        
        for n in range(N):
            # Write input + feedback into buffer
            self.buf_L[self.wp] = x_L[n]
            self.buf_R[self.wp] = x_R[n]
            
            # Read each tap
            out_L = 0.0
            out_R = 0.0
            
            for i, t in enumerate(self.taps):
                # Read delay tap from left and right buffers
                rp = (self.wp - t.delay_samples) % self.buf_len
                tap_L = self.buf_L[rp]
                tap_R = self.buf_R[rp]
                
                # Per-tap filter
                self.filt_state_L[i] = self.alpha_vals[i] * self.filt_state_L[i] \
                    + (1 - self.alpha_vals[i]) * tap_L
                self.filt_state_R[i] = self.alpha_vals[i] * self.filt_state_R[i] \
                    + (1 - self.alpha_vals[i]) * tap_R
                
                # Apply gain and pan
                g_L = t.gain * np.sqrt(1.0 - t.pan)
                g_R = t.gain * np.sqrt(t.pan)
                out_L += g_L * self.filt_state_L[i]
                out_R += g_R * self.filt_state_R[i]
                
                # Feedback (ducking-modulated)
                fb = t.feedback * (1.0 - t.duck * self.env)
                write_pos = (self.wp + t.delay_samples) % self.buf_len
                self.buf_L[write_pos] += fb * tap_L
                self.buf_R[write_pos] += fb * tap_R
            
            # Output
            y_L[n] = out_L
            y_R[n] = out_R
            
            # Envelope follower (for ducking)
            self.env = 0.999 * self.env + 0.001 * abs(x_L[n] + x_R[n]) / 2.0
            
            # Advance write pointer
            self.wp = (self.wp + 1) % self.buf_len
        
        return (y_L, y_R)
    
    def reset(self):
        """Flush buffer (section boundary)."""
        self.buf_L.fill(0.0)
        self.buf_R.fill(0.0)
        self.filt_state_L.fill(0.0)
        self.filt_state_R.fill(0.0)
        self.env = 0.0
        self.wp = 0
```

## References

- Zölzer, U. *DAFX — Digital Audio Effects*, 2nd ed. Wiley, 2011.
- Eventide Inc. "H90 Algorithms Reference: MultiTap, UltraTap." 2024.
- Databroth. "Multi-Tap Delays." *databroth.com*, Aug 2022.
- Smyth, T. "Multi-Tap Delay Line Example." *Music 206*, UC San Diego, 2019.
- Dattorro, J. "The Dattorro Dimension-Effect Design." Stanford CCRMA, 2000.