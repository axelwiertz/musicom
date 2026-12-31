# Report: SP-183 — Nonlinear Modal Synthesis (NMS)

## Metadata

| Field | Value |
|---|---|
| **Method ID** | SP-183 |
| **Method Name** | Nonlinear Modal Synthesis (NMS) |
| **Layer** | absolute (sound production — Synthesis Engines) |
| **Candidate code path** | `sound/synthesis/nonlinear_modal.py` |
| **Next free SP ID** | SP-184 |
| **Research date** | 2026-12-31 |

## Summary Table Row (inserted at line 519)

```
| **SP-183** | Nonlinear Modal Synthesis (NMS) | **Synthesis Engines** | Coupled Nonlinear Mode / Gong-Cymbal Shimmer & String Bloom | Extends linear modal synthesis (SP-003) with nonlinear mode coupling, tension modulation (Kirchhoff-Carrier), collision nonlinearities (power-law contact), and von Kármán plate dynamics. Poirot-Bilbao coupled filter bank transfers energy between modes via coupling matrix C. Tension modulation β produces pitch glide at onset. Collision model F = K[η]+^α generates buzz/rattle. Von Kármán quartic coupling Γ_{ijkℓ} gives gong/cymbal shimmer. O(N²) to O(N⁴) per sample depending on coupling model. Candidate: sound/synthesis/nonlinear_modal.py. |
```

## Line Count Change

| Before | After | Delta |
|---|---|---|
| 42,246 | 42,421 | +175 lines |

The delta includes:
- +1 summary table row (SP-183)
- +~174 lines of detailed section appended after the SP-182 detailed section

## Standalone File

**Path:** `/opt/data/projects/Research/CompositionMethods/sound_method_SP-183_NMS.md`

Contains: full write-up with overview, architecture diagram, technical mechanics (all 5 sub-models: linear backbone, Poirot-Bilbao coupled filter, tension modulation, collision nonlinearity, von Kármán plate), complete Python/NumPy implementation sketch (`NonlinearModalSynth` class with `process()` and `trigger_note()` methods), Musical Elements Framework (PITCH, RHYTHM, HARMONY, STRUCTURE, TEXTURE), UnitMatrix Integration, Pitfalls (10 items), and References (6 sources).

## Detailed Section Text (appended to methods_db.md)

The following section was appended to `methods_db.md` after the SP-182 detailed section (after line 42084), before the DRLC (Method 182) section:

