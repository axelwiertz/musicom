# Report: Method 177 — Barabási-Albert Preferential Attachment Composition (BAPAC)

## Overview
- **Method ID**: 177
- **Method Name**: Barabási-Albert Preferential Attachment Composition (BAPAC)
- **Acronym**: BAPAC
- **Paradigm**: Nature-Led
- **Layer**: concrete
- **One-line Description**: Generates musical sequences from a growing scale-free network where new events preferentially attach to high-degree hubs, causing tonic/dominant to emerge as network hubs with power-law degree distributions matching real tonal music statistics.

## Summary Table Row
```
| **177** | concrete | Barabási-Albert Preferential Attachment Composition (BAPAC) | **Nature-Led** | Pitch, Rhythm, Harmony, Structure, Texture | Moderate (Hub-degree-guided: HOME = highest-degree hub/tonic, LIFT = fitness-driven hub emergence, TENSE = degree-rank oscillation/hub competition, TURN = kernel reset/recapitulation) | Grid-Locked / Continuous (growth steps quantize to tick grid; m edges per step = simultaneous onsets) | Macro / Growth Horizon (full network trajectory; section = growth phase) | $\mathcal{O}(N^2)$ naive, $\mathcal{O}(N \log N)$ Batagelj-Brandes | Generates musical sequences from a growing scale-free network via preferential attachment. New events (nodes) connect to existing events with probability proportional to their degree, creating power-law degree distributions where tonic/dominant emerge as hubs. Growth = temporal unfolding; m = polyphonic density; attachment exponent α = tonal hierarchy steepness. Feeds generators/barabasi_preferential.py. |
```

## File Statistics
- **methods_db.md before**: 40069 lines
- **methods_db.md after**: 40194 lines (+125 lines: 1 table row + ~124 method section)
- **Line delta**: +125

## Files Created/Modified
| File | Action | Path |
|------|--------|------|
| methods_db.md | Modified (table row + method section appended) | `/opt/data/projects/Research/CompositionMethods/methods_db.md` |
| method_177_BAPAC.md | Created (standalone write-up) | `/opt/data/projects/Research/CompositionMethods/method_177_BAPAC.md` |
| report_177.md | Created (this file) | `/opt/data/projects/Research/CompositionMethods/report_177.md` |

## Candidate Code Path
`generators/barabasi_preferential.py` — a standalone generator class that takes (n_steps, m, alpha, seed_pitches, coupling_kernel) and returns a list of MusicEvents per voice per section.

## Complete Method Section (as appended to methods_db.md)

### Method 177 — Barabási-Albert Preferential Attachment Composition (BAPAC)

### Source
Barabási, A.-L. & Albert, R. (1999). "Emergence of scaling in random networks." *Science* 286(5439), 509–512. arXiv:cond-mat/9910332. — The original BA model paper defining growth + preferential attachment as the mechanism for scale-free network emergence.

Albert, R. & Barabási, A.-L. (2002). "Statistical mechanics of complex networks." *Reviews of Modern Physics* 74(1), 47–97. arXiv:cond-mat/0106096. — Comprehensive review of network models including the BA model, degree distribution derivations, and scaling properties.

Barabási, A.-L. (2016). *Network Science*. Cambridge University Press. — Textbook treatment of the BA model (Ch. 5), growth and preferential attachment, degree distribution P(k) ~ k^{-3}, master equation derivation.

Simon, H. A. (1955). "On a class of skew distribution functions." *Biometrika* 42(3–4), 425–440. — Predecessor "cumulative advantage" model; the master equation approach to power-law distributions.

Price, D. J. de S. (1976). "A general theory of bibliometric and other cumulative advantage processes." *Journal of the American Society for Information Science* 27(5), 292–306. — Price's model of cumulative advantage in citation networks; directed-graph predecessor of the BA model.

Krapivsky, P. L., Redner, S. & Leyvraz, F. (2000). "Connectivity of growing random networks." *Physical Review Letters* 85(21), 4629–4632. — Non-linear preferential attachment (NLPA) generalization with exponent α.

Bollobás, B. & Riordan, O. M. (2004). "The diameter of a scale-free random graph." *Combinatorica* 24, 5–34. — Rigorous mathematical results on BA model diameter (~log N / log log N).

