# Method 177 — Barabási-Albert Preferential Attachment Composition (BAPAC)

## Source
Barabási, A.-L. & Albert, R. (1999). "Emergence of scaling in random networks." *Science* 286(5439), 509–512. arXiv:cond-mat/9910332.

Albert, R. & Barabási, A.-L. (2002). "Statistical mechanics of complex networks." *Reviews of Modern Physics* 74(1), 47–97. arXiv:cond-mat/0106096.

Barabási, A.-L. (2016). *Network Science*. Cambridge University Press. Ch. 5.

Simon, H. A. (1955). "On a class of skew distribution functions." *Biometrika* 42(3–4), 425–440.

Price, D. J. de S. (1976). "A general theory of bibliometric and other cumulative advantage processes." *Journal of the American Society for Information Science* 27(5), 292–306.

Krapivsky, P. L., Redner, S. & Leyvraz, F. (2000). "Connectivity of growing random networks." *Physical Review Letters* 85(21), 4629–4632.

Bollobás, B. & Riordan, O. M. (2004). "The diameter of a scale-free random graph." *Combinatorica* 24, 5–34.

Batagelj, V. & Brandes, U. (2005). "Efficient generation of large random networks." *Physical Review E* 71(3), 036113.

Bianconi, G. & Barabási, A.-L. (2001). "Bose-Einstein condensation in complex networks." *Physical Review Letters* 86(24), 5632–5635.

## Layer
**concrete** — generates concrete pitch, rhythm, harmony, and texture events that fill UnitMatrix cells. Each musical event is a node in the growing network; edges represent transitions. The preferential attachment mechanism directly produces the event stream with power-law statistics matching real music. Feeds generators/barabasi_preferential.py.

## Paradigm
**Nature-Led** — the Barabási-Albert model describes the growth mechanism of real networks (WWW, citation, social, protein interaction) where new nodes preferentially attach to well-connected hubs. The rich-get-richer mechanism is the same positive feedback loop found in autocatalytic chemical systems and ecosystem dominance hierarchies.

## Description

### Core Algorithm (BA Model)

The Barabási-Albert model generates a scale-free network through two mechanisms:

1. **Growth**: Start with $m_0$ seed nodes. At each time step, add one new node with $m$ edges ($m \le m_0$).

2. **Preferential attachment**: The probability $\Pi(k_i)$ that the new node connects to existing node $i$ is proportional to its degree $k_i$:
   $$\Pi(k_i) = \frac{k_i}{\sum_j k_j}$$

After $t$ steps, the network has $N = t + m_0$ nodes and $m_0 + mt$ edges.

### Musical Mapping

| Network Concept | Musical Interpretation |
|----------------|----------------------|
| Node | Musical event (pitch class + onset + duration + velocity) |
| Edge | Sequential transition between events |
| Degree $k_i$ | Frequency/importance of pitch class $i$ |
| Hub (high-degree node) | Tonic, dominant, stable scale degrees |
| Growth | Temporal unfolding (one event per step) |
| $m$ | Polyphonic density (simultaneous voices per event) |
| $\Pi(k_i)$ | Tonal gravity — stable tones attract more events |
| Power law $P(k) \sim k^{-3}$ | Zipfian pitch-class distribution |
| Non-linear $\alpha$ | Tonal hierarchy steepness ($\alpha=1$ standard, $\alpha<1$ atonal, $\alpha>1$ monotonal) |
| Fitness $\eta_i$ (Bianconi-Barabási) | Modulation — new tonic overtakes old via fitness |
| Diameter $\sim \log N/\log\log N$ | Cognitive proximity of any two notes in a tonal piece |
| Assortativity | Rich-club: tonic-dominant axis in tonal harmony |
| Clustering $C(k) \sim k^{-1}$ | Local motivic groupings |

### Mathematical Properties

**Degree distribution** (master equation, continuous approximation):
$$P(k) = \frac{2m(m+1)}{k(k+1)(k+2)} \sim 2m^2 k^{-3}$$

**Node degree over time** (mean-field):
$$k_i(t) = m\left(\frac{t}{t_i}\right)^{1/2}$$
where $t_i$ is the arrival time of node $i$. The first nodes grow as $t^{1/2}$; late nodes remain peripheral.

**Diameter**:
$$d \sim \frac{\log N}{\log\log N}$$

**Clustering coefficient**:
$$\langle C \rangle \sim \frac{(\ln N)^2}{N}$$

