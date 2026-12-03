# Sound Production Method SP-153 — Dynamic Sidechain Compression Ducking (DSCD)

## Overview

- **SP-ID**: SP-153
- **Name**: Dynamic Sidechain Compression Ducking (DSCD)
- **Layer**: absolute — Post-Processing / DSP
- **One-line**: Feed-forward compressor with dedicated sidechain trigger input: the level envelope of one signal controls gain reduction on another.

## Source

- Film sound de-esser, Douglas Shearer, MGM 1930s
- Daft Punk / French house, 1990s — the "pumping" EDM effect
- DSP literature: Zölzer *DAFX* §9 (2002), Reiss & McPherson (2014), Eventide H9000 ducker architecture
- DAW implementation: Ableton Live Compressor, Logic Pro Compressor, FL Studio Fruity Limiter (sidechain mode)

## Technical Mechanics

### Five-Stage DSP Pipeline

**Stage 1: Full-wave rectification**
$$ e[n] = |x_s[n]| $$

**Stage 2: Log-domain envelope follower**
$$ L[n] = 20\log_{10}(e[n] + \epsilon) $$

$$ G_{\text{env}}[n] = \begin{cases}
\alpha_a G_{\text{env}}[n-1] + (1-\alpha_a)L[n], & L[n] > G_{\text{env}}[n-1] \\
\alpha_r G_{\text{env}}[n-1] + (1-\alpha_r)L[n], & L[n] \le G_{\text{env}}[n-1]
\end{cases} $$

Time constants: 
$$ \alpha_a = \exp\!\big(-1/(\tau_a f_s)\big), \quad \alpha_r = \exp\!\big(-1/(\tau_r f_s)\big) $$

**Stage 3: Soft-knee gain computer**
$$ R = L - T_{\text{dB}} $$

$$ G_{\text{dB}} = \begin{cases}
0, & 2R \le -K \\
S R + \frac{S K}{2}\big(\frac{2R+K}{2K}\big)^2, & -K < 2R < K \\
S R, & 2R \ge K
\end{cases} $$

where $S = 1 - 1/r$ (ratio), $K$ = knee width (dB).

**Stage 4: Gain smoothing**
$$ g[n] = \alpha_s g[n-1] + (1-\alpha_s)\,10^{G_{\text{dB}}[n]/20} $$

**Stage 5: Lookahead delay + VCA multiply**
$$ y[n] = g[n] \cdot x_t[n - \tau_{\text{la}}] $$

The lookahead buffer length is $L_{\text{la}} = \lceil \tau_{\text{la}} f_s / 1000 \rceil$ with linear interpolation.

### Parameter Table

| Parameter | Symbol | Range | Typical |
|-----------|--------|-------|---------|
| Threshold | $T$ | -80…0 dB | -20 dB |
| Ratio | $r$ | 1:1…∞:1 | 4:1 (ducking), 8:1 (pumping) |
| Attack | $\tau_a$ | 0.1…100 ms | 4 ms |
| Release | $\tau_r$ | 10…2000 ms | tempo-synced |
| Knee | $K$ | 0…12 dB | 3 dB |
| Lookahead | $\tau_{\text{la}}$ | 0…10 ms | 2 ms |
| Dry/wet | $\alpha_{\text{mix}}$ | 0…1 | 1.0 |
| Makeup gain | $G_{\text{mk}}$ | 0…24 dB | auto |

## Musical Elements Framework

**PITCH**: Unaffected. Broadband gain reduction acts equally on all frequencies. Frequency-conscious sidechain highpass filtering available (default 80 Hz removes subsonic trigger flutter).

**RHYTHM**: The primary emergent dimension. The release time + trigger pattern produce a rhythmic gain modulation waveform that is *not* encoded in symbolic note events. The pumping rhythm is an audio-domain texture rhythm superposed on the existing material. Release synced to beat: $\tau_r \approx 60\,000/\text{BPM}$ ms.

**HARMONY**: Unaffected. Compression is level-independent; all chord tones duck equally. The harmonic profile is preserved.

**STRUCTURE**: Per-section parameter automation is the macro-form. Verse→Chorus→Drop sections each have their own threshold/ratio/release, creating structural dynamics variation. The trigger source per section can change (kick→bass in verse, snare→pad in chorus). Sidechain routing matrix $R_{v,\text{sc}}$ per section.

**TEXTURE**: The gain modulation waveform is the textural dimension. Fast release = tight, staccato ducking; slow release = legato breathing. Extreme ratios create a new rhythmic layer. Multi-band DSP (sidechain EQ) allows frequency-selective texture shaping.

## UnitMatrix Integration

**Voices**: Per-voice DSCD processor with independent parameter set $(\tau_a^v, \tau_r^v, S^v, T^v, \tau_{\text{la}}^v)$. Sidechain trigger routing: $R_{ij}=1$ means voice $j$ triggers ducking on voice $i$. Multiple triggers summed rectified.

