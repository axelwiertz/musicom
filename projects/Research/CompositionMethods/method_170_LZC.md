# Method 170: Lempel-Ziv Composition (LZC)

**Paradigm**: Stochastic
**Layer**: concrete
**Acronym**: LZC
**Next Free ID**: 171

---

## Source

- Ziv, J. & Lempel, A. (1978). "Compression of Individual Sequences via Variable-Rate Coding." *IEEE Transactions on Information Theory* 24(5): 530–536. doi:10.1109/TIT.1978.1055934.
- Lempel, A. & Ziv, J. (1976). "On the Complexity of Finite Sequences." *IEEE Transactions on Information Theory* 22(1): 75–81. doi:10.1109/TIT.1976.1055501.
- Welch, T. A. (1984). "A Technique for High-Performance Data Compression." *IEEE Computer* 17(6): 8–19. doi:10.1109/MC.1984.1659158.
- Dubnov, S. & Assayag, G. (2002). "Universal Prediction Applied to Stylistic Music Generation." In *Mathematics and Music*, Springer, pp. 147–158.
- Mishan, N. & Zamir, R. (2025). "Copying Versus Randomization in Lempel-Ziv Music Synthesis." arXiv:2609.11353.
- Ding, C. et al. (2025). "LzMidi: Compression-Based Symbolic Music Generation." *2025 IEEE ISIT*, pp. 1–6. doi:10.1109/ISIT63088.2025.11195229.
- Langdon, G. G. (1983). "A Note on the Ziv-Lempel Model for Compressing Individual Sequences." *IEEE Transactions on Information Theory* 29(2): 284–287.

---

## Description

**Lempel-Ziv Composition (LZC)** applies the LZ78 incremental parsing algorithm to music generation. The LZ dictionary encodes recurring patterns (motifs, figures, gestures) as variable-length phrases. Generation traverses the dictionary tree with controllable copy-vs-randomization balance: follow existing paths (repetition/development) or branch to new symbols (variation/innovation).

### LZ78 Parsing

Given sequence $X = x_1 x_2 \ldots x_N$ over alphabet $\Sigma$:
1. Start with empty dictionary $D = \{\epsilon\}$.
2. Parse incrementally: extend current match while the concatenation exists in $D$; when it doesn't, add the new phrase $(index, x_t)$ and reset.

The result is a **prefix tree** where each node = a phrase, with depth = phrase length, frequency = times seen, children = possible continuations.

### Generation

1. **Seed**: Start at root. Choose initial symbol (weighted by frequency).
2. **Traverse**: At each node:
   - **Copy** (prob $p_{\text{copy}}$): Follow child weighted by frequency.
   - **Novel** (prob $1-p_{\text{copy}}$): Create new child with novel symbol.
3. **Terminate** at depth $D_{\max}$ or random phrase end (prob $p_{\text{end}}$).
4. **Reset** to root for next phrase.

### Copy-Randomization Balance

- **High $p_{\text{copy}}$, high $D_{\max}$**: Long verbatim excerpts → plagiarism risk.
- **Low $p_{\text{copy}}$, low $D_{\max}$**: Random fragments → no style coherence.
- **Critical**: Moderate $p_{\text{copy}} \approx 0.7-0.85$, $D_{\max} \approx 4-8$.

---

## Musical Elements Framework

| Element | Application |
|---|---|
| **PITCH** | Interval alphabet (delta-MIDI). LZ tree captures interval patterns. Small alphabet → stepwise; large → leaping. |
| **RHYTHM** | Duration alphabet. LZ tree captures rhythmic patterns (dotted, syncopated). Combined pitch-duration for joint motifs. |
| **HARMONY** | Scale-degree or chord-quality alphabet. LZ tree learns chord progression patterns. |
| **STRUCTURE** | LZ tree hierarchy = macro-form: depth-1 = cells, depth-2 = sub-phrases, deeper = passages. Section = phrase boundary. |
| **TEXTURE** | Multi-voice via independent LZ trees (one per voice). Coupling via shared seed + harmonic constraint layer. |

---

## UnitMatrix Integration

**Voices (rows).** Each voice has its own LZ tree trained on voice-appropriate data. Coupling via shared seed and harmonic constraint layer.

**Sections (columns).** Each section = one or more LZ phrases. Section ends at target phrase count or target duration.

**Cells (MusicUnit).** Each cell = one LZ phrase traversal → sequence of MusicEvents(pitch, onset, duration, velocity).

---

## Pitfalls

1. **Over-copying**: $p_{\text{copy}} > 0.85$ with large $D_{\max}$ reproduces verbatim excerpts. Use plagiarism detection.
2. **Under-copying**: $p_{\text{copy}} < 0.5$ produces random sequences. Keep $p_{\text{copy}} \ge 0.5$.
3. **Alphabet sparsity**: Compound alphabets (pitch+duration) are very sparse. Use separate trees.
4. **Distinction from 002 Markov**: Markov = fixed-order transitions. LZ = variable-length phrases (adaptive memory).
5. **Distinction from 054 ATS**: ATS = neural transformer (GPU). LZ = deterministic tree (CPU).
6. **Corpus dependency**: LZ faithfully captures corpus statistics — good and bad.
7. **Interval drift**: Accumulated delta-intervals drift outside range. Use periodic pitch correction.
8. **No explicit harmony**: Pair with harmonic constraint layer for multi-voice.

---

## Code Path

`generators/lempel_ziv.py`