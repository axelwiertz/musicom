# Report: SP-176 — Constant-Q Non-Stationary Gabor Transform Synthesis (CQ-NSGT)

## Method Identity

| Field | Value |
|-------|-------|
| **SP-ID** | SP-176 |
| **Acronym** | CQ-NSGT |
| **Full Name** | Constant-Q Non-Stationary Gabor Transform Synthesis |
| **Layer** | absolute |
| **Paradigm** | Spectral Analysis / Resynthesis Engine |
| **Candidate Code Path** | `sound/synthesis/cqt_nsgt_synthesis.py` |

## Summary Table Row

```
|||| **SP-176** | Constant-Q Non-Stationary Gabor Transform Synthesis (CQ-NSGT) | **Synthesis Engines** | Log-Frequency Spectral Analysis/Resynthesis / Perfect-Reconstruction CQT | Invertible constant-Q spectral analysis/resynthesis using non-stationary Gabor frames with perfect reconstruction. Each bin $k$ uses a distinct window $g_k$ of length $N_k=Q f_s/f_k$ and its canonical dual $\gamma_k$, giving logarithmic frequency resolution ($Q=f_k/\Delta f_k$ constant, $n$ bins/octave). Enables log-frequency pitch shifting (harmonic-aligned), time stretching without phase unwrapping, formant-preserving transposition, harmonic filtering, and spectral morph — all in a musically-aligned frequency grid. $\mathcal{O}(K N \log N)$ direct; $\mathcal{O}(N \log N + N n_{\text{bpo}})$ sliced CQT. Candidate: `sound/synthesis/cqt_nsgt_synthesis.py`. |
```

## Line Count

| Metric | Value |
|--------|-------|
| Lines before | 40,155 |
| Lines after | 40,309 |
| Delta | +154 lines |
| File | `methods_db.md` |

## Standalone File

**Path:** `/opt/data/projects/Research/CompositionMethods/sound_method_SP-176_CQ-NSGT.md`

Contains: full write-up with extended mathematics, Python/NumPy implementation sketch (CQT_NSGT class with analysis, synthesis, pitch_shift, harmonic_filter methods), spectral modifications guide, complexity table, and references.

## Report File

**Path:** `/opt/data/projects/Research/CompositionMethods/report_SP-176.md` (this file)

## Detailed Section Appended

The following section was appended to `methods_db.md` under the Sound Production Methods Framework:

### **SP-176** | Constant-Q Non-Stationary Gabor Transform Synthesis (CQ-NSGT)

Sections:
- **Source**: 5 references (Velasco et al. 2011, Balazs et al. 2011, Holighaus et al. 2013, Brown 1991, Schörkhuber et al. 2013)
- **Layer**: absolute — Spectral Analysis / Resynthesis Engine
- **Description**: Detailed explanation of CQT, NSGT framework, perfect reconstruction via dual frames, and distinctions from SP-026/SP-069/SP-027/SP-108/SP-114/SP-031
- **Technical Mechanics**: Constant-Q filter bank design, analysis window per bin, CQT coefficient computation, dual frame formula, resynthesis formula, sliced CQT for real-time, spectral modifications enabled
- **Musical Elements Framework**: PITCH, RHYTHM, HARMONY, STRUCTURE, TEXTURE mappings
- **UnitMatrix Integration**: Voices (rows) with per-voice $n_v$, $f_{\min,v}$, Sections (columns) with per-section $G_s[k,m]$, Cells (MusicUnit) as audio buffers, Hybridization with SP-031/SP-114/SP-050/SP-027/SP-072
- **Pitfalls**: 8 pitfalls (computational cost, latency, dual frame stability, phase preservation, not standalone, oversampling at HF, perfect reconstruction vs modification, memory)

## Technical Mechanics Summary

CQ-NSGT replaces the linear FFT filter bank of the STFT phase vocoder with a logarithmically-spaced filter bank where:

1. **Q is constant**: $Q = f_k / \Delta f_k = 1/(2^{1/n} - 1)$
2. **Each bin has its own window length**: $N_k = Q \cdot f_s / f_k$ (longer at low frequencies, shorter at high)
3. **Perfect reconstruction via dual frames**: The synthesis windows $\gamma_k$ are the canonical dual of the analysis windows $g_k$, computed offline via the frame operator
4. **Resynthesis is overlap-add of bandpass signals**: $y[n] = \sum_k \sum_m \tilde{X}[k,m] \gamma_k[n - m a_k] e^{j 2\pi f_k n / f_s}$
5. **Spectral modifications are natural in log-frequency**: pitch shift = shift along $k$ axis, time stretch = resample along $m$ axis, harmonic filter = per-bin gain mask

### Distinction from existing methods

- **SP-026 (Phase Vocoder)**: Linear frequency bins → CQT's log-spaced bins
- **SP-069 (Wavelet Packet)**: Dyadic (power-of-2) octave spacing → CQT's arbitrary BPO (12, 24, 36, 48, 96)
- **SP-027 (SMS)**: Harmonic + stochastic separation → CQT is a general invertible transform
- **SP-108 (MQSAS)**: Partial tracking → CQT full TF grid
- **SP-114 (SDCX)**: Linear STFT → CQT bins are already perceptually spaced

## Quirks / Pitfalls Hit

1. **Patch tool pipe-count confusion**: The `patch` tool's fuzzy matching produced unexpected results on table rows with multiple pipe characters. The `sed` approach via terminal was more reliable for fixing the `|||||` → `||||` prefix issue.

2. **Detailed section header mangling**: The first `patch` call accidentally matched the detailed section header (`### **SP-175** | ...`) instead of just the summary row, converting it to `|||| **SP-175** | ...`. Fixed by re-patching with more context.

3. **read_file line-number prefix illusion**: The `read_file` tool prepends line numbers with `|` separator (e.g., `507|`), making `||||` look like `|||||`. Use `cat -A` or `sed -n 'Np'` via terminal to verify actual content.

4. **LaTeX escaping**: The `patch` tool preserves backslashes correctly in most cases, but the table row LaTeX (`\mathcal{O}`, `\Delta`, `\lambda`) must be checked after patching to ensure no double-escaping.

5. **Summary table column alignment**: The summary table has inconsistent pipe counts (3 vs 4 leading pipes) across rows — matching the surrounding rows' pattern is more important than strict consistency. SP-176 uses `||||` (4 pipes) to match the adjacent SP-175.

## Next Free SP-ID

The next available SP-ID after SP-176 is **SP-177**.