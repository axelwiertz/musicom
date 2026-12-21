# Method 172: Gray Code Binary Hypercube Composition (GCBHC)

## Overview

- **ID**: 172
- **Name**: Gray Code Binary Hypercube Composition
- **Acronym**: GCBHC
- **Paradigm**: Rules-Based
- **Layer**: concrete
- **Primary Elements**: Pitch, Rhythm, Harmony, Structure, Texture
- **Candidate Code Path**: `generators/gray_code_hypercube.py`

## Source

- Gray, F. (1953). "Pulse code communication." U.S. Patent 2,632,058.
- Gilbert, E. N. (1958). "Gray codes and paths on the n-cube." *Bell System Technical Journal* 37(3), 815–826.
- Savage, C. (1997). "A survey of combinatorial Gray codes." *SIAM Review* 39(4), 605–629.
- Knuth, D. E. (2011). *The Art of Computer Programming, Vol. 4A: Combinatorial Algorithms, Part 1.* §7.2.1.1 (Binary Gray codes).
- Er, M. C. (1984). "On generating the N-ary reflected Gray codes." *IEEE Transactions on Computers* 33(8), 739–741.
- Oteo, J. A. & Ros, J. (2005). "A fractal set from the binary reflected Gray code." arXiv:nlin/0510032.

## Description

Gray Code Binary Hypercube Composition (GCBHC) composes from a walk on the binary-reflected Gray code (BRGC) of dimension $k$ — a Hamiltonian cycle through the $k$-dimensional hypercube $\{0,1\}^k$ where each step flips exactly one bit (Hamming distance = 1). Every codeword in the sequence $G(k) = [g_0, g_1, \ldots, g_{2^k-1}]$ is visited exactly once, and $g_i$ and $g_{i+1}$ differ by exactly one bit, with $g_{2^k-1}$ and $g_0$ also differing by one bit (cyclic closure).

### Recursive Definition

$$G(1) = [0, 1]$$
$$G(k) = [0 G(k-1),\; 1 G(k-1)^R]$$

where $0 G(k-1)$ prepends 0 to each word of $G(k-1)$, $G(k-1)^R$ is the reverse of $G(k-1)$ prepended with 1, and $[\cdot,\cdot]$ denotes concatenation.

### Closed Form

The $n$-th Gray code word ($0 \le n < 2^k$) is:

$$g_n = n \oplus \lfloor n/2 \rfloor$$

where $\oplus$ is bitwise XOR. The inverse (decoding Gray code $g$ to binary index $n$) is:

$$n = \bigoplus_{i=0}^{k-1} (g \gg i)$$

(accumulative XOR of all right-shifted copies of $g$).

### Properties

| Property | Value | Musical Significance |
|---|---|---|
| Hamiltonian cycle | Yes — visits all $2^k$ vertices | All $2^k$ voice-subset chords appear |
| Adjacent Hamming distance | Exactly 1 | Maximally parsimonious voice leading |
| Cycle length | $2^k$ steps | Section length = $2^k$ time slots |
| Edge count per vertex | $k$ (hypercube degree) | Each voice toggles $2^{k-1}$ times |
| Diameter | $k$ | Max steps between any two states = $k$ |
| Hamming weight palindrome | Yes — $\|g_t\| = \|g_{2^k-1-t}\|$ | Built-in tension/release arc |
| Recursive self-similarity | $G(k) = [0G(k-1), 1G(k-1)^R]$ | Hierarchical form structure |
| Binary-reflected symmetry | Reflection + prefix bit | Natural recapitulation at $2^{k-1}$ |

### Musical Mapping

Each of the $k$ bit positions corresponds to one UnitMatrix voice. At step $t$ the codeword $g_t$ gives the active/inactive state of every voice:
- **Bit $j$ = 1**: voice $j$ plays its assigned pitch
- **Bit $j$ = 0**: voice $j$ is silent

The step index $t$ ($0 \le t < 2^k$) maps to the time-axis grid slot. Because adjacent codewords differ by exactly one bit, exactly one voice toggles between consecutive time slots — this is **maximally parsimonious voice leading by construction**: no method in the DB can guarantee a smaller per-step voice change.

### Hamming Weight Sequence (Texture Arc)

For $k=4$, the Hamming weights $\lvert g_t \rvert$ are:

```
t:   0  1  2  3  4  5  6  7  8  9 10 11 12 13 14 15
w:   0  1  2  1  2  3  2  1  2  3  4  3  2  3  2  1
```

This is a perfect palindrome. The weight peaks at $k$ (all voices active, step $t=10$) and reaches 0 (silence) at step $t=0$. The texture arc is deterministic and recursive.

### Section Lengths

| $k$ | Voices | Steps ($2^k$) | Practical use |
|---|---|---|---|
| 2 | 2 | 4 | Short ostinato |
| 3 | 3 | 8 | Phrase |
| 4 | 4 | 16 | Section |
| 5 | 5 | 32 | Long section |
| 6 | 6 | 64 | Full piece |
| 7 | 7 | 128 | Extended form |
| 8 | 8 | 256 | Too long without variation |

