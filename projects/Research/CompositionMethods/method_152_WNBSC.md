# Method 152 — Wythoff Nim Beatty Sequence Composition (WNBSC)

**Layer:** concrete · **Paradigm:** Rules-Based · **Elements:** Pitch, Rhythm, Harmony, Structure, Texture
**Feeds:** `generators/beatty_sequence.py` · **Status:** documented, not yet verified

---

## 1. One-line idea

Partition the natural numbers into two complementary Beatty sequences (Rayleigh's theorem), map them to pitch onset and class, and use Wythoff's Nim cold positions as provable cadence anchors — a deterministic, aperiodic, fully partitioned compositional framework.

## 2. Mathematical foundation

### 2.1 Rayleigh's theorem (1894)

Let **r** > 1 be an irrational number and define **s** = r/(r−1). Then 1/r + 1/s = 1 and the two Beatty sequences

$$\mathcal{B}_r = \{\lfloor nr\rfloor : n = 1,2,3,\ldots\}$$
$$\mathcal{B}_s = \{\lfloor ns\rfloor : n = 1,2,3,\ldots\}$$

form a **partition of the positive integers** — every positive integer belongs to exactly one of the two sequences.

*Proof* (Beatty 1926, Uspensky 1927): For any integer m, the count of terms ≤ m in ℬ_r is ⌊m/r⌋, and in ℬ_s is ⌊m/s⌋. Since 1/r + 1/s = 1, we have ⌊m/r⌋ + ⌊m/s⌋ = m or m−1. Working through the fractional parts shows the partition is exact. ∎

### 2.2 Wythoff sequences (golden-ratio case)

Set r = φ = (1+√5)/2 ≈ 1.618, then s = φ² = (3+√5)/2 ≈ 2.618:

- **Lower Wythoff** (OEIS A000201): a_n = ⌊nφ⌋ = 1,3,4,6,8,9,11,12,14,16,17,19,21,22,24,25,27,29,30,...
- **Upper Wythoff** (OEIS A001950): b_n = ⌊nφ²⌋ = 2,5,7,10,13,15,18,20,23,26,28,31,34,36,39,41,44,47,49,...

Key identities: b_n = a_n + n (Wythoff 1907). The cold positions of Wythoff's Nim are the pairs (a_k, b_k).

### 2.3 General Beatty slope dial

Any irrational r > 1 generates a valid Beatty pair:
| r | s | Gap set | Character |
|---|---|---|---|
| φ ≈ 1.618 | φ² ≈ 2.618 | {1,2} | Golden-ratio, most balanced |
| √2 ≈ 1.414 | 2+√2 ≈ 3.414 | {1,2} | Dense lower sequence |
| e ≈ 2.718 | e/(e−1) ≈ 1.582 | {2,3} | Sparse lower, dense upper |
| π ≈ 3.142 | π/(π−1) ≈ 1.467 | {3,4} | Very sparse lower |
| 1+φ⁻¹ ≈ 1.382 | φ+1 ≈ 2.618 | {1,2} | Dense (Narayana's cow) |

### 2.4 Kimberling composite sequences

Clark Kimberling (1995–2007) defined the Wythoff composite array:
- AA_n = a(a_n), AB_n = a(b_n), BA_n = b(a_n), BB_n = b(b_n)
- These give extra voices that are fully determined by the base sequences
- Composite sequences generalize to AAA, AAB, ABA, ABB, BAA, BAB, BBA, BBB, etc.
- Every composite is itself a Beatty sequence with a rational-or-irrational slope

### 2.5 Fraenkel n-ary Beatty partitions

Fraenkel (1969, 1982) generalized to k sequences: given irrationals α_1,...,α_k with ∑ 1/α_i = 1, the sequences {⌊nα_i⌋} partition the positive integers. This gives k voices from one parameter set.

## 3. Compositional mapping

### 3.1 Timing (rhythm)

- The n-th event onset = Beatty term (in tick units, or quantized to a slot grid)
- Gaps Δ_n = term_{n+1} − term_n ∈ {⌊r⌋, ⌈r⌉} — a binary Sturmian rhythm
- For r = φ: gaps alternate 1 and 2 in the Fibonacci word pattern
- Section length: choose N_s such that term_{N_s} ≤ section_tick_budget

### 3.2 Pitch

- Pitch class = Beatty term mod m (m = 12 for chromatic, 7 for diatonic)
- Register = floor(term / m) mod register_range
- The Wythoff φ case gives a fully aperiodic, never-repeating pitch stream
- General r gives different interval vocabularies

### 3.3 Harmony (complementary dyads)

- Voice 1: ℬ_r, Voice 2: ℬ_s — the pair (term_n, term'_n) defines a dyad = harmonic cell
- Composite sequences give additional voice layers
- Cold positions (a_k, b_k) = provable cadence anchor (TURN = both sequences meet in the N-partition sense)

### 3.4 Structure (macro-form)

Each section uses a different slope r_s:
- Switch slopes at section boundaries → new density, new gap character
- The Wythoff array provides re-entry possibilities
- Per-section slope schedule = the macro-form's curve

### 3.5 Texture

- Voice count = number of coexisting Beatty-pair streams
- Co-prime slopes guarantee disjointness (Fraenkel theorem)
- Each voice has a distinct, deterministic aperiodic trajectory

## 4. Algorithm (Python sketch)

```python
import math

def beatty_sequence(r, n_terms):
    """Generate first n_terms of Beatty sequence B_r = {floor(k*r)}."""
    return [int(math.floor(k * r)) for k in range(1, n_terms + 1)]

def complementary_beatty(r, n_terms):
    """Generate both sequences of the Beatty pair (r, s)."""
    s = r / (r - 1.0)
    B_r = beatty_sequence(r, n_terms)
    B_s = beatty_sequence(s, n_terms)
    return B_r, B_s

def wythoff_cold_positions(K):
    """Generate K Wythoff Nim cold positions (a_k, b_k)."""
    phi = (1 + math.sqrt(5)) / 2.0
    a = [int(math.floor(k * phi)) for k in range(1, K + 1)]
    b = [a[k-1] + k for k in range(1, K + 1)]
    return a, b

def compose_section(r, n_events, scale_size=12, base_octave=4):
    """Fill one UnitMatrix section from a Beatty sequence."""
    B = beatty_sequence(r, n_events)
    events = []
    for idx, term in enumerate(B):
        pitch_class = term % scale_size
        octave = base_octave + (term // scale_size) % 4
        pitch = octave * 12 + pitch_class
        onset = term  # in tick units or grid slots
        duration = 1  # minimal tick; derive from gap
        events.append((onset, pitch, duration, 100))
    return events

# Example: 4-section form with different slopes
slopes = [1.618, 1.414, 2.718, 1.618]  # phi, sqrt2, e, back to phi
sections = []
for i, r in enumerate(slopes):
    section_events = compose_section(r, 32)
    sections.append(section_events)
```

## 5. References

1. Rayleigh (Lord John William Strutt). *The Theory of Sound*, Vol. I, 2nd ed., Macmillan, 1894, §124.
2. Beatty, Samuel. "Problem 3173." *American Mathematical Monthly* 33 (1926): 159. Solutions by A. Ostrowski and A. Yaglom.
3. Uspensky, J. "On a problem of Beatty." *American Mathematical Monthly* 34 (1927): 160–161.
4. Wythoff, W. A. "A modification of the game of nim." *Nieuw Archief voor Wiskunde* 7(2) (1907): 199–202.
5. Kimberling, Clark. "Complementary equations and Wythoff sequences." *Fibonacci Quarterly* 33 (1995): 25–44.
6. Fraenkel, Aviezri. "Complementary systems of integers." *American Mathematical Monthly* 84 (1969): 114–115.
7. Fraenkel, Aviezri. "Wythoff's game and Fibonacci representations." *The Fibonacci Quarterly* 20 (1982): 339–345.
8. Lothaire, M. *Algebraic Combinatorics on Words*. Cambridge University Press, 2002. (Chapter 2: Sturmian words.)
9. Allouche, Jean-Paul and Shallit, Jeffrey. *Automatic Sequences: Theory, Applications, Generalizations*. Cambridge University Press, 2003. (Chapter 9: Beatty sequences.)
10. OEIS A000201 — Lower Wythoff sequence. https://oeis.org/A000201
11. OEIS A001950 — Upper Wythoff sequence. https://oeis.org/A001950