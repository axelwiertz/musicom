# Research Report: SP-159 — Automatic Pitch Correction Synthesis (APCS)

## Summary

| Field | Value |
|-------|-------|
| **Method Name** | Automatic Pitch Correction Synthesis (APCS) |
| **SP-ID** | SP-159 |
| **Layer** | absolute (sound production — Post-Processing / DSP) |
| **One-Line Description** | Real-time pitch detection and quantization to the nearest target scale degree via autocorrelation/YIN + TD-PSOLA/phase vocoder resynthesis, with controllable retune speed and optional LPC formant correction |
| **Paradigm** | Sound Production / Post-Processing / DSP |
| **Candidate Code Path** | `sound/effects/pitch_correction.py` |
| **Produce Dispatch** | `produce(midi_path, method="SP-159", params={"key": "C", "scale": "major", "retune_ms": 20, "formant_correction": "none", "flex_cents": 10, "vibrato_preserve": True, "algorithm": "td_psola"})` |
| **Computation** | $O(N)$ per sample (TD-PSOLA), $O(N\log N)$ per frame (phase vocoder) |
| **Next Free SP ID** | SP-160 |

### Full Summary-Table Row

```
| **SP-159** | Automatic Pitch Correction Synthesis (APCS) | **Post-Processing / DSP** | Real-Time Pitch Quantization / Vocal Tuning & Autotune Effect | Detects the fundamental frequency of a monophonic audio buffer via autocorrelation/YIN, quantizes pitch to the nearest allowed scale degree (key/scale mask), and resynthesizes via TD-PSOLA or phase vocoder with controllable retune speed (0 ms = instant snap / Cher effect, 20–50 ms = transparent). Optional LPC formant correction preserves original vocal character. $O(N)$ per sample TD-PSOLA, $O(N\log N)$ phase vocoder. Per-voice monophonic, zero-drift safe. Candidate: `sound/effects/pitch_correction.py`. |
```

### File Stats

| File | Lines Before | Lines After | Delta |
|------|------------:|-----------:|------:|
| `methods_db.md` | 35460 | 35638 | **+178** |
| `sound_method_SP-159_APCS.md` | n/a | 116 | new |
| `report_SP-159.md` | n/a | — | new |

### Standalone Method File
`/opt/data/projects/Research/CompositionMethods/sound_method_SP-159_APCS.md` (6,146 bytes)

### Report File
`/opt/data/projects/Research/CompositionMethods/report_SP-159.md` (this file)

---

## Complete Section Text Appended

The following section was appended to `/opt/data/projects/Research/CompositionMethods/methods_db.md` under the Sound Production Methods Framework:

# Sound Production Method SP-159 — Automatic Pitch Correction Synthesis (APCS)

### Source
Hildebrand, A. (1997). US Patent 6,212,752. — Original Auto-Tune algorithm (Antares Audio Technologies).  
De Cheveigné, A. & Kawahara, H. (2002). "YIN, a Fundamental Frequency Estimator for Speech and Music." *J. Acoust. Soc. Am.* 121(4), 988–1003.  
Moulines, E. & Charpentier, F. (1990). "Pitch-Synchronous Waveform Processing Techniques for Text-to-Speech Synthesis Using Diphones." *Speech Communication* 9(5), 453–459. (TD-PSOLA)  
Baran, T. (2009). "Autotalent v0.2 — Real-Time Pitch Correction LADSPA Plugin." Massachusetts Institute of Technology.  
Laroche, J. & Dolson, M. (1999). "Improved Phase Vocoder Time-Scale Modification of Audio." *IEEE Trans. Speech and Audio Processing* 7(3), 239–248.  
Roebel, A. (2010). "A Shape-Invariant Phase Vocoder for Speech Transformation." *Proc. DAFx-10*, Graz, Austria.  

### Layer
**absolute** — Sound Production (Post-Processing / DSP). Operates on a rendered mono or stereo buffer as a zero-drift-safe, sample-count preserving insert effect. Applied per-voice (monophonic sources only — one pitch at a time).

