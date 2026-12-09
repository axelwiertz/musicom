# Sound Production Method SP-159 — Automatic Pitch Correction Synthesis (APCS)

**ID:** SP-159 · **Acronym:** APCS · **Layer:** absolute (sound production — Post-Processing / DSP) · **Candidate code path:** `sound/effects/pitch_correction.py`

**Produce dispatch:** `produce(midi_path, method="SP-159", params={"key": "C", "scale": "major", "retune_ms": 20, "formant_correction": "none", "flex_cents": 10, "vibrato_preserve": True, "algorithm": "td_psola"})`

---

## Overview

**Automatic Pitch Correction Synthesis (APCS)** is a real-time-capable audio DSP pipeline that detects the fundamental frequency (F0) of a monophonic vocal or instrumental source, compares it against a user-specified musical scale, and shifts the pitch to the nearest allowed target note. Developed by Dr. Andy Hildebrand for Antares Audio Technologies (US Patent 6,212,752, 1997), APCS became the defining vocal effect of modern pop music. The characteristic "Cher effect" (Believe, 1998) is simply the zero-retune-speed extreme of the same algorithm that in transparent mode (20–50 ms retune) is used for imperceptible pitch correction on nearly all modern vocal recordings.

## Pipeline Stages

### Stage 1: Pitch Detection (Autocorrelation or YIN)

The input frame $x[n]$ (typically 1024–4096 samples) yields the autocorrelation:

$$R[k] = \\sum_{n=0}^{N-1} x[n] \\, x[n+k]$$

The first significant peak above lag $k=0$ gives the pitch period $T_0$. Parabolic interpolation around the peak gives sub-sample accuracy:

$$\\hat{T}_0 = T_0 - \\frac{R[T_0+1] - R[T_0-1]}{2(2R[T_0] - R[T_0-1] - R[T_0+1])}$$

Pitch in Hz: $f_0 = f_s / \\hat{T}_0$.

The YIN refinement replaces autocorrelation with a cumulative mean normalized squared-difference function:

$$d'[k] = \\begin{cases} 1 & k = 0 \\\\ d[k] / \\big(\\frac{1}{k}\\sum_{j=1}^{k} d[j]\\big) & k > 0 \\end{cases}$$

where $d[k] = \\sum_n (x[n] - x[n+k])^2$. The first dip below threshold $\\tau = 0.1$ gives $T_0$.

Frame-level voiced/unvoiced decision: if $d'[T_0] > \\theta_v$, the frame is flagged unvoiced and bypassed.

### Stage 2: Correction Target Selection

Cent deviation from MIDI note 69 (A4=440 Hz):

$$c = 1200 \\cdot \\log_2(f_0 / 440)$$

Raw note $m = 69 + c/100$. Quantize to the nearest allowed scale degree (key/scale mask). Correction cents:

$$\\Delta c = \\text{round}(c / 100) \\cdot 100 - c$$

### Stage 3: Pitch Shift via TD-PSOLA

Pitch marks at each period $t_a^i$ are placed with local cross-correlation refinement. Hann-windowed grains of length $2T_0$ are extracted:

$$g_i[n] = \\frac{1}{2}\\left(1 - \\cos\\frac{\\pi n}{T_0}\\right) \\cdot x[t_a^i - T_0 + n], \\quad n = 0,\\ldots,2T_0-1$$

Grains are overlap-added onto a new grid with spacing $T_s = \\hat{T}_0 / r$, where $r = 2^{\\Delta c/1200}$:

$$y[n] = \\frac{\\sum_i g_i[n - t_s^i]}{\\sum_i w[n - t_s^i + T_0]}$$

### Stage 4: Formant Correction (LPC, Optional)

For shifts $|\\Delta c| > 200$ cents, LPC analysis removes the spectral envelope before pitch-shifting, then re-applies it. The all-pole coefficients $a_p$ (order $p \\approx f_s/1000 + 10$) are solved via Levinson–Durbin recursion. The residual $e[n]$ is pitch-corrected, then re-filtered:

$$y_c[n] = e'[n] - \\sum_{k=1}^p a_k \\, y_c[n-k]$$

### Complexity

| Mode | Cost |
|------|------|
| Autocorrelation/YIN | $\\mathcal{O}(N \\log N)$ per frame |
| TD-PSOLA | $\\mathcal{O}(N)$ per sample |
| Phase vocoder | $\\mathcal{O}(N \\log N)$ per frame |
| LPC formant correction | $\\mathcal{O}(pN)$ per frame |

All modes run real-time at 48 kHz on modern hardware.

## Musical Elements Framework

| Element | APCS Behaviour |
|---------|----------------|
| **PITCH** | Core: quantizes detected pitch to nearest scale degree. Retune speed controls transition character (instant snap vs. smooth glide). Formant correction preserves identity. |
| **RHYTHM** | Untouched — TD-PSOLA and phase vocoder preserve temporal positions exactly. Fast retune can create subtle rhythmic accents at correction points. |
| **HARMONY** | Enforces the selected key/scale. Chromatic = no constraint; diatonic = strict scale adherence; user-defined mask = arbitrary pitch-class filtering. Per-voice independent correction for multi-voice tracks. |
| **STRUCTURE** | Per-section automation of key, scale, retune speed, and formant correction creates macro-form arcs. Verse slow/transparent → chorus fast/hard-tuned is a canonical arc. |
| **TEXTURE** | Monophonic per voice. Polyphonic textures require per-voice splitting. Texture ranges from transparent (slow retune, formant-fixed) to glitch/snapped (zero retune, no formant correction). |

## UnitMatrix Integration

**Voices = rows.** Each voice is a monophonic audio buffer processed independently. Chord-voice rows must be split into monophonic sub-rows for APCS.

**Sections = columns.** Section-level key/scale/retune-speed changes structure the correction arc.

**Cells = MusicUnit** — per-cell parameter overrides:
- `key` (tonic), `scale` (bitmask), `retune_ms` (0–100), `formant_correction` (none/LPC-fixed/LPC-warp), `flex_cents` (0–50), `vibrato_preserve` (bool)

**Stage in render chain:**
```
Voice render (SP-001/011/029/...) → SP-159 APCS → SP-007 EQ → ... → mix bus
```

## References

- Hildebrand, A. (1997). Antares Auto-Tune. US Patent 6,212,752.
- De Cheveigné, A. & Kawahara, H. (2002). "YIN, a Fundamental Frequency Estimator for Speech and Music." *J. Acoust. Soc. Am.* 121(4), 988–1003.
- Moulines, E. & Charpentier, F. (1990). "Pitch-Synchronous Waveform Processing Techniques for Text-to-Speech Synthesis Using Diphones." *Speech Communication* 9(5), 453–459.
- Laroche, J. & Dolson, M. (1999). "Improved Phase Vocoder Time-Scale Modification of Audio." *IEEE Trans. Speech and Audio Processing* 7(3), 239–248.
- Baran, T. (2009). "Autotalent v0.2 — Real-Time Pitch Correction." MIT.
- Roebel, A. (2010). "A Shape-Invariant Phase Vocoder for Speech Transformation." *Proc. DAFx-10*.
- Zölzer, U. (2011). *DAFX: Digital Audio Effects*, 2nd ed. Wiley. Ch. 7: "Time-Scale and Pitch Modification."

*Created 2026-12-09 by sound-production research cron job.*
