# Method 173 — Deep Energy-Based Model Composition (DEBMC)

## Overview

**Paradigm**: AI-Driven
**Layer**: concrete
**Acronym**: DEBMC

**One-line description**: Deep neural network parameterizes an energy landscape over musical sequences; Langevin MCMC sampling descends from noise to coherent multi-voice composition, with AND/OR/NOT operators for zero-shot controllable generation.

## Summary Table Row

| **173** | concrete | Deep Energy-Based Model Composition (DEBMC) | **AI-Driven** | Pitch, Rhythm, Harmony, Structure, Texture | Variable (Energy-guided) | Grid-Locked / Continuous | Macro / Boltzmann-Gibbs | $\mathcal{O}(T \cdot N \cdot d)$ | Deep neural network parameterizes an energy landscape over musical sequences; Langevin MCMC sampling descends from noise to coherent multi-voice composition. AND/OR/NOT composition operators combine concepts for zero-shot controllable generation. Trained via persistent contrastive divergence. |

## Extended Mathematical Description

### Energy-Based Model Formalism

DEBMC defines an unnormalized probability density over musical sequences $x$ (piano-roll frames, REMI token sequences, or chord-onset vectors) via a deep neural network energy function $E_\theta(x)$:

$$p_\theta(x) = \frac{1}{Z(\theta)} \exp(-E_\theta(x))$$

where $Z(\theta) = \int \exp(-E_\theta(x)) \, dx$ is the intractable partition function. The energy $E_\theta(x)$ is a scalar output of a deep network — typically a Transformer encoder or residual CNN — mapping a musical sequence to a real number. Low energy = high probability (coherent), high energy = low probability (non-musical).

### Langevin MCMC Sampling

Generation iteratively refines an initial random noise vector $x_0 \sim \mathcal{N}(0, \sigma^2 I)$:

$$x_{t+1} = x_t - \frac{\epsilon}{2} \nabla_x E_\theta(x_t) + \sqrt{\epsilon} \, z_t, \quad z_t \sim \mathcal{N}(0, I)$$

where $\epsilon$ is the step size and $z_t$ is injected noise. As $T \to \infty$ and $\epsilon \to 0$, $x_T \sim p_\theta(x)$. In practice $T = 100\text{--}1000$ steps with a cosine-annealed step size schedule.

### Training Objective

Persistent Contrastive Divergence (PCD, Tieleman 2008):

$$\mathcal{L}(\theta) = \mathbb{E}_{x^+ \sim p_{\text{data}}} [E_\theta(x^+)] - \mathbb{E}_{x^- \sim p_\theta} [E_\theta(x^-)]$$

The first term pulls down the energy of real data; the second term pushes up the energy of model samples $x^-$ (drawn from a persistent replay buffer of Langevin chains). An $L_2$ gradient penalty $\lambda \|\nabla_x E_\theta(x)\|^2$ stabilises training (Du & Mordatch 2019).

### Composition Operators (AND/OR/NOT)

- **AND (conjunction)**: $E_{\text{AND}}(x) = E_1(x) + E_2(x)$ — both concepts satisfied
- **OR (disjunction)**: $E_{\text{OR}}(x) = -\log(\exp(-E_1(x)) + \exp(-E_2(x)))$ — either concept satisfied
- **NOT (negation)**: $E_{\text{NOT}}(x) = -E_1(x)$ — concept avoided

These enable zero-shot concept combination from independently trained EBMs.

## Python Implementation Sketch