**Degree correlations** (nearest-neighbor degree):
$$p(\ell|k) = \frac{m(k+2)}{k\ell(\ell+1)}\left[1 - \frac{2m+2}{m+1}\frac{\binom{k+\ell-2m}{\ell-m}}{\binom{k+\ell+2}{\ell+1}}\right]$$

**Non-linear preferential attachment** (Krapivsky-Redner-Leyvraz):
$$\Pi(k_i) = \frac{k_i^\alpha}{\sum_j k_j^\alpha}$$
- $\alpha = 1$: BA model, $P(k) \sim k^{-3}$
- $\alpha < 1$: stretched exponential (weaker tonal centers)
- $\alpha > 1$: winner-take-all (extreme hub, single tonal center)

**Bianconi-Barabási fitness model**:
$$\Pi(k_i) = \frac{\eta_i k_i}{\sum_j \eta_j k_j}$$
Fitness $\eta_i$ allows late-arriving nodes to become hubs — the musical modulation mechanism.

### Python Implementation Sketch

```python
import random
from collections import defaultdict

def ba_preferential_attachment(
    n_steps: int,          # number of events (nodes) to generate
    m: int,                # edges per new node (polyphonic density)
    m0: int = 3,           # seed nodes
    alpha: float = 1.0,    # non-linear attachment exponent
    seed_pitches: list = None  # pitch classes for seed nodes
):
    """
    Generate a sequence of musical events using the BA preferential
    attachment model. Returns (nodes, edges) where each node has
    attributes {pitch, onset, duration, velocity}.
    """
    if seed_pitches is None:
        seed_pitches = [0, 4, 7]  # C major triad

    # Initialize: m0 seed nodes fully connected
    nodes = []
    edges = set()
    degrees = defaultdict(int)

    for i in range(m0):
        pitch = seed_pitches[i % len(seed_pitches)]
        nodes.append({
            'id': i,
            'pitch': pitch,
            'onset': i,        # onset in arbitrary time units
            'duration': 480,   # default quarter note in ticks
            'velocity': 80,    # default velocity
            'degree': 0
        })

    # Connect seeds in a complete graph (or any arbitrary pattern)
    for i in range(m0):
        for j in range(i+1, m0):
            edges.add((i, j))
            degrees[i] += 1
            degrees[j] += 1

    # Update node degrees
    for node in nodes:
        node['degree'] = degrees[node['id']]

    # Growth + preferential attachment
    for step in range(n_steps):
        node_id = len(nodes)
        total_degree = sum(degrees.values())

        # Compute attachment probabilities
        # Non-linear: Π(k) = k^α / Σ k^α
        if alpha == 1.0:
            # Linear: standard BA
            probs = [degrees[i] / total_degree for i in degrees]
        else:
            k_alpha = {i: degrees[i] ** alpha for i in degrees}
            sum_k_alpha = sum(k_alpha.values())
            probs = [k_alpha[i] / sum_k_alpha for i in degrees]

        # Sample m neighbors (with possible repeats)
        neighbors = random.choices(
            population=list(degrees.keys()),
            weights=probs,
            k=m
        )

        # Pitch = mode of neighbor pitches (harmonic anchoring)
        neighbor_pitches = [nodes[nb]['pitch'] for nb in neighbors]
        pitch = max(set(neighbor_pitches), key=neighbor_pitches.count)

        # Duration and velocity scale with average neighbor degree
        avg_nb_degree = sum(degrees[nb] for nb in neighbors) / m
        duration = int(240 + 240 * (avg_nb_degree / max(degrees.values())))
        velocity = int(60 + 30 * (avg_nb_degree / max(degrees.values())))

        # Create new node
        new_node = {
            'id': node_id,
            'pitch': pitch,
            'onset': len(nodes),    # one event per time step
            'duration': duration,
            'velocity': velocity,
            'degree': m             # initial degree = m
        }
        nodes.append(new_node)
        degrees[node_id] = m

        # Add edges
        for nb in set(neighbors):  # unique neighbors for degree count
            edges.add((node_id, nb))
            degrees[node_id] += 1
            degrees[nb] += 1

    # Final degree update
    for node in nodes:
        node['degree'] = degrees[node['id']]

    return nodes, edges


def ba_compose(voices: int, sections: int, events_per_section: int,
               m_per_voice: list, alpha_schedule: list,
               seed_pitches_per_voice: list, bpm: int = 120):
    """
    Compose a UnitMatrix using the BA model.

    Args:
        voices: number of voices
        sections: number of sections
        events_per_section: events per voice per section
        m_per_voice: polyphonic density per voice
        alpha_schedule: attachment exponent per section
        seed_pitches_per_voice: seed pitch classes per voice

    Returns:
        List of lists: voices[s][v] = [MusicEvent, ...]
    """
    # For each voice, run BA growth per section
    # with section-specific alpha and seed reset
    result = []
    for s in range(sections):
        section_data = []
        for v in range(voices):
            nodes, _ = ba_preferential_attachment(
                n_steps=events_per_section,
                m=m_per_voice[v],
                m0=3,
                alpha=alpha_schedule[s],
                seed_pitches=seed_pitches_per_voice[v]
            )
            section_data.append(nodes)
        result.append(section_data)
    return result
```