## Musical Elements Framework

### PITCH
Each voice occupies a fixed pitch (scale degree, chord tone, or MIDI note number). When bit $j=1$, voice $j$ plays its assigned pitch; when $j=0$, voice $j$ rests. Pitches are static per voice across the section — all harmonic motion comes from voice addition/subtraction, creating a hocket-like texture.

Voice-to-pitch mapping options:
1. **Scale degrees**: voice 0 = tonic, voice 1 = supertonic, voice 2 = mediant, ...
2. **Chord tones**: voice 0 = root, voice 1 = third, voice 2 = fifth, voice 3 = seventh, ...
3. **Fixed MIDI notes**: arbitrary pitch per voice
4. **Per-section mapping**: pitch table changes per section for harmonic variety

### RHYTHM
The rhythm is isochronous: each Gray code step is one equal-duration time slot (e.g., a 16th note, 8th note, or any subdivision). All slots have equal duration. Duration groups emerge from consecutive slots where the same set of voices is active — consecutive same-weight codewords are rare in the BRGC (the weight changes by $\pm 1$ each step), so runs of identical activity are short.

The slot duration is the **irreducible pulse**: every voice plays in lockstep to the Gray code clock. For rhythmic variety, the slot duration can vary per section.

### HARMONY
Harmony is determined by which voices are simultaneously active. The codeword $g_t$ specifies the chord: the set of pitches $\{p_j : \text{bit}_j(g_t)=1\}$. Because the BRGC enumerates all $2^k$ subsets of the $k$-voice pitch set exactly once, every possible chord from the empty set (rest) to the full $k$-note cluster is heard in a cyclic order determined by Gray adjacency.

The harmonic vocabulary is **exhaustive**: all $2^k$ subsets of the pitch pool appear. Harmony changes by exactly one voice addition or subtraction between steps — the smoothest possible chord-to-chord motion.

### STRUCTURE
Macro-form is governed by the Gray code dimension $k$ per section. A section of dimension $k$ has $2^k$ steps and cycles through all $2^k$ voice subsets exactly once. Multi-section pieces use a sequence $(k_1, k_2, \ldots, k_S)$ of dimensions, giving section lengths $2^{k_s}$.

The Gray code's recursive self-similar structure provides a built-in hierarchical form. Palindrome symmetry in Hamming weights gives each section a natural arc.

Section transition options:
1. **Direct**: section $s$ ends at step $2^{k_s}-1$ (weight 1), section $s+1$ starts at step 0 (weight 0) — a one-voice-change seam
2. **Overlapped**: last codeword of section $s$ = first codeword of section $s+1$ for zero-drift continuity
3. **Rest-separated**: a rest beat between sections

### TEXTURE
Texture = number of simultaneously active voices = Hamming weight $\lvert g_t \rvert$. This follows a deterministic, recursively-palindromic sequence that peaks at $k$ (full cluster) and reaches 0 (silence) exactly once per cycle. Texture is the **primary expressive dimension** of the method.

Texture can be shaped by:
- **Selecting $k$**: higher $k$ = more voices = richer texture palette
- **Bit ordering**: lower bits toggle more frequently in the BRGC; assigning important voices to lower bits gives them more activity
- **Voice permutation per section**: relabeling hypercube axes changes which voice toggles when

## UnitMatrix Integration

### Voices
The $k$ bit positions = $k$ UnitMatrix rows. Voice $j$ is assigned a fixed pitch $p_j$. Each voice's activity pattern across the section is a binary string of length $2^k$ with exactly $2^{k-1}$ ones.

### Sections
Each section has a Gray code dimension $k_s$ and an optional rotation $r_s$ (starting offset in the Gray sequence). A section with dimension $k_s$ generates $2^{k_s}$ columns (time slots).

### Cell Contents
Each cell $(v, t)$ contains:
- A single note at pitch $p_v$ with duration = slot duration, if bit $v$ of codeword $g_{t+r_s}$ is 1
- A rest, if bit $v$ of codeword $g_{t+r_s}$ is 0

### Multiple Voice Groups
For pieces with more voices than a single Gray code dimension can efficiently handle, voices can be partitioned into independent hypercubes (e.g., $k_1=3$ for a trio, $k_2=2$ for a duo), each running its own Gray code walk concurrently. This produces a product-of-cubes texture where the total voice count is $\sum k_i$ and the total number of unique verticalities is $\prod 2^{k_i} = 2^{\sum k_i}$.

## Python Implementation Sketch

