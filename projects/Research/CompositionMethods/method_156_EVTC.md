# Extreme Value Theory Composition (EVTC) — Method 156

## Overview
**Extreme Value Theory Composition (EVTC)** applies the Fisher–Tippett–Gnedenko theorem (1928) and the Pickands–Balkema–de Haan theorem (1974/1975) — the twin pillars of extreme value theory — to the systematic generation of musical climaxes, rare events, and dramatic contrasts. Musical climaxes (highest note, loudest passage, most dissonant chord, densest texture) are extreme events in a time series and obey rigorous limiting distributions.

- **Paradigm**: Stochastic
- **Layer**: concrete
- **Line count delta**: +110 lines (34,243 → 34,353)
- **Standalone file**: `method_156_EVTC.md`
- **Report file**: `report_156.md`
- **Candidate code path**: `generators/extreme_value_theory.py`
- **Next free ID**: 157

## Summary table row
```
|| **156** | concrete | Extreme Value Theory Composition (EVTC) | **Stochastic** | Pitch, Rhythm, Harmony, Structure, Texture | Strong (GEV-return-level-guided: HOME = low-return-period baseline; LIFT = Fréchet heavy-tail explosive climax; TENSE = high return-level / GPD threshold exceedance; TURN = block-maxima return to baseline) | Grid-Locked / Continuous (block maxima over tick-quantized slots; continuous POT exceedances) | Meso / Block-Maxima Window | O(N) per block, O(B*N) total | Applies Fisher–Tippett–Gnedenko and Pickands–Balkema–de Haan extreme value theorems to generate musical climaxes. GEV shape parameter ξ (Gumbel/Fréchet/Weibull) selects climax character; return-level plot = form diagram; POT Poisson process places accent events; extremal dependence χ_{vw} couples voice climaxes. Feeds generators/extreme_value_theory.py. |
```

## Extended Mathematical Background

### Fisher–Tippett–Gnedenko Theorem (Block Maxima)
Let $X_1, X_2, \ldots, X_n$ be i.i.d. random variables with distribution $F$. Define $M_n = \max\{X_1, \ldots, X_n\}$. If there exist sequences $a_n > 0$, $b_n$ such that:

$$P\left(\frac{M_n - b_n}{a_n} \leq z\right) \to G(z) \quad \text{as } n \to \infty$$

for a non-degenerate distribution $G$, then $G$ belongs to the **Generalized Extreme Value (GEV)** family:

$$G(z) = \exp\left\{-\left[1 + \xi\left(\frac{z - \mu}{\sigma}\right)\right]^{-1/\xi}\right\}$$

where $\mu \in \mathbb{R}$ (location), $\sigma > 0$ (scale), $\xi \in \mathbb{R}$ (shape). The three sub-families:

| $\xi$ | Name | Tail | Density support |
|---|---|---|---|
| $\xi \to 0$ | Gumbel | $\exp(-e^{-(z-\mu)/\sigma})$ | $(-\infty, \infty)$ |
| $\xi > 0$ | Fréchet | $\sigma/\xi \cdot (z/\sigma)^{-1-1/\xi}$ | $z > \mu - \sigma/\xi$ |
| $\xi < 0$ | Weibull | $(-\xi/\sigma)((\mu-z)/\sigma)^{-1+1/\xi}$ | $z < \mu - \sigma/\xi$ |

### Pickands–Balkema–de Haan Theorem (Peaks Over Threshold)
For a sufficiently high threshold $u$, the conditional distribution of exceedances $Y = X - u$ converges to the **Generalized Pareto Distribution (GPD)**:

$$H(y) = 1 - \left(1 + \frac{\xi y}{\tilde{\sigma}}\right)^{-1/\xi}$$

for $y > 0$ and $1 + \xi y/\tilde{\sigma} > 0$, where $\tilde{\sigma} = \sigma + \xi(u - \mu)$.

The threshold exceedances form a **Poisson process** in time with intensity $\lambda = n_u / n$ where $n_u$ is the number of exceedances.