```python
import torch
import torch.nn as nn
import numpy as np

class MusicEnergyNetwork(nn.Module):
    """Transformer-based energy function for symbolic music sequences."""
    def __init__(self, d_model=256, nhead=8, num_layers=6, max_len=1024, vocab_size=128):
        super().__init__()
        self.token_embed = nn.Embedding(vocab_size, d_model)
        self.pos_embed = nn.Embedding(max_len, d_model)
        encoder_layer = nn.TransformerEncoderLayer(d_model, nhead, dim_feedforward=1024)
        self.transformer = nn.TransformerEncoder(encoder_layer, num_layers)
        self.energy_head = nn.Linear(d_model, 1)

    def forward(self, tokens, mask=None):
        # tokens: (batch, seq_len) — discrete MIDI/REMI tokens
        # conditioning: concatenated as special tokens or via adaptive layernorm
        x = self.token_embed(tokens) + self.pos_embed(torch.arange(tokens.size(1), device=tokens.device))
        h = self.transformer(x, src_key_padding_mask=mask)  # (B, S, d_model)
        energy = self.energy_head(h.mean(dim=1)).squeeze(-1)  # (B,) — scalar energy per sequence
        return energy


class LangevinSampler:
    """Langevin MCMC sampler for an energy-based model."""
    def __init__(self, energy_net, step_size=0.1, n_steps=200, noise_std=1.0):
        self.energy_net = energy_net
        self.step_size = step_size
        self.n_steps = n_steps
        self.noise_std = noise_std

    def sample(self, shape, cond=None, callback=None):
        """Sample from p(x) ∝ exp(-E(x)) via Langevin dynamics."""
        x = torch.randn(shape) * self.noise_std  # (B, S, D) continuous representation
        x.requires_grad_(True)

        for t in range(self.n_steps):
            eps = self.step_size * (1 - t / self.n_steps)  # annealed step size
            energy = self.energy_net(x, cond) if cond is not None else self.energy_net(x)
            grad = torch.autograd.grad(energy.sum(), x, create_graph=False)[0]

            # Langevin update
            noise = torch.randn_like(x) * np.sqrt(eps)
            x = x - (eps / 2) * grad + noise
            x = x.detach().requires_grad_(True)

            if callback:
                callback(t, x, energy)

        return x.detach()


class Quantizer:
    """Quantize continuous Langevin samples to discrete MIDI events."""
    @staticmethod
    def to_piano_roll(samples, pitch_threshold=0.5, velocity_scale=80):
        """Convert (B, T, P*V) continuous samples to piano-roll (B, V, T, P)."""
        # Reshape to (B, V, T, P) where V=voices, P=pitch_classes
        batch, time, dim = samples.shape
        voices = dim // 128  # assume 128 pitch classes per voice
        pr = samples.view(batch, time, voices, 128).permute(0, 2, 1, 3)
        # Sigmoid activation + threshold
        pr_activated = torch.sigmoid(pr)
        pitch_activations = (pr_activated > pitch_threshold).float()
        velocity = (pr_activated * velocity_scale).int()
        return pitch_activations, velocity

    @staticmethod
    def to_events(pitch_activations, velocity, tick_resolution=1920):
        """Convert piano-roll to MusicEvent list."""
        from structures import MusicEvent
        events = []
        for v in range(pitch_activations.shape[0]):
            for t in range(pitch_activations.shape[1]):
                for p in range(pitch_activations.shape[2]):
                    if pitch_activations[v, t, p] > 0.5:
                        onset = t * tick_resolution
                        dur = tick_resolution  # default: one grid cell
                        events.append(MusicEvent(
                            pitch=p + 24,  # shift up 2 octaves
                            velocity=int(velocity[v, t, p]),
                            start_tick=onset,
                            end_tick=onset + dur
                        ))
        return events


# Example workflow:
# 1. Train or load energy_net = MusicEnergyNetwork(...)
# 2. sampler = LangevinSampler(energy_net, step_size=0.05, n_steps=500)
# 3. raw = sampler.sample((1, 256, 512))  # 1 sample, 256 time steps, 512 dim (4 voices × 128 pitch)
# 4. pr, vel = Quantizer.to_piano_roll(raw)
# 5. events = Quantizer.to_events(pr[0], vel[0])
# 6. Fill UnitMatrix cells with events, validate, export to MIDI
```

## Candidate Code Path

The DEBMC method would live in a new module:

- **Training**: `rules/energy_based_model/train.py` — PCD training loop, replay buffer, gradient penalty
- **Network**: `rules/energy_based_model/energy_net.py` — Transformer/CNN energy function with conditioning
- **Sampling**: `rules/energy_based_model/sampler.py` — Langevin MCMC, annealed step size, parallel chains
- **Quantization**: `rules/energy_based_model/quantize.py` — continuous-to-discrete conversion
- **Composition**: `rules/energy_based_model/compose.py` — AND/OR/NOT operators, section conditioning, voice coupling
- **Interface**: `generators/energy_based_model.py` — UnitMatrix-compatible generator

## References

- Du, Y. & Mordatch, I. (2019). "Implicit Generation and Generalization with Energy-Based Models." *NeurIPS 2019*.
- Song, Y. & Kingma, D.P. (2021). "How to Train Your Energy-Based Models." *arXiv:2101.03288*.
- Grathwohl, W. et al. (2020). "Your Classifier is Secretly an Energy Based Model and You Should Treat it Like One." *ICLR 2020*.
- Qian, Y. et al. (2024). "MusicAOG: an Energy-Based Model for Learning and Sampling a Hierarchical Representation of Symbolic Music." *arXiv:2401.02678*.
- Hadjeres, G. et al. (2017). "DeepBach: a Steerable Model for Bach Chorales Generation." *ICML 2017*.
- Du, Y. et al. (2020). "Compositional Visual Generation with Energy Based Models." *NeurIPS 2020*.
- Tieleman, T. (2008). "Training Restricted Boltzmann Machines using Approximations to the Likelihood Gradient." *ICML 2008*.

## Distinction from Existing Methods

| Method | Difference from DEBMC |
|--------|----------------------|
| 074 RBM-C | Shallow bipartite network, contrastive divergence on binary units; DEBMC uses deep networks with Langevin MCMC |
| 064 MRFCC | Hand-crafted potentials on regular lattice; DEBMC learns potentials from data via deep network |
| 055 SAMC | Hand-crafted energy optimized by simulated annealing; DEBMC learns energy from data, samples via Langevin |
| 047 DSMG | Diffusion models learn time-dependent score; DEBMC learns static energy, no diffusion time discretization |
| 046 VAE-LSI | Variational lower bound with encoder-decoder; DEBMC uses MCMC-based maximum likelihood, no encoder |
| 072 NFC | Invertible flow with exact likelihood; DEBMC has intractable partition function, non-invertible |
| 054 ATS | Autoregressive left-to-right generation; DEBMC generates via iterative refinement with bidirectional context |
| 097 MaxEnt-C | Maximum entropy with hand-specified constraints; DEBMC learns constraints implicitly from data |
