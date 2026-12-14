# Method 165: Riemann Zeta Zero Composition (RZFC)

## Paradigm
**Rules-Based** — the Riemann zeta zeros are a fixed deterministic mathematical sequence (like the Collatz orbits in 136 CHC or the Thue-Morse sequence in 076 PTM-ASC). The zeros are precomputed or looked up from public tables; generation is a deterministic mapping from mathematical data to musical parameters.

## Layer
**concrete** — zero heights $t_n$ and zeta-function magnitudes map directly to pitch, onset, velocity, and chord events filling UnitMatrix cells. Feeds `generators/riemann_zeta_zeros.py`.

## Mathematical Foundation

### The Riemann Zeta Function

$$\zeta(s) = \sum_{n=1}^{\infty} \frac{1}{n^s} \quad (\Re(s) > 1)$$

Analytically continued to the whole complex plane except $s=1$ (simple pole). The functional equation:

$$\zeta(s) = 2^s \pi^{s-1} \sin\left(\frac{\pi s}{2}\right) \Gamma(1-s) \zeta(1-s)$$

### Non-Trivial Zeros

All known non-trivial zeros lie on the critical line $\Re(s) = 1/2$. First heights:

$$t_1 \approx 14.134725, \quad t_2 \approx 21.022040, \quad t_3 \approx 25.010858,$$
$$t_4 \approx 30.424876, \quad t_5 \approx 32.935062, \quad t_6 \approx 37.586178,$$
$$t_7 \approx 40.918719, \quad t_8 \approx 43.327073, \quad t_9 \approx 48.005150,$$
$$t_{10} \approx 49.773832, \quad t_{100} \approx 236.524229, \quad t_{1000} \approx 1419.422482$$

Zero density: $N(T) \sim \frac{T}{2\pi} \log\frac{T}{2\pi e}$ (Riemann–von Mangoldt formula).

### Gram Points

Gram points $g_n$ satisfy $\vartheta(g_n) = n\pi$ where:

$$\vartheta(t) = \Im\log\Gamma\left(\frac14 + \frac{it}{2}\right) - \frac{t}{2}\log\pi$$

At Gram points, the Hardy Z-function $Z(t) = e^{i\vartheta(t)}\zeta(1/2 + it)$ is real. Gram's law: there is usually exactly one zero between consecutive Gram points.

### Zeta-Peak EDOs

The function $|\zeta(1/2 + 2\pi i t / \log 2)|$ peaks at EDO sizes that best approximate just intonation:

$$5, 12, 19, 22, 31, 41, 53, 72, 99, 171, 270, 342, 612, 1170, 1854, \ldots$$

### Explicit Formula (von Mangoldt)

$$\psi(x) = x - \sum_{\rho} \frac{x^\rho}{\rho} - \log 2\pi - \frac12 \log(1 - x^{-2})$$

Fourier dual:

$$\sum_{\rho} e^{i\rho t} \sim -\sum_{p} \frac{\log p}{p^{1/2}} \left(e^{it\log p} + e^{-it\log p}\right)$$

### GUE Spacing Distribution (Montgomery–Odlyzko Law)

Normalized zero spacings $\delta_n = (t_{n+1} - t_n) \cdot \frac{\log(t_n/2\pi)}{2\pi}$ follow:

$$P(s) \approx \frac{32}{\pi^2} s^2 e^{-4s^2/\pi} \quad (\text{GUE Wigner surmise})$$

Mean = 1, variance $\approx 0.088$. Level repulsion: $P(s) \to 0$ as $s \to 0$.

## Musical Mappings

### Pitch Mapping
$$p_n = \left(\{t_n / E\} \cdot E\right) \bmod E, \quad \text{register} = \left\lfloor \frac{t_n}{12} \right\rfloor$$
where $E$ is the per-section EDO size (zeta-peak EDOs recommended), and $\{\cdot\}$ denotes fractional part.

### Rhythm Mapping
$$\text{IOI}_n = \tau_s \cdot \delta_n$$
where $\delta_n$ is the normalized zero spacing and $\tau_s$ is the per-section tempo scaling factor.

### Harmony Mapping
Per-section prime limit $L_s$ selects the harmonic vocabulary:
- $L_s = 5$: 5-limit just triads (major/minor)
- $L_s = 7$: septimal chords (harmonic 7th, 7-limit tetrads)
- $L_s = 11$: undecimal chords
- $L_s = 13$: tridecimal chords

The explicit formula's spectral peaks at $\log p$ provide the chord-family structure.

### Structure Mapping
Macro-form = sequence of zero-index bands $[a_s, b_s]$ each with parameters $(E_s, L_s, \tau_s)$.

## Python Implementation Sketch

