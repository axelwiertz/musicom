# Sound Production Method SP-180 — Klatt Cascade/Parallel Formant Synthesizer (KCFS)

**Layer:** absolute (sound production — Synthesis Engines)
**Candidate code path:** `sound/synthesis/klatt_synth.py`

## Overview

The Klatt Cascade/Parallel Formant Synthesizer (KCFS) is a source-filter parametric speech and vocal-timbre synthesizer that generates audio from two parallel synthesis paths: a cascade (series) resonator chain for vowels and a parallel resonator bank with per-formant amplitude controls for fricatives, plosives, and nasals. It is the most widely cited formant synthesis architecture (Klatt 1980, 2552+ citations).

## Architecture

```
                    ┌─ Cascade Branch ─────────────────────────────┐
Glottal Source ────→│ Nasal Zero → Nasal Pole → F1 → F2 → ... → F6 │──→ +6 dB/oct ──┐
 (Rosenberg/LF)     │                      → Radiation Filter      │               │
                    └──────────────────────────────────────────────┘               │
                                                                                   ├──→ Output
                    ┌─ Parallel Branch ───────────────────────────┐               │
Noise Source ──────→│ F1(A1) ─┐                                   │               │
 (Frication)        │ F2(A2) ─┤→ Σ ─→ Output                     │───────────────┘
                    │ F3(A3) ─┤                                   │
                    │ F4(A4) ─┤                                   │
                    │ F5(A5) ─┤                                   │
                    │ F6(A6) ─┘                                   │
                    │ Bypass(AB) ────────────────────────────────→│
                    └──────────────────────────────────────────────┘
Aspiration: noise → same cascade chain (AH amplitude)
```

## Technical Mechanics

### Digital Resonator (Second-Order IIR)

$$H_k(z) = \\frac{A_k}{1 - B_k z^{-1} - C_k z^{-2}}$$

Coefficients from formant frequency $F_k$ and bandwidth $B_k$:

$$C_k = -\\exp(-2\\pi B_k / f_s)$$
$$B_k = 2\\exp(-\\pi B_k / f_s) \\cos(2\\pi F_k / f_s)$$
$$A_k = 1 - B_k - C_k$$

Difference equation: $y_k[n] = A_k x_k[n] + B_k y_k[n-1] + C_k y_k[n-2]$

### Rosenberg Glottal Pulse

$$g(t) = \\begin{cases}
2a t / T_p - a (t/T_p)^2, & 0 \\le t \\le T_p \\\\
a - a (t - T_p)^2 / (T_0 - T_p)^2, & T_p < t \\le T_0 \\\\
0, & T_0 < t \\le T
\\end{cases}$$

### LF Glottal Model

$$U_g(t) = \\begin{cases}
A_0 e^{\\alpha t} \\sin(\\omega_g t), & 0 \\le t \\le T_e \\quad \\text{(open phase)} \\\\
-A_0 \\frac{e^{-\\epsilon(t-T_e)} - e^{-\\epsilon(T_c-T_e)}}{1 - e^{-\\epsilon(T_c-T_e)}}, & T_e < t \\le T_c \\quad \\text{(return phase)}
\\end{cases}$$

### Nasal Antiresonator (Zero)

$$H_{NZ}(z) = 1 - B_{NZ} z^{-1} - C_{NZ} z^{-2}$$

### Radiation Characteristic

$$H_R(z) = 1 - z^{-1} \\quad (+6\\text{ dB/oct})$$

### Full Cascade Output

$$Y_{\\text{cascade}}[n] = \\left( \\prod_{k=1}^{6} H_k(z) \\right) \\cdot H_N(z) \\cdot H_{NZ}(z) \\cdot H_R(z) \\cdot U_g[n]$$

### Full Parallel Output

$$Y_{\\text{parallel}}[n] = \\sum_{k=1}^{6} A_k \\cdot H_k(z) \\cdot U_f[n] + AB \\cdot U_f[n]$$

### Complexity

$\\mathcal{O}(1)$ per sample per voice — ~50 multiplications + 50 additions for the full dual-branch voice. Coefficient update: $\\mathcal{O}(K)$ exponentials/trig per parameter frame.

## Python/NumPy Implementation

