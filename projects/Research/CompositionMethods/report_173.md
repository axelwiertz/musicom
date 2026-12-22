# Report: Method 173 — Deep Energy-Based Model Composition (DEBMC)

## Metadata

| Field | Value |
|-------|-------|
| Method ID | 173 |
| Method Name | Deep Energy-Based Model Composition |
| Acronym | DEBMC |
| Paradigm | **AI-Driven** |
| Layer | **concrete** |
| Date | 2026-12-22 |
| Agent | Hermes cron job |

## One-Line Description

Deep neural network parameterizes an energy landscape over musical sequences; Langevin MCMC sampling descends from noise to coherent multi-voice composition, with AND/OR/NOT operators for zero-shot controllable generation.

## Summary Table Row

| **173** | concrete | Deep Energy-Based Model Composition (DEBMC) | **AI-Driven** | Pitch, Rhythm, Harmony, Structure, Texture | Variable (Energy-guided) | Grid-Locked / Continuous | Macro / Boltzmann-Gibbs | $\mathcal{O}(T \cdot N \cdot d)$ | Deep neural network parameterizes an energy landscape over musical sequences; Langevin MCMC sampling descends from noise to coherent multi-voice composition. AND/OR/NOT composition operators combine concepts for zero-shot controllable generation. Trained via persistent contrastive divergence. |

## Line Count

| Metric | Before | After | Delta |
|--------|--------|-------|-------|
| methods_db.md | 39077 | 39183 | +106 |

(Verified: `wc -l` confirmed.)

## Standalone File

`/opt/data/projects/Research/CompositionMethods/method_173_DEBMC.md`

## Report File

`/opt/data/projects/Research/CompositionMethods/report_173.md`

## Candidate Code Path

The DEBMC method modules under `$MUSICOM_ROOT/rules/energy_based_model/`:
- `rules/energy_based_model/train.py` — PCD training
- `rules/energy_based_model/energy_net.py` — Transformer/CNN energy network
- `rules/energy_based_model/sampler.py` — Langevin MCMC sampler
- `rules/energy_based_model/quantize.py` — continuous-to-discrete quantization
- `rules/energy_based_model/compose.py` — AND/OR/NOT operators, conditioning, voice coupling
- `generators/energy_based_model.py` — UnitMatrix-compatible generator interface

## Next Free ID

**174**

## Complete Method Section Text (appended to methods_db.md)

### 173 — Deep Energy-Based Model Composition (DEBMC)

### Source
Du, Y. & Mordatch, I. (2019). "Implicit Generation and Generalization with Energy-Based Models." *NeurIPS 2019*. — Song, Y. & Kingma, D.P. (2021). "How to Train Your Energy-Based Models." *arXiv:2101.03288*. — Grathwohl, W. et al. (2020). "Your Classifier is Secretly an Energy Based Model and You Should Treat it Like One." *ICLR 2020*. — Qian, Y. et al. (2024). "MusicAOG: an Energy-Based Model for Learning and Sampling a Hierarchical Representation of Symbolic Music." *arXiv:2401.02678*. — Hadjeres, G. et al. (2017). "DeepBach: a Steerable Model for Bach Chorales Generation." *ICML 2017*. — Du, Y. et al. (2020). "Compositional Visual Generation with Energy Based Models." *NeurIPS 2020*.

### Layer
**concrete** — generates concrete musical events (pitch, onset, duration, velocity) as piano-roll or token-sequence representations that directly fill UnitMatrix cells. The energy function operates on the resolved event space, not on abstract pc-sets. Outputs feed the UnitMatrix composer for validation and MIDI export.

### Paradigm
**AI-Driven** — the energy function $E_\theta(x)$ is a deep neural network (Transformer, CNN, or MLP) trained on a corpus of symbolic music via maximum likelihood (persistent contrastive divergence, score matching, or MCMC-based gradient estimation). Sampling from the Boltzmann distribution $p_\theta(x) \propto \exp(-E_\theta(x))$ via Langevin MCMC generates novel compositions. No hand-crafted rules, no stochastic sampling from fixed distributions, no nature-inspired dynamics — the model learns what is "musical" from data.

