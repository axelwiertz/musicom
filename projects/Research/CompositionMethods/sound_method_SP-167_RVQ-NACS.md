# Residual Vector Quantization Neural Audio Codec Synthesis (RVQ-NACS)

**SP-ID:** SP-167
**Layer:** absolute (Sound Production — Synthesis Engines / Neural Audio Generation)
**Candidate code path:** `sound/synthesis/rvq_codec.py`

---

## Overview

RVQ-NACS (Residual Vector Quantization Neural Audio Codec Synthesis) generates raw audio waveforms by compressing a reference audio signal into discrete tokens via a learned encoder + Residual Vector Quantizer (RVQ), then reconstructing via a learned decoder (reconstruction mode) or generating new tokens with a language model (generative mode). This is the architecture behind Google SoundStream, Meta EnCodec, AudioLM, and MusicGen — the dominant neural audio paradigm of 2021–present.

---

## Architecture

### 1. Encoder (SEANet / ConvNeXt-style)

Input waveform $x \in \mathbb{R}^T$ passes through $B$ convolutional encoder blocks:

```
x → Conv1D(S=2, K=7) → ELU → ResidualUnit(conv-ELU-conv) → ... → z ∈ ℝ^{S×D}
```

Channel progression: 32 → 64 → 128 → 256 → 512 (SoundStream/EnCodec default).  
Total stride $M = \prod S_i$ (typically 320 for 24 kHz → $S = 75$ frames/s).  
Latent dimension $D$: 128 (EnCodec) or 256 (SoundStream).

### 2. Residual Vector Quantizer (RVQ)

**Algorithm (SoundStream Alg. 1, Zeghidour 2021):**

```
Input: z ∈ ℝ^{S×D}
z_0 = z
for q = 1 ... N_q:
    ĉ_q = argmin_{c ∈ C_q} ‖z_{q-1} − c‖₂   # nearest codebook vector
    r_q = z_{q-1} − ĉ_q                       # residual
    z_q = r_q                                 # pass to next stage
    store index i_q = index(ĉ_q)
Output: ẑ = Σ_{q=1}^{N_q} ĉ_q = z − r_{N_q}
```

**Codebook:** $N = 2^{r/N_q}$ entries per codebook, $D$-dimensional.  
Example: $N_q=8$, $r=80$ bits/frame → $N=1024$ per codebook.

**Training:** Exponential Moving Average (EMA) codebook update + codebook reset (replace unused vectors with random batch samples). Straight-through gradient estimator for backprop through the argmin.

**Bitrate:** $R = (f_s / M) \cdot N_q \cdot \log_2 N$ bps.  
Single model trained with random $n_q \sim U[1, N_q]$ supports bitrate scalability at inference.

### 3. Decoder

Mirror of encoder: $B$ transposed-convolution decoder blocks with ELU + residual units.  
Output: $\hat{x} = D(\tilde{z}) \in \mathbb{R}^T$ (1-channel waveform).

### 4. Loss Functions

Total loss:
$$\mathcal{L} = \lambda_t \mathcal{L}_t + \lambda_s \mathcal{L}_s + \lambda_g \mathcal{L}_g + \lambda_f \mathcal{L}_f + \lambda_c \mathcal{L}_c$$

| Loss | Expression | Weight |
|---|---|---|
| Time L1 | $\mathcal{L}_t = \|x - \hat{x}\|_1$ | $\lambda_t=1$ |
| Multi-scale STFT | $\mathcal{L}_s = \sum_m (\frac{\|S_m(x)-S_m(\hat{x})\|_F}{\|S_m(x)\|_F} + \frac{\|\log S_m(x)-\log S_m(\hat{x})\|_1}{N_m})$ | $\lambda_s=1$ |
| Adversarial (LS-GAN) | $\mathcal{L}_g = \mathbb{E}[(\text{Dis}(\hat{x}) - 1)^2]$ | $\lambda_g=1$ |
| Feature matching | $\mathcal{L}_f = \sum_l \frac{\|\text{Dis}_l(x)-\text{Dis}_l(\hat{x})\|_1}{\mathbb{E}[\|\text{Dis}_l(x)\|_1]}$ | $\lambda_f=1$ |
| Commitment | $\mathcal{L}_c = \sum_q \|z_{q-1} - \text{sg}[\hat{z}_q]\|_2^2$ | $\lambda_c=1$ |

Discriminator: multi-scale STFT discriminator (SoundStream) or multi-period discriminator (EnCodec HiFi-GAN).

### 5. Generative Token Modeling (MusicGen / AudioLM)

A causal transformer with cross-attention (text/chroma conditioning) models:
$$P(\text{token}_t \mid \text{token}_{<t}, \text{condition})$$

**MusicGen** (Copet 2023): 300M or 1.5B parameter transformer. RVQ tokens flattened via delay-pattern (parallel codebook prediction with staggered start) or flat sequence. Sampling: top-$k$ ($k=250$), top-$p$ ($p=0.95$), temperature $T=0.3$–$1.0$.

