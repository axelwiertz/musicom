# Method 175 — Queueing Theory Composition (QTC)

**Paradigm:** Stochastic  
**Layer:** concrete  
**Acronym:** QTC  

## Mathematical Foundation

Queueing theory (Kendall 1953; Kleinrock 1975) studies systems where customers arrive at service stations, wait in queues if servers are busy, get served, and depart. Applied to music, arrivals = note onsets, service time = note duration, queue length = active polyphony.

### Kendall Notation $A/S/c/K/N/D$

- $A$: inter-arrival time distribution (M = Markovian/exponential, D = deterministic, G = general)
- $S$: service time distribution
- $c$: number of parallel servers (voices)
- $K$: system capacity (max queue + servers)
- $N$: population size
- $D$: queue discipline (FIFO, LIFO, priority, PS)

### M/M/1 Queue (Single Voice)

The simplest model: Poisson arrivals (rate $\lambda$), exponential service (rate $\mu$), 1 server.

**Stationary distribution:**
$$\pi_n = \rho^n (1-\rho), \quad n = 0, 1, 2, \ldots$$

where $\rho = \lambda / \mu < 1$ is server utilization.

**Key performance measures:**
- Mean queue length: $L = \frac{\rho}{1-\rho}$
- Mean sojourn time: $W = \frac{1}{\mu - \lambda}$
- Idle probability: $\pi_0 = 1 - \rho$
- $p$-percentile queue: $n_p = \lceil \log(1-p) / \log \rho \rceil$

### M/M/c Queue (Multi-Voice Pool)

$c$ parallel servers, each with rate $\mu$, single arrival stream rate $\lambda$.

**Erlang C formula** (probability all servers busy):
$$C(c, \rho c) = \frac{(\rho c)^c / c!}{(1-\rho)\sum_{k=0}^{c-1} (\rho c)^k/k! + (\rho c)^c / c!}$$

**Mean queue length:**
$$L_q = \frac{\rho c \, C(c, \rho c)}{1 - \rho}$$

### M/G/1 Queue (General Durations)

General service distribution with mean $\bar{x}$ and second moment $\overline{x^2}$.

**Pollaczek–Khinchine formula:**
$$L = \rho + \frac{\rho^2 (1 + C_s^2)}{2(1-\rho)}$$

where $C_s^2 = \sigma_s^2 / \bar{x}^2$ is the squared coefficient of variation.

This is the **rhythmic character dial**: $C_s^2 = 0$ (deterministic) = metronomic; $C_s^2 = 1$ (exponential) = Poisson; $C_s^2 > 1$ (hyperexponential) = bursty/clustered.

### Jackson Queueing Networks (Harmonic Grammar)

An open network of $N$ $M/M/c_i$ queues with Markovian routing matrix $P = [p_{ij}]$ and external arrival rates $\gamma_i$.

**Traffic equations:**
$$\lambda_i = \gamma_i + \sum_{j=1}^N \lambda_j p_{ji}, \quad i = 1,\ldots,N$$

**Product-form stationary distribution:**
$$\pi(\mathbf{n}) = \prod_{i=1}^N \pi_i(n_i)$$

where each $\pi_i$ is the stationary distribution of an $M/M/c_i$ queue with arrival rate $\lambda_i$.

This product form is the key musical result: **each voice can be analyzed independently** while the routing matrix encodes the harmonic grammar.

### Transient Analysis (Section Transitions)

Time-dependent queueing: $P_n(t) = P(Q(t) = n)$ for the $M/M/1$ queue has closed form:

$$P_n(t) = e^{-(\lambda+\mu)t} \left[ \rho^{n/2} I_n(2t\sqrt{\lambda\mu}) + \rho^{(n-1)/2} I_{n+1}(2t\sqrt{\lambda\mu}) + (1-\rho)\rho^n \sum_{k=n+2}^\infty \rho^{-k/2} I_k(2t\sqrt{\lambda\mu}) \right]$$

where $I_n$ is the modified Bessel function of the first kind.

### Little's Law (Universal)

$$L = \lambda W$$

Links active polyphony ($L$), onset rate ($\lambda$), and note lifetime ($W$). Holds for any stable queueing system — a conservation law for musical texture.

## Python Implementation Sketch

