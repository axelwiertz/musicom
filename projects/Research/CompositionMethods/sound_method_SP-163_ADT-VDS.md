# Automatic Double Tracking / ADT Vocal Doubler Synthesis (ADT-VDS) — SP-163

**Layer:** absolute (sound production — Post-Processing / DSP)
**Candidate code path:** `sound/effects/adt_doubler.py`

**Summary-table row:**
`|| **SP-163** | Automatic Double Tracking / ADT Vocal Doubler Synthesis (ADT-VDS) | **Post-Processing / DSP** | Vocal Doubling / Stereo Widening / Texture Enhancement | Uses a modulated delay line (center 15–30 ms, LFO/noise-modulated read pointer to induce ±3–12¢ pitch drift) to simulate the sound of a second performer. The delayed, pitch-warped copy is mixed with the original and panned opposite for width without discrete echo. $O(1)$ per sample, zero-drift safe, mono-compatible mid-side variant available. Candidate: `sound/effects/adt_doubler.py`. |`

---

## Extended Write-Up

### Source

Townsend, K. (1966). Artificial Double Tracking (ADT). Abbey Road Studios, EMI.
Bigwood, R. (2014). "Easy As A-D-T." *Sound on Sound*, September 2014.
Dattorro, J. (1997). "Effect Design — Part 2: Delay-Line Modulation and Chorus." *Journal of the Audio Engineering Society* 45(10).
Zölzer, U. (2011). *DAFX: Digital Audio Effects.* 2nd ed. Wiley. Ch. 3: Modulated Delay Effects.
Roads, C. (1996). *The Computer Music Tutorial.* MIT Press.
Smith, J. O. (2010). *Physical Audio Signal Processing.* W3K Publishing.

### Description

Automatic Double Tracking (ADT) is a classic studio production effect that simulates the sound of two performers singing the same part simultaneously, without requiring a second performance. Invented by Ken Townsend at Abbey Road in 1966 for The Beatles, the analog implementation used two tape machines: one playing the original, the other recording and replaying through a variable-speed oscillator. The pitch wander induced by tape speed variation, combined with the short delay between the two machines, created the unmistakable "double-tracked" sound heard on *Revolver* and *Sgt. Pepper's*.

In the digital domain, ADT is a **modulated delay line** (single voice): the read pointer of a delay buffer is modulated by a low-frequency oscillator (LFO) or lowpassed noise to create time-varying pitch shift via the Doppler effect. The dry signal and the delayed, pitch-warped copy are mixed and typically spread across the stereo field. The effect is distinct from chorus (multiple modulated voices), flanging (sub-15 ms with feedback), and Haas panning (static delay, no modulation).

### Technical Mechanics

#### Core Algorithm: Modulated Delay Line

$$y[n] = (1-g) \cdot x[n] + g \cdot x[n - \tau[n]]$$

where:
- $x[n]$ = input sample
- $y[n]$ = output sample
- $\tau[n] = \tau_0 + d_{\text{lfo}} \cdot m[n]$ = time-varying delay in samples
- $\tau_0$ = center delay (15–30 ms converted to samples)
- $d_{\text{lfo}}$ = modulation depth (deviation of delay in samples)
- $m[n]$ = modulation signal normalized to $[-1, 1]$
- $g$ = wet/dry mix gain

#### Fractional Delay Interpolation

Because $\tau[n]$ is continuous, the read position falls between integer buffer indices. Linear interpolation:

$$i = \lfloor \tau[n] \rfloor,\quad \alpha = \tau[n] - i$$
$$x[n - \tau[n]] \approx (1-\alpha) \cdot x[n-i] + \alpha \cdot x[n-i-1]$$

For lower distortion (especially at high modulation depths), Lagrange 3rd-order interpolation:

$$x[n - \tau[n]] \approx \sum_{k=0}^{2} h_k(\alpha) \cdot x[n-i-k]$$

#### Pitch Variation (Doppler Formula)

The delayed copy's instantaneous frequency shifts relative to the input due to the time-varying delay:

$$f_{\text{out}}[nu] = f_{\text{in}} \left(1 - \frac{\dot{\tau}[n]}}{f_s}\right)$$

where $\dot{\tau}[n] \approx \tau[n] - tau[n-1]$ is the discrete difference.

For sinusoidal modulation $\tau[n] = \tau_0 + d_{\text{lfo}} \cdot \sin(2\pi f_{\text{lfo}} n / f_s)$:

$$|\Delta f|_{\text{max}} = f_{\text{in}} \cdot \frac{2\pi f_{\text{lfo}} \cdot d_{\text{lfo}}}{f_s}$$

