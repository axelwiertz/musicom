# Sound Production Method SP-156 — Shimmer / Pitch-Shifted Feedback Reverb (SHRV)

## Overview

- **SP-ID**: SP-156
- **Name**: Shimmer / Pitch-Shifted Feedback Reverb (SHRV)
- **Acronym**: SHRV
- **Layer**: absolute — sound production (Post-Processing / DSP)
- **One-line**: Pitch-shifter inserted inside a reverb's feedback loop to generate infinite harmonic overtone cascades, creating an ethereal "celestial" wash.
- **Candidate code path**: `sound/effects/shimmer_reverb.py`

## Source

- Zhang, J. (2018). "Shimmer Audio Effect: A Harmonic Reverberator." CCRMA, Stanford University. — FDN + phase-vocoder architecture.
- Valhalla DSP (2010). "Valhalla Shimmer." — Cascaded allpass diffuser + granular pitch shifter.
- Eventide (2020). "ShimmerVerb." — Dual parallel pitch shifters in FDN.
- DuskVerb (2023). "Shimmer Engine." — 8-channel Hadamard FDN with granular pitch shifter.
- Zölzer, U. (2011). *DAFX*, 2nd ed. — Phase vocoder TSM (Ch. 7), FDN (Ch. 3).
- Laroche & Dolson (1999). *IEEE Trans. SAP* 7(3): 323–332. — Phase-locked PV pitch shifting.
- Smith, J. O. (2010). *Physical Audio Signal Processing*. — FDN/Hadamard theory.
- Eno, B. & Lanois, D. (1980s). Original hardware shimmer: AMS DMX 15-80S → Lexicon 224.

## Architecture

### Core block diagram

```
x[n] → (+) → REVERB (FDN or cascaded allpass) → y[n] (wet out)
           ↑                                      ↓
           ← PITCH SHIFTER ← feedback_gain (g_fb)
```

### Two architectural families

**Family A — Cascaded Allpass Diffuser (Valhalla approach)**
- M stages of allpass filters in series
- Each stage: `y_m[n] = -g_m·x_m[n] + x_m[n-τ_m] + g_m·y_m[n-τ_m]`
- Gaussian impulse response (Central Limit Theorem) — slow fade-in/fade-out
- Randomised modulation per diffusor for mode smearing
- Pitch shifter: granular (overlapping windows with randomized grain boundaries)
- Result: "backwards reverb" texture at low diffusion, orchestral wash at high diffusion

**Family B — FDN (CCRMA/DuskVerb approach)**
- N-channel Hadamard FDN (N=8–16)
- Coprime prime-delay lines, unitary feedback matrix
- Per-channel one-pole damping filters
- Pitch shifter: phase vocoder (Laroche-Dolson TSM + resampling)
- Internal buffer 2048–4096 samples (46–93 ms latency at 44.1 kHz)

### Pitch shifter (phase vocoder)

1. STFT of analysis frames at hop $R_a$
2. Estimate instantaneous frequency from phase difference across frames
3. Lock phases for pitch peaks (Laroche-Dolson)
4. Set synthesis hop $R_s = \alpha R_a$ with $\alpha = 2^{r/12}$
5. IFFT + overlap-add → time-stretched signal
6. Resample by $1/\alpha$ → pitch-shifted signal at original length

### Feedback loop

$$x_{\text{loop}}[n] = x_{\text{dry}}[n] + g_{\text{fb}}\; S(y_{\text{reverb}}[n - \tau_{\text{ps}}])$$

### DC blocker

$$y[n] = x[n] - x[n-1] + 0.999\,y[n-1]$$

### Power-complementary wet/dry mix

$$y_{\text{wet}}[n] = \sqrt{1-m}\;x_{\text{dry}}[n] + \sqrt{m}\;y_{\text{reverb}}[n]$$

## Implementation Sketch (Python/NumPy)

