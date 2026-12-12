# Haas Effect / Precedence Effect Panning (HEPP) — SP-162

**Layer:** absolute (sound production — Post-Processing / DSP)
**Candidate code path:** `sound/effects/haas_effect.py`

**Summary-table row:**
`| **SP-162** | Haas Effect / Precedence Effect Panning (HEPP) | **Post-Processing / DSP** | Stereo Widening / Psychoacoustic Spatialization | Exploits the precedence effect (Haas 1951) to widen mono signals: delaying one channel by 1–40 ms tricks the ear into perceiving a single fused sound whose apparent width and spaciousness increase. $O(1)$ per sample, zero-drift safe. Mid-side variant preserves mono compatibility. Candidate: `sound/effects/haas_effect.py`. |`

---

## Extended Write-Up

### Source

Haas, H. (1951). "Über den Einfluss eines Einfachechos auf die Hörsamkeit von Sprache." *Acustica* 1, 49–58.
Wallach, H., Newman, E. B. & Rosenzweig, M. R. (1949). "The Precedence Effect in Sound Localization." *The American Journal of Psychology* 62(3), 315–336. doi:10.2307/1418275.
Henry, J. (1851). "On the Limit of Perceptibility of A Direct and Reflected Sound." *Proceedings of the American Association for the Advancement of Science* 5, 101–105.
Blauert, J. (1997). *Spatial Hearing: The Psychophysics of Human Sound Localization.* MIT Press.
Zwicker, E. & Fastl, H. (1999). *Psychoacoustics: Facts and Models.* 2nd ed. Springer.

### Description

The Haas Effect (also called the Precedence Effect) is a psychoacoustic phenomenon where two identical sounds arriving within ~1–40 ms of each other are perceived as a single fused sound event, with localization determined almost entirely by the first arrival. This principle is exploited in audio production for stereo widening: by splitting a mono signal into two channels and applying a short delay (5–35 ms) to one channel, the ear perceives the sound as originating from the earlier channel while the delayed copy adds spaciousness and width without being heard as a discrete echo.

### Technical Mechanics

#### Core Algorithm

Simple channel delay:
```
y_L[n] = x[n]
y_R[n] = g * x[n - τ]
```
where τ = Δ·f_s is the delay in samples (fractional with linear interpolation), Δ ∈ [0.001, 0.040] s, and g ∈ [0.5, 2.0].

#### Fractional Delay Interpolation (Linear)

```
τ_samples = Δ · f_s
i = floor(τ_samples), α = τ_samples - i
y_R[n] = g · [(1-α) · x[n-i] + α · x[n-i-1]]
```

#### Mid-Side Implementation (Mono-Compatible)

```
M = L + R, S = L - R
S'[n] = S[n] + g · S[n - τ] - S[n]
L' = (M + S') / 2, R' = (M - S') / 2
```

This preserves the mid channel unchanged, so the effect collapses to the original mono signal when summed to mono, eliminating comb filtering entirely.

#### Comb Filter Analysis (Simple Variant)

```
|H(f)| = sqrt(1 + g² + 2g cos(2π f Δ))
```
Notch frequencies: f_k = (2k+1) / 2Δ for k = 0, 1, 2, ...

### Python/NumPy Implementation Sketch

