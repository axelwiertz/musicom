# Sound Production Method SP-155 — De-Esser / Frequency-Selective Sibilance Suppression (DEES)

## Overview

- **SP-ID**: SP-155
- **Name**: De-Esser / Frequency-Selective Sibilance Suppression (DEES)
- **Acronym**: DEES
- **Layer**: absolute — sound production (Post-Processing / DSP)
- **One-line**: Frequency-selective dynamics processor that reduces sibilant energy in the 2–12 kHz range using wideband sidechain or split-band crossover architectures, with spectral skew detection to distinguish sibilance from bright timbre.
- **Candidate code path**: `sound/effects/deesser.py`

## Source

- Zölzer, U. (2011). *DAFX: Digital Audio Effects*, 2nd ed. John Wiley & Sons, Ch. 9 "Dynamic Range Control." — Section 9.5: Frequency-selective dynamics and de-essing.
- Bohn, D. A. (1980). "dbx 902 De-Esser Service Manual." dbx Professional Products. Split-band architecture with fixed 5 kHz Linkwitz-Riley crossover.
- Orban Associates (1977). "Orban 516EC Dynamic Sibilance Controller." — Original dedicated de-esser using wideband compressor with sidechain bandpass.
- Giannoulis, P., & Reiss, J. D. (2016). "Digital De-Essing: A Survey of Techniques." *AES Convention 140*, Paris. — Survey of wideband, split-band, and spectral de-essing algorithms.
- Reiss, J. D., & McPherson, A. (2014). *Digital Audio Effects: Theory and Implementation*. Oxford University Press. — Chapter on dynamic range control including frequency-selective dynamics.
- FabFilter (2014). "Pro-DS De-Esser White Paper." — Wideband + split-band dual-mode digital de-esser with spectral skew detection and lookahead.

## Layer

**absolute** — sound production (Post-Processing / DSP). Per LAYER_ARCHITECTURE.md every SP method is absolute (symbolic MIDI → rendered WAV/OGG). DEES consumes rendered per-voice or per-bus audio buffers and emits stereo audio of identical length; it holds no timing authority, emits no events, and decides nothing about composition. Runs after per-row sources and dynamics processing, before dither and loudness normalization.

## Description

**De-Esser / Frequency-Selective Sibilance Suppression (DEES)** reduces or eliminates excessive sibilance (harsh "s", "sh", "ch", "z", "j" sounds) in vocal and instrument recordings by applying frequency-selective dynamic range compression in the 2–12 kHz range.

### Two canonical architectures

1. **Wideband (sidechain) mode**: A bandpass filter isolates the sibilant frequency range. An envelope follower tracks this sidechain. When sidechain energy exceeds threshold, a full-band compressor applies gain reduction — ducking the entire signal only when sibilance is present. Preserves broadband tonality but can cause spectral pumping (audible level changes on non-sibilant content).

2. **Split-band (multiband) mode**: A Linkwitz-Riley crossover (2nd-order LR4 at ~5–8 kHz) splits the signal into low and high bands. The high band alone passes through a dedicated compressor (envelope follower + gain computer). The low band passes untouched. Bands are recombined (sum) with latency-compensated alignment. More transparent — only the sibilant-frequency band is compressed, leaving lower frequencies untouched.

### Spectral skew detection (advanced)

Modern de-essers measure the ratio of high-band energy to total energy to distinguish sibilance from intentional brightness:

$$\rho[n] = \frac{e_{\text{high, rms}}[n]}{e_{\text{total, rms}}[n]}$$

A "sh" sound has a higher HF/total ratio than a sustained bright vowel at the same absolute level. The skew threshold $\rho_{\text{thresh}} \approx 0.35$–$0.50$ differentiates them.

## Technical Mechanics

### Wideband sidechain de-esser

**Sidechain filter**: 2nd-order bandpass biquad at $f_c$ (4–8 kHz, Q ~ 1.0–2.0):