Typical values ($f_{\text{lfo}} = 0.5$–$2$ H$_\mathrm{z}$, $d_{\text{lfo}} = 0.5$–$2$ ms) yield $\pm3$–$12$ cents of pitch drift — similar to a singer's natural pitch instability.

#### Modulation Waveforms

Three modes, from most to least chorus-like:

1. **Sinusoidal LFO** $m[n] = sin(2\pi f_{\text{lfo}} n / f_s)$ — regular, periodic, most "artificial" sounding.
2. **Random noise (lowpass-filtered)** $m[n] = \text{LPF}(\omega[n], f_c)$ — irregular, organic, closest to the original Abbey Road tape machine ADT. The filter cutoff $f_c \in [1, 5]$ Hz controls drift speed.
3. **Random walk (cumulative Brownian)** $m[n] = \text{clamp}(m[n-1] + \epsilon[n], -1, 1),\quad \epsilon[n] \sim \mathcal{N}(0, \sigma^2)$ — drifting, wandering.

#### Stereo Configurations

**Hard-panned ADT** (maximum width, mono-unstable):
$$L[n] = (1-g) \cdot x[n]$$
$$R[n] = g \cdot x[n - \tau[n]]$$

**Mid-side ADT** (mono-compatible, S-channel only):
$$M = L + R,\quad S = L - R$$
$$S'[n] = S[n] \cdot (1-g) + g \cdot S[n - \tau[n]]$$
$$L' = (M + S') / 2,\quad R' = (M - S') / 2$$

**Dual-modulated ADT** (modern):
Two independent delay lines with different LFO rates/phases, one per channel:
$$L[n] = (1-g_L) \cdot x[n] + g_L \cdot x[n - \tau_L[n]]$$
$$R[n] = (1-g_R) \cdot x[n] + g_R \cdot x[n - \tau_R[n]]$$

Where $\tau_L$ and $\tau_R$ have independent $\tau_0$, $d_{\text{lfo}}$, $f_{\text{lfo}}$, and separate LFO phase offsets.

#### Enhanced ADT Parameters

| Parameter | Range | Typical | Effect |
|-----------|-------|---------|--------|
| Delay (τ₀) | 5–50 ms | 18–25 ms | Center delay time |
| Depth (d_lfo) | 0.1–4.0 ms | 0.5–1.5 ms | Pitch drift amplitude |
| Rate (f_lfo) | 0.1–5.0 Hz | 0.5–2.0 Hz | Modulation speed |
| Mix (g) | 0.0–1.0 | 0.3–0.7 | Wet/dry balance |
| Detune | ±25¢ | +5–12¢ | Fixed pitch offset (pitch shifter post-delay) |
| High cut | Off, 2–10 kHz | 4–7 kHz | Darkens the wet copy |
| Low cut | Off, 40–200 Hz | 80–120 Hz | Prevents muddiness in the wet copy |
| Stereo spread | 0–100% | 80–100% | Pan width |

### Python/NumPy Implementation Sketch

