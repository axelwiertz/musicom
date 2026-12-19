# Multiband Frequency-Dependent Stereo Width Processor (MFDSWP) — SP-169

**Layer:** absolute (Sound Production — Post-Processing / DSP)
**Candidate code path:** `sound/effects/stereo_width_processor.py`

**Summary-table row:**
`|| **SP-169** | Multiband Frequency-Dependent Stereo Width Processor (MFDSWP) | **Post-Processing / DSP** | Frequency-Dependent Stereo Spatialization / Bass-Mono Wide-Highs Enhancement | Splits stereo audio into $B$ frequency bands via Linkwitz-Riley 4th-order crossover filters, applies independent stereo width per band via Mid/Side gain scaling, and recombines. Canonical "bass mono, wide highs" spatial enhancement. Optional per-band Haas delay for depth layering, transient protection to prevent attack smearing. $\mathcal{O}(B \cdot N)$ per sample, zero-drift safe. Candidate: `sound/effects/stereo_width_processor.py`. |`

---

## Source

Das, O. (2024). "An Open-Source Stereo Widening Plugin." *Proceedings of the 27th International Conference on Digital Audio Effects (DAFx24)*, Guildford, UK. — Linkwitz, S. H. (1976). "Active Crossover Networks for Noncoincident Drivers." *Journal of the Audio Engineering Society* 24(1), 2–8. — Behrens, S. (2025). "Audio Signal Processing in Python: Panning and Stereo Width." sbehrens4d.com. — Griesinger, D. (2002). "Stereo and Surround Panning in Practice." *AES Convention 112*. — Pulkki, V. (2001). "Localization of Amplitude-Panned Virtual Sources II." *J. Audio Eng. Soc.* 49(9), 753–767. — Valimaki, V. et al. (2017). "Velvet-noise decorrelator." *DAFx 2017*. — Kermit-Canfield, E. & Abel, J. (2016). "Signal Decorrelation Using Perceptually Informed Allpass Filters." *DAFx 2016*.

## Description

The Multiband Frequency-Dependent Stereo Width Processor (MFDSWP) is a spatialization DSP method that applies independent stereo width control to different frequency regions of a stereo audio signal. It uses a bank of Linkwitz-Riley 4th-order crossover filters to split the signal into N frequency bands (typically 2–4: sub, low, mid, high), encodes each band into the Mid/Side (M/S) representation, applies a per-band width gain to the Side channel, decodes back to Left/Right, and recombines the bands into a single stereo output. This enables the canonical "bass mono, wide highs" mixing technique where low frequencies remain centered for mono compatibility and high frequencies are spread for spaciousness, without the phase artifacts and mono-incompatibility of allpass-based decorrelation.

### Canonical configurations

1. **2-band (bass/sub vs. rest)**: Crossover at 120–250 Hz. Bass band: width=0 (mono). Rest: width=1.0–1.5 (original or widened). Standard "bass mono" processing.
2. **3-band (sub, mid, high)**: Crossovers at 250 Hz and 5 kHz. Sub: width=0 (mono). Mid: width=0.8–1.2. High: width=1.2–2.0. "Spatial enhancement" preset.
3. **4-band with Haas delay**: Crossovers at 120 Hz, 2 kHz, 8 kHz. Per-band width + per-band inter-channel delay (0–20 ms on Side channel) for Haas-effect depth layering. "Deep spatial" preset.

## Technical Mechanics

### Mid/Side encoding/decoding

For a stereo signal $x = [x_L, x_R]^T$, the M/S transform is:

$$x_M = \frac{x_L + x_R}{\sqrt{2}}, \quad x_S = \frac{x_L - x_R}{\sqrt{2}}$$

with inverse:

$$x_L = \frac{x_M + x_S}{\sqrt{2}}, \quad x_R = \frac{x_M - x_S}{\sqrt{2}}$$

The $\sqrt{2}$ normalization preserves signal power (equal-power transform).

### Width control

Per-band width $w_b \in [0, 2]$ scales the side channel:

