# Research Report — Method 170: Lempel-Ziv Composition (LZC)

## Summary

| Field | Value |
|---|---|
| **Method ID** | 170 |
| **Acronym** | LZC |
| **Full Name** | Lempel-Ziv Composition |
| **Paradigm** | Stochastic |
| **Layer** | concrete |
| **Next Free ID** | 171 |

## One-Line Description

Applies LZ78 incremental parsing to music: builds a prefix tree of recurring interval/duration/chord patterns from a corpus, then generates by traversing the tree with controllable copy-vs-randomization balance.

## Summary Table Row

```
||| **170** | concrete | Lempel-Ziv Composition (LZC) | **Stochastic** | Pitch, Rhythm, Harmony, Structure, Texture | Moderate (Corpus-learned: HOME = high-frequency LZ phrase (common motif/scale fragment); LIFT = tree branch extension (phrase continuation); TENSE = novel branch creation (new motif at low copy probability); TURN = phrase-boundary reset to root (return to corpus baseline)) | Grid-Locked / Continuous (generated durations quantized to tick grid; LZ reset points = continuous-time phrase boundaries) | Macro / LZ Tree (full dictionary of variable-length phrases; memory of ALL seen patterns, not fixed-order Markov) | $\mathcal{O}(N)$ tree building, $\mathcal{O}(G)$ generation ($N$ = training length, $G$ = generated symbols) | Applies LZ78 incremental parsing to music: builds a prefix tree of recurring interval/duration/chord patterns from a corpus, then generates by traversing the tree with controllable copy-vs-randomization balance. Copy probability $p_{\text{copy}}$ and max phrase depth $D_{\max}$ control the repetition-novelty trade-off. Feeds `generators/lempel_ziv.py`. |
```

## Line Count

| Metric | Value |
|---|---|
| Before append | 37,896 lines |
| After append | 38,395 lines |
| Delta | +499 lines |
| Method section length | ~498 lines |
| Summary table row | +1 line |

## File Paths

| File | Path |
|---|---|
| **Methods DB** | `/opt/data/projects/Research/CompositionMethods/methods_db.md` |
| **Standalone method** | `/opt/data/projects/Research/CompositionMethods/method_170_LZC.md` |
| **Report** | `/opt/data/projects/Research/CompositionMethods/report_170.md` |

## Candidate Code Path

`generators/lempel_ziv.py` — under the musicom generators/ directory.

## Classification Details

### Paradigm: Stochastic
The LZ tree is built deterministically from training data, but generation involves random choices: which child to follow (weighted by frequency), whether to copy or create novel, when to end a phrase, which novel symbol to create. These stochastic choices make the output non-deterministic (unless seeded).

### Layer: concrete
Generates concrete MIDI events (pitch intervals accumulated to absolute pitches, durations quantized to ticks). Output directly fills UnitMatrix cells with MusicEvents. Feeds `generators/lempel_ziv.py`.

### Distinction from Existing Methods

| Method | Distinction |
|---|---|
| **002 Markov** | Markov = fixed-order transition probabilities (memory of n previous states). LZ = variable-length phrases (memory of ALL seen patterns via dictionary). Markov generates symbol-by-symbol; LZ generates phrase-by-phrase. |
| **003 Genetic** | Genetic = evolutionary (mutation/crossover over population). LZ = dictionary traversal (no population, no fitness function). |
| **054 ATS (Autoregressive Transformer)** | ATS = neural transformer (learned attention, GPU training). LZ = deterministic tree with frequency counts (CPU, no training). |
| **082 RBNCC (Random Boolean Network)** | RBNCC = attractor cycles of random Boolean functions. LZ = prefix tree from data. RBNCC's dynamics are emergent; LZ's are dictionary-based. |
| **096 DTWC (Dynamic Time Warping)** | DTW = optimal alignment between two sequences. LZ = dictionary of patterns from one corpus. |
| **097 MaxEnt-C** | MaxEnt = maximum entropy over pairwise constraints. LZ = compression-based pattern dictionary. |
| **169 MDGC (Musical Dice Game)** | MDGC = pre-composed table, selection from variants. LZ = learned dictionary, traversal with extension. MDGC has fixed cells; LZ has growing dictionary. |

## Quirks and Pitfalls

1. **First-attempt duplicate (RMT-C).** My first attempt was Random Matrix Theory Composition, but method 120 (RMTC) already covers it. Had to undo and restart.
2. **File cleanup.** After undoing the duplicate, I had to clean up orphaned standalone files and restore the methods_db.md to its original state (37896 lines).
3. **Copy-randomization balance is the critical dial.** The method is trivial without this: pure copy produces plagiarism; pure random produces noise. The balance is the creative insight.
4. **No explicit harmony.** LZC learns sequential patterns only. For multi-voice composition, it MUST be paired with a harmonic constraint layer.
5. **Corpus dependency is extreme.** The LZ tree is a lossless encoding of the training corpus. A bad corpus → bad output. A tiny corpus → sparse tree → mostly random generation. A large, varied corpus → rich tree → good style imitation.