```python
import numpy as np

class KlattResonator:
    """Second-order digital resonator (biquad)."""
    def __init__(self):
        self.y1 = 0.0
        self.y2 = 0.0

    def set_coefficients(self, f: float, bw: float, fs: float):
        c = -np.exp(-2 * np.pi * bw / fs)
        b = 2 * np.exp(-np.pi * bw / fs) * np.cos(2 * np.pi * f / fs)
        a = 1.0 - b - c
        self.A, self.B, self.C = a, b, c

    def process(self, x: np.ndarray) -> np.ndarray:
        y = np.zeros_like(x)
        for n in range(len(x)):
            y[n] = self.A * x[n] + self.B * self.y1 + self.C * self.y2
            self.y2 = self.y1
            self.y1 = y[n]
        return y


class KlattSynthesizer:
    """Klatt cascade/parallel formant synthesizer."""

    def __init__(self, fs: float = 16000.0):
        self.fs = fs
        self.formants_cascade = [KlattResonator() for _ in range(6)]
        self.nasal_pole = KlattResonator()
        self.formants_parallel = [KlattResonator() for _ in range(6)]

    def rosenberg_pulse(self, n: int, f0: float, Oq: float = 0.4) -> float:
        T0 = self.fs / f0
        Tp = Oq * T0
        t = n % int(T0)
        if t < Tp:
            return 2 * t / Tp - (t / Tp) ** 2
        elif t < T0:
            return (T0 - t) / (T0 - Tp)
        return 0.0

    def synthesize_frame(self, f0, formant_freqs, formant_bws,
                         AV=60.0, AF=0.0, AH=0.0,
                         parallel_amps=None, n_samples=160,
                         use_cascade=True, use_parallel=True,
                         noise_seed=0) -> np.ndarray:
        rng = np.random.default_rng(noise_seed)
        output = np.zeros(n_samples)

        for i, (f, bw) in enumerate(zip(formant_freqs, formant_bws)):
            self.formants_cascade[i].set_coefficients(f, bw, self.fs)
            self.formants_parallel[i].set_coefficients(f, bw, self.fs)

        if use_cascade and AV > 0:
            AV_lin = 10 ** (AV / 20.0)
            voice = np.array([self.rosenberg_pulse(n, f0) * AV_lin
                              for n in range(n_samples)])
            x = voice.copy()
            for res in self.formants_cascade:
                x = res.process(x)
            x[1:] = x[1:] - x[:-1]  # radiation
            output += x * 0.5

        if use_parallel:
            if AF > 0:
                AF_lin = 10 ** (AF / 20.0)
                noise = rng.uniform(-1, 1, n_samples) * AF_lin
                x_par = noise.copy()
                if parallel_amps:
                    for i, res in enumerate(self.formants_parallel):
                        if i < len(parallel_amps) and parallel_amps[i] > 0:
                            amp = 10 ** (parallel_amps[i] / 20.0)
                            y = res.process(noise * amp)
                            x_par += y
                output += x_par * 0.3

        return output
```

## Musical Elements

| Element | KCFS Control |
|---------|-------------|
| PITCH | $f_0$ from glottal pulse rate; independent of formant envelope |
| RHYTHM | Parameter automation envelopes ($AV$, $AF$, $AH$) |
| HARMONY | Multi-voice stacking at different $f_0$ with shared/allowed formant targets |
| STRUCTURE | Section-level parameter trajectories interpolated across formants and sources |
| TEXTURE | Voiced/breathy/fricated balance via $AV/AH/AF$ mix; $O_q$ controls pressed↔breathy |

## UnitMatrix Integration

- **Voices**: Independent Klatt instances with per-voice $(f_0, F_{1..6}, AV, AF, AH, O_q)$
- **Sections**: Parameter target vectors with frame interpolation between sections
- **Cells**: Per-voice, per-section parameter trajectories producing sample-count-exact audio

## References

1. Klatt, D. H. (1980). "Software for a cascade/parallel formant synthesizer." *JASA* 67(3), 971–995.
2. Klatt, D. H. & Klatt, L. C. (1990). "Analysis, synthesis, and perception of voice quality variations." *JASA* 87(2), 820–857.
3. Fant, G. (1960). *Acoustic Theory of Speech Production*. Mouton.
4. Rosenberg, A. E. (1971). "Effect of glottal pulse shape on the quality of natural vowels." *JASA* 49(2B), 583–590.
5. Stevens, K. N. (1998). *Acoustic Phonetics*. MIT Press.
6. Weenink, D. (2009). "The KlattGrid speech synthesizer." *Interspeech 2009*, 2047–2050.