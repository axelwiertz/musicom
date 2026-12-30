# Research Report — Method 181: Bayesian Online Changepoint Detection Composition (BOCDC)

## Metadata

| Field | Value |
|---|---|
| **Method ID** | 181 |
| **Acronym** | BOCDC |
| **Method Name** | Bayesian Online Changepoint Detection Composition |
| **Paradigm** | Stochastic |
| **Layer** | concrete |
| **Date Added** | 2026-12-30 |
| **Next Free ID** | 182 |

## One-Line Description

Generates music by treating the composition as a sequence of regimes (phrases/sections) with abrupt generative-parameter changes, using Bayesian online changepoint detection (Adams & MacKay 2007) with conjugate-exponential UPMs. The run-length posterior governs the probability of section boundaries; the UPM predictive within each run generates the note events.

## Summary Table Row

```
| **181** | concrete | Bayesian Online Changepoint Detection Composition (BOCDC) | **Stochastic** | Pitch, Rhythm, Harmony, Structure, Texture | Moderate (Hazard-guided: HOME = long-run steady state, LIFT = hazard increase / shorter expected phrase, TENSE = high hazard / frequent changepoints, TURN = hazard drop / section end with RL posterior reset) | Continuous / Fluid (event times sampled in continuous time from UPM predictive; quantized to tick grid) | Meso / Run-Length State (the RL posterior p(r_t | x_{1:t}) stores the full history of the current section; within-section memory = the UPM's sufficient statistics; between-section memory = none (parameters reset at changepoint)) | O(T*K) (pruned BOCD: T events, K active run-length hypotheses; exact O(T^2)) | Generates event sequences from Bayesian online changepoint detection (Adams & MacKay 2007). The run-length posterior p(r_t | x_{1:t}) governs the probability of section boundaries; the UPM predictive within each run generates the next event. Hazard function H(tau) controls expected section length (macro-form); conjugate-exponential UPM (Gaussian for pitch, Poisson for density, categorical for chord) provides closed-form sequential updating. Multi-voice with coupled hazard for synchronized sections. Feeds generators/bocd_composition.py. |
```

## Line Count

- **Before**: 41704 lines (methods_db.md, before appending)
- **After**: 41784 lines (methods_db.md, after appending method section)
- **Delta**: +80 lines (method section) + ~1 line (summary row)
- **Standalone file**: method_181_BOCDC.md (13,083 bytes)
- **Report file**: report_181.md

## Files Created/Modified

| File | Action |
|---|---|
| `methods_db.md` | Appended method section + summary table row |
| `method_181_BOCDC.md` | Created (standalone write-up) |
| `report_181.md` | Created (this file) |

## Candidate Code Path

The method feeds `generators/bocd_composition.py`. It would contain:
- `BOCDCGenerator` class with configurable hazard function (constant/Weibull/fixed-period) and UPM type (Gaussian/categorical/Poisson)
- `ComposeBOCDC` workflow function wrapping the generator into the UnitMatrix composer
- Integration with `musicom_workflow.py` via the generator registry

## Classification Details

### Paradigm: Stochastic
The composition emerges from sequential Bayesian inference. The run-length posterior is a probability distribution over when the current section began; the UPM predictive is a distribution over the next event; the hazard function governs the expected section length. Every step involves sampling from a probabilistic model with no deterministic rewrite rules, no nature-inspired dynamics, and no learned neural parameters.

### Layer: concrete
Generates concrete pitch/rhythm/harmony events that fill UnitMatrix cells. The UPM predictive at each time step produces the actual note-on/off events, durations, and velocities for each voice.

### Musical Elements Framework

| Element | How BOCDC Handles It |
|---|---|
| **PITCH** | Gaussian UPM with NIW prior: $\mu_s$ = tonal center, $\sigma_s$ = range. Categorical UPM with Dirichlet prior: $\pi_s$ = scale-degree distribution. |
| **RHYTHM** | Poisson UPM for onset density ($\lambda_s$). Gaussian UPM for IOI distribution. Hazard function controls phrase/section length in events. |
| **HARMONY** | Per-voice categorical UPMs with shared Dirichlet prior encode chord progressions. Changepoints = chord changes and cadences. |
| **STRUCTURE** | Hazard schedule $\{H_s(\tau)\}$ = macro-form template. Expected section length from hazard. Recapitulation = UPM return. |
| **TEXTURE** | Per-voice BOCD processes with coupled hazard. Voice count = number of processes. Density = sum of Poisson intensities. |

### UnitMatrix Integration

- **Voices (Rows)**: Each voice runs an independent BOCD process with its own UPM. Shared hazard schedule for synchronized sections.
- **Sections (Columns)**: Each section = contiguous run between changepoints. UPM parameters define character. Length = run length.
- **Cells**: Each cell $(v,s)$ filled by UPM of voice $v$ during section $s$, generating MusicEvents.

## Quirks and Pitfalls

1. **Quadratic memory**: Naive BOCD is $O(T^2)$. Mitigated by Fearnhead-Liu pruning (drop messages with $p(r_t) < \epsilon$) or particle filtering.
2. **UPM misspecification**: Gaussian UPM for multimodal pitch distributions (arpeggios) causes variance overestimation and spurious changepoints. Use categorical or mixture UPM instead.
3. **Hazard calibration**: Constant hazard gives geometric section lengths with high variance. Use Weibull ($\kappa > 1$) for regular phrases, fixed-period for strict bar alignment.
4. **Changepoint latency**: BOCD detects changepoints retroactively; first few events of new section may use old UPM. Mitigate by discarding transition zone or modeling interpolation.
5. **Per-voice vs shared changepoints**: Independent hazards break column alignment. Always couple hazards or use master-slave BOCD.
6. **Zero-drift**: Continuous-time UPM events quantized to tick grid may introduce drift. Pad/compress last cell per section to match section length.

## Distinctiveness from Similar Methods

| Method | Difference from BOCDC |
|---|---|
| **002 Markov** | Fixed order-1 transition matrix; no changepoint structure |
| **086 HMM-C** | Fixed number of latent states; BOCD has unbounded run length |
| **066 GTTM-HC** | Tree-based prolongational structure; BOCD is sequential Bayesian |
| **145 DPBC** | Ballot-law path (Dyck); BOCD has probabilistic hazard, not deterministic constraint |
| **097 MaxEnt-C** | Maximum entropy over full sequence; BOCD is sequential with changepoints |
| **087 MVS-C** | Ensemble of Markov viewpoints; BOCD is a single changepoint model |
| **164 MaxCal** | Path-entropy maximization; BOCD is sequential Bayesian updating |
| **045 HPSEC** | Self-exciting point process; BOCD has changepoint-reset memory |
| **161 CPC** | Cox process (stochastic intensity); BOCD models changepoints in UPM parameters |
| **105 PURC** | Pólya urn reinforcement; BOCD uses conjugate Bayesian updating, not reinforcement |