```python
"""
Riemann Zeta Zero Composition (RZFC) — generator module.
Feeds into UnitMatrixComposer as a generator/ method.

Usage:
    from generators.riemann_zeta_zeros import RZFCGenerator
    gen = RZFCGenerator(zero_table_path="data/riemann_zeros_first_100k.txt")
    gen.set_section_params(edo=53, prime_limit=5, tempo_scale=120)
    units = gen.generate(voice=0, num_events=64)
"""

import numpy as np
from typing import List, Tuple, Optional
from structures import MusicUnit, MusicEvent


class RZFCGenerator:
    """Generates musical events from Riemann zeta zeros."""

    ZETA_PEAK_EDOS = [5, 12, 19, 22, 31, 41, 53, 72, 99, 171, 270, 342, 612]

    def __init__(self, zero_table_path: str):
        """
        Load precomputed zero heights t_n from a text file (one per line).
        Public sources: Odlyzko tables, LMFDB, or precompute via mpmath.
        """
        self.zeros: List[float] = []
        with open(zero_table_path) as f:
            for line in f:
                line = line.strip()
                if line and not line.startswith("#"):
                    self.zeros.append(float(line))
        self.zeros = np.array(self.zeros)
        # Precompute normalized spacings
        n = np.arange(1, len(self.zeros) + 1, dtype=float)
        self.delta = np.diff(self.zeros) * np.log(self.zeros[:-1] / (2 * np.pi)) / (2 * np.pi)

    def set_section_params(
        self,
        edo: int = 12,
        prime_limit: int = 5,
        tempo_scale: float = 120.0,
        zero_start: int = 0,
        zero_end: Optional[int] = None,
    ):
        """Configure per-section parameters."""
        assert edo in self.ZETA_PEAK_EDOS or edo <= 12, (
            f"EDO {edo} not in zeta-peak list; consider using one of {self.ZETA_PEAK_EDOS}"
        )
        self.edo = edo
        self.prime_limit = prime_limit
        self.tempo_scale = tempo_scale
        self.zero_start = zero_start
        self.zero_end = zero_end if zero_end else len(self.zeros)

    def pitch_from_zero(self, t: float) -> Tuple[int, int]:
        """Map zero height to (pitch_class, register)."""
        pc = int(round((t % self.edo))) % self.edo
        reg = int(np.floor(t / 12.0))
        return pc, reg

    def ioi_from_delta(self, delta: float) -> int:
        """Map normalized spacing to inter-onset interval in ticks."""
        # At 120 BPM, 480 ticks/beat: 1 second = 960 ticks
        ticks_per_sec = self.tempo_scale * 480 / 60
        ioi_sec = delta * 0.5  # scale factor; delta ~ 1 on average
        return max(1, int(round(ioi_sec * ticks_per_sec)))

    def generate_voice(
        self,
        voice_index: int = 0,
        num_voices: int = 1,
        num_events: Optional[int] = None,
    ) -> List[MusicEvent]:
        """
        Generate events for one voice from interleaved zeros.
        Voice v takes zeros at indices v, v+num_voices, v+2*num_voices, ...
        """
        indices = np.arange(
            self.zero_start + voice_index,
            min(self.zero_end, len(self.zeros)),
            num_voices,
        )
        if num_events:
            indices = indices[:num_events]

        events = []
        tick = 0
        for i, idx in enumerate(indices):
            t = self.zeros[idx]
            pc, reg = self.pitch_from_zero(t)
            midi_pitch = 60 + pc + 12 * reg

            # Get IOI from normalized spacing (or fallback)
            if idx < len(self.delta):
                ioi = self.ioi_from_delta(self.delta[idx])
            else:
                ioi = self.ioi_from_delta(1.0)

            duration = max(1, int(ioi * 0.8))  # 80% of IOI
            velocity = int(round(64 + 32 * np.sin(t)))  # sinusoidal velocity modulation

            events.append(MusicEvent(
                pitch=midi_pitch,
                volume=velocity,
                start_tick=tick,
                end_tick=tick + duration,
            ))
            tick += ioi

        return events

    def harmonic_spectrum(self, limit: int) -> List[float]:
        """
        Compute the explicit-formula prime-power spectrum up to a given prime limit.
        Returns spectral peak frequencies (log p) for primes p <= limit.
        """
        from sympy import primerange, log
        return [float(log(p)) for p in primerange(2, limit + 1)]

    def section_tension_profile(self, zero_start: int, zero_end: int) -> np.ndarray:
        """
        Compute tension from zero spacing statistics over a band.
        Lower spacing variance = more stable (HOME); higher = more chaotic (TENSE).
        """
        deltas = self.delta[zero_start:zero_end]
        return np.cumsum((deltas - 1.0) ** 2)
```

### Precomputed Zero Tables
For compositional use, the first $10^5$ zeros are sufficient. Sources:
- Odlyzko Tables: https://www-users.cse.umn.edu/~odlyzko/zeta_tables/
- LMFDB: https://www.lmfdb.org/L/RI/ (Riemann zeta zeros database)
- Compute via mpmath: `mpmath.zetazero(n)` for the first $10^4$ zeros

## References

- Collins, N. (2019). "Sonification of the Riemann Zeta Function." *Proc. 25th ICAD*. doi:10.21785/icad2019.003.
- Edwards, H. M. (1974). *Riemann's Zeta Function*. Academic Press.
- Odlyzko, A. M. (1987). "On the distribution of spacings between zeros of the zeta function." *Mathematics of Computation* 48(177), 273–308.
- Berry, M. V. & Shukla, P. (2013). "Hearing random matrices and random waves." *New Journal of Physics* 15, 013026.
- Buch, P. (2005). "Favored Cardinalities of Scales." Unpublished.
- Montgomery, H. L. (1973). "The pair correlation of zeros of the zeta function." *Proc. Symp. Pure Math.* 24, 181–193.
- Platt, D. J. & Trudgian, T. S. (2021). "The Riemann hypothesis is true up to $3\cdot 10^{12}$." *Bull. London Math. Soc.* 53(3), 792–797.