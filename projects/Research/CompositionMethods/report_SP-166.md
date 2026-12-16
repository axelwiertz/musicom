# Report: Optimal Transport Spectral Morphing (OTSM) — SP-166

## Method Identity

| Field | Value |
|---|---|
| **SP-ID** | SP-166 |
| **Name** | Optimal Transport Spectral Morphing (OTSM) |
| **Layer** | absolute (sound production — Post-Processing / DSP) |
| **One-line description** | Morphs between two audio spectra via Wasserstein-2 optimal transport, producing smooth timbral interpolation without crossfade artifacts. NMF decomposition extracts spectral bases; optimal transport (Sinkhorn algorithm) pairs them; displacement interpolation (McCann 1997) slides spectral mass from source to target frequencies along the Wasserstein geodesic. |
| **Candidate code path** | `sound/effects/spectral_morph.py` |
| **Previous highest SP-ID** | SP-165 (Glass Harmonica / Friction-Driven Bowl Physical Modeling) |
| **Next free SP-ID** | SP-167 |

## Summary Table Row

```
|| **SP-166** | Optimal Transport Spectral Morphing (OTSM) | **Post-Processing / DSP** | Spectral Morph / Timbre Interpolation | Morphs between two audio spectra via Wasserstein-2 optimal transport, producing smooth timbral interpolation without crossfade artifacts. NMF decomposition extracts spectral bases; optimal transport (Sinkhorn algorithm) pairs them; displacement interpolation (McCann 1997) slides spectral mass from source to target frequencies along the Wasserstein geodesic. HPSS pre-processing splits harmonic/percussive components for independent morph control. Phase reconstructed via PGHI or Griffin-Lim. $\mathcal{O}(I \cdot K \cdot F \cdot T)$ NMF + $\mathcal{O}(K^2)$ Sinkhorn per sound pair. Candidate: `sound/effects/spectral_morph.py`. |
```

## File Stats

| Metric | Before | After | Delta |
|---|---|---|---|
| **methods_db.md** | 37303 lines | 37432 lines | +129 lines |
| **sound_method files** | 108 files | 109 files | +1 file |
| **report files** | 97 files | 98 files | +1 file |

## Files Created / Modified

| File | Action |
|---|---|
| `methods_db.md` | Modified — summary table row added at line ~403; detailed section inserted at line ~37146 |
| `sound_method_SP-166_OTSM.md` | Created — standalone write-up with extended math, Python/NumPy implementation sketch, references |
| `report_SP-166.md` | Created — this report |

## Detailed Section Content (appended to methods_db.md)

The detailed section was inserted between the SP-165 detailed section (ending at line 37145) and Method 167 — Reed-Solomon Code Composition (starting at line 37147). It includes:

- **Source**: 8 references (Roma et al. DAFx 2020, Bonneel et al. 2011, Peyré & Cuturi 2019, McCann 1997, Kazazis et al. 2016, Slaney et al. 1996, Villani 2009, Flamary & Courty 2017)
- **Layer**: absolute — Post-Processing / DSP
- **Description**: Two architectures — NMF-Component Morphing and Frame-Level Wasserstein Barycenter
- **Technical Mechanics**: Wasserstein-2 distance, Kantorovich problem, displacement interpolation, quantile interpolation, NMF cross-synthesis pipeline, phase reconstruction (PGHI, Griffin-Lim), HPSS pre-processing
- **Musical Elements Framework**: PITCH, RHYTHM, HARMONY, STRUCTURE, TEXTURE
- **UnitMatrix Integration**: Voices as independent OTSM channels, sections as morph parameter waypoints, cells as pre-rendered sample-exact segments
- **Pitfalls**: 10 items covering computational cost, phase quality, rank sensitivity, initialization, duration mismatch, basis pairing ambiguity, and distinctions from SP-026/SP-031/SP-123/SP-151

## Technical Mechanics Summary

**Core equation**: $W_2(\mu, \nu) = \left( \inf_{\pi \in \Pi(\mu,\nu)} \int \|x - y\|^2 d\pi(x,y) \right)^{1/2}$

**Key algorithms**:
1. NMF decomposition: $V \approx WH$ (KL-divergence multiplicative updates)
2. Optimal transport: Sinkhorn algorithm ($\mathcal{O}(K^2)$ per iteration)
3. Displacement interpolation: $\mu_\lambda = ((1-\lambda)F_\mu^{-1} + \lambda F_\nu^{-1})\#\mathcal{U}[0,1]$
4. Phase reconstruction: PGHI (real-time) or Griffin-Lim (higher quality)

**Complexity**: $\mathcal{O}(I \cdot K \cdot F \cdot T)$ NMF + $\mathcal{O}(K^2)$ Sinkhorn per sound pair

## Quirks / Pitfalls Hit During Implementation

1. **Patch double-escaped LaTeX backslashes**: The `patch` tool converted `$\mathcal{O}$` → `$\\\\mathcal{O}$` (double backslash). Had to fix with a Python post-processing script.
2. **Table pipe prefix inconsistency**: The summary table has mixed pipe prefixes (`||`, `|||`, `||||`). The patch introduced extra pipes. Had to normalize with regex.
3. **Summary table row insertion**: Had to use surrounding context (SP-164 row + SP-165 row + closing `|||`) to make the patch unique, since the SP-165 row appears both in the summary table and in the detailed section's embedded table.
4. **Detailed section insertion**: Couldn't use `patch` for multi-page insertion. Used `head` + temp file + `tail` split approach.
5. **File growth**: methods_db.md grew from 37303 to 37432 lines (+129 lines). The detailed section is comprehensive at ~15K characters.