### Musical Elements Framework

| Element | How BAPAC Controls It |
|---------|----------------------|
| **PITCH** | Preferential attachment to high-degree pitch classes creates tonal centers. Hub = tonic; second hub = dominant. Peripheral low-degree nodes = chromatic passing tones. Non-linear exponent $\alpha$ controls hierarchy steepness. |
| **RHYTHM** | Step index $n$ maps to onset time. $m$ edges per step create simultaneous events (chord density). Clustering coefficient $C(k) \sim k^{-1}$ creates local rhythmic groupings. Degree-derived durations (higher-degree = longer). |
| **HARMONY** | Degree distribution IS the harmonic hierarchy. Top ~3 nodes = tonic triad. Second-tier = dominant. Bianconi-Barabási fitness $\eta$ models modulation. Edge bundling creates chord voicings. |
| **STRUCTURE** | Growth trajectory defines macro-form: early nodes = exposition, mid = development, late = recapitulation. Kernel reset = section boundary. Fitness shock = key change. Alpha schedule = formal arc. |
| **TEXTURE** | $m$ controls voice density ($m=1$ monophony, $m=2-3$ counterpoint, $m=4+$ chordal). Degree maps to duration and velocity. Peripheral nodes = ornamental figuration. Inter-voice edge fraction $\gamma$ controls voice independence. |

### UnitMatrix Integration

**Voices**: Each voice is an independent BA network with per-voice $m_v$ and seed pitches. Voice coupling through shared hub nodes (tonic shared across voices). Inter-voice edge fraction $\gamma$ controls voice independence ($\gamma=0$ = independent monodies, $\gamma=1$ = fully synchronized chordal texture).

**Sections**: Section boundary mechanisms:
1. **Kernel reset**: Clear degrees, restart with fresh seeds → new tonal center
2. **Fitness shock**: High-$\eta$ node overtakes old hubs → smooth modulation
3. **Alpha schedule**: Vary $\alpha$ across sections (flat → tonal → monotonal)
4. **Edge rewiring**: Rewire fraction $p$ of edges → modulatory pivot

**Cell filling**: For each cell (voice $v$, section $s$):
1. Run BA growth for $n_{vs}$ steps
2. Degree sequence = event stream
3. Pitch = degree-ranked PC assignment (highest degree → tonic)
4. Onset = step index × tempo
5. Duration $\propto$ degree
6. Velocity $\propto$ degree

**Candidate code path**: `generators/barabasi_preferential.py`

### Pitfalls

1. **Seed sensitivity**: Poor seed choices produce monotonous single-hub networks. Seed each tonic triad pitch class exactly once.
2. **Parameter coupling**: $m$ controls both polyphony AND degree tail exponent. Keep $m \le 4$ for clear tonal hierarchy.
3. **Non-linear attachment ($\alpha \neq 1$)**: $\alpha < 1$ gives weak tonal centers (atonal/ambient); $\alpha > 1$ gives extreme winner-take-all (drone/pedal). Use $\alpha = 1.0$ for standard tonal music.
4. **Temporal resolution**: $m$ edges per step create simultaneous bursts. Spread edges across sub-steps with micro-timing for staggered polyphony.
5. **Modulation**: Simple kernel reset is abrupt. Use fitness model for smooth modulation arcs.
6. **Minimum section length**: $n \ge 50$ events for stable hub structure.
7. **Computational cost**: Naive $\mathcal{O}(N^2)$; use Batagelj-Brandes $\mathcal{O}(N \log N)$ for large $N$.