$$H_{\text{SC}}(z) = \frac{b_0 + b_1 z^{-1} + b_2 z^{-2}}{1 + a_1 z^{-1} + a_2 z^{-2}}$$

(coefficients from standard biquad BPF design)

**Envelope follower** (dual-time one-pole smoother):

$$e[n] = 
\begin{cases}
\alpha_a \cdot |x_{\text{sc}}[n]| + (1-\alpha_a) \cdot e[n-1] & \text{if } |x_{\text{sc}}[n]| > e[n-1] \\
\alpha_r \cdot |x_{\text{sc}}[n]| + (1-\alpha_r) \cdot e[n-1] & \text{otherwise}
\end{cases}$$

$$\alpha_a = 1 - \exp(-1/(f_s \cdot \tau_a)), \quad \alpha_r = 1 - \exp(-1/(f_s \cdot \tau_r))$$

$\tau_a \approx 0.1$–$1$ ms (fast attack for sibilant onsets), $\tau_r \approx 10$–$100$ ms (slower release to avoid pumping).

**Gain computer** (log-domain, soft-knee):

$$G_{\text{dB}} = 
\begin{cases} 
0 & e_{\text{dB}} < T - K/2 \\
-\frac{R}{2}\left(\frac{e_{\text{dB}} - T + K/2}{K}\right)^2 & |e_{\text{dB}} - T| \leq K/2 \\
-R \cdot (e_{\text{dB}} - T) & e_{\text{dB}} > T + K/2 
\end{cases}$$

$T$ = threshold (dB), $R$ = ratio (1:1 to 10:1), $K$ = knee width (dB).

**VCA multiply** (with lookahead):

$$y[n] = x[n - D] \cdot 10^{G_{\text{dB}}[n]/20}$$

$D$ = lookahead delay (samples, typically 0.5–2 ms at 48 kHz) to catch sibilant onset before transient.

### Split-band de-esser

**Crossover**: 2nd-order Linkwitz-Riley at $f_x$ (default 5–8 kHz):

$$H_{\text{LP}}(z), H_{\text{HP}}(z)$$ — cascaded 2nd-order Butterworth lowpass/highpass. LR4 ensures $|H_{\text{LP}} + H_{\text{HP}}| = 0$ dB at all frequencies (no amplitude bump/dip at crossover).

$$x_{\text{low}}[n] = h_{\text{LP}} * x[n], \quad x_{\text{high}}[n] = h_{\text{HP}} * x[n]$$

**Compress high band only** (same gain computer as wideband):

$$y_{\text{high}}[n] = x_{\text{high}}[n - D] \cdot 10^{G_{\text{high,dB}}[n]/20}$$

**Recombine**:

$$y[n] = x_{\text{low}}[n - D] + y_{\text{high}}[n]$$

Latency-matched: both LR4 crossover filters and the lookahead delay are applied to the low band as well.

### Multi-band de-esser (advanced)

3–5 narrow bandpass filters from 2–12 kHz, each with independent threshold/ratio. Allows surgical targeting of specific sibilant bands (e.g., 5–6 kHz for "s", 7–9 kHz for "sh") without affecting adjacent frequencies.

## Python / NumPy Implementation Sketch