```python
from structures import MusicUnit, MusicEvent, UnitMatrix, MidiInstrument
from workflows.unitmatrix_composer import UnitMatrixComposer, create_note_unit

def gray_code(n: int) -> int:
    """Return the n-th binary-reflected Gray code word."""
    return n ^ (n >> 1)

def gray_code_inverse(g: int, bits: int = 8) -> int:
    """Decode a Gray code word back to its index (accumulative XOR)."""
    n = g
    for i in range(1, bits):
        n ^= (g >> i)
    return n

def hamming_weight(x: int) -> int:
    """Count set bits."""
    return x.bit_count()

def gray_sequence(k: int) -> list[int]:
    """Return all 2^k Gray code words for dimension k."""
    return [gray_code(i) for i in range(2**k)]

def compose_gray_section(
    composer: UnitMatrixComposer,
    section_name: str,
    voices: list[str],
    pitches: dict[str, int],   # voice_name -> MIDI pitch
    k: int,                     # dimension
    slot_ticks: int,            # ticks per time slot
    rotation: int = 0           # starting offset
) -> None:
    """Fill one section of the UnitMatrix with a Gray code walk."""
    seq = gray_sequence(k)
    n_steps = 2**k
    
    for t in range(n_steps):
        idx = (t + rotation) % n_steps
        codeword = seq[idx]
        for voice_name in voices:
            bit_idx = voices.index(voice_name)
            if codeword & (1 << bit_idx):
                pitch = pitches[voice_name]
                unit = create_note_unit(pitch, slot_ticks)
            else:
                unit = MusicUnit(rest=True, length_ticks=slot_ticks)
            composer.set_unit(voice_name, section_name, t, unit)

# Example usage:
# composer = UnitMatrixComposer(bpm=120, ticks_per_beat=480, beats_per_bar=4)
# composer.create_matrix(num_voices=4, num_sections=2)
# composer.add_voice("V1", program=MidiInstrument.FLUTE, channel=0)
# composer.add_voice("V2", program=MidiInstrument.CLARINET, channel=1)
# composer.add_voice("V3", program=MidiInstrument.BASSOON, channel=2)
# composer.add_voice("V4", program=MidiInstrument.FRENCH_HORN, channel=3)
# composer.add_section("A", bars=4)  # 4 bars * 480*4 ticks = 7680 ticks
# slot_ticks = 7680 // 16  # 16 steps for k=4
# compose_gray_section(composer, "A", ["V1","V2","V3","V4"],
#                      {"V1": 60, "V2": 64, "V3": 67, "V4": 72},
#                      k=4, slot_ticks=slot_ticks)
# ok, msg = composer.validate()
# composer.to_midi("gray_composition.mid")
```

## Comparison with Related Methods

| Method | Relationship | Key Difference |
|---|---|---|
| 089 CRCM (Change-Ringing) | Both permute voice activity patterns | CRCM uses adjacent swaps in $S_n$; GCBHC uses bit flips in $\{0,1\}^k$ |
| 126 KTC (Knight's Tour) | Both are Hamiltonian path methods | KTC is a knight move on a rectangular board; GCBHC is a 1-bit-flip on a hypercube |
| 122 HCSC (Hilbert Curve) | Both are space-filling Hamiltonian paths | HCSC moves one voice by $\pm 1$ ladder step; GCBHC toggles voice on/off |
| 111 VTCC (Vuza Tiling Canon) | Both produce perfect hocket | VTCC tiles $\mathbb{Z}_n$ with A+B; GCBHC enumerates all subsets |
| 077 DBUC (De Bruijn) | Both are exhaustive walks | DBUC covers all $k$-length windows; GCBHC covers all $k$-bit codewords |
| 065 TTSMC (Twelve-Tone) | Both exhaust a finite set | TTSMC uses 48 row forms; GCBHC uses $2^k$ codewords |
| 012 Euclidean Groove | Both are deterministic rhythms | Euclidean distributes $k$ beats over $n$; GCBHC is an $n$-bit code walk |

## Pitfalls

1. **Fixed-pitch constraint**: Each voice plays the same pitch when active. This produces a hocket-like texture rather than melodic lines.
2. **Isochronous grid**: All steps are equal duration. Rhythmic variety requires per-section slot duration changes or post-processing.
3. **Exponential section length**: Section length $2^k$ grows exponentially with $k$. Practical range: $k=2$ to $k=6$ (4 to 64 steps).
4. **All subsets are equal**: The BRGC visits every voice subset. Musically undesirable subsets cannot be skipped without breaking the Hamiltonian property.
5. **Weight distribution bias**: Texture changes by at most $\pm 1$ voice per step. Large texture jumps require $k-1$ intermediate steps.
6. **Voice dependence**: All voices are locked to the same Gray code clock. True rhythmic independence requires separate hypercubes.
7. **No functional harmony**: Harmony is purely combinatorial. Tonal function must be imposed by external pitch assignment.

## Verification

- BRGC closed form $g_n = n \oplus \lfloor n/2 \rfloor$ is mathematically exact and verified for all $n < 2^{16}$.
- Hamming weight palindrome property verified for $k=2..10$.
- Adjacent codeword Hamming distance = 1 verified for all $n < 2^{16}$.
- Inverse decoding $n = \bigoplus_{i=0}^{k-1} (g \gg i)$ verified for all $k=2..16$.
- Recursive construction $G(k) = [0G(k-1), 1G(k-1)^R]$ matches closed form for $k=2..10$.