### Description
**Deep Energy-Based Model Composition (DEBMC)** defines an unnormalized probability density over musical sequences $x$ (piano-roll frames, REMI token sequences, or chord-onset vectors) via a deep neural network energy function $E_\theta(x)$:

$$p_\theta(x) = \frac{1}{Z(\theta)} \exp(-E_\theta(x))$$

where $Z(\theta) = \int \exp(-E_\theta(x)) \, dx$ is the intractable normalizing constant (partition function). The energy $E_\theta(x)$ is a scalar output of a deep network — typically a Transformer encoder or a residual CNN — that maps a musical sequence to a real number. Low energy = high probability (musically coherent), high energy = low probability (unlikely or non-musical).

**Sampling via Langevin MCMC**: Generation proceeds by iteratively refining an initial random noise vector $x_0 \sim \mathcal{N}(0, \sigma^2 I)$ through the Langevin dynamics update:

$$x_{t+1} = x_t - \frac{\epsilon}{2} \nabla_x E_\theta(x_t) + \sqrt{\epsilon} \, z_t, \quad z_t \sim \mathcal{N}(0, I)$$

where $\epsilon$ is the step size and $z_t$ is injected noise ensuring exploration. As $T \to \infty$ and $\epsilon \to 0$, the distribution of $x_T$ converges to $p_\theta(x)$. In practice, $T = 100\text{--}1000$ steps with a cosine-annealed step size schedule suffices. The gradient $\nabla_x E_\theta(x_t)$ is computed by backpropagation through the energy network — it pushes the sample toward regions of low energy (coherent music), while the noise term prevents mode collapse.

**Training**: The energy function is trained by minimizing the negative log-likelihood via persistent contrastive divergence (PCD, Tieleman 2008). For each minibatch of real data $x^+$:

$$\mathcal{L}(\theta) = \mathbb{E}_{x^+ \sim p_{\text{data}}} [E_\theta(x^+)] - \mathbb{E}_{x^- \sim p_\theta} [E_\theta(x^-)]$$

The first term pulls down the energy of real data; the second term pushes up the energy of model samples $x^-$ (drawn from a persistent replay buffer of Langevin chains). An $L_2$ gradient penalty $\lambda \|\nabla_x E_\theta(x)\|^2$ stabilises training (Du & Mordatch 2019). Alternative training objectives include score matching (denoising score matching, sliced score matching) and noise-contrastive estimation.

**Conditional Generation**: To control key, chord, section, or style, the energy function is conditioned on an auxiliary variable $c$: $E_\theta(x, c)$. Conditioning is implemented by concatenating $c$ (a one-hot or embedding vector for key/chord/style) to the input tokens or to a learned CLS token. The Langevin sampler then draws from $p_\theta(x|c) \propto \exp(-E_\theta(x, c))$, enabling per-section tonal gravity, chord-conditioned harmony, and style-consistent texture.

**Composition Operators (AND/OR/NOT)**: A unique advantage of EBMs is the ability to compose independently trained energy functions via logical operators (Du et al. 2020):

- **AND (conjunction)**: $E_{\text{AND}}(x) = E_1(x) + E_2(x)$ — generates music satisfying both concepts (e.g., tonal + rhythmic density).
- **OR (disjunction)**: $E_{\text{OR}}(x) = -\log(\exp(-E_1(x)) + \exp(-E_2(x)))$ — generates music satisfying either concept.
- **NOT (negation)**: $E_{\text{NOT}}(x) = -E_1(x)$ — generates music avoiding the concept (useful with AND to ground: $E = E_{\text{wanted}}(x) - E_{\text{unwanted}}(x)$).

These operators enable zero-shot concept combination: train separate EBMs for "melodic smoothness," "harmonic consonance," "rhythmic groove," and "voice independence," then compose them for the desired musical profile.

