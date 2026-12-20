# Method 171: Differential Privacy Composition (DPC)

**Paradigm**: Stochastic
**Layer**: concrete
**Status**: Complete

---

## Source

Dwork, C., McSherry, F., Nissim, K. & Smith, A. (2006). "Calibrating noise to sensitivity in private data analysis." *Theory of Cryptography* (TCC 2006), LNCS 3876, 265–284.

McSherry, F. & Talwar, K. (2007). "Mechanism design via differential privacy." *48th Annual IEEE Symposium on Foundations of Computer Science* (FOCS 2007), 94–103.

Dwork, C. & Roth, A. (2014). "The algorithmic foundations of differential privacy." *Foundations and Trends in Theoretical Computer Science* 9(3–4), 211–407.

---

## Mathematical Formulation

### Differential Privacy Definition

A randomized mechanism $M: \mathcal{D} \to \mathcal{R}$ satisfies $\varepsilon$-differential privacy if for all adjacent datasets $\mathcal{D}, \mathcal{D}'$ (differing in one element) and for all $S \subseteq \text{Range}(M)$:

$$\Pr[M(\mathcal{D}) \in S] \leq e^\varepsilon \cdot \Pr[M(\mathcal{D}') \in S]$$

In the musical context, $\mathcal{D}$ is a base musical skeleton (note sequence, chord progression, rhythmic grid), and "adjacent" means differing by one note/pitch/duration/velocity value. The parameter $\varepsilon \geq 0$ is the **privacy budget** — it bounds how much a single change can affect the output distribution.

### Laplace Mechanism

For a function $f: \mathcal{D} \to \mathbb{R}^k$ (e.g., a pitch sequence of length $k$):

$$M_L(\mathcal{D}) = f(\mathcal{D}) + (Y_1, \ldots, Y_k)$$

where $Y_i \sim \text{Lap}(\Delta f / \varepsilon)$ i.i.d., and $\Delta f = \max_{\mathcal{D}, \mathcal{D}'} \|f(\mathcal{D}) - f(\mathcal{D}')\|_1$ is the $L_1$ sensitivity.

The Laplace distribution has density $p(x) = \frac{1}{2b}e^{-|x|/b}$ with scale $b = \Delta f / \varepsilon$. Variance is $2b^2 = 2(\Delta f / \varepsilon)^2$.

**Musical sensitivity defaults**:
- Pitch: $\Delta = 12$ (one octave range), $b = 12/\varepsilon$ semitones
- Duration: $\Delta = 1920$ (one bar in ticks at 480 TPQN, 4/4), $b = 1920/\varepsilon$ ticks
- Velocity: $\Delta = 64$ (half the 0–127 range), $b = 64/\varepsilon$

### Exponential Mechanism

For selecting from a discrete set $\mathcal{R}$ with utility function $u: \mathcal{D} \times \mathcal{R} \to \mathbb{R}$:

$$M_E(\mathcal{D}, u, \mathcal{R}) = \text{choose } r \in \mathcal{R} \text{ with probability } \frac{\exp(\varepsilon \cdot u(\mathcal{D}, r) / (2\Delta u))}{\sum_{r' \in \mathcal{R}} \exp(\varepsilon \cdot u(\mathcal{D}, r') / (2\Delta u))}$$

where $\Delta u = \max_r \max_{\mathcal{D}, \mathcal{D}'} |u(\mathcal{D}, r) - u(\mathcal{D}', r)|$ is the sensitivity of the utility function.

**Musical utility functions**:
- Tonal fit: $u_{\text{tonal}}(\text{degree}) = \text{membership weight in current scale/chord}$
- Voice-leading: $u_{\text{VL}}(\text{chord}) = \text{common-tone count with previous chord}$
- Groove: $u_{\text{groove}}(\text{duration}) = \text{metric-position fit score}$
- Cadence: $u_{\text{cadence}}(\text{chord}) = \text{functional strength (V→I = max)}$

### Gaussian Mechanism (Alternative)

For $(\varepsilon, \delta)$-DP:

$$M_G(\mathcal{D}) = f(\mathcal{D}) + \mathcal{N}(0, \sigma^2 I)$$

where $\sigma = \Delta f \cdot \sqrt{2\ln(1.25/\delta)} / \varepsilon$.

### Composition Theorems

**Sequential Composition**: If $M_1$ is $\varepsilon_1$-DP and $M_2$ is $\varepsilon_2$-DP, then $M_{1,2}$ (adaptive composition) is $(\varepsilon_1 + \varepsilon_2)$-DP.

**Parallel Composition**: If $M_1, \ldots, M_k$ operate on disjoint subsets of $\mathcal{D}$, then the combined mechanism is $\max(\varepsilon_1, \ldots, \varepsilon_k)$-DP.

**Advanced Composition** (Dwork-Roth 2014): For $(\varepsilon, \delta)$-DP mechanisms, the composition of $k$ mechanisms satisfies $(\varepsilon\sqrt{2k\ln(1/\delta')} + k\varepsilon(e^\varepsilon-1), \delta')$-DP.

---

## Python Implementation Sketch

```python
import numpy as np
from structures import MusicEvent, MidiInstrument
from workflows.unitmatrix_composer import UnitMatrixComposer, create_note_unit

# ---------------------------------------------------------------------------
# Core DP mechanisms
# ---------------------------------------------------------------------------

def laplace_noise(scale, size=1):
    """Draw i.i.d. Laplace(0, scale) noise."""
    return np.random.laplace(0, scale, size=size)

def exponential_mechanism(candidates, utility_values, epsilon, delta_u):
    """
    Select from candidates with probability ~ exp(epsilon * u / (2 * delta_u)).
    Returns the selected candidate index.
    """
    scores = np.array(utility_values, dtype=np.float64)
    logits = (epsilon * scores) / (2.0 * delta_u)
    # numerical stability: shift by max
    logits -= logits.max()
    probs = np.exp(logits)
    probs /= probs.sum()
    return np.random.choice(len(candidates), p=probs)

# ---------------------------------------------------------------------------
# Composition parameter classes
# ---------------------------------------------------------------------------

class DPCConfig:
    """Configuration for a Differential Privacy Composition run."""

    def __init__(self, total_epsilon=1.0, sensitivity_pitch=12,
                 sensitivity_duration=1920, sensitivity_velocity=64,
                 mechanism='laplace', delta=1e-6):
        self.total_epsilon = total_epsilon
        self.sensitivity_pitch = sensitivity_pitch
        self.sensitivity_duration = sensitivity_duration
        self.sensitivity_velocity = sensitivity_velocity
        self.mechanism = mechanism          # 'laplace' or 'gaussian'
        self.delta = delta                  # only used for gaussian

    def section_epsilon(self, weight):
        """Return epsilon for a section given its weight of total budget."""
        return self.total_epsilon * weight

    def noise_scale(self, epsilon, sensitivity):
        """Return the noise scale parameter b (Laplace) or sigma (Gaussian)."""
        if epsilon <= 0:
            return float('inf')
        if self.mechanism == 'laplace':
            return sensitivity / epsilon
        else:  # gaussian
            return sensitivity * np.sqrt(2 * np.log(1.25 / self.delta)) / epsilon


# ---------------------------------------------------------------------------
# DP perturbation functions
# ---------------------------------------------------------------------------

def perturb_pitch(pitch, epsilon, sensitivity=12, mechanism='laplace', delta=1e-6):
    """Add DP noise to a pitch value and clamp to valid MIDI range [0, 127]."""
    scale = sensitivity / epsilon if mechanism == 'laplace' \
            else sensitivity * np.sqrt(2 * np.log(1.25 / delta)) / epsilon
    noise = np.random.laplace(0, scale) if mechanism == 'laplace' \
            else np.random.normal(0, scale)
    return int(np.clip(round(pitch + noise), 0, 127))


def perturb_onset(onset_ticks, epsilon, sensitivity=1920, mechanism='laplace', delta=1e-6):
    """Add DP noise to onset tick and clamp non-negative."""
    scale = sensitivity / epsilon if mechanism == 'laplace' \
            else sensitivity * np.sqrt(2 * np.log(1.25 / delta)) / epsilon
    noise = np.random.laplace(0, scale) if mechanism == 'laplace' \
            else np.random.normal(0, scale)
    return max(0, int(round(onset_ticks + noise)))


def select_chord(candidate_chords, prev_chord, epsilon, delta_u=3.0):
    """
    Select a chord from candidates using the Exponential mechanism.
    Utility = common-tone count with previous chord.
    """
    utilities = [len(set(c) & set(prev_chord)) for c in candidate_chords]
    idx = exponential_mechanism(candidate_chords, utilities, epsilon, delta_u)
    return candidate_chords[idx]


# ---------------------------------------------------------------------------
# Composer integration
# ---------------------------------------------------------------------------

def apply_dp_to_composer(composer, dpc_config, section_weights, voice_epsilons):
    """
    Post-hoc apply DP noise to a built UnitMatrixComposer.
    
    Parameters
    ----------
    composer : UnitMatrixComposer
        A validated composer with populated cells.
    dpc_config : DPCConfig
        Global DP configuration.
    section_weights : list[float]
        Per-section epsilon budget weights (sums to 1).
    voice_epsilons : list[float]
        Per-voice epsilon values (parallel composition).
    """
    total_eps = dpc_config.total_epsilon
    for s_idx, section in enumerate(composer.sections):
        sec_eps = total_eps * section_weights[s_idx]
        for v_idx, voice in enumerate(composer.voices):
            v_eps = voice_epsilons[v_idx]
            cell_eps = min(sec_eps, v_eps)  # composition: min = tightest budget
            
            # Get current cell content
            unit = composer.get_unit(voice.name, section.name)
            if unit is None or not unit.events:
                continue
            
            # Perturb each event
            perturbed_events = []
            for ev in unit.events:
                p = perturb_pitch(ev.pitch, cell_eps,
                                  dpc_config.sensitivity_pitch,
                                  dpc_config.mechanism, dpc_config.delta)
                o = perturb_onset(ev.start_tick, cell_eps,
                                  dpc_config.sensitivity_duration,
                                  dpc_config.mechanism, dpc_config.delta)
                d = perturb_onset(ev.end_tick, cell_eps,
                                  dpc_config.sensitivity_duration,
                                  dpc_config.mechanism, dpc_config.delta)
                v = perturb_pitch(ev.velocity, cell_eps,
                                  dpc_config.sensitivity_velocity,
                                  dpc_config.mechanism, dpc_config.delta)
                perturbed_events.append(MusicEvent(p, v, o, d))
            
            # Replace cell content
            composer.set_unit(voice.name, section.name, unit._replace(events=perturbed_events))
    
    return composer


# ---------------------------------------------------------------------------
# Example usage
# ---------------------------------------------------------------------------
if __name__ == '__main__':
    np.random.seed(42)
    
    # 1. Build a base skeleton
    composer = UnitMatrixComposer(bpm=120, ticks_per_beat=480, beats_per_bar=4)
    composer.create_matrix(num_voices=3, num_sections=4)
    composer.add_voice("Bass", program=MidiInstrument.ELECTRIC_BASS_PICK, channel=0)
    composer.add_voice("Pad", program=MidiInstrument.PAD_SYNTH_STRINGS, channel=1)
    composer.add_voice("Lead", program=MidiInstrument.SYNTH_VOICE, channel=2)
    composer.add_section("Intro", bars=2)
    composer.add_section("Verse", bars=4)
    composer.add_section("Chorus", bars=4)
    composer.add_section("Outro", bars=2)
    
    # Fill with skeleton material...
    # (omitted for brevity — use 001 Skeleton-First or 002 Markov)
    
    # 2. Configure DP
    config = DPCConfig(total_epsilon=1.0, mechanism='laplace')
    
    # 3. Section weights: Intro=0.1, Verse=0.3, Chorus=0.4, Outro=0.2
    sec_weights = [0.1, 0.3, 0.4, 0.2]
    
    # 4. Voice epsilons: Bass=10 (tight), Pad=0.5 (moderate), Lead=0.1 (wild)
    voice_eps = [10.0, 0.5, 0.1]
    
    # 5. Apply DP perturbation
    composer = apply_dp_to_composer(composer, config, sec_weights, voice_eps)
    
    # 6. Validate and export
    ok, msg = composer.validate()
    if ok:
        composer.to_midi("dpc_composition.mid")
        print(f"DPC composition exported ({config.mechanism}, ε_total={config.total_epsilon})")
    else:
        print(f"Validation failed: {msg}")
```

---

## Musical Elements Framework

| Element | Mechanism | Parameter | ε Effect |
|---------|-----------|-----------|----------|
| **PITCH** | Laplace noise | $\Delta=12$, $b=12/\varepsilon$ | Low ε: octave-spanning chromatic jitter; High ε: sub-semitone ornamentation |
| **RHYTHM** | Laplace noise | $\Delta=1920$, $b=1920/\varepsilon$ | Low ε: swing, flams, polyrhythmic drift; High ε: quantized grid |
| **HARMONY** | Exponential mechanism | $u_{\text{harmony}}$, $\Delta u=3$ | Low ε: random substitutions, modal interchange; High ε: deterministic functional progression |
| **STRUCTURE** | Sequential composition | $\varepsilon_s = \varepsilon_{\text{total}} \cdot w_s$ | Budget schedule across sections = macro-form arc |
| **TEXTURE** | Parallel composition | $\varepsilon_{\text{overall}} = \max_v \varepsilon_v$ | Per-voice ε distribution = homophony/polyphony/hocket |

---

## UnitMatrix Integration

**Voices (rows)**: Each voice $v$ has its own $\varepsilon_v$ (parallel composition). Independent budgets per voice: bass locked ($\varepsilon=10$), pad moderate ($\varepsilon=0.5$), lead wild ($\varepsilon=0.05$). The max-over-voices guarantee means texture emerges from ε distribution.

**Sections (columns)**: Each section $s$ gets weight $w_s$ of $\varepsilon_{\text{total}}$ (sequential composition). Section ε-budget schedule IS the macro-form. Sections can switch between Laplace (impulsive) and Gaussian (smooth) noise.

**Cells**: Cell $(v,s)$ receives combined noise from $\min(\varepsilon_v, \varepsilon_s)$ (composition of overlapping mechanisms). Laplace noise on pitch/duration/velocity values; Exponential mechanism on discrete harmonic choices.

**Candidate code path**: `generators/dprivacy_composition.py`

---

## References

1. Dwork, C., McSherry, F., Nissim, K. & Smith, A. (2006). "Calibrating noise to sensitivity in private data analysis." *TCC 2006*, 265–284.
2. McSherry, F. & Talwar, K. (2007). "Mechanism design via differential privacy." *FOCS 2007*, 94–103.
3. Dwork, C. & Roth, A. (2014). "The algorithmic foundations of differential privacy." *Foundations and Trends in TCS* 9(3–4), 211–407.
4. Dong, J., Roth, A. & Su, W. J. (2020). "Optimal differential privacy composition for exponential mechanisms." *ICML 2020*.
5. McKenna, R. & Sheldon, D. (2020). "Permute-and-Flip: A new mechanism for differentially private selection." *NeurIPS 2020*.