### Return Levels
The $m$-observation return level $z_m$ is the value exceeded once every $m$ blocks:

$$z_m = \mu - \frac{\sigma}{\xi}\left[1 - (-\log(1 - 1/m))^{-\xi}\right] \quad (\xi \neq 0)$$
$$z_m = \mu - \sigma\log(-\log(1 - 1/m)) \quad (\xi = 0)$$

### Extremal Dependence
For bivariate extremes $(M_v, M_w)$, the **extremal dependence measure**:

$$\chi = \lim_{p \to 1} P(F_v(M_v) > p \mid F_w(M_w) > p)$$

$\chi = 1$ = perfect dependence (voices climax together), $\chi = 0$ = asymptotic independence (voices never climax together). The **extremal coefficient** $\theta = \lim_{p\to1} P(\max(F_v, F_w) \leq p) / (1-p)$ gives the effective number of independent variables at extremes ($1 \leq \theta \leq 2$).

## Python Implementation Sketch

```python
"""
generators/extreme_value_theory.py

Extreme Value Theory Composition (EVTC) — Method 156
Applies GEV block-maxima and GPD peaks-over-threshold to generate musical climaxes.
"""

import numpy as np
from scipy import stats
from typing import List, Tuple, Optional, Dict

from structures import MusicUnit, MusicEvent, MidiInstrument
from workflows.unitmatrix_composer import UnitMatrixComposer, create_note_unit


def gev_sample(mu: float, sigma: float, xi: float, size: int = 1) -> np.ndarray:
    """Sample from the Generalized Extreme Value distribution.
    
    Parameters:
        mu: location (typical climax value)
        sigma: scale (climax variability)
        xi: shape (Gumbel=0, Frechet>0, Weibull<0)
    
    Returns:
        Array of sampled maxima
    """
    return stats.genextreme.rvs(c=xi, loc=mu, scale=sigma, size=size)


def gpd_sample(threshold: float, sigma_tilde: float, xi: float, 
               size: int = 1) -> np.ndarray:
    """Sample from the Generalized Pareto Distribution (exceedances).
    
    Parameters:
        threshold: u (base level)
        sigma_tilde: GPD scale parameter
        xi: GPD shape (same as GEV shape)
    
    Returns:
        Array of exceedance magnitudes (not including threshold)
    """
    return stats.genpareto.rvs(c=xi, scale=sigma_tilde, size=size)


def return_level(m: int, mu: float, sigma: float, xi: float) -> float:
    """Compute the m-block return level.
    
    The value expected to be exceeded once every m blocks.
    """
    if abs(xi) < 1e-10:
        return mu - sigma * np.log(-np.log(1.0 - 1.0/m))
    else:
        return mu - (sigma/xi) * (1.0 - (-np.log(1.0 - 1.0/m))**(-xi))


class ExtremeValueProfile:
    """Per-voice, per-section EVT parameter set."""
    
    def __init__(self, mu: float, sigma: float, xi: float, 
                 threshold: float, sigma_tilde: float,
                 poisson_rate: float, block_size: int):
        self.mu = mu
        self.sigma = sigma
        self.xi = xi
        self.threshold = threshold
        self.sigma_tilde = sigma_tilde
        self.poisson_rate = poisson_rate
        self.block_size = block_size
    
    def sample_block_max(self) -> float:
        """Sample the block maximum (climax value) for this block."""
        return gev_sample(self.mu, self.sigma, self.xi)[0]
    
    def sample_exceedances(self, section_length: int) -> List[float]:
        """Sample POT exceedance events over a section.
        
        Returns list of exceedance magnitudes (one per Poisson event).
        """
        n_events = np.random.poisson(self.poisson_rate * section_length)
        if n_events == 0:
            return []
        return list(gpd_sample(self.threshold, self.sigma_tilde, 
                               self.xi, size=n_events))
    
    def return_level(self, m: int) -> float:
        return return_level(m, self.mu, self.sigma, self.xi)


class EVTComposer:
    """Main EVTC orchestrator.
    
    Generates UnitMatrix cells from GEV block-maxima and GPD 
    threshold-exceedance schedules.
    """
    
    def __init__(self, bpm: int = 120, ticks_per_beat: int = 480, 
                 beats_per_bar: int = 4):
        self.bpm = bpm
        self.tpb = ticks_per_beat
        self.bpb = beats_per_bar
        self.bar_ticks = ticks_per_beat * beats_per_bar
        
        # Per-voice, per-section EVT profiles
        self.voice_profiles: Dict[str, List[ExtremeValueProfile]] = {}
        self.extremal_dependence: Dict[Tuple[str, str], float] = {}
    
    def add_voice(self, name: str, profiles: List[ExtremeValueProfile]):
        """Add a voice with its per-section EVT profiles."""
        self.voice_profiles[name] = profiles
    
    def set_extremal_dependence(self, v1: str, v2: str, chi: float):
        """Set extremal dependence between two voices.
        
        chi = 1: voices climax together (tutti)
        chi = 0: voices never climax together (antiphonal)
        """
        self.extremal_dependence[(v1, v2)] = chi
        self.extremal_dependence[(v2, v1)] = chi
    
    def generate_climax_schedule(self, n_sections: int) -> Dict[str, List[float]]:
        """Generate block-maxima (climax values) for all voices and sections.
        
        Returns {voice_name: [climax_value_per_section]}
        """
        schedule = {}
        for vname, profiles in self.voice_profiles.items():
            schedule[vname] = [p.sample_block_max() for p in profiles[:n_sections]]
        
        # Enforce extremal dependence via rejection sampling
        for (v1, v2), chi in self.extremal_dependence.items():
            sched_v1 = np.array(schedule[v1])
            sched_v2 = np.array(schedule[v2])
            
            # Compute empirical extremal dependence
            # (rank-based: are both in top 25% at the same time?)
            q1 = np.percentile(sched_v1, 75)
            q2 = np.percentile(sched_v2, 75)
            both_extreme = (sched_v1 > q1) & (sched_v2 > q2)
            emp_chi = both_extreme.mean()
            
            # If empirical chi doesn't match target, resample
            max_attempts = 100
            attempt = 0
            while abs(emp_chi - chi) > 0.15 and attempt < max_attempts:
                # Resample only the extreme positions
                for s in range(n_sections):
                    if both_extreme[s]:
                        # Resample this section for one voice
                        new_max = self.voice_profiles[v1][s].sample_block_max()
                        sched_v1[s] = new_max
                
                both_extreme = (sched_v1 > q1) & (sched_v2 > q2)
                emp_chi = both_extreme.mean()
                attempt += 1
        
        return schedule
    
    def fill_unitmatrix(self, composer: UnitMatrixComposer, 
                        climax_schedule: Dict[str, List[float]],
                        base_pitch: int = 60, pitch_range: int = 48):
        """Fill a UnitMatrixComposer with EVTC-generated events.
        
        Args:
            composer: A UnitMatrixComposer with voices and sections defined
            climax_schedule: {voice: [climax_per_section]}
            base_pitch: MIDI pitch offset
            pitch_range: MIDI pitch range (default 48 = 4 octaves)
        """
        for vname, profiles in self.voice_profiles.items():
            for s_idx, profile in enumerate(profiles):
                climax = climax_schedule[vname][s_idx]
                
                # Map climax value to MIDI pitch
                # Normalize climax to [0, 1] then scale to pitch range
                norm_climax = (climax - profile.mu) / (profile.sigma * 3)
                norm_climax = np.clip(norm_climax, 0, 1)
                midi_pitch = int(base_pitch + norm_climax * pitch_range)
                
                # Create the climax note (longer duration for emphasis)
                bar_ticks = self.bar_ticks
                climax_dur = bar_ticks * 2  # half note as climax
                
                try:
                    composer.fill_voice_section(
                        vname, f"S{s_idx}", 
                        create_note_unit(midi_pitch, climax_dur)
                    )
                except (ValueError, KeyError):
                    pass  # Section may not exist with that name


# Example usage
if __name__ == "__main__":
    # 3 voices × 4 sections
    evtc = EVTComposer(bpm=120)
    
    # Gumbel (smooth) profile for lead voice
    lead_profiles = [
        ExtremeValueProfile(mu=72, sigma=4, xi=0.0, threshold=78, 
                           sigma_tilde=2, poisson_rate=0.1, block_size=4),
        ExtremeValueProfile(mu=76, sigma=5, xi=0.0, threshold=82,
                           sigma_tilde=2, poisson_rate=0.15, block_size=4),
        ExtremeValueProfile(mu=84, sigma=6, xi=0.0, threshold=88,
                           sigma_tilde=3, poisson_rate=0.2, block_size=4),
        ExtremeValueProfile(mu=74, sigma=4, xi=0.0, threshold=80,
                           sigma_tilde=2, poisson_rate=0.1, block_size=4),
    ]
    
    # Frechet (explosive) profile for bass
    bass_profiles = [
        ExtremeValueProfile(mu=40, sigma=3, xi=0.3, threshold=45,
                           sigma_tilde=2, poisson_rate=0.05, block_size=4),
        ExtremeValueProfile(mu=42, sigma=4, xi=0.3, threshold=48,
                           sigma_tilde=2, poisson_rate=0.08, block_size=4),
        ExtremeValueProfile(mu=48, sigma=5, xi=0.3, threshold=52,
                           sigma_tilde=3, poisson_rate=0.1, block_size=4),
        ExtremeValueProfile(mu=38, sigma=3, xi=0.3, threshold=44,
                           sigma_tilde=2, poisson_rate=0.05, block_size=4),
    ]
    
    evtc.add_voice("Lead", lead_profiles)
    evtc.add_voice("Bass", bass_profiles)
    evtc.set_extremal_dependence("Lead", "Bass", 0.5)  # moderate coupling
    
    schedule = evtc.generate_climax_schedule(4)
    
    composer = UnitMatrixComposer(bpm=120)
    composer.create_matrix(num_voices=2, num_sections=4)
    composer.add_voice("Lead", program=MidiInstrument.FLUTE, channel=0)
    composer.add_voice("Bass", program=MidiInstrument.PIZZICATO_STRINGS, channel=1)
    for s in range(4):
        composer.add_section(f"S{s}", bars=1)
    
    evtc.fill_unitmatrix(composer, schedule)
    ok, msg = composer.validate()
    if ok:
        composer.to_midi("evtc_example.mid")
        print(f"EVTC example written. Validate: {ok}")
    else:
        print(f"Validation failed: {msg}")
```

## References
1. Fisher, R. A. & Tippett, L. H. C. (1928). "Limiting forms of the frequency distribution of the largest or smallest member of a sample." *Mathematical Proceedings of the Cambridge Philosophical Society* 24(2), 180–190.
2. Gumbel, E. J. (1958). *Statistics of Extremes*. Columbia University Press.
3. Pickands, J. (1975). "Statistical inference using extreme order statistics." *Annals of Statistics* 3(1), 119–131.
4. Balkema, A. A. & de Haan, L. (1974). "Residual life time at great age." *Annals of Probability* 2(5), 792–804.
5. Kahneman, D. et al. (1993). "When more pain is preferred to less: Adding a better end." *Psychological Science* 4(6), 401–405.
6. Coles, S. (2001). *An Introduction to Statistical Modeling of Extreme Values*. Springer.
7. Heffernan, J. E. & Tawn, J. A. (2004). "A conditional approach for multivariate extreme values." *Journal of the Royal Statistical Society: Series B* 66(3), 497–546.
8. Leadbetter, M. R., Lindgren, G. & Rootzén, H. (1983). *Extremes and Related Properties of Random Sequences and Processes*. Springer.