### Layer
**concrete** — generates concrete pitch, rhythm, harmony, and texture events that fill UnitMatrix cells. Each musical event is a node in the growing network; edges represent transitions. The preferential attachment mechanism directly produces the event stream (onset times, pitch classes, velocities) with power-law statistics matching real music. Feeds generators/barabasi_preferential.py.

### Paradigm
**Nature-Led** — the Barabási-Albert model describes the growth mechanism of real networks (WWW, citation, social, protein interaction) where new nodes preferentially attach to well-connected hubs. This natural growth dynamic is repurposed as a generative musical process. The rich-get-richer mechanism is the same positive feedback loop found in autocatalytic chemical systems, economic concentration, and ecosystem dominance hierarchies — all Nature-Led phenomena.

### Description
**Barabási-Albert Preferential Attachment Composition (BAPAC)** generates musical sequences by simulating a growing scale-free network where each new node (musical event) connects to m existing nodes with probability proportional to their degree. Two mechanisms — **growth** (the network expands one node at a time) and **preferential attachment** (new nodes prefer well-connected destinations) — jointly produce a power-law degree distribution P(k) ~ k^{-3}, meaning a few hub events (tonic, dominant) receive the majority of connections while most events are peripheral.

**Musical mapping**: Nodes = musical events (pitch-class + onset + duration + velocity). Edges = sequential transitions between events. Degree k_i = total number of times event i has been used/transitioned to. The preferential attachment probability Π(k_i) = k_i / Σ_j k_j means that once a pitch class or chord becomes established (high degree), new events are more likely to transition to it — this is the network formulation of **tonal gravity**. The tonic emerges as the highest-degree hub; the dominant as the second hub; other scale degrees fill the power-law tail.

**Growth** = temporal unfolding. The network grows by adding one node at each time step, which maps directly to note-by-note composition. The m parameter (number of edges per new node) controls polyphonic density: m = 1 produces a tree (monophonic melody), m > 1 produces multi-voice connections (chordal/homophonic texture).

**Key properties**:
1. **Power-law degree distribution**: P(k) ~ k^{-3} — matches the Zipfian pitch-class usage distribution found in real tonal music (Aarden 2003; Temperley 2007).
2. **Hub emergence**: The highest-degree node(s) automatically become the tonal center(s) — no explicit key signature needed.
3. **Small diameter**: d ~ log N / log log N — any two events are connected by a short path, corresponding to the cognitive proximity of any two notes in a well-formed tonal piece.
4. **Assortative degree correlations**: Hubs connect preferentially to other hubs (rich-club phenomenon), mirroring the tonic-dominant axis in tonal harmony.
5. **Bose-Einstein condensation (fitness model)**: The Bianconi-Barabási extension introduces a fitness parameter η_i that allows late-arriving nodes to overtake early hubs — corresponding to modulation to a new key where a new tonic "fitness" overcomes the established hierarchy.

### Musical Elements Framework

| Element | How BAPAC Controls It |
|---------|----------------------|
| **PITCH** | Each node carries a pitch class (0–11). Preferential attachment to high-degree pitch classes creates tonal centers. The hub pitch class = tonic; the second-hub = dominant. Peripheral low-degree nodes = chromatic passing tones and non-chord tones. Non-linear attachment exponent α controls the steepness of the tonal hierarchy (α > 1 = extreme centrality, α < 1 = flatter distribution). |
| **RHYTHM** | Inter-onset intervals are derived from the growth process: the step index n maps to onset time via a tempo map (t_n = n · δ, or Poisson-distributed gaps). The m parameter controls simultaneous events: m > 1 edges from a new node are distributed across its m target nodes, creating chordal density. The clustering coefficient C(k) ~ k^{-1} creates local rhythmic groupings. |
| **HARMONY** | The degree distribution IS the harmonic hierarchy. The hub set (top ~3 nodes by degree) forms the tonic triad; the second-tier hubs form the dominant chord. Edge bundling (multiple new-node edges targeting the same existing node) creates chord voicings. The Bianconi-Barabási fitness parameter η models key modulation: a new node with high fitness can become a new hub, shifting the tonal center. |
| **STRUCTURE** | The network's growth trajectory defines macro-form. Early nodes (low step index) = exposition/statement of tonal centers. Mid-growth nodes = development (hub competition). Late nodes = recapitulation (re-attachment to established hubs). Section boundaries can be inserted by resetting the attachment kernel or introducing a fitness shock. The rich-club coefficient φ(k) provides a quantitative form measure. |
| **TEXTURE** | The m parameter controls voice density (m = 1 = monophony, m = 2–3 = two/three-voice counterpoint, m = 4+ = chordal texture). Node degree k maps to event duration (higher-degree nodes sustain longer) and velocity (higher-degree nodes are louder). Peripheral low-degree nodes = ornamental figuration. |

