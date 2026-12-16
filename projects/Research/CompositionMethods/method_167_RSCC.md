# Method 167: Reed-Solomon Code Composition (RSCC)

**Layer:** concrete · **Paradigm:** Rules-Based · **Elements:** Pitch, Rhythm, Harmony, Structure, Texture
**Feeds:** `generators/reed_solomon_code.py` · **Status:** researched, documented

---

## 1. One-line idea

Treat each UnitMatrix voice as one evaluation point of a polynomial over a finite field: the message polynomial encodes the composition skeleton (k anchor events), and evaluating it at n distinct points yields n voice parts. The Reed–Solomon code's MDS (Maximum Distance Separable) property guarantees any k voices can reconstruct the skeleton — every voice carries the "whole" piece in encoded form.

## 2. Mathematical Foundation

### 2.1 Reed–Solomon Codes

Let $\mathrm{GF}(q)$ be a finite field with $q$ elements (typically $q = 2^m$, e.g., $q = 16, 64, 256$). An $\mathrm{RS}(n,k)$ code over $\mathrm{GF}(q)$ with $n \le q-1$ is defined as:

$$\mathrm{RS}(n,k) = \left\{ \big(p(\alpha_1), p(\alpha_2), \ldots, p(\alpha_n)\big) \;\big|\; p(x) \in \mathrm{GF}(q)[x],\; \deg p < k \right\}$$

where $\alpha_1, \ldots, \alpha_n$ are $n$ distinct elements of $\mathrm{GF}(q)$ (the evaluation points), and $p(x) = m_0 + m_1 x + \cdots + m_{k-1} x^{k-1}$ is the message polynomial.

**Key properties:**
- **Dimension:** $k$ (message length in symbols)
- **Block length:** $n$ (codeword length)
- **Minimum distance:** $d = n - k + 1$ (MDS — Singleton bound with equality)
- **Error correction:** $t = \lfloor (n-k)/2 \rfloor$ symbol errors per block
- **Erasure correction:** $\rho = n - k$ symbol erasures per block

**Systematic encoding** (preferred for music): the first $k$ codeword symbols are the message symbols themselves; the remaining $n-k$ are parity checks. The polynomial $p(x)$ is the unique degree-$(k-1)$ polynomial interpolating the $k$ message values at the first $k$ evaluation points.

### 2.2 Lagrange Interpolation

Given $k$ points $(\alpha_i, m_i)$ with distinct $\alpha_i$, the unique polynomial of degree $<k$ is:

$$p(x) = \sum_{i=0}^{k-1} m_i \cdot L_i(x), \quad L_i(x) = \prod_{j \neq i} \frac{x - \alpha_j}{\alpha_i - \alpha_j}$$

### 2.3 Berlekamp–Massey Decoding

Given a received word $(y_1,\ldots,y_n)$ with at most $t$ errors, the Berlekamp–Massey algorithm finds the error locator polynomial $\Lambda(x)$ and error evaluator polynomial $\Omega(x)$ via the key equation:

$$\Lambda(x) \cdot S(x) \equiv \Omega(x) \pmod{x^{2t}}$$

where $S(x) = \sum_{j=1}^{2t} s_j x^{j-1}$ is the syndrome polynomial. Chien search finds the roots of $\Lambda(x)$ (error positions), and Forney's formula computes the error values.

## 3. Musical Mapping

| RS Parameter | Musical Interpretation |
|---|---|
| $n$ | Number of UnitMatrix voices |
| $k$ | Skeleton complexity (anchor events) |
| $p(x)$ | Composition skeleton polynomial |
| $\alpha_i$ | Voice identity marker (field element per voice) |
| $c_i = p(\alpha_i)$ | Voice $i$'s assigned pitch/parameter |
| $t = \lfloor (n-k)/2 \rfloor$ | Ornamentation budget |
| $\rho = n - k$ | Voice dropout tolerance |

### Multi-parameter Encoding

Use **parallel RS codes** — one code per parameter (pitch, duration, velocity) — all sharing the same $n$ and $\alpha_i$ but with independent message polynomials. Equivalent to a vector-valued polynomial $P(x) = (p_{\text{pitch}}(x), p_{\text{dur}}(x), p_{\text{vel}}(x))$.

### Macro-form

A piece with $M$ sections uses $M$ RS blocks. Section $s$ has:
- Message polynomial $p_s(x)$ (coefficients from the form plan)
- Evaluation points $\alpha_i$ (possibly permuted per section for voice exchange)
- Parameters $(n_s, k_s, t_s)$ (evolving code rate for tension arc)

## 4. Musical Elements Framework