**Sections**: Per-column parameter schedule $\Pi_s = \{T_s, r_s, \tau_{a,s}, \tau_{r,s}, K_s, \tau_{\text{la},s}, \alpha_{\text{mix},s}, G_{\text{mk},s}\}$. Interpolated across 1–2 beat section transitions.

**Cells**: Cell $(v,s)$ is DSP-processed PCM buffer of same length as raw cell. The cell contains no `MusicUnit` — only processed audio. Section boundaries flush lookahead buffers (with short crossfade to avoid clicks).

## Python / NumPy Implementation Sketch

```python
import numpy as np

class SidechainCompressorDSP:
    """Feed-forward sidechain compressor with soft-knee and lookahead."""

    def __init__(self, fs=48000):
        self.fs = fs
        self.env_db = -120.0  # envelope follower state (dB)
        self.gain_lin = 1.0   # smoothed gain state
        self.la_buffer = np.zeros(int(10e-3 * fs))  # 10 ms max lookahead
        self.la_idx = 0

    def calc_coeffs(self, attack_ms, release_ms):
        return (
            np.exp(-1.0 / (attack_ms * 1e-3 * self.fs)),
            np.exp(-1.0 / (release_ms * 1e-3 * self.fs)),
        )

    def set_params(self, threshold_db=-20, ratio=4.0, attack_ms=4,
                   release_ms=250, knee_db=3, lookahead_ms=2):
        self.T = threshold_db
        self.S = 1.0 - 1.0 / ratio  # slope
        self.K = knee_db
        self.La = max(1, int(lookahead_ms * 1e-3 * self.fs))
        self.alpha_a, self.alpha_r = self.calc_coeffs(attack_ms, release_ms)

    def process_frame(self, x_target, x_sidechain):
        """Process one sample frame. x_target and x_sidechain are 1D arrays."""
        out = np.zeros_like(x_target)
        for n in range(len(x_target)):
            # Stage 1: rectify
            e = abs(x_sidechain[n])
            # Stage 2: log envelope follower
            L = 20 * np.log10(max(e, 1e-12))
            if L > self.env_db:
                self.env_db = self.alpha_a * self.env_db + (1 - self.alpha_a) * L
            else:
                self.env_db = self.alpha_r * self.env_db + (1 - self.alpha_r) * L
            # Stage 3: gain computer (soft knee)
            R = self.env_db - self.T
            if 2 * R <= -self.K:
                G_db = 0.0
            elif 2 * R >= self.K:
                G_db = self.S * R
            else:
                frac = (2 * R + self.K) / (2 * self.K)
                G_db = self.S * R + (self.S * self.K / 2) * frac * frac
            # Stage 4: smooth (one-pole on linear gain)
            g = 10 ** (G_db / 20)
            self.gain_lin += 0.3 * (g - self.gain_lin)  # small smoothing
            # Stage 5: lookahead + VCA
            self.la_buffer[self.la_idx] = x_target[n]
            read_idx = (self.la_idx - self.La) % len(self.la_buffer)
            delayed_target = self.la_buffer[read_idx]
            out[n] = self.gain_lin * delayed_target
            self.la_idx = (self.la_idx + 1) % len(self.la_buffer)
        return out

    def reset(self):
        self.env_db = -120.0
        self.gain_lin = 1.0
        self.la_buffer.fill(0.0)
        self.la_idx = 0
```

## Pitfalls

1. **Phase misalignment**: Lookahead delay introduces constant latency. Apply same delay to all voices, or compensate with SP-013 delay buffers on non-compressed tracks.
2. **Pumping over-modulation**: Release too fast = gain recovers fully between hits → "chatter". Release too slow = gain never recovers → stuck ducking. Calibrate $\tau_r \le 0.75 \times \text{IOI}_{\min}$.
3. **Zipper noise**: Stepped parameter changes at section boundaries. Always crossfade parameters over 1–2 beats.
4. **Silent trigger**: No trigger event for a bar → compressor releases fully → target jumps loud. Freeze gain or switch trigger source during break sections.
5. **IMD from fast modulation**: $\tau_r < 10$ ms tracks waveform cycles → IMD. Keep $\tau_r \ge 3/f_{\min}$.
6. **Sidechain gain staging**: Different trigger sources have different levels. Normalize $g_{\text{sc},v} = L_{\text{ref}} / L_{\text{RMS},v}$.

## Candidate Code Path

`sound/effects/sidechain_compressor.py` — NumPy/SciPy implementation. Dispatched from `workflows/musicom_workflow.py::produce(method="SP-153", ...)`.

## References

- Zölzer, U. *DAFX: Digital Audio Effects*, 2nd ed., Wiley 2011, §9.2 Compression
- Giannoulis, E., et al. "Digital Dynamic Range Compressor Design — A Tutorial and Analysis." *JAES* 130(4), 2012
- Eventide H9000 VSIG Ducker module documentation
- Reiss & McPherson, *Audio Engineering 101*, Routledge 2014
- Daito Iwasaki, "Sidechain Compression Guide: Pumping & Ducking Explained" (2026)
- Variety of Sound, "Compressor Gain Control Principles" (2009)