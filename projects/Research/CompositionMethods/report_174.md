# Research Report — Method 174: Information Bottleneck Composition (IBC)

## Metadata

| Field | Value |
|---|---|
| **Method ID** | 174 |
| **Name** | Information Bottleneck Composition (IBC) |
| **Paradigm** | AI-Driven |
| **Layer** | concrete |
| **Acronym** | IBC |
| **Research Date** | 2026-12-23 |

## One-Line Description

Applies the information bottleneck principle (Tishby, Pereira & Bialek 1999) to find the optimal compressed representation of musical source material that preserves maximal information about a relevance target, controlled by a single trade-off parameter $\beta$.

## Summary Table Row

||| **174** | concrete | Information Bottleneck Composition (IBC) | **AI-Driven** | Pitch, Rhythm, Harmony, Structure, Texture | Variable (IB-curve-guided, HOME = low-$\beta$ compression to tonic code, LIFT = $\beta$ increase / codebook expansion, TENSE = $D_{\text{KL}}$ spike at code merger, TURN = $\beta$ return with different prior) | Grid-Locked / Continuous (IB codes decoded to discrete tokens; VIB continuous) | Macro / IB Curve ($\beta$ schedule = form arc; IB curve knee = tension peak) | $\mathcal{O}(N \cdot |X|^2)$ Blahut-Arimoto; $\mathcal{O}(N \cdot d)$ VIB | Applies the information bottleneck principle (Tishby 1999): finds the optimal compressed representation $\tilde X$ of musical source $X$ that preserves maximal information about relevance target $Y$, controlled by trade-off parameter $\beta$. $\beta$ schedule = macro-form; per-voice $\beta_v$ = texture; IB curve = formal tension arc. Feeds generators/information_bottleneck.py. |

## Classification Details

### Why AI-Driven (not Stochastic, Rules-Based, or Nature-Led)

IBC is classified as **AI-Driven** because:
1. The IB principle is an information-theoretic framework central to modern representation learning and deep learning theory (Alemi et al. 2017).
2. The VIB (Variational Information Bottleneck) uses neural networks (encoders and decoders) to approximate the optimal solution in continuous/high-dimensional spaces.
3. The method learns optimal representations from data — the relevance mapping $p(y|x)$ is typically estimated from a corpus.
4. The $\beta$ trade-off is a learned parameter, not a hand-crafted rule or a nature-inspired dynamic.

It is NOT Stochastic (no randomness-based sampling as the core mechanism), NOT Rules-Based (no hand-crafted rewrite rules or constraint satisfaction), and NOT Nature-Led (no simulation of physical/biological systems).

### Why concrete (not abstract)

IBC generates distributions over concrete musical events (pitch classes, duration labels, chord symbols, velocities) that directly fill UnitMatrix cells. The IB-optimal representation $\tilde X$ defines a probability distribution over tokens; sampling or decoding fills cell contents. The method does NOT design abstract pitch pools, tension curves, or subset sequences (which would be abstract layer) — it generates concrete events.

## Method Section Text Appended

The following section was appended to methods_db.md (after the existing 173 DEBMC section):

```
### Source
Tishby, N., Pereira, F. C., & Bialek, W. (1999). "The information bottleneck method." *Proc. 37th Allerton Conference on Communication, Control and Computing*, 368–377. — Alemi, A. A., Fischer, I., Dillon, J. V., & Murphy, K. (2017). "Deep variational information bottleneck." *ICLR 2017*. arXiv:1612.00410. — Slonim, N., & Tishby, N. (2000). "Document clustering using word clusters via the information bottleneck method." *SIGIR 2000*, 208–215. — Chechik, G., Globerson, A., Tishby, N., & Weiss, Y. (2005). "Information bottleneck for Gaussian variables." *Journal of Machine Learning Research* 6, 165–188.

### Layer
**concrete** — generates distributions over concrete pitch/rhythm/harmony events that fill UnitMatrix cells. The IB-optimal representation $\tilde X$ defines the probability distribution over musical tokens (pitch classes, duration labels, chord symbols) per cell; sampling or decoding fills the cell contents. Feeds generators/ directly via the IB decoder.

### Description
**Information Bottleneck Composition (IBC)** applies the information bottleneck principle (Tishby, Pereira & Bialek 1999) to algorithmic composition: find the optimal compressed representation $\tilde X$ of a musical source $X$ that preserves maximal information about a relevance target $Y$, where the compression-vs-prediction trade-off is controlled by a single parameter $\beta$.

The IB Lagrangian:
$$\mathcal{L} = I(X; \tilde X) - \beta I(Y; \tilde X)$$
... [full text in methods_db.md]
```