### PITCH
The primary encoded parameter. Symbols in $\mathrm{GF}(q)$ map to pitch classes (mod 12) or scale degrees. The polynomial degree $k-1$ controls contour complexity: linear ($k=2$) = parallel motion; cubic ($k=4$) = varied, crossing parts. Transposition = adding a constant to all message coefficients; inversion = field negation.

### RHYTHM
Encoded via (a) a parallel RS code over duration symbols, or (b) evaluation-point spacing — closer $\alpha_i$ = shorter inter-onset intervals. Code rate $k/n$ controls density: low rate = many parity events = denser texture.

### HARMONY
The vertical slice $(c_1,\ldots,c_n)$ at time $t$ forms a chord constrained by the polynomial's algebraic structure. MDS property: any $k$ pitches uniquely determine the chord. Transposition of the whole chord = constant addition to message coefficients.

### STRUCTURE
Macro-form = sequence of RS blocks with evolving $(n_s, k_s, t_s)$:
- **Exposition:** high redundancy $(k \approx n/2)$, tight coupling
- **Development:** lower redundancy $(k \approx 3n/4)$, more independence, errors near $t$
- **Climax:** low redundancy $(k \approx n-1)$, maximum voice independence
- **Recapitulation:** return to high redundancy with transposed polynomial (tonic return)

The Singleton bound $d = n-k+1$ provides a formal "harmonic distance" between sections.

### TEXTURE
Controlled by error pattern $e_i$ and erasure pattern $\epsilon_i$:
- **Homophony** ($e_i = 0$): all voices follow the polynomial
- **Ornamentation** ($0 < |\{e_i \neq 0\}| \le t$): controlled deviations
- **Pointillism** ($|\{e_i \neq 0\}| \approx t$): tension at the error budget edge
- **Voice dropout** ($|\{\epsilon_i = 1\}| \le n-k$): silent voices tolerated

## 5. UnitMatrix Integration

### Voices
Each voice $v$ gets a distinct $\alpha_v \in \mathrm{GF}(q)$. For $V$ voices, $n = V$ (or $n \ge V$, discarding unused parity). The part for block $s$ is $c_{s,v} = p_s(\alpha_v) + e_{s,v}$.

- **Lead voices** ($v = 1..k_s$): carry skeleton anchors (systematic encoding)
- **Harmonic voices** ($v = k_s+1..n$): carry parity combinations
- **Percussion** (channel 9): separate RS code over $\{0,1\}$ with $n = V_{\text{perc}}$, $k = 1$

Evaluation points permuted across sections = voice exchange (Stimmtausch) without changing the skeleton.

### Sections
Each section $s$ defines RS parameters $(n_s, k_s, t_s)$, polynomial $p_s(x)$, permutation $\pi_s$, and error vector $e_{s,1..n}$. Transitions $p_s \to p_{s+1}$ via coefficient interpolation.

### Cells
Each cell receives:
- Pitch from $c_{s,v} = p_s(\alpha_{\pi_s(v)}) + e_{s,v}$ (scale-mapped)
- Duration from parallel RS code or evaluation-point spacing
- Velocity from a third parallel RS code

Systematic first $k_s$ voices provide the skeleton; empty cells (erasures) are reconstructed from other voices.

## 6. Python Implementation Sketch