$$x_{L,b}' = \frac{x_{M,b} + w_b \cdot x_{S,b}}{\sqrt{2}}, \quad x_{R,b}' = \frac{x_{M,b} - w_b \cdot x_{S,b}}{\sqrt{2}}$$

- $w_b = 0$: mono collapse (side channel suppressed entirely)
- $w_b = 1$: original stereo width preserved
- $w_b > 1$: stereo expansion (side channel boosted; values above ~1.5 risk mono compatibility)
- $w_b < 0$: channel inversion (side channel flipped, producing "outside-the-speakers" effect)

### Linkwitz-Riley crossover filters

A 4th-order (24 dB/oct) Linkwitz-Riley crossover splits the signal into adjacent bands with a flat summed magnitude response and zero phase difference at the crossover frequency. Each band is formed by cascading two 2nd-order Butterworth filters:

Lowpass: $H_{LP}(z) = H_{B2}(z) \cdot H_{B2}(z)$
Highpass: $H_{HP}(z) = H_{B2}(z) \cdot H_{B2}(z)$ with $Q = 1/\sqrt{2}$

For a crossover at $f_c$, the LR4 transfer functions are:

$$H_{LP}(f) = \left(\frac{1}{1 + j(f/f_c)}\right)^2, \quad H_{HP}(f) = \left(\frac{j(f/f_c)}{1 + j(f/f_c)}\right)^2$$

The LR4 sum is: $|H_{LP}(f)|^2 + |H_{HP}(f)|^2 = 1$ for all $f$ (power complementarity).

For multi-band splitting, a binary crossover tree is used: the full-range signal is lowpass/highpass split at $f_{c1}$, then the low band is split again at $f_{c2}$ (< $f_{c1}$) and the high band at $f_{c3}$ (> $f_{c1}$), etc.

### Per-band optional delay (Haas widening)

An optional inter-channel delay $\Delta_b$ (0–20 ms) can be applied to the side channel of band $b$ before M/S decoding:

$$x_{S,b}^{\text{delayed}}[n] = x_{S,b}[n - \lfloor \Delta_b \cdot f_s \rfloor]$$

This exploits the precedence effect (Haas 1951) to add spatial depth in the band without changing its perceived direction. Delay values above ~35 ms produce a discrete echo rather than width.

### Transient protection

To prevent transient smearing from crossover filter ringing and decorrelation, a transient detector (per-band envelope follower with fast attack ~5 ms, slow release ~50 ms) can bypass width processing for transient-heavy content. On transient onset, the band's width is momentarily forced to $w_b=1$ (original signal) and crossfaded back to the target width over 10–50 ms.

### Computational complexity

$\mathcal{O}(B \cdot N)$ per sample for $B$ bands and $N$ taps per biquad filter chain (each LR4 band requires 2 cascaded biquads = 4 second-order sections). For the 3-band case with 2 crossover filters (LR4 each = 4 biquads total), the cost is $\mathcal{O}(8 \cdot N)$ per sample, well within real-time budgets on modern hardware. The M/S encoding/decoding adds 4 multiply-adds per sample per band. Sample-count preserving, zero-drift safe.

## Python/NumPy Implementation Sketch