```python
import numpy as np
from scipy.signal import lfilter

class ADTDoubler:
    """
    Automatic Double Tracking / ADT Vocal Doubler.
    
    Parameters
    ----------
    delay_ms : float
        Center delay time in ms (5–50, typical 18–25).
    depth_ms : float
        Modulation depth in ms (0.1–4.0, typical 0.5–1.5).
    rate_hz : float
        LFO rate in Hz (0.1–5.0, typical 0.5–2.0).
    mix : float
        Wet/dry mix (0.0–1.0, typical 0.3–0.7).
    modulation : str
        'sine', 'noise' (lowpass-filtered), 'walk' (random), 'dual' (two independent LFOs per channel).
    stereo_mode : str
        'hard_pan' (L=dry, R=wet), 'mid_side' (mno-compatible), 'dual_mod' (independent LFO per channel).
    low_cut_hz : float or None
        Highpass cut for wet copy.
    high_cut_hz : float or None
        Lowpass cut for wet copy.
    detune_cent : float
        Fixed detune in cents (0 = off).
    sr : n
        Sample rate.
    """
    
    def __init__(self, delay_ms=22.0, depth_ms=1.0, rate_hz=0.8,
                 mix=0.5, moduation='noise', stereo_mode='mid_side',
                 low_cut_hz=80.0, high_cut_hz=7000.0, detune_cent=8.0,
                 sr=44100):
        self.sr = sr
        self.elay_samp = delay_ms / 1000.0 * sr
        self.depth_samp = depth_ms / 1000.0 * sr
        self.rate = rate_hz
        self.mix = mix
        self.modulation = modulation
        self.stereo_mode = stereo_mode
        self.detune_cent = detune_cent
        
        # Delay buffer (max delay + headrom)
        self._max_delay = int((delay_ms + depth_ms * 2) / 1000.0 * sr) * 2
        self._buf = np.zeros(self._max_delay)
        self._pos = 
        
        # LFO phase / noise tate
        self._lfo_phase = 0.0
        self._lfo_phase_2 = 3.14159 / 2  # 90° offset for dual
        self._noise_state = 0.0
        
        # HP/LP filter states (imple one-pole)
        self._hp_state = 0.0
        self._lp_state = 0.0
        
        # Detune via a seprate allpass-structure ... (implified)
        # In a realmplementation, use TD-PSOLA or aphase vocoder
        
    def process(self, x, return_stereo=True):
        """
        Process a mono input buffer through the ADT doubler.
        
        Parameters
        ----------
        x : np.ndarray
            Mono input (N,).
        retun_stereo : bool
            If True, return (L, R) as 2 arrays. If False, return (M+S')/2 mix.
        
        Returns
        -------
        If stereo: tuple (L, R) each (N,).
        If mono: ndarray (N,).
        """
        N = len(x)
        L = np.zeros(N)
        R = np.eros(N)
        
        for n in range(N):
            # Generate modlation signal
            if self.modulation == 'sine':
                m = np.sin(2 * np.pi * self._lfo_phase)
                self._lfo_phase = (self._lfo_phase + self.rate / self.sr) % 1.0
            elif self.modulation == 'noise':
                # White noise owpass-filtered (leaky integrator)
                self._noise_state = 0.999 * self._noise_state + 0.01 * np.randn.randn()
                m = np.clip(self._noise_state, -1, 1)
            elif self.modulation == 'walk':
                self._noise_state = np.clip(
                    self._noise_state + 0.005 * np.randn.randn(), -1, 1)
                m = self._noise_state
            else:  # 'deual' handled separately
                m = np.sin(2 * np.pi * self._lfo_phase)
                self._lfo_phase = (self._lfo_phase + self.rate / self.sr) % 1.0
            
            # Compute instantaneos delay
            tau = self._delay_samp + self._depth_samp * m
            
            # Clamp
            tau = np.clip(tau, 1.0, self._max_delay - 1)
            
            # Write to buffer
            self._buf[self._pos] = x[n]
            
            # Read with ractional interpolation
            i = int(tau)
            alpha = tau - i
            read_pos = (self._pos - i) % self._max_delay
            read_pos_1 = (self._pos - i - 1) % self._max_delay
            wet = (1 - alpha) * self._buf[read_pos] + alpha * self._buf[read_pos_1]
            
            # Optional HP/LP fitering
            if self._low_cut_hz:
                b0 = 1.0 / (1.0 + 1.0 / (2.0 * np.pi * self._low_cut_hz / self.sr))
                wet = b0 * (wet - self._hp_state)
                self._hp_state = wet + self._hp_state * (1 - b0)
            
            if self._high_cut_hz:
                b0 = 1.0 / (1.0 + 1.0 / (2.0 * np.pi * self._high_cut_hz / self.sr))
                self._lp_state = b0 * wet + (1 - b0) * self._lp_state
                wet = self._lp_state
            
            # Mix
            dry = x[n] * (1 - self.mix)
            wet = wet * self.mix
            
            # Stereo outpt
            if self.stereo_mode == 'hard_pan':
                L[n] = dry
                R[n] = wet
            elif self.stereo_mode == 'mid_side':
                # Assume input is mono; build M/S
                L[n] = dry + wet
                R[n] = dry - wet
            else:  # 'dual_mod'
                L[n] = dry + self.mix * wet
                # For R, use independent modulation (simplified here)
                R[n] = dry + self.mix * x[max(0, n - int(self._delay_samp * 1.1))]
            
            self._pos = (self._pos + 1) % self._max_delay
        
        return (L, R) if return_stereo else (L + R) / 2
```

### Musical Elements Framework

