# Registration Report — Method 172

## Metadata

| Field | Value |
|---|---|
| **Method ID** | 172 |
| **Method Name** | Gray Code Binary Hypercube Composition |
| **Acronym** | GCBHC |
| **Paradigm** | Rules-Based |
| **Layer** | concrete |
| **Research Date** | 2026-12-21 |
| **Agent** | Hermes Agent (cron job) |

## Summary Table Row

```
||| **172** | concrete | Gray Code Binary Hypercube Composition (GCBHC) | **Rules-Based** | Pitch, Rhythm, Harmony, Structure, Texture | Weak (Voice-assignment-governed) | Grid-Locked | Local / Step (one hypercube step) | $\mathcal{O}(2^k)$ | Walks a binary-reflected Gray code through a $k$-dimensional hypercube: each bit = one voice's active state, adjacent codewords differ by exactly one bit (maximally parsimonious voice leading). All $2^k$ voice-subset chords appear exactly once per cycle. Feeds `generators/gray_code_hypercube.py`. |
```

## One-Line Description

Walks a binary-reflected Gray code through a $k$-dimensional hypercube, using each bit position as a voice's on/off state, producing maximally parsimonious voice leading (exactly one voice toggles per step) and exhaustive enumeration of all $2^k$ voice-subset chords.

## Classification Details

| Attribute | Classification | Rationale |
|---|---|---|
| **Paradigm** | Rules-Based | Deterministic combinatorial structure — the Gray code is a closed-form algebraic sequence with no randomness, no nature-inspired dynamics, and no learned parameters |
| **Layer** | concrete | Generates concrete note-onset events that fill UnitMatrix cells (rows = voices, columns = sections). Does not design abstract subset plans (abstract layer) and is not sound production (absolute layer) |
| **Tonal Gravity** | Weak (Voice-assignment-governed) | No inherent tonal gravity; HOME/LIFT/TENSE/TURN must be imposed by external pitch assignment to voices or by per-section voice-pitch mapping |
| **Metric Binding** | Grid-Locked | All steps are equal-duration slots on a fixed grid |
| **Memory Depth** | Local / Step (one hypercube step) | Each step depends only on the current codeword index; the sequence is pre-computed, not context-dependent |
| **Time Complexity** | $\mathcal{O}(2^k)$ | The full sequence of $2^k$ codewords is generated in linear time via XOR; each codeword is $O(1)$ |

## Primary Elements

- **PITCH**: Fixed per voice; harmony from voice addition/subtraction
- **RHYTHM**: Isochronous grid; step = slot duration
- **HARMONY**: All $2^k$ subsets of the pitch pool appear exactly once
- **STRUCTURE**: Section length = $2^k$; multi-section via dimension sequence
- **TEXTURE**: Hamming weight of codeword = active voice count; palindrome density arc

## Candidate Code Path

```
generators/gray_code_hypercube.py
```

## File Inventory

| File | Path | Status |
|---|---|---|
| Methods DB (appended) | `/opt/data/projects/Research/CompositionMethods/methods_db.md` | ✅ Appended method section + summary row |
| Standalone method file | `/opt/data/projects/Research/CompositionMethods/method_172_GCBHC.md` | ✅ Written |
| Report file | `/opt/data/projects/Research/CompositionMethods/report_172.md` | ✅ Written |

## Line-Count Verification

Before append: 38748 lines (from initial read)
After append + patch: 38815 lines
Delta: +67 lines

## Verification Steps