```python
import numpy as np
from scipy import signal

class MultibandStereoWidthProcessor:
    """Multiband frequency-dependent stereo width processor."""
    
    def __init__(self, fs=44100):
        self.fs = fs
        
    def design_crossovers(self, crossover_freqs):
        """Design LR4 crossover filter bank.
        
        Args:
            crossover_freqs: list of crossover frequencies in Hz
                            (N bands = len(crossover_freqs) + 1)
        Returns:
            list of (sos_low, sos_high) biquad SOS tuples
        """
        bands = []
        prev_fc = 0
        for fc in crossover_freqs + [self.fs / 2.1]:
            # LR4 = cascaded B2 Butterworth
            if prev_fc > 0:
                # Bandpass = lowpass at fc - highpass at prev_fc
                sos_lp = signal.butter(2, prev_fc, btype='low', fs=self.fs, output='sos')
                sos_hp = signal.butter(2, fc, btype='high', fs=self.fs, output='sos')
                # Cascade for LR4
                sos_band = np.vstack([sos_lp, sos_lp, sos_hp, sos_hp])
            else:
                # Lowest band: just lowpass at first crossover
                sos_band = signal.butter(4, fc, btype='low', fs=self.fs, output='sos')
            bands.append(sos_band)
            prev_fc = fc
        return bands
    
    def process(self, audio, crossover_freqs, widths, haas_delays_ms=None,
                transient_protect=True):
        """Process stereo audio with per-band width control.
        
        Args:
            audio: (2, N) numpy array (L, R channels)
            crossover_freqs: list of crossover frequencies [Hz]
            widths: list of per-band width values (len = len(crossover_freqs)+1)
            haas_delays_ms: optional list of per-band Haas delays [ms]
            transient_protect: enable transient protection
        Returns:
            (2, N) processed stereo audio
        """
        L, R = audio[0], audio[1]
        n_bands = len(crossover_freqs) + 1
        
        # Design filters
        sos_bands = self.design_crossovers(crossover_freqs)
        
        output = np.zeros_like(audio)
        
        for b in range(n_bands):
            # Filter to band
            band = signal.sosfilt(sos_bands[b], audio)
            band_L, band_R = band[0], band[1]
            
            # M/S encode
            M = (band_L + band_R) / np.sqrt(2)
            S = (band_L - band_R) / np.sqrt(2)
            
            # Apply width
            w = widths[b]
            S = S * w
            
            # Optional Haas delay on side
            if haas_delays_ms and b < len(haas_delays_ms) and haas_delays_ms[b] > 0:
                delay_samples = int(haas_delays_ms[b] * self.fs / 1000)
                S = np.roll(S, delay_samples)
                if delay_samples > 0:
                    S[:delay_samples] = 0
            
            # M/S decode
            band_L_out = (M + S) / np.sqrt(2)
            band_R_out = (M - S) / np.sqrt(2)
            
            output[0] += band_L_out
            output[1] += band_R_out
        
        return output
```

## Musical Elements Framework

| Element | Application |
|---|---|
| **PITCH** | Pitch is unaffected — the method preserves the full frequency content of all voices. Per-band width can be frequency-dependent but not pitch-dependent. |
| **RHYTHM** | Rhythm is preserved sample-exactly. Transient protection ensures percussive attacks are not smeared by crossover ringing or decorrelation. |
| **HARMONY** | Harmony is unaffected in the mid channel; the side channel carries the spatial/harmonic difference. Boosting the side channel emphasizes out-of-phase harmonic content (stereo synth pads, doubled parts). |
| **STRUCTURE** | Macro-form via per-section width automation: verse = narrow (w=0.5), chorus = wide (w=1.3), bridge = mono-to-wide sweep, outro = narrow-to-center fade. Width schedules across sections define the spatial arc of the piece. |
| **TEXTURE** | Texture is the primary axis: narrow bands (sub/lows) define the solid, centered foundation; wide bands (highs) define air, sparkle, and ethereal texture. The width-per-band vector $(w_{\text{sub}}, w_{\text{low}}, w_{\text{mid}}, w_{\text{high}})$ is a 4-dimensional texture knob. |

## UnitMatrix Integration

MFDSWP operates at the **Absolute layer** (sound production), accepting stereo audio buffers rendered from preceding synthesis/effects stages:

- **Voices (rows)**: Each voice can be processed independently with its own per-band width profile. A lead vocal might have moderate width (w=0.8 mid, w=1.0 high) while a pad voice has extreme width (w=1.5 mid, w=2.0 high). A bass voice has all bands at w=0 (mono).
- **Sections (columns)**: Each section defines a width vector $(w_{\text{sub}}, w_{\text{low}}, w_{\text{mid}}, w_{\text{high}})$ plus optional per-band delays. Section transitions can be instantaneous (hard cut) or crossfaded over 10–100 ms (avoid zipper noise from sudden width changes).
- **Cells (MusicUnit)**: Cells are untouched — MFDSWP operates on the rendered stereo buffer per voice per section, not on individual events.