### UnitMatrix Integration (Voices & Sections)

**Voices**: Each voice is an independent BA network with its own seed nodes and m parameter. Voice coupling is achieved through shared hub nodes — the tonic pitch class is shared across all voice networks, creating harmonic coherence. Per-voice m_v controls independent texture density. Voice-leading emerges from the degree correlation structure: when two voice networks share hub nodes, their degree distributions co-evolve, producing correlated voice-leading motion.

For m > 1 per voice, the m edges from a new node are partitioned across target nodes by a coupling kernel: intra-voice edges go to nodes in the same voice (melodic continuity), inter-voice edges go to nodes in other voices (harmonic alignment). The inter-voice edge fraction γ controls voice independence (γ = 0 = independent monodies, γ = 1 = fully synchronized chordal texture).

**Sections**: Each section corresponds to a growth phase of the network. A section boundary is created by one of:
1. **Kernel reset**: Clear the degree list and restart with fresh seed nodes → new tonal center (modulation).
2. **Fitness shock**: Introduce a node with anomalously high fitness η_i that rapidly accumulates degree, shifting the hub hierarchy → key change.
3. **Attachment exponent schedule**: Vary α across sections (α < 1 = flat/floating tonality, α = 1 = standard tonal, α > 1 = extreme/monotonal).
4. **Edge rewiring**: Rewire a fraction p of existing edges at section boundaries, creating a "modulatory pivot" — the same node now connects to a different set of neighbors.

**Cell filling**: For each cell (voice v, section s):
1. Run the BA growth process for n_vs steps (one step = one event).
2. The degree sequence {k_1, ..., k_n} after n steps is the event stream.
3. Pitch = node index mapped through a pitch-class assignment function (degree-ranked selection: highest-degree node → tonic, second → dominant, etc.).
4. Onset = step index scaled by the section's tempo: t_i = t_{i-1} + δ_s.
5. Duration = function of node degree: d_i = d_min + (d_max - d_min) · (k_i / k_max).
6. Velocity = function of node degree: v_i = v_min + (v_max - v_min) · (k_i / k_max).

**Candidate code path**: generators/barabasi_preferential.py — a standalone generator class that takes (n_steps, m, α, seed_pitches, coupling_kernel) and returns a list of MusicEvents per voice per section.

### Pitfalls

1. **Seed sensitivity**: The first m_0 seed nodes and their initial connections determine which pitch classes become hubs. A poor seed choice (e.g., all seeds on the same pitch class) produces a monotonous single-hub network. Solution: seed each pitch class of the tonic triad exactly once to guarantee triadic emergence. Multiple random seed trials with degree-distribution comparison select the most balanced hierarchy.

2. **Parameter coupling**: The m parameter controls both polyphonic density AND the degree distribution's tail exponent. Higher m flattens the hierarchy (more edges → more nodes share connections). For m > 5, the power law weakens and the distribution approaches exponential. Keep m ≤ 4 for clear tonal hierarchy.

3. **Non-linear attachment (α ≠ 1)**: Sub-linear attachment (α < 1) produces stretched-exponential degree distributions with weaker tonal centers — suitable for atonal/ambient textures. Super-linear attachment (α > 1) produces extreme winner-take-all networks where a single node hogs all connections — suitable for drone/pedal-point compositions but dangerous for multi-voice music (all voices converge to the same pitch). Use α = 1.0 for standard tonal music.