```python
import numpy as np
from structures import MusicUnit, MusicEvent

def simulate_mm1(lambda_rate, mu_rate, T, base_pitch=60, tick_res=480, seed=None):
    """Simulate M/M/1 queue → list of MusicEvents."""
    if seed is not None:
        np.random.seed(seed)
    events = []
    t = 0.0
    active = {}  # pitch -> off_time
    
    while t < T:
        if len(active) == 0:
            # idle → next arrival
            dt = np.random.exponential(1.0 / lambda_rate)
            t += dt
            if t >= T:
                break
            pitch = base_pitch + len(active)
            dur = np.random.exponential(1.0 / mu_rate)
            off = t + dur
            active[pitch] = off
            events.append(MusicEvent(
                pitch=int(pitch),
                start_tick=int(t * tick_res),
                end_tick=int(off * tick_res),
                volume=80
            ))
        else:
            # next arrival vs next departure
            dt_arr = np.random.exponential(1.0 / lambda_rate)
            dt_dep = min(active.values()) - t
            if dt_arr < dt_dep:
                t += dt_arr
                if t >= T:
                    break
                pitch = base_pitch + len(active)
                dur = np.random.exponential(1.0 / mu_rate)
                off = t + dur
                active[pitch] = off
                events.append(MusicEvent(
                    pitch=int(pitch),
                    start_tick=int(t * tick_res),
                    end_tick=int(off * tick_res),
                    volume=80
                ))
            else:
                t += dt_dep
                # remove departed pitches
                departing = [p for p, off in active.items() if off <= t + 1e-9]
                for p in departing:
                    del active[p]
    
    return MusicUnit(events)


def pollaczek_khinchine(rho, cs2):
    """Mean queue length for M/G/1."""
    return rho + (rho**2 * (1 + cs2)) / (2 * (1 - rho))


def jackson_traffic(gamma, P):
    """Solve traffic equations λ = γ + λP for open Jackson network."""
    n = len(gamma)
    I = np.eye(n)
    return np.linalg.solve(I - P.T, gamma)


def queueing_composition(params_per_section, voices, tick_res=480, seed=42):
    """Full UnitMatrix composition via queueing networks.
    
    params_per_section: list of dicts with keys:
        lambda_v: array of arrival rates per voice
        mu_v: array of service rates per voice
        c_v: array of server counts per voice
        P: routing matrix (n_voices x n_voices)
        gamma_v: external arrival rates
        T: section duration in seconds
    """
    from workflows.unitmatrix_composer import UnitMatrixComposer
    from structures import MidiInstrument
    
    n_voices = len(voices)
    n_sections = len(params_per_section)
    
    composer = UnitMatrixComposer(bpm=120, ticks_per_beat=tick_res, beats_per_bar=4)
    composer.create_matrix(num_voices=n_voices, num_sections=n_sections)
    
    for v, name in enumerate(voices):
        composer.add_voice(name, program=MidiInstrument.PIANO, channel=v)
    
    for s, params in enumerate(params_per_section):
        section_name = f"S{s+1}"
        bars = max(1, int(params['T'] * params.get('bpm', 120) / 60 / 4))
        composer.add_section(section_name, bars=bars)
        
        # Solve traffic equations for network
        lam = jackson_traffic(params['gamma_v'], params['P'])
        
        for v in range(n_voices):
            mu = params['mu_v'][v]
            rho = lam[v] / (mu * params['c_v'][v])
            unit = simulate_mm1(lam[v], mu, params['T'],
                                base_pitch=60 + v*12, tick_res=tick_res, seed=seed+v*n_sections+s)
            composer.fill_voice_section(voices[v], section_name, unit)
    
    ok, msg = composer.validate()
    assert ok, f"Validation failed: {msg}"
    return composer
```

## References

1. Kendall, D. G. (1953). "Stochastic processes occurring in the theory of queues and their analysis by the method of the imbedded Markov chain." *The Annals of Mathematical Statistics* 24(3), 338–354.
2. Kleinrock, L. (1975). *Queueing Systems, Volume I: Theory*. Wiley.
3. Jackson, J. R. (1957). "Networks of waiting lines." *Operations Research* 5(4), 518–521.
4. Erlang, A. K. (1909). "The theory of probabilities and telephone conversations." *Nyt Tidsskrift for Matematik B* 20, 33–39.
5. Pollaczek, F. (1930). "Über eine Aufgabe der Wahrscheinlichkeitstheorie." *Mathematische Zeitschrift* 32, 64–100.
6. Khinchine, A. Y. (1932). "Mathematical theory of stationary queues." *Matematicheskii Sbornik* 39(4), 73–84.
7. Little, J. D. C. (1961). "A proof for the queuing formula: $L = \lambda W$." *Operations Research* 9(3), 383–387.
8. Baskett, F., Chandy, K. M., Muntz, R. R. & Palacios, F. G. (1975). "Open, closed, and mixed networks of queues with different classes of customers." *Journal of the ACM* 22(2), 248–260.
9. Newell, G. F. (1982). *Applications of Queueing Theory* (2nd ed.). Chapman & Hall.
10. Kingman, J. F. C. (1961). "The single server queue in heavy traffic." *Mathematical Proceedings of the Cambridge Philosophical Society* 57(4), 902–904.