```python
import numpy as np

class HaasEffectProcessor:
    """Simple Haas Effect / Precedence Effect Panning.
    
    Parameters
    ----------
    delay_ms : float
        Delay time in milliseconds (1–40 ms).
    gain : float
        Level of delayed channel (0.0–2.0, typical 0.5–1.0).
    mode : str
        'simple' (delay right channel), 'mid_side' (delay only side), 
        'crossfeed' (with bleed between channels).
    lowpass_hz : float or None
        Optional lowpass cutoff for delayed copy.
    sr : int
        Sample rate.
    """
    
    def __init__(self, delay_ms=12.0, gain=0.8, mode='mid_side',
                 lowpass_hz=None, sr=44100):
        self.delay_samples = delay_ms / 1000.0 * sr
        self.gain = gain
        self.mode = mode
        self.sr = sr
        
        # Lowpass filter state (optional)
        self.lowpass_hz = lowpass_hz
        self._lp_state = 0.0
        
        # Delay buffer
        max_delay = max(int(self.delay_samples * 1.5), 2)  # 50% headroom
        self._buf = np.zeros(max_delay)
        self._pos = 0
    
    def _read_delay(self, delay_samp):
        """Linear-interpolated read from circular buffer."""
        pos = self._pos - delay_samp
        while pos < 0:
            pos += len(self._buf)
        frac = pos - int(pos)
        idx = int(pos) % len(self._buf)
        nxt = (idx + 1) % len(self._buf)
        return self._buf[idx] * (1.0 - frac) + self._buf[nxt] * frac
    
    def _write(self, sample):
        self._buf[self._pos] = sample
        self._pos = (self._pos + 1) % len(self._buf)
    
    def _lowpass(self, sample):
        """Simple one-pole lowpass."""
        if self.lowpass_hz is None:
            return sample
        rc = 1.0 / (2.0 * np.pi * self.lowpass_hz)
        dt = 1.0 / self.sr
        alpha = dt / (rc + dt)
        self._lp_state += alpha * (sample - self._lp_state)
        return self._lp_state
    
    def process(self, audio):
        """Process mono audio, return stereo (N, 2) array."""
        if audio.ndim > 1:
            audio = np.mean(audio, axis=1)
        
        out = np.zeros((len(audio), 2))
        
        for i in range(len(audio)):
            self._write(audio[i])
            delayed = self._read_delay(self.delay_samples)
            delayed = self._lowpass(delayed) * self.gain
            
            if self.mode == 'simple':
                out[i, 0] = audio[i]  # L = dry
                out[i, 1] = delayed   # R = delayed
            elif self.mode == 'mid_side':
                m = audio[i]
                s = delayed  # side channel = delayed difference
                out[i, 0] = (m + s) / 2.0
                out[i, 1] = (m - s) / 2.0
            elif self.mode == 'crossfeed':
                out[i, 0] = audio[i] + delayed * 0.3
                out[i, 1] = delayed + audio[i] * 0.3
        
        return out
```

### Musical Elements Framework

- **PITCH**: Pitch-neutral — pure time delay, no frequency shift.
- **RHYTHM**: Delays <10 ms preserve transient impact; 15–30 ms add pre-echo spaciousness.
- **HARMONY**: No harmonic alteration. Perceived loudness increase can reveal soft harmonic details.
- **STRUCTURE**: Per-section delay schedule creates spatial macro-form.
- **TEXTURE**: Perceived width and spaciousness, especially effective on monophonic sources.

### UnitMatrix Integration

- **Rows (Voices)**: Independent Haas effect per voice with per-voice delay, gain, mode.
- **Columns (Sections)**: Section-level parameters: `haas_delay_ms`, `haas_gain`, `haas_mode`, `haas_lowpass_hz`, `haas_mix`.
- **Cells (MusicUnit)**: Cell-level delay override for spatial accents.
- **Pipeline placement**: Post-synthesis, pre/post-reverb, pre-bus-dynamics.

### Pitfalls

1. **Mono compatibility**: Simple channel-delay variant creates comb filter notches. Use mid-side mode.
2. **Delay time**: <2 ms = center shift, >35 ms = slap echo. Sweet spot 5–20 ms.
3. **Headphone listening**: No crosstalk = phasiness. Add crossfeed.
4. **Parameter smoothing**: Ramp delay changes over 1–5 ms to avoid clicks.
5. **Sample rate dependence**: Buffer size must accommodate max delay at highest f_s.

### References

- Haas, H. (1951). *Acustica* 1, 49–58.
- Wallach et al. (1949). *Am. J. Psychology* 62(3), 315–336.
- Blauert, J. (1997). *Spatial Hearing.* MIT Press.
- Zwicker & Fastl (1999). *Psychoacoustics.* Springer.