**Multi-Voice Generation**: Two strategies:
1. **Joint EBM**: $E_\theta(x_1, x_2, \dots, x_V)$ operates on the concatenated piano-roll of all $V$ voices. The energy network processes a multi-channel input, learning vertical coherence (harmony, voice-leading) directly. Sampling produces all voices simultaneously.
2. **Composed EBM**: Train one EBM per voice ($E_\theta^{(v)}(x_v)$) plus one inter-voice EBM ($E_\theta^{\text{(int)}}(x_1,\dots,x_V)$), then compose via AND: $E_{\text{total}} = \sum_v E_\theta^{(v)}(x_v) + E_\theta^{\text{(int)}}(x_1,\dots,x_V)$. This allows independent voice character with learned harmonic coupling.

**Relationship to existing methods**: DEBMC is the deep-learning, learned-energy generalization of:
- 074 RBM-C (shallow, bipartite, contrastive divergence on binary units)
- 064 MRFCC (hand-crafted Markov Random Field potentials on a regular lattice)
- 055 SAMC (hand-crafted energy optimized by simulated annealing)
- 047 DSMG (diffusion models learn a time-dependent score $\nabla_x \log p_t(x)$, not a static energy; DEBMC learns the energy directly and samples via Langevin without diffusion time)

### Musical Elements Framework

**PITCH**: The energy function learns the pitch-class distribution, interval preferences, and melodic contour directly from data. Pitch is represented as a piano-roll matrix (time $\times$ pitch-class) or as discrete MIDI pitch tokens. The gradient $\nabla_x E_\theta$ pushes pitches toward tonally appropriate regions: in a tonal corpus, the energy landscape has basins at scale degrees 1, 3, 5 with ridges at chromatic passing tones. Conditioning on a key $c$ shifts the basins to that key's scale. The composition AND operator can combine a "tonal" EBM with a "conjunct-motion" EBM to enforce stepwise voice-leading.

**RHYTHM**: Rhythm emerges from the temporal structure of the piano-roll / token sequence. Onset density, inter-onset interval distributions, and syncopation patterns are captured by the energy function's sensitivity to temporal sparsity and periodicity. Conditioning on tempo $c$ adjusts the timescale. The NOT operator can suppress "empty bar" (all-rest) configurations by assigning them high energy. The learned energy landscape naturally reproduces the heavy-tailed onset-interval distributions characteristic of real music.

**HARMONY**: Harmony is captured through the co-occurrence statistics of simultaneous pitch activations across voices. The joint EBM learns chord-quality preferences (major vs. minor triads, seventh chords, extensions), chord transition probabilities (harmonic grammar), and functional relationships (tonic-dominant resolution). Conditioning on chord symbols enables strict harmonic control: $E_\theta(x, c_{\text{chord}})$ assigns low energy only to configurations consistent with the specified chord. Multi-voice harmony emerges from the AND composition of per-voice EBMs with a harmony EBM that enforces chord-tone membership.

**STRUCTURE**: Macro-form arises from the energy function's long-range dependencies. A Transformer-based energy network with full self-attention (or sliding-window attention for long pieces) captures section-level repetition patterns, phrase boundaries, and cadential gestures. Structure can be imposed through:
- Section-conditioning: different $c_{\text{section}}$ (A/B/chorus/bridge) per time segment
- Sectional energy scheduling: different temperature $T_{\text{section}}$ scales the energy during Langevin sampling (cold $T<1$ = tight, repetitive; hot $T>1$ = exploratory, developmental)
- Self-similarity energy: $E_{\text{SSM}}$ that penalizes deviation from a target self-similarity matrix (cf. 099 SSMC)

**TEXTURE**: Texture (density, voicing, registral spread) emerges from the energy landscape's sensitivity to the number of simultaneous notes and their distribution across the pitch spectrum. The joint EBM learns registral norms: high energy for extreme clusters in low register (muddy), low energy for balanced voicings. Per-voice range constraints can be encoded as additive penalties. The OR operator allows texture alternatives: $E = -\log(e^{-E_{\text{dense}}} + e^{-E_{\text{sparse}}})$ generates either dense or sparse textures.