**AudioLM** (Borsos 2022): hierarchical coarse-to-fine generation — semantic tokens first (w2v-BERT), then acoustic tokens (SoundStream RVQ), stage by stage.

---

## Python/NumPy Implementation Sketch

```python
import numpy as np
from typing import Optional

class RVQCodec:
    """
    Inference-only wrapper for pre-trained neural audio codec.
    Uses encodec or audiocraft Python packages as backend.
    """
    
    def __init__(self, model_name: str = "facebook/encodec_24khz",
                 bitrate: float = 6.0,  # kbps
                 device: str = "cpu"):
        self.bitrate = bitrate
        self.device = device
        self.model = self._load_model(model_name)
        
    def _load_model(self, name: str):
        """Load pre-trained EnCodec or SoundStream model."""
        from encodec import EncodecModel
        model = EncodecModel.encodec_model_24khz()
        model.set_target_bandwidth(self.bitrate)
        model.eval()
        return model
    
    def encode(self, waveform: np.ndarray, sample_rate: int = 24000):
        """
        Encode waveform to RVQ token indices.
        
        Args:
            waveform: shape (C, T) float32 numpy array
            sample_rate: Hz
        
        Returns:
            tokens: shape (N_q, T_frame) int array of codebook indices
        """
        import torch
        with torch.no_grad():
            wav_t = torch.from_numpy(waveform).unsqueeze(0)  # (1, C, T)
            if hasattr(self.model, 'encoder'):
                # EnCodec path
                encoded = self.model.encoder(wav_t)
                tokens = self.model.quantizer.encode(encoded)
            else:
                # Generic path
                tokens = self.model.encode(wav_t)
        return tokens.cpu().numpy()
    
    def decode(self, tokens: np.ndarray) -> np.ndarray:
        """
        Decode RVQ token indices back to waveform.
        
        Args:
            tokens: shape (N_q, T_frame) int array
        
        Returns:
            waveform: shape (C, T) float32 array
        """
        import torch
        with torch.no_grad():
            tok_t = torch.from_numpy(tokens)
            waveform = self.model.decode(tok_t)
        return waveform.cpu().numpy()
    
    def generate(self, prompt: Optional[str] = None,
                 chroma: Optional[np.ndarray] = None,
                 duration_sec: float = 5.0,
                 seed: int = 42) -> np.ndarray:
        """
        Generate audio from text prompt or chroma conditioning.
        Requires MusicGen-style generative model.
        """
        try:
            from audiocraft.models import MusicGen
            mg = MusicGen.get_pretrained('facebook/musicgen-medium')
            mg.set_generation_params(duration=duration_sec)
            if prompt:
                wav = mg.generate([prompt])
            elif chroma is not None:
                wav = mg.generate_with_chroma(chroma)
            else:
                wav = mg.generate_unconditional(1)
            return wav.cpu().numpy()
        except ImportError:
            raise RuntimeError(
                "Generative mode requires audiocraft package: "
                "pip install audiocraft"
            )


# UnitMatrix integration
def rvq_process_stem(stem_wav: np.ndarray, bitrate: float = 6.0,
                     sample_rate: int = 24000) -> np.ndarray:
    """
    Process a rendered UnitMatrix stem through RVQ codec.
    Encode → quantize → decode for neural timbre transfer.
    """
    codec = RVQCodec(bitrate=bitrate)
    tokens = codec.encode(stem_wav, sample_rate)
    return codec.decode(tokens)


def rvq_generate_section(prompt: str, duration: float = 5.0,
                          seed: int = 42) -> np.ndarray:
    """
    Generate a section from text prompt using MusicGen-style model.
    """
    codec = RVQCodec()
    return codec.generate(prompt=prompt, duration_sec=duration, seed=seed)
```

---

## References

1. Zeghidour, N., et al. (2021). "SoundStream: An End-to-End Neural Audio Codec." *arXiv:2107.03312*.
2. Défossez, A., et al. (2022). "High Fidelity Neural Audio Compression." *arXiv:2210.13438* (EnCodec).
3. Borsos, Z., et al. (2022). "AudioLM: A Language Modeling Approach to Audio Generation." *arXiv:2209.03143*.
4. Copet, J., et al. (2023). "Simple and Controllable Music Generation." *arXiv:2306.05284* (MusicGen).
5. Kumar, R., et al. (2023). "High-Fidelity Audio Compression with Improved RVQGAN." *arXiv:2306.06546* (Descript).
6. Gray, R. M. (1984). "Vector Quantization." *IEEE ASSP Magazine*, 1(2), 4–29.
7. Juang, B. H., & Gray, A. H. (1982). "Multiple stage vector quantization for speech coding." *ICASSP*.
8. Van Den Oord, A., et al. (2017). "Neural Discrete Representation Learning." *NeurIPS* (VQ-VAE).
9. Kong, J., et al. (2020). "HiFi-GAN: Generative Adversarial Networks for Efficient and High Fidelity Speech Synthesis." *NeurIPS*.