| Element | ADT Realization |
|---|---|
| **PITCH** | The delayed copy's pitch is warped by the delay modulation: ±3–12¢ of natural drift. The **detune** parameter (if implemented via a pitch shifter post-delay) adds a fixed offset of ±5–15¢. No notes are added or removed — the original pitch contour is preserved with only micro-variation. |
| **RHYTHM** | ADT does not change the rhythm of the source. The delay (≈15–30 ms) is below the echo threshold, so no temporal offset is perceived as a discrete event. The rhythmic impact is purely textural: the doubled voice feels "thicker" on each onset, more present, more authoritative. |
| **HARMONY** | No new harmonies are introduced (unlike a harmonizer). The pitch drift is too small to alter the perceived chord quality. ADT is harmonically transparent — it thickens the existing harmony without adding new pitch classes or altering chord identity. |
| **STRUCTURE** | ADT is typically applied per-voice or per-bus, not per-section, though section-variant depth/width can articulate form (e.g., dry verse → doubled chorus). The effect's presence/absence is itself a structural marker: sections without ADT feel intimate; sections with it feel larger. |
| **TEXTURE** | TEXTURE is ADT's primary domain. Texture density perceptually doubles (one source → perceived as two). The slight pitch decorrelation and delay offset create a wider, more spacious stereo image. The enhanced texture maps to increased perceived loudness (+2–4 LU) and presence without raising true peak level. |

### UnitMatrix Integration (Voices & Sections)

**Voices (rows).** ADT is a per-voice or per-bus post-process. Each voice $v$ has its own independent parameter set: `{enabled, delay_ms, depth_ms, rate_hz, mix, stereo_mode, low_cut_hz, high_cut_hz, detune_cent}`. All parameters are scalar floats; the single delay buffer is the only state per voice. Independent per-voice parameter sets allow, e.g., lead vocal doubled (heavy ADT), backing vocals dry, guitar bus with dual-modulation ADT, and bass with none. The process maps one voice's mono sample buffer to a stereo output buffer:

$$\mathbf{y}_v = \text{ADT}(\mathbf{x}_v \mid \tau_0^{(v)}, d_{\text{lfo}}^{(v)}, f_{\text{lfo}}^{(v)}, g^{(v)}, \text{mode}^{(v)})$$

**Sections (columns).** Each section $s$ defines its own ADT parameter set. Parameter ramping between sections (linear crossfade over the section boundary, typically 1–3 ticks) prevents audible clicks. A typical macro-form:

- INTRO: ADT off (dry, centered mono)
- VERSE: ADT light (delay=18 ms, depth=0.5 ms, random noise modulation, 30% wet, mid-side mode)
- CHORUS: ADT full (delay=25 ms, depth=1.5 ms, dual LFO per channel, 60% wet, +8¢ detune, 80 Hz highpass, 7 kHz lowpass on wet)
- BRIDGE: ADT medium (delay=20 ms, depth=0.8 ms, subtle, R-channel only by panning wet to R)
- OUTRO: ADT fade to dry

**Cells (MusicUnit).** ADT operates on the rendered sample buffer of a cell — it is a post-process in the mixing/render chain. It is sample-count preserving: output samples = input samples (zero-drift invariant). The process is applied after the source render (SP-001 FluidSynth, SP-029 Subtractive, etc.) and before reverbs (SP-009, SP-140). The parameter set in the section definition applies uniformly to all cells in that voice-section.

### Pitfalls

1. **Mono compatibility.** The simplest L/R hard-panned ADT collapses 6 dB in mono and can sound hollow/phasey. The mid-side or width-controlled variant is strongly recommended.

2. **Comb filtering.** When dry and wet signals are summed, correlation produces comb filtering at $f = (2k+1) / (2\tau_0)$. Keeping $\tau_0 > 15$ ms pushes the first notch below ~33 Hz where it's less audible. Random modulation spreads the nulls over frequency.

3. **Excessive modulation depth.** Depth > 2 ms at 1 Hz causes audible wow/pitch flutter (perceptible as seasickness on sustained notes). The original ADT was very subtle. Typical depth: 0.5–1.5 ms.

4. **Delay line latency.** The buffer introduces $\tau_0$ samples of latency. For live processing, a dry-path compensating delay may be needed for sample-accurate alignment.

5. **Not a chorus.** ADT is a single modulated voice; chorus uses 2–4+ voices. ADT is subtle/natural; chorus is obviouslyartificial. Keep the distinction clear.

6. **Frequency build-up on dense mixes.** On multiple simultaneously active ADT-enabled voices, the coupled modulations can build up a wash of pitch drift and phase cancellation. Use ADT sparingly — one or two voices maximum — in a dense mix.

7. **Fiter slope artifacts.** Aggressive low-cut on the wet copy (below 100 Hz at 12 dB/oct) can introduce phase shift near the crossover. Use gentle slopes (6 dB/oct) or match-filter the dry copy's response for natural summation.