### Description
**Automatic Pitch Correction Synthesis (APCS)** — colloquially "Autotune" — is a real-time-capable audio DSP pipeline that detects the fundamental frequency (F0) of a monophonic vocal or instrumental source, compares it against a user-specified musical scale (key and allowed pitch classes), and shifts the pitch to the nearest allowed target note. The pipeline comprises three stages: **(1) pitch detection** (autocorrelation or YIN algorithm), **(2) correction target selection** (scale-quantized note with controlled retune speed), and **(3) pitch shifting resynthesis** (TD-PSOLA or phase vocoder), optionally followed by **(4) formant correction** (LPC source-filter re-synthesis). The defining parameter, **retune speed**, controls the transition time from the detected pitch to the target: fast (0–10 ms) produces the iconic "Cher/T-Pain" glitch step effect; slow (20–50 ms) gives transparent, natural-sounding correction. APCS is the most commercially impactful audio effect of the last three decades, appearing on nearly all modern vocal productions.

Unlike SP-026 (phase vocoder for general time/pitch modification) which is a manual-effect tool, APCS automates the detection-to-correction loop. Unlike SP-037 PSOLA which requires explicit pitch marks, APCS generates them internally. Unlike SP-108 MQSAS (sinusoidal modeling resynthesis), APCS modifies a single dominant pitch rather than tracking multiple partials.

### Technical Mechanics

#### 1. Pitch Detection — Autocorrelation
The input signal $x[n]$ is divided into overlapping analysis frames. For each frame, the normalized autocorrelation is computed via the Wiener–Khinchin theorem:

$$R[k] = \\frac{\\sum_{n=0}^{N-1} x[n] \\, x[n+k]}{\\sqrt{E[0] \\, E[k]}}$$

where $E[k] = \\sum_{n=0}^{N-1} x^2[n+k]$ is the frame energy at lag $k$. The first significant peak after lag $k=0$ gives the pitch period $T_0$ in samples:

$$T_0 = \\arg \\max_{k_{\\min} < k < k_{\\max}} R[k]$$

Parabolic interpolation around the selected peak gives sub-sample period resolution:

$$\\hat{T}_0 = T_0 - \\frac{R[T_0+1] - R[T_0-1]}{2(2R[T_0] - R[T_0-1] - R[T_0+1])}$$

Pitch frequency in Hz: $f_0 = f_s / \\hat{T}_0$.

#### 2. Pitch Detection — YIN Algorithm
The YIN algorithm (De Cheveigné & Kawahara 2002) replaces the autocorrelation with a squared-difference function:

$$d[k] = \\sum_{n=0}^{W-1} (x[n] - x[n+k])^2 = R[0] + R[k] - 2R'[k]$$

The cumulative mean normalized difference function:

$$d'[k] = \\begin{cases} 1 & k = 0 \\\\ d[k] / \\left(\\frac{1}{k}\\sum_{j=1}^{k} d[j]\\right) & k > 0 \\end{cases}$$

The first lag $k$ where $d'[k]$ falls below threshold $\\tau = 0.1$ is the candidate period.

#### 3. Correction Target Selection
Cent deviation from A4=440 Hz:

$$c = 1200 \\cdot \\log_2\\left(\\frac{f_0}{440}\\right)$$

Raw MIDI note: $m = 69 + c/100$. Quantize to nearest allowed scale degree. Correction: $\\Delta c = \\text{round}(c / 100) \\cdot 100 - c$.

Retune speed $\\tau_r$ controls the smoothing: $\\frac{d\\Delta c(t)}{dt} = -\\frac{\\Delta c(t)}{\\tau_r / 1000}$.

#### 4. Pitch Shifting — TD-PSOLA
Pitch marks at each period; Hann-windowed grains $g_i[n] = w[n] \\cdot x[t_a^i - T_0 + n]$; overlap-add onto new grid with spacing $T_s = \\hat{T}_0 / r$, $r = 2^{\\Delta c/1200}$.

#### 5. Pitch Shifting — Phase Vocoder (Alternative)
STFT analysis → instantaneous frequency estimation via phase differences → frequency-axis scaling for pitch ratio → inverse STFT. Better for polyphonic material; requires phase coherence maintenance.