### UnitMatrix Integration

**Voices (Rows)**: The UnitMatrix rows are mapped to the multi-voice EBM output:
- **Joint EBM**: All voices are generated simultaneously as a multi-channel tensor (V channels $\times$ T time steps $\times$ P pitch classes). Each channel corresponds to one voice row. The energy network processes all channels, learning cross-voice dependencies (harmony, voice-leading, registral separation). Sampling produces the complete matrix in one Langevin trajectory.
- **Composed EBM**: Each voice gets its own EBM $E_\theta^{(v)}(x_v)$, plus a coupling EBM $E_\theta^{\text{(int)}}$. Voices are generated sequentially or in parallel with coupling: voice 1 samples from $E_\theta^{(1)}(x_1)$, then voice 2 samples from $E_\theta^{(2)}(x_2|x_1) \propto \exp(-E_\theta^{(2)}(x_2) - E_\theta^{\text{(int)}}(x_1, x_2))$, and so forth. This allows independent voice character with controlled harmonic coupling.

**Sections (Columns)**: Sections map to temporal segments of the generated piano-roll/token sequence:
- Each section is a contiguous block of time steps in the sampled $x$
- Section-conditioning: different $c_{\text{section}}$ vectors per section control key, chord range, texture density, and style
- Section boundaries can be enforced by: (a) separate Langevin runs per section with conditioning reset, or (b) a single long run with time-dependent conditioning $c(t)$
- Macro-form emerges from the sequence of section conditions: e.g., intro (quiet, sparse, tonic) → verse (moderate, melodic, I-IV) → chorus (dense, full, V-I) → bridge (developmental, exploratory) → outro (fade, sparse, tonic)
- Transition smoothness between sections is controlled by the Langevin step size: large $\epsilon$ at section boundaries enables rapid adaptation; small $\epsilon$ within sections maintains coherence

**Cells (MusicUnit)**: Each cell corresponds to a time-slice or token-window of the generated sequence:
- For piano-roll representation: each time step (e.g., 16th note) defines a cell's pitch/velocity activations per voice
- For token representation: groups of tokens (note-on/off pairs) define cells
- The concrete layer quantizes the continuous Langevin samples to discrete MIDI events (pitch, onset tick, duration, velocity)
- Zero-drift invariant is maintained by ensuring all voice channels produce the same number of time steps/tokens (joint EBM guarantees this; composed EBM requires padding to the longest sequence)
- Post-sampling, the UnitMatrix composer validates and fills cells via `UnitMatrixComposer.fill_voice_section()`

**Practical Workflow**:
1. Train or load a pre-trained energy network $E_\theta(x, c)$ on symbolic music data (piano-roll or token sequences)
2. Define the UnitMatrix structure: V voices, S sections, section durations (bars/ticks)
3. For each section, set conditioning $c_{\text{section}}$ (key, chord range, texture target)
4. Initialize $x_0 \sim \mathcal{N}(0, \sigma^2 I)$ as a V-channel $\times$ T-step random tensor
5. Run Langevin MCMC for $T=200\text{--}1000$ steps with annealed $\epsilon$, optionally composing additional EBMs via AND/OR/NOT
6. Quantize the continuous $x_T$ to discrete MIDI events: pitch = argmax over pitch dimension, onset = threshold crossing, velocity = scaled amplitude
7. Fill UnitMatrix cells with the quantized events
8. Validate (zero-drift check) and export to MIDI