**Stage placement in the render chain:**
`per-row source (SP-001/SP-029/SP-141/...) → per-row EQ (SP-007) → MFDSWP (per-row stereo width) → spatialize (SP-021/SP-053 VBAP) → room tail (SP-009/SP-032/SP-140/SP-148) → bus dynamics (SP-008/SP-107) → loudness (SP-126) → dither (SP-122)`

MFDSWP sits **before** spatialization (VBAP/binaural) so that width processing applies to the raw voice signal, and spatialization places the already-wide signal in the 3D field. If placed after spatialization, MFDSWP would widen the already-spatialized signal, potentially causing phase cancellation.

**Produce dispatch:**
```python
produce(midi_path, method="SP-169", params={
    "rows": {
        "lead": {"bands": [{"freq": 250, "width": 0.9}, {"freq": 5000, "width": 1.2}], "transient_protect": True},
        "pad": {"bands": [{"freq": 250, "width": 0.5}, {"freq": 5000, "width": 1.8}], "transient_protect": False},
        "bass": {"bands": [{"freq": 250, "width": 0.0}], "transient_protect": False},
        "drums": {"bypass": True}
    },
    "columns": {
        "verse": {"width_scale": 0.6, "haas_delay_ms": 0},
        "chorus": {"width_scale": 1.3, "haas_delay_ms": 8},
        "bridge": {"width_scale": 1.0, "haas_delay_ms": 5},
        "outro": {"width_scale": 0.3, "haas_delay_ms": 0}
    }
})
```

## Pitfalls

1. **Mono compatibility**: Width values above 1.0 boost the side channel, which cancels in mono sum (L+R). For broadcast/streaming delivery, ensure mono fold-down does not exceed -3 dB level drop. Mitigation: a mono compatibility meter showing the level difference between stereo and mono sum; per-band width limiter that prevents the side channel from exceeding the mid channel level.
2. **Crossover phase artifacts**: While LR4 has a flat summed magnitude response, the phase response is not flat — there is a 180° phase shift at each crossover frequency. This is inaudible on typical program material but can cause cancellation in specific multi-mic recordings. Mitigation: use linear-phase (FIR) crossover implementation for critical material.
3. **Transient smearing**: The crossover filters introduce group delay (~2 ms per LR4 section at 100 Hz). On transient-heavy material (drums, percussion), this can smear attacks. Mitigation: transient protection mode (bypass width processing on transient onsets) or use of linear-phase crossovers.
4. **Haas delay comb filtering**: Per-band inter-channel delay introduces comb filtering in the summed signal. Delay values below 5 ms are most audible as coloration. Mitigation: keep Haas delays in the 5–20 ms range and apply only to high bands (>2 kHz) where comb filtering is less audible.
5. **Over-widening artifacts**: Width > 1.5 on broadband material can cause "hole in the middle" effect where the phantom center weakens. Mitigation: keep low/mid bands at width ≤ 1.0; apply extreme width only to high bands.
6. **Crossover frequency choice**: Fixed crossover frequencies may not align with the spectral content of the voice. A lead vocal centered at 1 kHz might sound thin if the crossover at 250 Hz splits its fundamental from its formants. Mitigation: voice-adaptive crossover frequencies based on spectral centroid analysis, or at minimum, per-voice crossover presets.

## References

- Das, O. (2024). "An Open-Source Stereo Widening Plugin." *DAFx24*, Guildford, UK.
- Linkwitz, S. H. (1976). "Active Crossover Networks for Noncoincident Drivers." *J. Audio Eng. Soc.* 24(1), 2–8.
- Behrens, S. (2025). "Audio Signal Processing in Python: Panning and Stereo Width." sbehrens4d.com.
- Griesinger, D. (2002). "Stereo and Surround Panning in Practice." *AES Conv. 112*.
- Pulkki, V. (2001). "Localization of Amplitude-Panned Virtual Sources II." *J. Audio Eng. Soc.* 49(9), 753–767.
- Kermit-Canfield, E. & Abel, J. (2016). "Signal Decorrelation Using Perceptually Informed Allpass Filters." *DAFx 2016*.