```python
import numpy as np
from dataclasses import dataclass, field
from typing import Callable

@dataclass
class DeEsserConfig:
    """De-esser configuration per voice/section."""
    mode: str = "splitband"  # 'wideband' or 'splitband'
    crossover_hz: float = 6000.0  # LR4 crossover frequency (split-band mode)
    fc: float = 6000.0       # sidechain BPF center (wideband mode)
    q: float = 1.5           # sidechain BPF Q
    threshold_db: float = -30.0
    ratio: float = 4.0       # 4:1 = moderate, 8:1 = aggressive
    knee_db: float = 6.0
    attack_ms: float = 0.5   # 0.1-2 ms
    release_ms: float = 50.0
    lookahead_ms: float = 1.0
    skew_threshold: float = 0.40  # spectral skew ratio threshold
    mix: float = 1.0         # wet/dry mix

class BiquadBPF:
    """2nd-order bandpass biquad filter."""
    def __init__(self, fc, q, fs):
        w0 = 2 * np.pi * fc / fs
        alpha = np.sin(w0) / (2 * q)
        self.b = np.array([alpha, 0.0, -alpha])
        self.a = np.array([1.0 + alpha, -2.0 * np.cos(w0), 1.0 - alpha])
        self.x1 = 0.0; self.x2 = 0.0
        self.y1 = 0.0; self.y2 = 0.0
    
    def process(self, x):
        y = (self.b[0] * x + self.b[1] * self.x1 + self.b[2] * self.x2
             - self.a[1] * self.y1 - self.a[2] * self.y2)
        self.x2, self.x1 = self.x1, x
        self.y2, self.y1 = self.y1, y
        return y
    
    def reset(self):
        self.x1 = self.x2 = self.y1 = self.y2 = 0.0

class LR4Crossover:
    """2nd-order Linkwitz-Riley crossover pair (LP + HP)."""
    def __init__(self, fc, fs):
        w0 = 2 * np.pi * fc / fs
        alpha = np.sin(w0) / np.sqrt(2)  # Q = 1/√2 for Butterworth
        # Lowpass
        self.b_lp = np.array([alpha, 2*alpha, alpha])
        self.a_lp = np.array([1+alpha, -2*np.cos(w0), 1-alpha])
        # Highpass
        self.b_hp = np.array([1, -2*np.cos(w0), 1])
        self.a_hp = np.array([1+alpha, -2*np.cos(w0), 1-alpha])
        # State
        self.x1_lp = self.x2_lp = self.y1_lp = self.y2_lp = 0.0
        self.x1_hp = self.x2_hp = self.y1_hp = self.y2_hp = 0.0
        self.fs = fs
    
    def process(self, x):
        # Lowpass
        y_lp = (self.b_lp[0]*x + self.b_lp[1]*self.x1_lp + self.b_lp[2]*self.x2_lp
                - self.a_lp[1]*self.y1_lp - self.a_lp[2]*self.y2_lp)
        self.x2_lp, self.x1_lp = self.x1_lp, x
        self.y2_lp, self.y1_lp = self.y1_lp, y_lp
        # Highpass
        y_hp = (self.b_hp[0]*x + self.b_hp[1]*self.x1_hp + self.b_hp[2]*self.x2_hp
                - self.a_hp[1]*self.y1_hp - self.a_hp[2]*self.y2_hp)
        self.x2_hp, self.x1_hp = self.x1_hp, x
        self.y2_hp, self.y1_hp = self.y1_hp, y_hp
        return y_lp, y_hp
    
    def reset(self):
        self.x1_lp = self.x2_lp = self.y1_lp = self.y2_lp = 0.0
        self.x1_hp = self.x2_hp = self.y1_hp = self.y2_hp = 0.0

class EnvelopeFollower:
    """Dual-time envelope follower (fast attack, slower release)."""
    def __init__(self, attack_ms, release_ms, fs):
        self.alpha_a = 1.0 - np.exp(-1.0 / (fs * attack_ms * 1e-3))
        self.alpha_r = 1.0 - np.exp(-1.0 / (fs * release_ms * 1e-3))
        self.env = 0.0
    
    def process(self, x_abs):
        if x_abs > self.env:
            self.env += self.alpha_a * (x_abs - self.env)
        else:
            self.env += self.alpha_r * (x_abs - self.env)
        return self.env
    
    def reset(self):
        self.env = 0.0

class DeEsserDSP:
    """De-esser: frequency-selective sibilance suppression."""
    
    def __init__(self, config: DeEsserConfig, sr: float = 48000):
        self.sr = sr
        self.cfg = config
        self.fs_float = float(sr)
        
        # Sidechain BPF (wideband mode)
        self.sidechain_filter = BiquadBPF(config.fc, config.q, sr)
        
        # Crossover (split-band mode)
        self.xover = LR4Crossover(config.crossover_hz, sr)
        
        # Envelope followers
        self.env_sidechain = EnvelopeFollower(
            config.attack_ms, config.release_ms, sr)
        self.env_total = EnvelopeFollower(
            config.attack_ms, config.release_ms, sr)
        self.env_high = EnvelopeFollower(
            config.attack_ms, config.release_ms, sr)
        
        # Lookahead buffer
        self.lookahead_samples = int(config.lookahead_ms * sr / 1000.0)
        self.la_buf = np.zeros(self.lookahead_samples + 1)
        self.la_idx = 0
    
    def _gain_computer(self, env_db):
        """Compute gain reduction in dB from envelope."""
        t = self.cfg.threshold_db
        r = self.cfg.ratio
        k = self.cfg.knee_db
        
        if env_db < t - k/2:
            return 0.0
        elif abs(env_db - t) <= k/2:
            return -r/2 * ((env_db - t + k/2) / k)**2
        else:
            return -r * (env_db - t)
    
    def process_wideband(self, x):
        """Wideband (sidechain) de-esser. x: mono ndarray."""
        N = len(x)
        y = np.zeros(N)
        
        for n in range(N):
            # Sidechain bandpass
            x_sc = self.sidechain_filter.process(abs(x[n]))
            
            # Envelope follower on sidechain
            env_sc = self.env_sidechain.process(x_sc)
            
            # Gain computer
            env_db = 20 * np.log10(max(env_sc, 1e-12))
            g_db = self._gain_computer(env_db)
            g = 10 ** (g_db / 20)
            
            # Lookahead delay
            self.la_buf[self.la_idx] = x[n]
            delayed = self.la_buf[(self.la_idx - self.lookahead_samples) 
                                  % (self.lookahead_samples + 1)]
            
            # VCA multiply
            y[n] = delayed * (1.0 + g_db/20 * self.cfg.mix)  # linear mix
            
            self.la_idx = (self.la_idx + 1) % (self.lookahead_samples + 1)
        
        return y
    
    def process_splitband(self, x):
        """Split-band de-esser. x: mono ndarray."""
        N = len(x)
        y = np.zeros(N)
        
        for n in range(N):
            # Crossover
            x_low, x_high = self.xover.process(x[n])
            
            # Envelope follower on high band
            env_high = self.env_high.process(abs(x_high))
            
            # Spectral skew detection: ratio of high-band to total energy
            env_total = self.env_total.process(abs(x[n]))
            skew = max(env_high, 1e-12) / max(env_total, 1e-12)
            
            # Only compress if skew exceeds threshold (sibilance detected)
            if skew > self.cfg.skew_threshold:
                env_db = 20 * np.log10(max(env_high, 1e-12))
            else:
                env_db = self.cfg.threshold_db - 1  # below threshold = no gain reduction
            
            g_db = self._gain_computer(env_db)
            g = 10 ** (g_db / 20)
            
            # Lookahead buffer
            self.la_buf[self.la_idx] = x_high
            delayed_high = self.la_buf[
                (self.la_idx - self.lookahead_samples) % (self.lookahead_samples + 1)]
            delayed_low = self.la_buf[
                (self.la_idx - self.lookahead_samples) % (self.lookahead_samples + 1)]
            
            # Compress only high band
            y_high = delayed_high * g
            
            # Recombine (mix: 0 = dry, 1 = full de-ess)
            y[n] = x_low * (1.0 + self.cfg.mix*g_db/20) + y_high * (1.0 + self.cfg.mix*g_db/20)
            
            self.la_idx = (self.la_idx + 1) % (self.lookahead_samples + 1)
        
        return y
    
    def process(self, x):
        if self.cfg.mode == "wideband":
            return self.process_wideband(x)
        else:
            return self.process_splitband(x)
    
    def reset(self):
        self.sidechain_filter.reset()
        self.xover.reset()
        self.env_sidechain.reset()
        self.env_total.reset()
        self.env_high.reset()
        self.la_buf.fill(0.0)
        self.la_idx = 0

# Example usage:
if __name__ == "__main__":
    import soundfile as sf
    sr = 48000
    cfg = DeEsserConfig(mode="splitband", crossover_hz=6000.0, 
                        threshold_db=-30, ratio=4.0, attack_ms=0.5, 
                        release_ms=50, lookahead_ms=1.0, mix=1.0)
    deesser = DeEsserDSP(cfg, sr)
    
    # Load audio, process, save
    # x, _ = sf.read("input_vocal.wav")
    # y = deesser.process(x)
    # sf.write("output_deessed.wav", y, sr)
```

