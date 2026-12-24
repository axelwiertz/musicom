# SP-174 — Parametric Equalization (PEQ)

**ID:** SP-174
**Layer:** absolute — sound production (Post-Processing / DSP)
**Category:** Multi-Band Frequency Shaping / Mix-Stage EQ
**Candidate code path:** `sound/effects/parametric_eq.py`
**Pipeline hook:** per-voice insert after synthesis (SP-001/SP-029/SP-141), before dynamics (SP-008/SP-107), before master bus processing.
**Produce dispatch:** `workflows.musicom_workflow.produce(method="SP-174")`
**One-line:** Cascaded biquad IIR filter bank with five filter types (peaking, low-shelf, high-shelf, lowpass, highpass) per band, each with independent $f_0$, $G$ (dB), and $Q$ controls — the foundational mix-stage tonal shaping tool.

---

## 1. Overview

Parametric Equalization (PEQ) is the most fundamental and widely-used audio mixing tool. It shapes frequency response using a cascade of second-order IIR biquad filters, each implementing one of five standard EQ curves. Unlike graphic EQs (fixed frequency bands) or shelving-only tone controls, parametric EQ offers continuous, independent control over three parameters per band:

- **Frequency $f_0$**: The center (peaking) or corner (shelf/cutoff) frequency.
- **Gain $G$**: Boost or cut in dB, applied at $f_0$ (peaking) or asymptotically (shelf).
- **Quality factor $Q$**: Bandwidth inversely proportional to $Q$; higher $Q$ = narrower band.

The five filter types cover every EQ use case in mix engineering:

| Filter Type | Use Case |
|-------------|----------|
| Peaking (Bell) | Resonance suppression, presence boost, frequency correction |
| Low Shelf | Bass cut/boost, mud reduction, warmth enhancement |
| High Shelf | Air/presence boost, dullness correction, de-essing assist |
| Lowpass | Lo-fi effect, sub-bass isolation, feedback prevention |
| Highpass | DC offset removal, rumble filtering, thinning muddy sources |

Why this is a missing method rather than a footnote to an existing one:

| Existing | What it does | Why PEQ is different |
|----------|-------------|---------------------|
| **SP-007** (Spectral Masking EQ) | Mid/side EQ for masking reduction only | Not a general EQ; operates on stereo matrix, not bands |
| **SP-020** (ZDF State Variable Filter) | Single resonant multimode analog-emulation filter | One filter only; no multi-band, no shelf types |
| **SP-106** (Phaser) | Modulated allpass notch sweep | Creative effect, not fixed EQ; no gain control |
| **SP-114** (Spectral Dynamics) | STFT-domain per-band dynamics | FFT-based with latency; not parametric IIR |
| **SP-115** (Auto-Wah) | Envelope-driven filter sweep | Effect only; no static EQ mode |
| **SP-158** (Multiband Crossover Dynamics) | Fixed crossover LR4 filters + dynamics | No bell/shelf parametric bands; crossover-based only |

No SP method owned the parametric IIR filter bank, so the catalogue had no way to perform simple frequency correction, resonance suppression, or tonal balance without reaching for an FFT-based method (SP-114/SP-026) or a single-resonance filter (SP-020).

---

## 2. History & Sources

- **Bristow-Johnson, R. (1997).** "Cookbook Formulae for Audio EQ Biquad Filter Coefficients." music-dsp mailing list / W3C Audio EQ Cookbook. The canonical reference; all coefficient formulas in this method derive from RBJ's work.
- **Zölzer, U. (2011).** *DAFX: Digital Audio Effects*, 2nd ed. Wiley. Ch. 2 — comprehensive treatment of filter design for audio.
- **Smith III, J. O. (2010).** *Physical Audio Signal Processing*. W3K Publishing. Ch. 8 — biquad filter theory.
- **Orfanidis, S. J. (1997).** "Digital Parametric Equalizer Design with Prescribed Nyquist-Frequency Gain." *J. Audio Eng. Soc.* 45(6), 444–455. Shelf filter design with controllable high-frequency gain.
- **Regalia, P. A. & Mitra, S. K. (1987).** "Kaiser-Window-Based MEF Design." *IEEE Trans. ASSP* 35(6). Shelf filter design methodology.
- **White, S. A. (1986).** "Design of a Digital Biquad Peaking Filter." *J. Audio Eng. Soc.* 34(6), 478–483. Early digital peaking filter design.
- **Zavalishin, V. (2011).** *The Art of VA Filter Design*. native-instruments.com. Alternative SVF-based EQ design (complementary to RBJ biquads).

