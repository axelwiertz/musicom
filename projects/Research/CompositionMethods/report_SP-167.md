# Report: SP-167 — Residual Vector Quantization Neural Audio Codec Synthesis (RVQ-NACS)

## Metadata

| Field | Value |
|---|---|
| **Method ID** | SP-167 |
| **Method Name** | Residual Vector Quantization Neural Audio Codec Synthesis (RVQ-NACS) |
| **Acronym** | RVQ-NACS |
| **Layer** | absolute (Sound Production — Synthesis Engines / Neural Audio Generation) |
| **Previous max ID** | SP-166 |
| **Next free ID** | SP-168 |
| **Candidate code path** | `sound/synthesis/rvq_codec.py` |
| **Standalone file** | `sound_method_SP-167_RVQ-NACS.md` |
| **DB line count (before)** | 37636 |
| **DB line count (after)** | 37716 |
| **Delta** | +80 lines (2 summary table + 78 detailed section) |

## Summary Table Row (exact)

```
| **SP-167** | Residual Vector Quantization Neural Audio Codec Synthesis (RVQ-NACS) | **Synthesis Engines** | Neural Codec / Generative Audio Tokens | Generates audio via learned encoder→RVQ→decoder pipeline (SoundStream/EnCodec). Coarse RVQ layers encode pitch/harmony; fine layers encode texture/transients. Generative mode uses causal transformer over token sequence (MusicGen/AudioLM). Bitrate-scalable (1.5–24 kbps), parallel decode, text/chroma conditioning. $\mathcal{O}(N \cdot N_q \cdot H \cdot d)$ per token generation; $\mathcal{O}(L)$ decoder inference. Candidate: `sound/synthesis/rvq_codec.py`. |
```

## Detailed Section Text Appended

The following was appended to `methods_db.md` under the "Sound Production Methods Framework" section:

### Source
Zeghidour et al., "SoundStream: An End-to-End Neural Audio Codec" (2021, Google Research); Défossez et al., "High Fidelity Neural Audio Compression" (2022, Meta AI / EnCodec); Borsos et al., "AudioLM: A Language Modeling Approach to Audio Generation" (2022, Google); Copet et al., "Simple and Controllable Music Generation" (2023, Meta / MusicGen). Foundational RVQ literature: Gray (1984) vector quantization; Juang & Gray (1982) multi-stage VQ.

### Layer
absolute — Sound Production (Synthesis Engines / Neural Audio Generation). Candidate code path: `sound/synthesis/rvq_codec.py`.

### Description
Generates raw audio waveforms by first compressing a reference audio signal into a sequence of discrete tokens via a learned encoder and a cascaded Residual Vector Quantizer (RVQ), then either (a) reconstructing the waveform from those tokens via a learned decoder, or (b) generating new tokens with an autoregressive or diffusion language model over the token sequence and decoding. RVQ breaks the quantization into $N_q$ stages: the first vector quantizer (VQ) assigns the nearest codebook vector to the encoder embedding; each subsequent VQ quantizes the residual error of all previous stages. The $N_q$ codebook indices per frame form a hierarchical token representation — coarse layers carry pitch/timbre, fine layers carry noise/transients — enabling bitrate scalability and generative modeling. The encoder/decoder are convolutional neural networks (SEANet residual blocks, strided/transposed convolutions, ELU activations) trained end-to-end with reconstruction (L1 time-domain + multi-scale STFT spectral convergence + log-magnitude L1), adversarial (multi-scale STFT discriminator or multi-period discriminator), and commitment losses. For generative use, the discrete RVQ token sequence is modeled by a causal transformer (MusicGen: 300M/1.5B params, cross-attended to text/chroma conditioning) or by a hierarchical autoregressive model (AudioLM: coarse-to-fine token generation). Decoding is parallel ($\mathcal{O}(1)$ in tokens per frame, $\mathcal{O}(L)$ total for $L$ waveform samples) after the token sequence is complete.

### Technical Mechanics

**Encoder architecture (SEANet, SoundStream/EnCodec).** Input waveform $x \in \mathbb{R}^T$ is passed through $B$ convolutional encoder blocks. Each block: 1D convolution (stride $S=2$ or 4, kernel $K=7$, causal padding), ELU activation, residual unit (conv-ELU-conv with skip connection). Channel dimensions: $C_0 \to C_1 \to \dots \to C_B$ (typically 32→64→128→256→512). The encoder output is $z = E(x) \in \mathbb{R}^{S \times D}$ where $S = T / \prod S_i$ is the frame count (e.g., $T=24000$, total stride $M=320 \to S=75$ frames/s) and $D$ is the latent dimension (typically 128 or 256).