4. **Temporal resolution**: The BA model is intrinsically sequential (one node added per step). For polyphonic textures where multiple events occur simultaneously, the m edges of a single new node are distributed across the same time step — but this creates a "burst" of simultaneous events rather than staggered polyphony. Solution: spread the m edges across multiple sub-steps with micro-timing offsets (swing/groove).

5. **Modulation**: Simple kernel reset at section boundaries produces abrupt key changes with no pivot. Solution: use the fitness model (Bianconi-Barabási) where the new tonic node has high fitness η, allowing it to gradually accumulate degree and overtake the old hubs over several steps — a smooth modulation arc.

6. **Form length**: The BA model's degree distribution converges to the power law only after many steps (N >> m_0). Very short sections (< 20 events) will not exhibit stable hub structure. Minimum section length of n ≥ 50 events is recommended for tonal clarity.

7. **Computational cost**: Naive preferential attachment (recomputing Π(k) = k_i / Σ k_j at each step by iterating all nodes) is O(N^2) for N events. Use the Batagelj-Brandes algorithm (O(N log N)) or the exact linear-time algorithm (Bollobás & Riordan, arXiv:2110.00287). For typical sections of 50–200 events, the naive O(N^2) is acceptable (200² = 40,000 operations).

## Classification Details
- **Primary Elements**: Pitch, Rhythm, Harmony, Structure, Texture
- **Tonal Gravity**: Moderate (Hub-degree-guided: HOME = highest-degree hub/tonic, LIFT = fitness-driven hub emergence, TENSE = degree-rank oscillation/hub competition, TURN = kernel reset/recapitulation)
- **Metric Binding**: Grid-Locked / Continuous (growth steps quantize to tick grid; m edges per step = simultaneous onsets)
- **Memory Depth**: Macro / Growth Horizon (full network trajectory; section = growth phase)
- **Time Complexity**: O(N^2) naive, O(N log N) Batagelj-Brandes

## Distinctiveness from Existing Methods
BAPAC is distinct from:
- **071 HAM-C** (Hopfield Associative Memory): HAM-C stores patterns as static attractors; BAPAC grows a network dynamically. HAM-C uses Hebbian storage; BAPAC uses preferential attachment.
- **082 RBNCC** (Random Boolean Network): RBNCC uses gene-regulatory network dynamics at criticality; BAPAC uses network GROWTH (not dynamics on a fixed graph).
- **035 PPTNO** (Slime Mold Transport Network): PPTNO optimizes paths on an existing graph; BAPAC grows the graph itself.
- **103 GNNC** (Graph Neural Network): GNNC uses learned message-passing on a fixed graph; BAPAC uses a principled growth process with no training.
- **041 ACOPF** (Ant Colony Optimization): ACOPF walks an existing graph depositing pheromones; BAPAC grows the graph via preferential attachment.
- **141 ACMTPC** (Cat Map): ACMTPC permutes cells on a torus; BAPAC grows a network with power-law statistics.
- **084 ZMRC** (Zipf-Mandelbrot): ZMRC imposes a static rank-frequency law; BAPAC's power law emerges dynamically from growth + attachment.

## Quirks / Pitfalls Hit During Implementation
1. The methods_db.md file has a complex structure: summary table (lines 1–186), then one detailed composition method section (MaxEnt-C, lines 188–251), then Sound Production methods (lines 252+). The method section was inserted before the SP section.
2. The summary table rows use format `| **NNN** | ... |` (single pipe at start) for IDs 001–176, but the grep pattern `\|\| \*\*176\*\*` matched something in the SP section due to the double-pipe. Had to use `| \*\*176\*\*` to find the table row.
3. The temp file was written to `/opt/data/projects/Research/CompositionMethods/_temp_method_177.md` (correctly scoped under `/opt/data`) then appended and removed per workflow.

## Verification
- methods_db.md line count: 40194 (+125 from 40069)
- Table row for ID 177 present: `| **177** | concrete | Barabási-Albert Preferential Attachment Composition (BAPAC) | ...`
- Method section present: grep for "Method 177" returns match
- Standalone file: `/opt/data/projects/Research/CompositionMethods/method_177_BAPAC.md` (12,439 bytes)
- Report file: `/opt/data/projects/Research/CompositionMethods/report_177.md` (this file)
- Next free ID: 178