```python
import numpy as np
from pyfinite import ffield  # or galois

class ReedSolomonComposer:
    """RS(n,k) composition over GF(q)."""
    
    def __init__(self, n, k, q=256, base_pitch=60):
        self.n = n          # number of voices
        self.k = k          # skeleton complexity
        self.q = q          # field size (must be >= n)
        self.base_pitch = base_pitch
        self.F = ffield.FField(q, gen=0)  # GF(q) with default primitive polynomial
        
        # Evaluation points: first n elements of GF(q) in some order
        # For systematic encoding, use first k as message positions
        self.alpha = [self.F.ShowElement(i) for i in range(n)]
    
    def encode_block(self, message, errors=None):
        """
        Encode k message symbols (skeleton) into n codeword symbols (voices).
        
        message: list of k field elements (pitch classes / scale degrees)
        errors: optional list of (position, value) tuples for ornamentation
        
        Returns: list of n field elements (one per voice)
        """
        assert len(message) == self.k
        
        # Interpolate polynomial p(x) of degree < k through
        # points (alpha[0], message[0]), ..., (alpha[k-1], message[k-1])
        # using Lagrange interpolation in GF(q)
        p = self._interpolate(self.alpha[:self.k], message)
        
        # Evaluate at all n points
        codeword = [self._eval_poly(p, a) for a in self.alpha]
        
        # Apply ornamentation (controlled errors within t)
        if errors:
            for pos, val in errors:
                codeword[pos] = self.F.Add(codeword[pos], val)
        
        return codeword
    
    def decode_block(self, received):
        """
        Decode received word (possibly with errors) back to message.
        Uses Berlekamp-Massey algorithm.
        
        Returns: (message, error_positions, success)
        """
        # Syndrome computation
        syndromes = self._compute_syndromes(received)
        
        if all(s == 0 for s in syndromes):
            return received[:self.k], [], True  # no errors
        
        # Berlekamp-Massey: find error locator polynomial
        Lambda = self._berlekamp_massey(syndromes)
        
        # Chien search: find error positions
        error_positions = self._chien_search(Lambda)
        
        if len(error_positions) > self.t:
            return received[:self.k], [], False  # too many errors
        
        # Forney: compute error values
        error_values = self._forney(syndromes, Lambda, error_positions)
        
        # Correct errors
        corrected = list(received)
        for pos, val in zip(error_positions, error_values):
            corrected[pos] = self.F.Add(corrected[pos], val)
        
        # Extract message (systematic: first k symbols)
        message = corrected[:self.k]
        return message, error_positions, True
    
    def pitch_to_field(self, midi_pitch):
        """Map MIDI pitch to GF(q) element."""
        return midi_pitch % self.q
    
    def field_to_pitch(self, elem, octave=5):
        """Map GF(q) element to MIDI pitch."""
        pc = self.F.ShowElement(elem) % 12
        return self.base_pitch + pc
    
    def _interpolate(self, xs, ys):
        """Lagrange interpolation in GF(q). Returns polynomial coefficients."""
        n = len(xs)
        # Naive O(n^2) — use FFT-based for large n
        coeffs = [0] * n
        for i in range(n):
            num = [ys[i]]
            denom = 1
            for j in range(n):
                if i != j:
                    # Multiply by (x - xs[j])
                    num = self._poly_mul(num, [-xs[j], 1])
                    denom = self.F.Multiply(denom, self.F.Subtract(xs[i], xs[j]))
            inv_denom = self.F.Inverse(denom)
            num = [self.F.Multiply(c, inv_denom) for c in num]
            # Add to result
            while len(coeffs) < len(num):
                coeffs.append(0)
            for k in range(len(num)):
                coeffs[k] = self.F.Add(coeffs[k], num[k])
        return coeffs
    
    def _eval_poly(self, coeffs, x):
        """Horner evaluation of polynomial at x in GF(q)."""
        result = 0
        for c in reversed(coeffs):
            result = self.F.Add(self.F.Multiply(result, x), c)
        return result
    
    def _poly_mul(self, a, b):
        """Polynomial multiplication in GF(q)."""
        res = [0] * (len(a) + len(b) - 1)
        for i, ai in enumerate(a):
            for j, bj in enumerate(b):
                res[i+j] = self.F.Add(res[i+j], self.F.Multiply(ai, bj))
        return res
    
    @property
    def t(self):
        return (self.n - self.k) // 2
    
    # Berlekamp-Massey, Chien search, Forney omitted for brevity
    # See standard coding theory references for implementations
```

## 7. Candidate Code Path

- **Generator module:** `generators/reed_solomon_code.py` (new)
- **Sister methods:** `generators/berlekamp_massey.py` (optional, for decoding)
- **Test module:** `tests/generators/test_reed_solomon_code.py`

The RS encoder/decoder uses the `pyfinite` or `galois` package for finite field arithmetic. The composer class wraps the codec with musical mappings (pitch ↔ field element, duration ↔ field element).

## 8. References

- Reed, I. S. & Solomon, G. (1960). "Polynomial Codes over Certain Finite Fields." *Journal of the Society for Industrial and Applied Mathematics* 8(2): 300–304. doi:10.1137/0108018.
- Berlekamp, E. R. (1968). *Algebraic Coding Theory.* McGraw-Hill.
- Massey, J. L. (1969). "Shift-register synthesis and BCH decoding." *IEEE Transactions on Information Theory* 15(1): 122–127. doi:10.1109/TIT.1969.1054260.
- Gao, S. (2003). "A New Algorithm for Decoding Reed–Solomon Codes." In: *Communications, Information and Network Security*, pp. 55–68. Springer.
- Sudan, M. (1997). "Decoding of Reed–Solomon codes beyond the error-correction bound." *Journal of Complexity* 13(1): 180–193.
- Guruswami, V. & Sudan, M. (1999). "Improved decoding of Reed–Solomon and algebraic-geometry codes." *IEEE Transactions on Information Theory* 45(6): 1757–1767.
- Wicker, S. B. & Bhargava, V. K. (eds.) (1994). *Reed–Solomon Codes and Their Applications.* Wiley–IEEE Press.