## Musical Elements Framework

| Element | DEES Contribution |
|---------|------------------|
| **PITCH** | No direct effect. Pitch-dependent sibilant band selection via per-voice $f_c$ tuning. |
| **RHYTHM** | Preserved exactly — zero-drift sample-count preservation. Attack/release times shape the rhythmic envelope of sibilant suppression. |
| **HARMONY** | No direct effect. Prevents sibilant intermodulation in the mix that could mask harmonic detail. |
| **STRUCTURE** | Per-section $f_c$, $T$, $R$, and $K$ automation enables macro-form variation of sibilance character. |
| **TEXTURE** | Primary impact. Reduces harsh high-frequency content, smoothing vocal texture. |

## UnitMatrix Integration

- **Voices** = independent channels (1–6 vocal stems: lead, double, harmony, background, plus high-frequency instrument stems).
- **Sections** = per-section parameter automation ($f_c$, $T$, $R$, mode) matching the mix density of each section.
- **Cells** = per-cell bypass/ducking for mic-bleed or special effects.

### Render chain position

```
Per-row source (SP-001/SP-029/SP-141/...)
  → SP-008 Compressor / SP-153 Sidechain
    → SP-155 DEES (this method)    ← after dynamics, before reverb
      → SP-032/SP-009 Reverb
        → SP-126 Loudness / SP-122 Dither
```