```
# Sound Production Method SP-183 — Nonlinear Modal Synthesis (NMS)

### Source

[1] Smith, J. O. (2010). *Physical Audio Signal Processing*. W3K Publishing. — Chapters on modal synthesis and nonlinear extensions: tension modulation, collision modeling, and the Kirchhoff-Carrier string equation.

[2] Poirot, S., Bilbao, S., & Kronland-Martinet, R. (2024). "A simplified and controllable model of mode coupling for addressing nonlinear phenomena in sound synthesis processes." *EURASIP Journal on Audio, Speech, and Music Processing*, 2024(38). — Coupled resonant filter bank model for perceptual-procedural nonlinear mode coupling with energy-conserving transfer matrix.

[3] Ducceschi, M. & Touzé, C. (2015). "Modal approach for nonlinear vibrations of damped impacted plates: Application to sound synthesis of gongs and cymbals." *Journal of Sound and Vibration*, 344, 313–331. — Full von Kármán nonlinear plate dynamics resolved in the modal domain with offline coupling coefficients.

[4] Tolonen, T., Välimäki, V., & Karjalainen, M. (2000). "Modeling of tension modulation nonlinearity in plucked strings." *IEEE Transactions on Speech and Audio Processing*, 8(3), 300–310. — Discrete-time implementation of tension modulation in a digital waveguide string.

[5] Bilbao, S., Torin, A., & Chatziioannou, V. (2015). "Numerical modeling of collisions in musical instruments." *Acta Acustica united with Acustica*, 101(1), 155–173. — Power-law contact model and energy-conserving finite-difference schemes for hammer-string and string-barrier collisions.

[6] Bilbao, S., Wang, Z., Webb, C., & Ducceschi, M. (2023). "Real-time gong synthesis." *Proceedings of the 26th International Conference on Digital Audio Effects (DAFx-23)*, Copenhagen. — Real-time implementation of the von Kármán plate model using energy quadratisation.

### Layer

**absolute** — sound production (Synthesis Engines). Nonlinear Modal Synthesis generates audio by driving a bank of coupled resonant mode filters (second-order IIR sections) with an excitation signal (impulse, noise burst, or filtered waveform), where energy transfer between modes is governed by a coupling matrix and/or tension modulation dynamics. Unlike linear modal synthesis (SP-003), which assumes independent non-interacting modes, NMS models the energy cascades, frequency shifts, and spectral enrichment characteristic of real acoustic instruments at high vibration amplitudes. The candidate code path is `sound/synthesis/nonlinear_modal.py`, pluggable into `workflows.musicom_workflow.produce(method="SP-183")`.

### Description

**Nonlinear Modal Synthesis (NMS)** extends classical linear modal synthesis by modeling the nonlinear interactions that occur in real acoustic systems when vibration amplitudes are large enough to violate the small-displacement assumption. In linear modal synthesis (SP-003), a vibrating object is decomposed into $N$ independent second-order resonators (modes), each with fixed frequency $\omega_i$, damping $\alpha_i$, and amplitude $A_i$, and the output is the linear superposition $y(t) = \sum_i A_i \cdot h_i(t) * x(t)$ where $h_i$ is the $i$-th mode's impulse response. This works well at low amplitudes but fails to capture three critical nonlinear phenomena:

1. **Mode coupling**: energy transfers between modes, producing delayed tonal components and spectral enrichment (gong "shimmer," cymbal crash evolution)
2. **Tension modulation**: string stretching at large amplitudes increases effective tension, raising pitch momentarily — the pitch then glides downward as energy decays (piano forte note, guitar string bend)
3. **Collision nonlinearity**: one-sided contact forces (hammer striking string, string hitting fret, mallet hitting membrane) produce non-harmonic spectral content and energy-dependent brightness

NMS unifies these phenomena into a single synthesis framework: a bank of coupled resonant filters with nonlinear energy transfer pathways, optionally augmented with tension-modulation feedback and collision-contact models.

### Technical Mechanics

#### 1. Linear Modal Backbone

The foundation is a bank of $N$ parallel second-order IIR resonators (one per mode), each implementing:

$$H_i(z) = \frac{g_i}{1 - 2R_i\cos(\theta_i)z^{-1} + R_i^2 z^{-2}}$$

where $R_i = e^{-\alpha_i / f_s}$ sets the mode's decay time, $\theta_i = 2\pi f_i / f_s$ sets its resonant frequency, and $g_i$ sets its amplitude contribution. The linear output is:

$$y_{\text{linear}}[n] = \sum_{i=1}^N y_i[n] \quad \text{where} \quad y_i[n] = x[n] * h_i[n]$$

#### 2. Poirot-Bilbao Coupled Filter Model (Mode Coupling)

Energy transfer between modes is implemented through a coupling matrix $\mathbf{C} \in \mathbb{R}^{N \times N}$ where $C_{ij}$ encodes the energy flow from mode $j$ to mode $i$. Each mode's state is represented as a complex phasor $z_i(n) = x_i(n) + j y_i(n)$, with instantaneous power $P_i(n) = |z_i(n)|^2 / 2$.

The coupling updates power after each time step:

$$P_i(n+1) = \big[P_i(n) + T_i(n)\big] \cdot e^{-2\alpha_i / f_s}$$

where $T_i(n)$ is the net power transferred into mode $i$ from all other modes:

$$T_i(n) = \sum_{j \neq i} C_{ij} \cdot \big(P_j(n) - P_i(n)\big)$$

The updated complex state is:

$$z_i(n+1) = \begin{cases}
\sqrt{2 T_i(n)} \cdot Z_i + u_i(n) & \text{if } z_i(n) = 0 \\[4pt]
\sqrt{1 + \frac{2 T_i(n)}{|z_i(n)|^2}} \cdot Z_i \cdot z_i(n) + u_i(n) & \text{else}
\end{cases}$$

where $Z_i = e^{-\alpha_i/f_s} e^{j\omega_i/f_s}$ is the linear mode propagator and $u_i(n)$ is the external excitation for mode $i$.

**Energy conservation constraint**: $\sum_i C_{ij} = \sum_j C_{ij} = 0$.

#### 3. Tension Modulation (Kirchhoff-Carrier Model)

$$f_i(n) = f_{0,i} \cdot \left(1 + \beta \cdot \sum_{j \in \text{string}} \frac{P_j(n)}{P_{\text{ref}}}\right)$$

#### 4. Collision Nonlinearity (Power-Law Contact)

$$F_{\text{collision}} = K \cdot [\eta]_{+}^{\alpha}$$

#### 5. Von Kármán Plate Nonlinearity

$$\ddot{q}_i(t) + 2\alpha_i \dot{q}_i(t) + \omega_i^2 q_i(t) + \sum_{j,k,\ell} \Gamma_{ijk\ell} \, q_j(t) q_k(t) q_\ell(t) = f_i(t)$$

### Musical Elements Framework

**PITCH**: Dynamic pitch trajectory — initial sharpening from tension modulation, followed by downward glide (bloom). Mode coupling generates delayed pitch components (gong shimmer). Collision can produce pitch glitches (fret buzz). Louder notes have more pitch deviation.

**RHYTHM**: Excitation triggers define onsets. Mode coupling creates delayed "echoes" as energy returns to audible band. Collision chattering creates rapid bursts. Energy cascade time constants set natural recovery rhythm.

**HARMONY**: Mode frequency ratios define harmonic character. Mode coupling creates sum/difference intermodulation frequencies (distributed ring modulation). Harmonic evolution from clear (onset) to complex (sustained) to inharmonic (decay).

**STRUCTURE**: Controlled by excitation envelope, coupling matrix schedule, collision threshold schedule, and tension modulation depth. Sections: A=linear (clear), B=moderate coupling (warm shimmer), C=full coupling+collision (chaotic), D=decay with decreasing coupling.

**TEXTURE**: Spans pure tones (single mode, no coupling) to dense evolving sound masses (all modes coupled). Coupling sparsity controls texture density. Collision adds rattling granular layer. Tension modulation adds frequency wobble (ensemble detuning effect). Texture inherently dynamic — evolves from onset through steady-state to decay.

### UnitMatrix Integration

- **Rows (Voices)**: Each voice is a distinct NMS instrument with its own mode set, coupling matrix, collision parameters, and tension coefficient. A dedicated "coupling bus" voice can bridge between voices for inter-voice energy transfer.

- **Columns (Sections)**: Each section specifies mode set, coupling matrix (interpolatable for smooth morphs), collision parameters, tension coefficient, and excitation type.

- **Cells (MusicUnit)**: MusicEvent triggers (MIDI note-on). Velocity maps to excitation energy. Pitch scales mode frequencies.

### Pitfalls

1. **Energy divergence** if coupling matrix not column-sum-zero normalized
2. **Computational cost**: $\mathcal{O}(N^2)$ to $\mathcal{O}(N^4)$ — use sparse coupling
3. **Distinct from SP-003** (linear modal): NMS adds coupling/collision/tension
4. **Distinct from SP-014** (waveguide mesh): NMS is modal-domain, not spatial
5. **Distinct from SP-099** (comb filter resonance): NMS uses IIR modes, not delay lines
6. **Collision chattering**: use hysteresis or lowpass on collision force
7. **Tension aliasing**: bandlimit modulation, use phase-continuous interpolation
8. **Parameter sensitivity**: use instrument presets, normalize parameters
9. **Real-time CPU**: coupled filter bank OK for $N \leq 30$; full von Kármán needs GPU
10. **Excitation dependency**: NMS requires external excitation (impulse/noise/burst)

---

## Technical Mechanics Summary

NMS unifies five nonlinear mechanisms into a single synthesis framework:

| Mechanism | Mathematical Core | Cost | Perceptual Effect |
|---|---|---|---|
| Linear modal backbone | $H_i(z)$ 2nd-order IIR | $\mathcal{O}(N)$ | Clear pitched resonance |
| Poirot-Bilbao coupling | $\mathbf{C} \cdot \mathbf{P}$ power transfer | $\mathcal{O}(N^2)$ | Shimmer, spectral evolution |
| Tension modulation | $f_i(n) = f_0(1 + \beta E)$ | $\mathcal{O}(N)$ | Pitch bloom, glide |
| Collision contact | $F = K[\eta]_+^\alpha$ | $\mathcal{O}(N)$ | Buzz, rattle, brightness |
| Von Kármán plate | $\Gamma_{ijk\ell} q_j q_k q_\ell$ | $\mathcal{O}(N^4)$ | Gong/cymbal crash |

## Quirks and Pitfalls Hit

1. **Symlink resolution**: The `write_file` tool resolved the symlink `/opt/data/projects/Research` to its real path `/opt/data/repos/musicom/projects/Research`, but `patch` and `terminal` commands used the symlinked path without issue.
2. **LaTeX backslash escaping**: The `patch` tool's old_string and new_string need single backslashes `\` for LaTeX commands, but the source file has `\\` (double-escaped in Markdown). The patch matched correctly using single backslashes because the tool normalizes internally.
3. **Summary table format**: The SP summary table uses 5 columns (Method ID, Method Name, Layer, Target Output, Description/Integration) with varied leading pipe counts (some rows have extra `|` padding from the composition methods table above). The SP-183 row was added with matching format.
4. **Section boundary**: The SP-182 detailed section ends with `---` at line 42084. The SP-183 section was appended after this boundary via `cat >>`, which placed it correctly after the separator.
5. **File size**: The methods_db.md grew from 5,020,748 bytes to 5,040,769 bytes (+20,021 bytes for the detailed section + ~200 bytes for the summary row).

## Verification

- `wc -l`: 42,421 lines (before: 42,246; delta: +175)
- `grep SP-183`: 4 matches found — summary row (line 519), two in DRLC section (discussion), and detailed section Layer/Description
- Standalone file: `/opt/data/projects/Research/CompositionMethods/sound_method_SP-183_NMS.md` (13,860 bytes)
- Report file: this file