---

## 3. Technical Mechanics (full)

### 3.1 Biquad Filter Structure

Every band is a second-order IIR filter in Direct Form 1 (most numerically stable for cascaded implementations):

$$y[n] = b_0 x[n] + b_1 x[n-1] + b_2 x[n-2] - a_1 y[n-1] - a_2 y[n-2]$$

Transfer function (normalized $a_0 = 1$):

$$H(z) = \frac{b_0 + b_1 z^{-1} + b_2 z^{-2}}{1 + a_1 z^{-1} + a_2 z^{-2}}$$

### 3.2 Pre-warping and Intermediate Variables

The analog prototype filters are digitized via the bilinear transform with frequency pre-warping:

$$s \leftarrow \frac{1}{\tan(\omega_0/2)} \cdot \frac{1 - z^{-1}}{1 + z^{-1}}$$

Given sampling rate $f_s$, center frequency $f_0$, gain $G$ dB, and quality factor $Q$:

$$\omega_0 = \frac{2\pi f_0}{f_s}$$
$$\alpha = \frac{\sin\omega_0}{2Q}$$
$$A = 10^{G/40} \quad \text{(peaking and shelving only)}$$

The shelf slope parameter $S$ relates to $Q$ as:

$$\frac{1}{Q} = \left(A + \frac{1}{A}\right)\left(\frac{1}{S} - 1\right) + 2$$

with $S=1$ giving the classic Baxandall-style shelf (maximally steep while monotonic).

### 3.3 Coefficient Formulas

**Peaking EQ** (bell shape, peak gain $G$ at $f_0$):

$$\begin{aligned}
b_0 &= 1 + \alpha A \\
b_1 &= -2\cos\omega_0 \\
b_2 &= 1 - \alpha A \\
a_0 &= 1 + \alpha/A \\
a_1 &= -2\cos\omega_0 \\
a_2 &= 1 - \alpha/A
\end{aligned}$$

**Low Shelf** (asymptotic gain $G$ below $f_0$):

$$\begin{aligned}
b_0 &= A\big[(A+1) - (A-1)\cos\omega_0 + 2\sqrt{A}\,\alpha\big] \\
b_1 &= 2A\big[(A-1) - (A+1)\cos\omega_0\big] \\
b_2 &= A\big[(A+1) - (A-1)\cos\omega_0 - 2\sqrt{A}\,\alpha\big] \\
a_0 &= (A+1) + (A-1)\cos\omega_0 + 2\sqrt{A}\,\alpha \\
a_1 &= -2\big[(A-1) + (A+1)\cos\omega_0\big] \\
a_2 &= (A+1) + (A-1)\cos\omega_0 - 2\sqrt{A}\,\alpha
\end{aligned}$$

**High Shelf** (asymptotic gain $G$ above $f_0$):

$$\begin{aligned}
b_0 &= A\big[(A+1) + (A-1)\cos\omega_0 + 2\sqrt{A}\,\alpha\big] \\
b_1 &= -2A\big[(A-1) + (A+1)\cos\omega_0\big] \\
b_2 &= A\big[(A+1) + (A-1)\cos\omega_0 - 2\sqrt{A}\,\alpha\big] \\
a_0 &= (A+1) - (A-1)\cos\omega_0 + 2\sqrt{A}\,\alpha \\
a_1 &= 2\big[(A-1) - (A+1)\cos\omega_0\big] \\
a_2 &= (A+1) - (A-1)\cos\omega_0 - 2\sqrt{A}\,\alpha
\end{aligned}$$

**Lowpass** (second-order, -12 dB/oct above $f_0$):

$$\begin{aligned}
b_0 &= \frac{1 - \cos\omega_0}{2} \\
b_1 &= 1 - \cos\omega_0 \\
b_2 &= \frac{1 - \cos\omega_0}{2} \\
a_0 &= 1 + \alpha \\
a_1 &= -2\cos\omega_0 \\
a_2 &= 1 - \alpha
\end{aligned}$$

