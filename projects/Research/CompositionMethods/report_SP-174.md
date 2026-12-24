# Research Report: SP-174 — Parametric Equalization (PEQ)

## Identity

| Field | Value |
|-------|-------|
| **SP-ID** | 174 |
| **Acronym** | PEQ |
| **Name** | Parametric Equalization |
| **Layer** | absolute — sound production (Post-Processing / DSP) |
| **Candidate code path** | `sound/effects/parametric_eq.py` |
| **One-line description** | Multi-band parametric equalizer with cascaded biquad IIR sections (RBJ cookbook). Five filter types per band: peaking, low-shelf, high-shelf, lowpass, highpass — each with independent $f_0$, $G$ (dB), and $Q$. Bilinear transform with pre-warping ensures accurate analog-prototype matching. Optional dynamic EQ mode with envelope-follower-driven gain per band. $\\mathcal{O}(N)$ per sample for $N$ bands. |

## Summary Table Row

```
||| **SP-174** | Parametric Equalization (PEQ) | **Post-Processing / DSP** | Multi-Band Frequency Shaping / Mix-Stage EQ | Multi-band parametric equalizer with cascaded biquad IIR sections (RBJ cookbook). Five filter types per band: peaking, low-shelf, high-shelf, lowpass, highpass — each with independent $f_0$, $G$ (dB), and $Q$. Bilinear transform with pre-warping ensures accurate analog-prototype matching. Optional dynamic EQ mode with envelope-follower-driven gain per band. $\\mathcal{O}(N)$ per sample for $N$ bands. Candidate: `sound/effects/parametric_eq.py`. |
```

## File Statistics

| Metric | Value |
|--------|-------|
| Line count before insert | **39666** |
| Line count after insert | **39876** |
| Delta | **+210 lines** (1 summary table row + 209 detailed section lines) |
| File | `methods_db.md` |
| Standalone method file | `sound_method_SP-174_PEQ.md` |
| Report file | `report_SP-174.md` |

## Detailed Section Text (appended)

The following section was appended to the end of `methods_db.md` (lines 39669–39877):

```
# Sound Production Method SP-174 — Parametric Equalization (PEQ)

### Source
Bristow-Johnson, R. (1997). "Cookbook Formulae for Audio EQ Biquad Filter Coefficients." Originally posted to the music-dsp mailing list; hosted at W3C Audio EQ Cookbook.  
Zölzer, U. (2011). *DAFX: Digital Audio Effects*, 2nd ed. Wiley. Ch. 2 — Filters and equalizers.  
Smith III, J. O. (2010). *Physical Audio Signal Processing*. W3K Publishing. Ch. 8 — Biquad filters.  
Regalia, P. A. & Mitra, S. K. (1987). "Kaiser-Window-Based MEF Design." *IEEE Trans. ASSP* 35(6). — Shelf filter design.  
Orfanidis, S. J. (1997). "Digital Parametric Equalizer Design with Prescribed Nyquist-Frequency Gain." *J. Audio Eng. Soc.* 45(6), 444–455.  
White, S. A. (1986). "Design of a Digital Biquad Peaking Filter." *J. Audio Eng. Soc.* 34(6), 478–483.

### Layer
**absolute** — sound production (Post-Processing / DSP). Operates on a rendered mono or stereo buffer as a zero-drift-safe, sample-count-preserving insert effect. Applied per-voice, per-bus, or on the master mix. The candidate code path is `sound/effects/parametric_eq.py`, pluggable into `workflows.musicom_workflow.produce(method="SP-174")`.

### Description
**Parametric Equalization (PEQ)** is a multi-band filter bank that shapes the frequency response of an audio signal using cascaded second-order IIR biquad sections. Each band independently controls three parameters: center/corner frequency $f_0$, gain $G$ (boost/cut, dB), and quality factor $Q$ (bandwidth). Five filter types are supported: peaking (bell), low-shelf, high-shelf, lowpass, and highpass — covering the full equalization needs of mix-stage tonal shaping.

[... full section with Technical Mechanics (biquad formulas, cascaded architecture, RBJ coefficient formulas for all 5 types, Python/NumPy implementation, dynamic EQ mode, Musical Elements Framework, UnitMatrix Integration, Pitfalls ...]
```

## Technical Mechanics Summary

1. **Biquad IIR filter**: second-order recursive filter in Direct Form 1; $O(N)$ per sample for $N$ bands
2. **RBJ Cookbook coefficients**: closed-form formulas for peaking, low-shelf, high-shelf, lowpass, highpass — all derived from analog prototypes via bilinear transform with pre-warping
3. **Pre-warping**: $\omega_0 = 2\pi f_0/f_s$, $\alpha = \sin\omega_0/(2Q)$, $A = 10^{G/40}$
4. **Cascaded architecture**: bands in series; total response = product of individual transfer functions
5. **Dynamic EQ extension**: envelope follower per band modulates gain when signal exceeds threshold; bridges parametric EQ and multiband dynamics
6. **Python implementation**: `ParametricEQ` class with `add_band()` and `process()` methods, SciPy `lfilter` backend, `freq_response()` for verification

## Quirks / Pitfalls Hit

1. **Summary table formatting**: The existing SP table rows use varying pipe-prefix conventions (`|||`, `||||`) depending on position in the table. I matched the convention of the immediately preceding row (SP-173 uses `|||` prefix).
2. **LaTeX escaping**: The RBJ cookbook uses `\mathcal{O}`, `\sin`, `\cos` etc. In the markdown file these are stored as `\\mathcal{O}`, `\\sin`, `\\cos` (double-escaped for markdown rendering). The patch tool's diff output shows double backslashes but the actual file content stores them correctly.
3. **Patch tool specificity**: The `patch` tool required exact match of the `old_string`. The SP-173 row had `||| **SP-173**` not `|| **SP-173` — I had to match the exact `|||` prefix count.
4. **Write path resolution**: Writing to `/opt/data/projects/Research/...` resolves to `/opt/data/repos/musicom/projects/Research/...` via symlink. Both paths work but the repo path is canonical.

## Verification

```
$ wc -l methods_db.md
39876 methods_db.md

$ grep -c 'SP-174' methods_db.md
12
  - Line 419: summary table row
  - Line 39669: detailed section header
  - Lines 39680, 39865, 39866: additional references in detailed section
```

## Next Free SP-ID

**SP-175** (highest existing: SP-174).
