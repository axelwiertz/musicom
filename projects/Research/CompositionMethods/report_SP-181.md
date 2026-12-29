# Report: Sound Production Method SP-181 — Spectral Dynamics Processor / Frequency-Selective Compander (SDP-FSC)

## Identification

| Field | Value |
|-------|-------|
| **SP-ID** | SP-181 |
| **Method Name** | Spectral Dynamics Processor / Frequency-Selective Compander (SDP-FSC) |
| **Layer** | absolute (sound production — Post-Processing / DSP) |
| **Candidate Code Path** | `sound/effects/spectral_dynamics.py` |
| **One-line Description** | STFT-domain frequency-selective dynamics: per-bin gain computed from threshold, ratio, attack, and release with envelope-follower smoothing for spectral gate, compander, and de-esser modes. |

## Summary Table Row

Added to the Sound Production Methods Framework table at line 515:

```
|||||||| **SP-181** | Spectral Dynamics Processor / Frequency-Selective Compander (SDP-FSC) | **Post-Processing / DSP** | Per-Bin Spectral Dynamics / Gate-Expand-Compress / De-Esser | STFT-domain frequency-selective dynamics: per-bin gain computed from threshold, ratio, attack, and release with envelope-follower smoothing. Three unified modes: spectral gate (noise reduction), spectral compander (per-bin compression/expansion with soft knee), and de-esser (sibilance-band compression). Noise floor estimation via minimum statistics (Martin 2001). Preserves original phase for zero phase distortion; overlap-add perfect reconstruction. $\mathcal{O}(L \log L)$ per frame. Candidate: `sound/effects/spectral_dynamics.py`. |
```

## Line Count

| Before | After | Delta |
|--------|-------|-------|
| 41340 | 41704 | **+364** |

## Standalone File

`/opt/data/projects/Research/CompositionMethods/sound_method_SP-181_SDP-FSC.md`

## Report File

`/opt/data/projects/Research/CompositionMethods/report_SP-181.md` (this file)

## Next Free SP-ID

**SP-182** is the next free ID (max SP in the sound production summary table is SP-181; no SP-182 exists).

## Detailed Section Location

The detailed section was appended to the end of `methods_db.md` under the "Sound Production Methods Framework" section (starting at line 41342). It follows the SP-180 KCFS detailed section end.

## Verification

- `grep -c 'SP-181' methods_db.md` = 3 (summary table row + detailed section header + layer section)
- Summary table row at line 515 verified
- Detailed section starting at line 41342 verified
- LaTeX backslash double-escape fixed on line 515 (sed repair after initial `\$` stripping)
- Standalone file at `sound_method_SP-181_SDP-FSC.md` written
- Report at `report_SP-181.md` written

## Technical Mechanics Summary

The SDP-FSC implements a full STFT analysis-modification-resynthesis pipeline:

1. **STFT analysis**: Hanning window (75% overlap), FFT size 2048, hop 512.
2. **Noise floor estimation**: Minimum statistics (Martin 2001) or first-frames method.
3. **Per-bin gain computation**: Soft-knee gain curve from threshold $T[k]$, ratio $R$, knee $W$.
4. **Gain smoothing**: Per-bin attack/release envelope followers ($\alpha_a$, $\alpha_r$).
5. **Gain application**: $Y[k,m] = G[k,m] \cdot X[k,m]$ (original phase preserved).
6. **ISTFT resynthesis**: Overlap-add with perfect reconstruction.

Three modes: gate (binary on/off per bin), compander (continuous gain with compression/expansion), de-esser (sibilance-band spectral compression).

Key equations:
- Soft-knee gain: $G_{\text{raw}} = (|X|/T)^{1/R-1}$ in knee region
- Envelope follower: $G[m] = \alpha G[m-1] + (1-\alpha)G_{\text{raw}}[m]$
- Attack/release: $\alpha = \exp(-H / (\tau f_s))$
- Cost: $\mathcal{O}(L \log L)$ per frame

## Quirks/Pitfalls Hit

1. **Sed ate the backslash**: The initial `sed -i` insertion used `\$` which bash interpreted as literal `$`, stripping the backslash from `$\mathcal{O}$`. Fixed with a second `sed` pass replacing `mathcal` with `\mathcal` and `log L` with `\log L`.

2. **Summary table row prefix**: The SP summary table uses varying numbers of `|` prefix characters (`||`, `|||`, `||||`, `|||||||`, `||||||||`). Matched the SP-180 prefix (`||||||||`) for SP-181.

3. **Duplicate check**: Confirmed SDP-FSC is distinct from existing dynamics/spectral methods (SP-008 multiband DRC, SP-073 TSDE transient shaping, SP-107 LBL brickwall limiter, SP-026 phase vocoder, SP-031 spectral cross-synthesis, SP-072 HPSS, SP-114 spectral dynamics).

4. **FFT size vs. time resolution trade-off**: Documented as pitfall #6 — the method requires user awareness of FFT size impact on transient response.

## Hybridization Partners

SDP-FSC pairs with:
- SP-072 (HPSS) — split into harmonic/percussive stems, gate/compress independently
- SP-008 (DRC) — cascaded spectral + broadband time-domain compression
- SP-073 (TSDE) — transient shaping before or after spectral processing
- SP-026 (Phase Vocoder) — shared STFT for combined spectral dynamics + time-stretch
- SP-031 (Spectral Cross-Synthesis) — noise-reduced output as source
- SP-007 (Spectral Masking EQ) — EQ after spectral dynamics
- SP-107 (LBL) — brickwall limiter on output for peak protection