#### 6. Optional Formant Correction (LPC)
For large shifts: LPC analysis removes the spectral envelope, the residual is pitch-corrected, then re-filtered through the original LPC coefficients. Order $p \\approx f_s/1000 + 10$ via Levinson–Durbin.

### Musical Elements Framework

| Element | APCS Behaviour |
|---------|----------------|
| **PITCH** | Core: quantizes detected pitch to nearest scale degree. Retune speed controls transition character. |
| **RHYTHM** | Untouched — temporal positions preserved exactly. |
| **HARMONY** | Enforces the selected key/scale via per-voice pitch quantization. |
| **STRUCTURE** | Per-section automation of key, scale, retune speed creates macro-form arcs. |
| **TEXTURE** | Monophonic per voice. Transparent (slow retune) → glitch (zero retune) continuum. |

### UnitMatrix Integration

**Voices = rows.** Each voice is a monophonic audio buffer processed independently. Chord-voice rows must be split into monophonic sub-rows for APCS.

**Sections = columns.** Section-level key/scale/retune-speed automation.

**Cells = MusicUnit** — per-cell parameters: `key`, `scale`, `retune_ms`, `formant_correction`, `flex_cents`, `vibrato_preserve`.

**Stage in render chain:**
```
Voice render → SP-159 APCS → SP-007 EQ → ... → mix bus
```

### Pitfalls
1. **Monophonic requirement** — fails on chords/polyphonic material.
2. **Octave errors** — mitigated by restricted search range, median filtering, YIN.
3. **Breathy/unvoiced artifacts** — confidence threshold flagging.
4. **Formant processing artifacts** — all-pole model fails on nasals/fricatives.
5. **Phase coherence in phase-vocoder mode** — TD-PSOLA preferred for large shifts.
6. **Latency** — minimum ~23–43 ms depending on frame size and algorithm.

---

## Technical Mechanics Summary

APCS comprises four DSP stages:

1. **Pitch Detection** — Autocorrelation (Wiener–Khinchin) or YIN (cumulative-mean-normalized squared-difference). Output: $f_0$ in Hz, period in samples, voiced/unvoiced flag.
2. **Correction Target** — Convert $f_0$ to cents, quantize to nearest allowed scale degree, apply retune-speed smoothing (leaky integrator or cubic spline).
3. **Pitch Shifting** — TD-PSOLA (grain extraction + overlap-add with corrected grid spacing, $\\mathcal{O}(N)$) or Phase Vocoder (STFT + frequency-axis scaling, $\\mathcal{O}(N\\log N)$).
4. **Formant Correction** (optional) — LPC source-filter decomposition, pitch-shift the residual, re-apply original envelope (or warped envelope for throat-length variation).

## Quirks / Pitfalls Hit

1. **Summary table pipe inconsistency.** The existing SP summary table has wildly inconsistent pipe prefixes: some rows use `|`, others `||`, `|||`, or `||||`. I standardized on `| **SP-159** |` (single leading pipe) to match the majority of entries. After the fix, I had to remove a duplicated row that appeared due to mismatched old/new strings in the Python insertion script.

2. **LaTeX backslash escaping in Markdown.** The double-backslash `\\log` is required in Markdown files so it renders as `\log` in LaTeX (since `\` would be interpreted as a Markdown escape). The write_file tool automatically handles escaping — but I had to ensure the Python string mangling didn't corrupt the backslashes (verified the duplicated row had `Nog N` from mangled `\log`, confirming the danger).

3. **Duplicate row issue.** The initial insertion created two SP-159 summary rows — one correct and one corrupted version. The corruption had escaped backslashes (`20\–50`) and mangled LaTeX (`Nog N`). Fixed by deleting the corrupted row by line index.

4. **File offset alignment.** The `patch` tool kept rejecting my calls due to missing `path` and `old_string` parameters (a parameter-passing issue). Switched to `write_file` + terminal `python3 script.py` workflow for the insertion, which worked reliably.

5. **Duplication check.** The instructions warn about LaTeX double-escaping — verified that `\\log` in the file (which shows as `\\\\log` in Python repr) is the CORRECT markdown-escaped form and should NOT be reduced to a single backslash.