### Routing matrix

Assign which voices are processed by a shared de-esser bus or have individual de-essers. Sidechain routing allows one voice (e.g. lead vocal) to trigger de-essing on another (e.g. background vocal bus).

## Pitfalls

1. **Spectral pumping (wideband mode)**: Full-band compression triggered by sibilance reduces low frequencies during sibilants. Use split-band mode or raise threshold.
2. **Lisping (over-de-essing)**: Excessive gain reduction removes natural "s"/"sh" energy. Use ratio ≤ 4:1, higher crossover frequency, or split-band mode.
3. **Phase issues in split-band mode**: LR4 crossovers introduce phase shift. Accept minimum-phase delay or use linear-phase FIR (more expensive).
4. **False triggering on bright content**: Loud cymbals or bright vowels trigger compression. Use spectral skew detection or narrow the sidechain bandwidth.
5. **Lookahead latency**: 0.5–2 ms delay. Acceptable for offline renders; bypass for real-time monitoring.
6. **Crossover frequency mis-match**: Too low (< 4 kHz) dulls presence; too high (> 10 kHz) misses sibilance. Use per-voice $f_c$ with "listen" solo to locate sibilant bands.

## References

- Zölzer, U. *DAFX: Digital Audio Effects*, 2nd ed. Wiley, 2011.
- Bohn, D. A. "dbx 902 De-Esser Service Manual." dbx Professional Products, 1980.
- Orban Associates. "Orban 516EC Dynamic Sibilance Controller." 1977.
- Giannoulis, P. & Reiss, J. D. "Digital De-Essing: A Survey of Techniques." *AES Convention 140*, 2016.
- Reiss, J. D. & McPherson, A. *Digital Audio Effects: Theory and Implementation*. Oxford University Press, 2014.
- FabFilter. "Pro-DS De-Esser White Paper." 2014.