```python
import numpy as np
from scipy.signal import stft, istft

class ShimmerReverb:
    def __init__(self, sr=44100, n_channels=8, mode='cascaded_allpass'):
        self.sr = sr
        self.mode = mode
        # FDN parameters
        self.n = n_channels
        # Coprime prime delays (in samples): 599, 719, 929, 1151, 1399, 1811, 2179, 2579
        self.delays = [599, 719, 929, 1151, 1399, 1811, 2179, 2579][:n_channels]
        # Hadamard matrix (normalized)
        from scipy.linalg import hadamard
        self.A = hadamard(n_channels, dtype=np.float32) / np.sqrt(n_channels)
        # State buffers
        self.bufs = [np.zeros(d) for d in self.delays]
        self.idx = [0] * n_channels
        # Damping one-pole
        self.damping = 0.5  # HF damping coefficient
        # Pitch shifter state
        self.ps_buffer = np.zeros(2048)
        self.ps_idx = 0

    def pitch_shift_pv(self, x, semitones=12):
        """Phase vocoder pitch shift (wrapper stub)."""
        alpha = 2 ** (semitones / 12.0)
        # Stretch via phase vocoder
        f, t, Zxx = stft(x, fs=self.sr, npershot=1024, noverlap=768)
        # Phase manipulation (simplified — real impl needs phase locking)
        _, x_stretched = istft(Zxx, fs=self.sr, npershot=1024, noverlap=768,
                               input_onesided=True)
        # Resample
        n_out = int(len(x_stretched) / alpha)
        indices = np.arange(n_out) * alpha
        x_shifted = np.interp(indices, np.arange(len(x_stretched)), x_stretched)
        return x_shifted[:len(x)]

    def process_cascaded_allpass(self, x, diffusion=0.8, size_ms=2000):
        """M-stage cascaded allpass diffuser with in-loop pitch shift."""
        M = 8
        size_samps = int(size_ms * self.sr / 1000)
        allpass_bufs = [np.zeros(size_samps // (i+2)) for i in range(M)]
        allpass_idx = [0] * M
        x_fb = x.copy()
        feedback = np.zeros_like(x)
        for n in range(len(x)):
            sig = x[n] + feedback[n]
            # Allpass cascade
            for m in range(M):
                buf = allpass_bufs[m]
                idx = allpass_idx[m]
                d = buf[idx]
                buf[idx] = sig
                sig = -diffusion * sig + d + diffusion * buf[idx]
                allpass_idx[m] = (idx + 1) % len(buf)
            feedback[n] = sig  # raw feedback from diffuser output
        # Apply pitch shift to feedback and re-route
        fb_shifted = self.pitch_shift_pv(feedback, semitones=12)
        # Mix dry + wet
        return x * 0.5 + fb_shifted * 0.5
```

## Musical Elements Framework

| Element | Description |
|---------|-------------|
| PITCH | Harmonically-doubled overtone cascade. +12 semitones: C4→C5→G5→C6→E6, preserving harmonic relationships of input chord. |
| RHYTHM | Secondary — shimmer smears transients. Best on sustained material. Low diffusion = pitch-shifted echo ("pitch delay"). |
| HARMONY | Shift interval selects colour: +12=consonant octave, +7=dominant tension, +5=bright open, +3=dark ambiguous. Dual mode fills both registers. |
| STRUCTURE | Per-section automation of feedback, shift, diffusion, size, colour, mix. Cumulative cascade builds intensity across a section. |
| TEXTURE | Low feedback=subtle wider reverb. Moderate feedback=orchestral string swell. High feedback=infinite self-sustaining harmonic drone. |

## UnitMatrix Integration

- **Rows (Voices)**: Per-voice shimmer parameters. Lead vocal = +12, 40% wet. Pad = +7, 75% wet. Bass = −12, 30% wet. Drums = bypassed.
- **Columns (Sections)**: Per-section automation curves. Verse=low fb, chorus=high fb+12st. Each section transitions via crossfade.
- **Cells (MusicUnit)**: Per-cell `shimmer_bypass` and `shimmer_reseed` overrides.

Post-chain position: **source → EQ → SHRV → spatialize → room → dynamics → loudness → dither**

Produce dispatch:
```python
produce(midi_path, method="SP-156", params={
    "rows": {"lead": {"pitch_shift": 12, "feedback": 0.4, "diffusion": 0.8, "wet_mix": 0.5, "color": "bright"},
             "pad": {"pitch_shift": 7, "feedback": 0.7, "diffusion": 0.9, "wet_mix": 0.75, "color": "dark"},
             "bass": {"pitch_shift": -12, "feedback": 0.3, "wet_mix": 0.3},
             "drums": {"bypass": True}},
    "columns": {"verse": {"pitch_shift": 7, "feedback": 0.25, "wet_mix": 0.35},
                "chorus": {"pitch_shift": 12, "feedback": 0.65, "wet_mix": 0.65, "color": "dark"},
                "bridge": {"pitch_shift": -5, "feedback": 0.4, "wet_mix": 0.5},
                "outro": {"pitch_shift": 12, "feedback": 0.8, "wet_mix": 0.7, "color": "dark"}}})
```

## Pitfalls

1. **Metallic artefacts**: Clean PV feedback at high gain rings. Mitigate with randomized grain boundaries, HF damping, high diffusion.
2. **Latency**: PV requires 2048–4096 sample buffer. Use granular or SOLA for low-latency.
3. **Percussive incompatibility**: Transients trigger unnatural ring. Bypass shimmer on percussive voices.
4. **DC accumulation**: FB > 0.95 can drift. Use DC blocker: `y[n] = x[n]-x[n-1]+0.999*y[n-1]`.
5. **Stereo collapse**: Mono-in-stereo-out narrows image. Use true-stereo allpass networks or per-channel FDN decorrelation.
6. **CPU**: FDN+N + PV is heavy. Partitioned FDN + optimised Laroche-Dolson reduces cost.

## References

1. Zhang (2018). CCRMA Stanford — FDN+PV shimmer.
2. Valhalla DSP (2010). Cascaded allpass diffuser + granular pitch shift.
3. Eventide (2020). Dual PV shifter + FDN.
4. Laroche & Dolson (1999). Phase-locked PV. *IEEE Trans. SAP* 7(3).
5. Smith (2010). FDN/Hadamard. *PASP* online book.
6. Zölzer (2011). *DAFX* 2nd ed.