# Report: SP-153 — Dynamic Sidechain Compression Ducking (DSCD)

## Method Identity

| Field | Value |
|-------|-------|
| **SP-ID** | SP-153 |
| **Name** | Dynamic Sidechain Compression Ducking |
| **Acronym** | DSCD |
| **Layer** | absolute (sound production — Post-Processing / DSP) |
| **One-line description** | Feed-forward compressor with dedicated sidechain trigger input: level envelope of one signal controls gain reduction on another |
| **Candidate code path** | `sound/effects/sidechain_compressor.py` |

## Summary Table Row

```
|| **SP-153** | Dynamic Sidechain Compression Ducking (DSCD) | **Post-Processing / DSP** | Sidechain Dynamics / Ducking & Pumping Audio Effect | Feed-forward compressor with dedicated sidechain trigger input: the level envelope of one signal (e.g. kick drum) controls gain reduction on another (e.g. bass). Five-stage DSP pipeline (rectification, log-domain envelope follower, soft-knee gain computer, lookahead delay, VCA multiply) produces the classic rhythmic ducking and pumping effect at $O(1)$ per sample. Per-voice parameters, per-section automation, sidechain routing matrix for any trigger->target voice pair. Sits between per-row sources (SP-001/SP-029/SP-141) and loudness/dither chain (SP-126/SP-122). Candidate: `sound/effects/sidechain_compressor.py`. |
```

## DB Line Count

| Metric | Value |
|--------|-------|
| Before | 33894 |
| After | 34033 |
| Delta | +139 lines (summary row + separator + detailed section content) |

## Standalone File

`/opt/data/projects/Research/CompositionMethods/sound_method_SP-153_DSCD.md` (8464 bytes)

## Report File

`/opt/data/projects/Research/CompositionMethods/report_SP-153.md` (this file)

## Next Free SP ID

SP-154 is the next available ID.

## Complete Section Appended

The full detailed section for SP-153 was appended to `methods_db.md` under the Sound Production Methods Framework. It includes:

- **Source**: 1930s film sound origins (Shearer), 1990s French house, DSP literature
- **Layer**: absolute — Post-Processing / DSP
- **Description**: Three canonical use modes — ducking (transparent), pumping (rhythmic), auto-gate (extreme)
- **Technical Mechanics**: Complete five-stage DSP pipeline with equations:
  - Stage 1: Full-wave rectification
  - Stage 2: Log-domain envelope follower (attack/release one-pole)
  - Stage 3: Soft-knee gain computer with quadratic knee interpolation
  - Stage 4: Gain smoothing
  - Stage 5: Lookahead delay buffer + VCA multiplication
- **Parameter table**: Threshold, Ratio, Attack, Release, Knee, Lookahead, Dry/wet, Makeup gain
- **Musical Elements Framework**: PITCH (unaffected), RHYTHM (emergent pumping), HARMONY (preserved), STRUCTURE (per-section schedule), TEXTURE (gain modulation waveform)
- **UnitMatrix Integration**: Per-voice/y/z processors, sidechain routing matrix, per-section parameter schedule, cell operation
- **Produce dispatch**: Example Python dict with rows/columns/routing_matrix
- **Pitfalls**: Phase misalignment, pumping over-modulation, zipper noise, silent triggers, IMD, gain staging, sample-count preservation

## Technical Mechanics Summary

The sidechain compressor implements a feed-forward dynamics processor:

1. **Rectification**: Sidechain signal full-wave rectified to DC level
2. **Envelope follower**: One-pole lowpass with separate attack/release time constants in log domain
3. **Gain computer**: Soft-knee transfer curve maps over-threshold dB to gain reduction
4. **Gain smoothing**: Optional one-pole to prevent zipper artifacts
5. **VCA + lookahead**: Delayed target buffer multiplied by linear gain

Equations:
$$
\alpha_a = \exp(-1/(\tau_a f_s)), \quad \alpha_r = \exp(-1/(\tau_r f_s))
$$
$$
G_{\text{env}}[n] = \begin{cases}
\alpha_a G_{\text{env}}[n-1] + (1-\alpha_a)L[n], & L[n] > G_{\text{env}}[n-1] \\
\alpha_r G_{\text{env}}[n-1] + (1-\alpha_r)L[n], & L[n] \le G_{\text{env}}[n-1]
\end{cases}
$$
$$
G_{\text{dB}} = \begin{cases}
0 & 2R \le -K \\
S R + \frac{S K}{2}(\frac{2R+K}{2K})^2 & -K < 2R < K \\
S R & 2R \ge K
\end{cases}
$$

$O(1)$ per sample, deterministic per seed, sample-count preserving (zero-drift safe).

## Quirks / Pitfalls Hit During Implementation

1. **LaTeX backslash doubling**: The patch tool double-escapes `$\mu$` to `$\\\\mu$`. Fixed with a second patch pass.
2. **Pipe prefix normalization**: The summary table has inconsistent pipe prefixes (`||` vs `|||` vs `||||`). Multiple patch passes were needed to normalize to `||`.
3. **File was read with pagination**: The warning `/opt/data/repos/musicom/projects/Research/CompositionMethods/methods_db.md was last read with offset/limit pagination (partial view). Re-read the whole file before overwriting it.` appeared. Used `sed` for verification instead.
4. **Patch mode replace vs mode patch**: Using `mode='replace'` with path parameter is the correct approach. Must include both `old_string` and `new_string`.

## Verification

- `wc -l` confirms line count 34033
- `grep SP-153` finds both the summary row and the detailed section
- Summary table renders with consistent `||` pipe prefix
- All 153 existing SP methods (001–152) remain untouched
- New SP-153 row inserted immediately after SP-152 in the summary table
- Sound method standalone file written with full implementation sketch