**Highpass** (second-order, -12 dB/oct below $f_0$):

$$\begin{aligned}
b_0 &= \frac{1 + \cos\omega_0}{2} \\
b_1 &= -(1 + \cos\omega_0) \\
b_2 &= \frac{1 + \cos\omega_0}{2} \\
a_0 &= 1 + \alpha \\
a_1 &= -2\cos\omega_0 \\
a_2 &= 1 - \alpha
\end{aligned}$$

### 3.4 Cascaded Architecture

Multiple bands connect in series:

$$H_{\text{total}}(z) = \prod_{k=1}^{N} H_k(z)$$

Band order matters for the cumulative phase response. The conventional mix-EQ topology is:
1. Highpass filter (lowest frequency, rumble removal)
2. Low shelf
3. Peaking bands (low to high frequency)
4. High shelf
5. Lowpass filter (highest frequency, hiss removal)

### 3.5 Python/NumPy Implementation

```python
import numpy as np
from scipy import signal

class ParametricEQ:
    """Multi-band parametric equalizer with cascaded biquads."""

    BAND_TYPES = ('peaking', 'low_shelf', 'high_shelf', 'lowpass', 'highpass')

    def __init__(self, fs=48000):
        self.fs = fs
        self.bands = []  # list of (btype, f0, gain_db, Q, b, a, zi)

    def add_band(self, btype, f0, gain_db=0.0, Q=0.707):
        assert btype in self.BAND_TYPES, f"Unknown band type: {btype}"
        coeff_fn = getattr(self, f'_design_{btype}')
        b, a = coeff_fn(f0, gain_db, Q)
        zi = signal.lfilter_zi(b, a) * 0
        self.bands.append((btype, f0, gain_db, Q, b, a, zi))

    def process(self, x):
        """Process a 1-D float array through all bands in series."""
        y = x.astype(np.float64)
        for i, (_, _, _, _, b, a, zi) in enumerate(self.bands):
            y, zi = signal.lfilter(b, a, y, zi=zi * y[0])
            self.bands[i] = (*self.bands[i][:4], b, a, zi)
        return y

    def freq_response(self, n_points=2048):
        """Compute the combined magnitude response in dB."""
        w = np.linspace(0, np.pi, n_points)
        H = np.ones(n_points, dtype=complex)
        for _, _, _, _, b, a, _ in self.bands:
            _, H_band = signal.freqz(b, a, worN=w)
            H *= H_band
        return w * self.fs / (2 * np.pi), 20 * np.log10(np.abs(H) + 1e-12)

    # --- RBJ Cookbook coefficient designs ---

    def _design_peaking(self, f0, gain_db, Q):
        w0 = 2 * np.pi * f0 / self.fs
        alpha = np.sin(w0) / (2 * Q)
        A = 10.0 ** (gain_db / 40.0)
        b0 = 1.0 + alpha * A
        b1 = -2.0 * np.cos(w0)
        b2 = 1.0 - alpha * A
        a0 = 1.0 + alpha / A
        a1 = -2.0 * np.cos(w0)
        a2 = 1.0 - alpha / A
        return np.array([b0/a0, b1/a0, b2/a0]), np.array([1.0, a1/a0, a2/a0])

    def _design_low_shelf(self, f0, gain_db, Q):
        w0 = 2 * np.pi * f0 / self.fs
        c, s = np.cos(w0), np.sin(w0)
        alpha = s / (2 * Q)
        A = 10.0 ** (gain_db / 40.0)
        sqrtA = np.sqrt(A)
        b0 = A * ((A+1) - (A-1)*c + 2*sqrtA*alpha)
        b1 = 2*A * ((A-1) - (A+1)*c)
        b2 = A * ((A+1) - (A-1)*c - 2*sqrtA*alpha)
        a0 = (A+1) + (A-1)*c + 2*sqrtA*alpha
        a1 = -2 * ((A-1) + (A+1)*c)
        a2 = (A+1) + (A-1)*c - 2*sqrtA*alpha
        return np.array([b0/a0, b1/a0, b2/a0]), np.array([1.0, a1/a0, a2/a0])

    def _design_high_shelf(self, f0, gain_db, Q):
        w0 = 2 * np.pi * f0 / self.fs
        c, s = np.cos(w0), np.sin(w0)
        alpha = s / (2 * Q)
        A = 10.0 ** (gain_db / 40.0)
        sqrtA = np.sqrt(A)
        b0 = A * ((A+1) + (A-1)*c + 2*sqrtA*alpha)
        b1 = -2*A * ((A-1) + (A+1)*c)
        b2 = A * ((A+1) + (A-1)*c - 2*sqrtA*alpha)
        a0 = (A+1) - (A-1)*c + 2*sqrtA*alpha
        a1 = 2 * ((A-1) - (A+1)*c)
        a2 = (A+1) - (A-1)*c - 2*sqrtA*alpha
        return np.array([b0/a0, b1/a0, b2/a0]), np.array([1.0, a1/a0, a2/a0])

    def _design_lowpass(self, f0, gain_db, Q):
        w0 = 2 * np.pi * f0 / self.fs
        alpha = np.sin(w0) / (2 * Q)
        cosw0 = np.cos(w0)
        b0 = (1 - cosw0) / 2
        b1 = 1 - cosw0
        b2 = b0
        a0 = 1 + alpha
        a1 = -2 * cosw0
        a2 = 1 - alpha
        return np.array([b0/a0, b1/a0, b2/a0]), np.array([1.0, a1/a0, a2/a0])

    def _design_highpass(self, f0, gain_db, Q):
        w0 = 2 * np.pi * f0 / self.fs
        alpha = np.sin(w0) / (2 * Q)
        cosw0 = np.cos(w0)
        b0 = (1 + cosw0) / 2
        b1 = -(1 + cosw0)
        b2 = b0
        a0 = 1 + alpha
        a1 = -2 * cosw0
        a2 = 1 - alpha
        return np.array([b0/a0, b1/a0, b2/a0]), np.array([1.0, a1/a0, a2/a0])
```