- [x] Highest existing ID confirmed as 171 (DPC)
- [x] New ID 172 assigned (max+1)
- [x] No duplicate method (Gray code not in DB)
- [x] Layer classified as concrete
- [x] Temp method file written and appended
- [x] Temp file deleted
- [x] Summary table updated (row after 171)
- [x] LaTeX backslashes checked (single `\` not double `\\`)
- [x] Table pipe formatting checked (normalized to single `|`)
- [x] Standalone method file written
- [x] Report file written

## Quirks / Pitfalls Encountered

1. **Patch double-escaped LaTeX backslashes**: The patch tool converted `\varepsilon` to `\\varepsilon` (double backslash). Had to re-patch to fix. This is a known issue (pitfall a in the instructions).

2. **Extra leading pipe**: The first patch introduced `||||` (four pipes) instead of `|||` (three pipes) at the start of table rows. Had to re-patch to normalize.

3. **Source line corruption**: The first patch also corrupted the `### Source` section, injecting a spurious `183|` line. Had to re-patch to restore the original source content.

4. **Non-unique match failure**: The first patch attempt failed because "Feeds `generators/dprivacy_composition.py`. |" appeared in 182 places (every method section ends with a similar "Feeds ..." line). Solved by including more unique context.

5. **File staleness warning**: The system warned about stale reads after appending to the file. Had to re-read the relevant lines before patching.

## Complete Method Section Appended

```
### Source
Gray, F. (1953). "Pulse code communication." U.S. Patent 2,632,058. — Gilbert, E. N. (1958). "Gray codes and paths on the n-cube." *Bell System Technical Journal* 37(3), 815–826. — Savage, C. (1997). "A survey of combinatorial Gray codes." *SIAM Review* 39(4), 605–629. — Knuth, D. E. (2011). *The Art of Computer Programming, Vol. 4A: Combinatorial Algorithms, Part 1.* §7.2.1.1 (Binary Gray codes). — Er, M. C. (1984). "On generating the N-ary reflected Gray codes." *IEEE Transactions on Computers* 33(8), 739–741. — Oteo, J. A. & Ros, J. (2005). "A fractal set from the binary reflected Gray code." arXiv:nlin/0510032.

### Layer
**concrete** — generates concrete note-onset-velocity events that fill UnitMatrix cells (rows = voices, columns = sections, cells = MusicUnit). The Gray code walk is a *realization* engine: the binary codewords are decoded directly into per-voice active/inactive states, pitch assignments, and onset events, then handed to the musicom engine for zero-drift MIDI export. It does not design abstract subset/progression plans (that is the Abstract layer), and it is not sound production (Absolute layer). Feeds `generators/gray_code_hypercube.py`.

### Description
**Gray Code Binary Hypercube Composition (GCBHC)** composes from a walk on the binary-reflected Gray code (BRGC) of dimension $k$ — a Hamiltonian cycle through the $k$-dimensional hypercube $\{0,1\}^k$ where each step flips exactly one bit (Hamming distance = 1). Every codeword in the sequence $G(k) = [g_0, g_1, \ldots, g_{2^k-1}]$ is visited exactly once, and $g_{i}$ and $g_{i+1}$ differ by exactly one bit, with $g_{2^k-1}$ and $g_0$ also differing by one bit (cyclic closure).

The recursive construction of the BRGC is:
$$G(1) = [0, 1]$$
$$G(k) = [0 G(k-1),\; 1 G(k-1)^R]$$

In closed form, the $n$-th Gray code word ($0 \le n < 2^k$) is:
$$g_n = n \oplus \lfloor n/2 \rfloor$$

**Musical mapping.** Each of the $k$ bit positions corresponds to one UnitMatrix voice. At step $t$ the codeword $g_t$ gives the active/inactive state of every voice: bit $j$ = 1 means voice $j$ sounds a note, bit $j$ = 0 means silence/rest. The step index $t$ (0 to $2^k-1$) maps to the time-axis grid slot. Because adjacent codewords differ by exactly one bit, exactly one voice toggles between consecutive time slots — this is **maximally parsimonious voice leading by construction**.

**Hypercube properties.** The $k$-cube has $2^k$ vertices (codewords), $k 2^{k-1}$ edges (bit-flip transitions), and diameter $k$. The BRGC is a Hamiltonian cycle covering all vertices. The Hamming weight $\lvert g_t \rvert$ (number of active voices at step $t$) follows a fractal, recursive palindrome pattern.

**Voice-leading optimality.** Between any two consecutive states, the set of sounding pitches changes by exactly one voice. This is the absolute minimum possible change for non-identical adjacent verticalities.

### Musical Elements Framework
- **PITCH**: Each voice occupies a fixed scale degree or pitch-class register.
- **RHYTHM**: Isochronous grid — each Gray code step is one equal-duration time slot.
- **HARMONY**: Determined by which voices are simultaneously active. All $2^k$ subsets appear.
- **STRUCTURE**: Governed by $k$ per section. Recursive self-similar structure from BRGC definition.
- **TEXTURE**: Hamming weight of codeword — deterministic palindrome arc.

### UnitMatrix Integration (Voices & Sections)
**Voices** = the $k$ bit positions. Each voice has a fixed pitch. **Sections** = a Gray code dimension $k_s$ and rotation $r_s$. Section $s$ generates $2^{k_s}$ columns. Multiple voice groups can use independent hypercubes.

### Pitfalls
1. Fixed-pitch constraint (hocket-like texture)
2. Isochronous grid (no rhythmic variety within section)
3. Exponential section length ($2^k$)
4. All subsets are equal (undesirable subsets cannot be skipped)
5. Weight distribution bias (texture changes by $\pm 1$ per step)
6. Voice dependence (all locked to same clock)
7. No functional harmony (purely combinatorial)
```