**Residual Vector Quantizer (RVQ).** Algorithm (SoundStream Alg. 1): given $z \in \mathbb{R}^{S \times D}$, for $q = 1 \dots N_q$: (1) nearest codebook lookup, (2) residual, (3) pass residual, (4) store index. Final quantized embedding $\tilde{z} = \sum \hat{z}_q$. Codebook size $N = 2^{r/N_q}$. Training with EMA + codebook reset.

**Decoder.** Mirror of encoder with transposed convolutions.

**Loss functions.** Multi-objective: time L1 + multi-scale STFT + LS-GAN adversarial + feature matching + VQ commitment.

**Generative token modeling.** Causal transformer (MusicGen) or hierarchical (AudioLM).

### Musical Elements Framework

| Element | Application |
|---|---|
| **PITCH** | Coarse RVQ layers ($q=1,2$) carry f0/pitch; generative model produces pitch from conditioning. |
| **RHYTHM** | Frame-level tokens (75 fps) encode temporal structure; generative model learns onset patterns. |
| **HARMONY** | Chroma conditioning directly controls chord progressions in generative mode. |
| **STRUCTURE** | Macro-form from autoregressive token sequence; section-conditioning via prompt tokens. |
| **TEXTURE** | Fine RVQ layers ($q \ge 3$) encode noise/transients/detail — the texture layer. |

### UnitMatrix Integration

- **Per-voice codec**: independent neural timbre transfer per voice.
- **Bitrate as texture parameter**: per-section $n_q$ mapped to TENSE/HOME zones.
- **Generative fill**: empty sections filled by token model conditioned on chroma/melody.
- **Cross-voice coupling**: multi-channel encoder for joint spectral processing.

### Pitfalls
1. Pre-trained model required (no zero-shot from scratch).
2. Frame-level latency ($M/f_s \approx 13.3$ ms at 24 kHz).
3. Bitrate-quality cliff below ~1.5 kbps (speech) / ~3 kbps (music).
4. Phase discontinuities at frame boundaries.
5. Text prompt engineering required for generative mode.
6. Non-deterministic generative mode without seed.
7. GPU beneficial for transformer inference (1.5B model).
8. Metallic/filtered output at very low bitrates.

## Technical Mechanics Summary

| Component | Details |
|---|---|
| **Encoder** | SEANet CNN: stride-2/4 convs, ELU, residual units, $C \in [32,512]$, total stride $M=320$ |
| **Quantizer** | RVQ: $N_q$ cascaded VQ layers, codebook $N=1024$ each, EMA training + codebook reset |
| **Decoder** | Mirror encoder: transposed convs, same channel progression |
| **Loss** | $\mathcal{L} = \lambda_t \mathcal{L}_t + \lambda_s \mathcal{L}_s + \lambda_g \mathcal{L}_g + \lambda_f \mathcal{L}_f + \lambda_c \mathcal{L}_c$ |
| **Bitrate** | $R = (f_s/M) \cdot N_q \cdot \log_2 N$ bps (1.5–24 kbps) |
| **Generative** | Causal transformer, cross-attention to text/chroma, top-$k$/top-$p$ sampling |
| **Complexity** | $\mathcal{O}(L)$ decode, $\mathcal{O}(N \cdot N_q \cdot H \cdot d)$ per token generation |

## Quirks and Pitfalls Hit

1. **Patch pipe-count normalization**: The initial patch to add the summary table row introduced extra leading `|` characters on the separator lines (`||||` → `|||||`), requiring two subsequent fixup patches. Root cause: the `old_string` included separator lines that had trailing `|` characters that the fuzzy matcher didn't handle correctly. Fixed by targeted single-line patches with `cat -A` verification.

2. **Concatenated section header**: The `write_file` + `cat >>` append workflow appended the temp file's content without a preceding newline because the original `methods_db.md` ended with a `|` separator line (no trailing content). The section header `# Residual Vector Quantization...` landed directly after `...lost.` on the last line of the preceding MTC section. Fixed with a `patch` inserting `\n\n` between the two sections.

3. **Line count discrepancy**: `read_file` tool reported different line contents than `cat -A`/`nl` due to display artifacts in the line-numbered output — the pipe character `|` was sometimes duplicated in the display column. Verified true content with `nl -ba file | sed -n 'N,Np' | cat -A`.

4. **LaTeX escaping**: The `$\mathcal{O}$` macros need double backslashes in the markdown file (`$\\mathcal{O}$`) for proper LaTeX rendering. The original database uses double backslashes, which was preserved.

## Verification

- `grep -n 'SP-167' methods_db.md` → 2 matches (summary row line 405 + detailed section at line 37638)
- `wc -l` before: 37636, after: 37716 (+80 lines)
- Standalone file: `sound_method_SP-167_RVQ-NACS.md` (8,621 bytes)
- Summary table row matches column format: Method ID | Method Name | Layer | Target Output | Description
- No duplicate SP-167 found in existing files