### 3.6 Dynamic EQ Mode (optional extension)

Each band can operate in dynamic mode: an envelope follower (one-pole IIR, attack/release times) measures the signal level in the band's frequency region. When the level exceeds a threshold $T$, the gain moves from its static value $G_0$ toward a target value $G_{\text{dyn}}$ at ratio $R$ (compressor-like behavior). The gain is updated per control frame (e.g., every 64 samples) with linear interpolation between frames to avoid zipper noise.

Dynamic EQ bridges parametric EQ and multiband dynamics: it provides frequency-selective dynamic control without the crossover artifacts of SP-158 or the FFT latency of SP-114.

### 3.7 Parameter Automation

Per-section EQ parameters are stored as a `List[EQBandParams]` per voice, one entry per section:

```python
@dataclass
class EQBandParams:
    btype: str          # 'peaking', 'low_shelf', 'high_shelf', 'lowpass', 'highpass'
    f0: float           # Hz
    gain_db: float      # dB
    Q: float            # quality factor
    dynamic: bool = False
    threshold: float = -20.0  # dB, for dynamic mode
    ratio: float = 2.0        # for dynamic mode
```

---

## 4. Musical Elements Framework

| Element | Role in PEQ |
|---------|-------------|
| **PITCH** | Indirect — EQ shapes spectral balance of pitched content but does not change pitch. Highpass/lowpass filters set the registral range. Peaking bands emphasize or suppress specific harmonics. |
| **RHYTHM** | None — PEQ is a linear time-invariant process (or quasi-linear in dynamic mode); it does not affect onset timing. Zero-drift safe. |
| **HARMONY** | Indirect — boosting/cutting frequency regions changes the perceived weight of chord tones. A low-shelf cut reduces muddy root-position density; a high-shelf boost brings out upper extensions (9ths, 11ths, 13ths). |
| **STRUCTURE** | Per-section EQ automation provides macro-form: verse (warm, dark) vs chorus (bright, present) vs bridge (filtered, narrow). Sections with different EQ settings act as distinct sonic scenes. |
| **TEXTURE** | Direct — EQ is the primary tool for texture sculpting: cutting resonant frequencies cleans mud, boosting presence adds air/detail, lowpass creates lo-fi/telephone effects, highpass thins percussive bodies. |

---

## 5. UnitMatrix Integration