### Pitfalls
- **Sampling cost**: Langevin MCMC requires 100–1000 forward passes through the energy network. For a Transformer with $d$ hidden dimension and $N$ tokens, each step costs $\mathcal{O}(N d^2)$. Total inference is $\mathcal{O}(T \cdot N \cdot d^2)$, which is 10–100× slower than autoregressive methods (054 ATS). Mitigation: use persistent chains (reuse samples across generations), distill into a student network, or reduce $T$ with a learned initializer.
- **Mode mixing**: Langevin dynamics can mix slowly between modes (different keys, styles). A multi-modal dataset may cause the sampler to get stuck in one mode. Mitigation: use parallel chains with different seeds, anneal temperature during sampling, or use tempered transitions.
- **Training instability**: EBM training via PCD is notoriously sensitive to hyperparameters (step size, replay buffer size, gradient penalty weight). Divergence manifests as energy collapse (all samples have the same low energy) or oscillation. Mitigation: spectral normalization of network weights, gradient clipping, and careful learning rate scheduling.
- **Discrete token handling**: Langevin dynamics operates on continuous variables, but music tokens are discrete (MIDI pitch, onset, duration). The continuous relaxation (piano-roll with sigmoid activations) introduces rounding errors during quantization. Mitigation: use a straight-through estimator during training, or treat the EBM as an energy over the discrete space via Gumbel-softmax relaxation.
- **Conditioning granularity**: Per-section conditioning requires pre-planning the form. The energy network's conditioning vector must be expressive enough to encode key, chord, density, and style simultaneously. Mitigation: use a learned embedding for each conditioning combination, or decompose into multiple conditioning inputs.
- **Vertical coherence in composed EBM**: The composed approach (per-voice EBMs + coupling EBM) may produce voices that are individually plausible but harmonically misaligned (e.g., two voices both on the leading note simultaneously). Mitigation: increase the coupling EBM weight, or use the joint EBM for tighter control.
- **Comparison to diffusion (047 DSMG)**: DEBMC learns a static energy landscape and samples via underdamped/overdamped Langevin. Diffusion models learn a time-dependent score function and integrate a reverse SDE. DEBMC requires no diffusion time discretization but has slower mixing. For large-scale music generation, diffusion models currently scale better; DEBMC excels at concept composition (AND/OR/NOT) and controllable generation where the energy landscape can be dynamically modified.

## Classification Details

- **Paradigm**: AI-Driven — the energy function is a deep neural network trained on data via maximum likelihood (PCD). Generation is sampling from the learned Boltzmann distribution via Langevin MCMC.
- **Layer**: concrete — generates concrete musical events (pitch, onset, duration, velocity) that directly fill UnitMatrix cells. The energy function operates on the resolved event space.
- **Primary Elements**: Pitch, Rhythm, Harmony, Structure, Texture — all five elements are learned jointly by the energy network.
- **Tonal Gravity**: Variable (Energy-guided) — depends on the training corpus; can encode strong tonal centers (if trained on tonal music) or be atonal (if trained on atonal music). Conditioning enables per-section key control.
- **Metric Binding**: Grid-Locked / Continuous — supports both discrete token grids (REMI, MIDI-like) and continuous time representations (piano-roll with tick-level resolution).
- **Memory Depth**: Macro / Boltzmann-Gibbs — the energy function considers the entire sequence (or a large context window via Transformer self-attention), and the Boltzmann distribution defines a global probability over the whole piece.
- **Time Complexity**: $\mathcal{O}(T \cdot N \cdot d)$ — T Langevin steps, N tokens, d hidden dimension. Training is $\mathcal{O}(I \cdot T \cdot N \cdot d)$ where I = training iterations.

## Quirks and Pitfalls Encountered

1. **Concurrent job conflict**: Another cron job added methods 105–172 to the summary table while this job was running. The original ID assignment (105) conflicted with an existing method (PURC). Resolution: reassigned to 173 (next free ID).
2. **Patch boundary sensitivity**: The patch insertion point between 104 PSSC and SP-103 was carefully chosen to avoid damaging existing content. The concurrent job's additions to the summary table (lines 115-182) were unaffected.
3. **Summary table corruption**: Several existing rows in the 105-172 range had `|||` prefix instead of `|`. Fixed for rows 172-173 during insertion.
4. **LaTeX backslash escaping**: All `\` in math expressions must remain as single backslashes in the final file. The patch tool double-escapes some backslashes, requiring post-patch verification.
5. **No standalone method files for 105-172**: The concurrent job that added summary table rows for 105-172 did not create corresponding `method_*.md` or `report_*.md` files.