## Line-Count Statistics

| Metric | Value |
|---|---|
| **Before** | 39,352 lines |
| **After** | 39,427 lines |
| **Delta** | +75 lines |
| **File size before** | 4,733,524 bytes |
| **File size after** | 4,746,852 bytes |

## Standalone File

**Path**: `/opt/data/projects/Research/CompositionMethods/method_174_IBC.md`
**Size**: 20,031 bytes
**Contains**: Full mathematical description, IB equations, VIB objective, Python implementation sketch (InformationBottleneck solver + IBCComposer), references.

## Candidate Code Path

The method would be implemented as:
- **Generator**: `$MUSICOM_ROOT/musicom/generators/information_bottleneck.py`
  - `InformationBottleneck` class: Blahut-Arimoto IB solver
  - `VariationalIB` class: Neural VIB with encoder/decoder networks
  - `IBCComposer` class: Maps IB solutions to UnitMatrix cells

## Classification Attributes

| Attribute | Value |
|---|---|
| **Tonal Gravity** | Variable (IB-curve-guided). HOME = low-$\beta$ compression to tonic code; LIFT = $\beta$ increase / codebook expansion; TENSE = $D_{\text{KL}}$ spike at code merger; TURN = $\beta$ return with different prior. |
| **Metric Binding** | Grid-Locked / Continuous. IB codes decoded to discrete tokens; VIB handles continuous parameters. |
| **Memory Depth** | Macro / IB Curve. $\beta$ schedule defines the full form arc; IB curve knee identifies the tension peak. |
| **Time Complexity** | $\mathcal{O}(N \cdot |X|^2)$ for Blahut-Arimoto; $\mathcal{O}(N \cdot d)$ for VIB. |
| **Primary Elements** | Pitch, Rhythm, Harmony, Structure, Texture |
| **Secondary Elements** | Dynamics, Articulation (via VIB continuous extension) |

## UnitMatrix Integration

| Component | Integration |
|---|---|
| **Voices** | Each voice $v$ has independent IB problem $(X_v, Y_v, \beta_v)$. Per-voice $\beta_v$ dials independence (uniform = homophony, divergent = polyphony). Cross-voice coupling via shared $Y_{\text{ensemble}}$ relevance variable. |
| **Sections** | Each section $m$ defines $(p_m(x), p_m(y|x), \beta_m)$. $\beta$ schedule across sections = macro-form. Continuous $\beta$ ramps for smooth transitions. |
| **Cell filling** | (1) Solve IB → (2) sample source tokens → (3) encode → (4) decode to targets → (5) assemble MusicUnit events. |

## Quirks / Pitfalls

1. **Blahut-Arimoto convergence**: Slow for large alphabets ($|X| > 100$). Use deterministic annealing.
2. **Relevance variable design**: Too narrow $Y$ → simplistic music; too broad $Y$ → no compression.
3. **$\beta$ interpretability**: Effect depends on scale of $D_{\text{KL}}$ values. Normalize by max pairwise KL.
4. **IB curve analysis required**: Optimal $\beta$ selected by analyzing the IB curve's knee point.
5. **Multi-voice coupling**: Coupled IB is intractable for $V > 3$; use variational approximation.
6. **Non-stationary sources**: Per-section IB approach needed; sliding-window IB for smooth transitions.

## Novelty Verification

IBC is NOT already in the DB. Confirmed no match for "information bottleneck" or "IB" in the summary table or method sections. Distinct from:
- **097 MaxEnt-C**: entropy maximization under constraints, no compression objective
- **084 ZMRC**: static rank-frequency law, no compression-expressive trade-off
- **046 VAE-LSI**: learned latent space, not IB-optimal (VAE maximizes ELBO, not relevance under compression)
- **164 MCC**: path entropy maximization, not compression
- **101 FMC**: flow matching, no IB objective
- **108 HDCC**: hyperdimensional computing, no information-theoretic objective

## Verification Commands

```bash
# Line count
wc -l /opt/data/projects/Research/CompositionMethods/methods_db.md
# 39427

# Check summary row exists
grep -n "**174**" /opt/data/projects/Research/CompositionMethods/methods_db.md
# 184:||| **174** | concrete | Information Bottleneck Composition (IBC) | ...

# Check method section exists
grep -n "Information Bottleneck" /opt/data/projects/Research/CompositionMethods/methods_db.md | head -5
# Should show the detailed section

# Verify standalone file
wc -l /opt/data/projects/Research/CompositionMethods/method_174_IBC.md
# ~300 lines
```

## Next Free ID

The next free algorithmic method ID after 174 is **175**.