- **Voices (rows)**: Each voice gets its own `ParametricEQ` instance with independent bands. Example voice EQ map:
  - Bass: low-shelf −3 dB at 200 Hz + peaking +2 dB at 60 Hz
  - Kick: highpass at 30 Hz + peaking −4 dB at 400 Hz (boxiness cut)
  - Snare: peaking +3 dB at 200 Hz (body) + peaking −3 dB at 800 Hz (honk cut) + high-shelf +2 dB at 6 kHz (crisp)
  - Lead: highpass at 80 Hz + peaking +3 dB at 4 kHz (presence) + high-shelf +2 dB at 10 kHz (air)
  - Pad: low-shelf +2 dB at 300 Hz + lowpass at 8 kHz

- **Sections (columns)**: Per-section EQ automation via `List[EQBandParams]`. The chorus might have a bright high-shelf boost (+3 dB at 8 kHz) that the verse lacks.

- **Cells (MusicUnit → Audio)**: EQ applies sample-by-sample during the voice render stage, after the synthesis engine and before dynamics in the per-voice processing chain.

- **Produce dispatch**: `workflows.musicom_workflow.produce(method="SP-174")` applies the per-voice, per-section EQ parameters from the UnitMatrix metadata and returns the equalized buffer.

---

## 6. Pitfalls

1. **Cascaded numerical noise**: Very high Q (>10) or extreme gain (±20 dB) can produce internal overflow in single-precision float. Always use float64 internally and clamp coefficients to stable ranges.

2. **Phase accumulation**: Cascaded biquads accumulate phase shift. A 10-band PEQ can produce significant group delay at low frequencies. For linear-phase applications, use FFT-based EQ (SP-114 or SP-026).

3. **Shelf filter gain at Nyquist**: The RBJ high-shelf filter's gain at $f_s/2$ asymptotically approaches $G$ dB. The shelf slope parameter $S$ affects transition steepness; $S=1$ gives the classic Baxandall curve. Verify with a frequency response sweep.

4. **Band interaction**: Adjacent peaking bands with overlapping Q interact nonlinearly (the total response is the product of individual responses, not the sum in dB). Two +6 dB peaks at nearby frequencies combine to ~+12 dB only if their Q is low enough that they don't overlap.

5. **Zipper noise on automation**: Changing coefficients per sample produces clicks. Always interpolate over a ramp (1–10 ms) using linear parameter smoothing or crossfade between old and new filter states.

6. **Pre-warping accuracy**: The bilinear transform's frequency warping is most severe near Nyquist. For corner frequencies above $f_s/6$, consider oversampling or alternative designs (matched-Z transform).

7. **Bypass transparency**: When bypassing a band, never skip the filter — set $b=[1,0,0], a=[1,0,0]$ to maintain sample-accurate timing and consistent state variable dimensions.

8. **Dynamic EQ stability**: Envelope follower attack/release times must be long enough to avoid modulation distortion (gain pumping at the signal's frequency). Minimum attack ≈ 5 ms; minimum release ≈ 20 ms.

---

## 7. References

1. Bristow-Johnson, R. (1997). "Cookbook Formulae for Audio EQ Biquad Filter Coefficients." W3C Audio EQ Cookbook. https://webaudio.github.io/Audio-EQ-Cookbook/
2. Zölzer, U. (2011). *DAFX: Digital Audio Effects*, 2nd ed. Wiley.
3. Smith III, J. O. (2010). *Physical Audio Signal Processing*. W3K Publishing.
4. Orfanidis, S. J. (1997). "Digital Parametric Equalizer Design with Prescribed Nyquist-Frequency Gain." *J. Audio Eng. Soc.* 45(6), 444–455.
5. Regalia, P. A. & Mitra, S. K. (1987). "Kaiser-Window-Based MEF Design." *IEEE Trans. ASSP* 35(6).
6. White, S. A. (1986). "Design of a Digital Biquad Peaking Filter." *J. Audio Eng. Soc.* 34(6), 478–483.
7. Zavalishin, V. (2011). *The Art of VA Filter Design*. native-instruments.com.
8. Wannamaker, R. A. (1992). "Psychoacoustically Optimal Noise Shaping." *J. Audio Eng. Soc.* 40(7/8), 611–620.
