# Method 154: Schrödinger Equation Wavefunction Composition (SEWC)

**Layer**: concrete | **Paradigm**: Nature-Led

## Extended Write-up

### Mathematical Foundation

The time-independent Schrödinger equation for a particle in a central potential $V(r)$ (the hydrogen atom) is:

$$-\frac{\hbar^2}{2\mu}\nabla^2\psi + V(r)\psi = E\psi$$

where $\hbar = h/2\pi$ is the reduced Planck constant, $\mu$ is the reduced mass, $V(r) = -e^2/(4\pi\epsilon_0 r)$ is the Coulomb potential, and $\psi$ is the complex-valued wavefunction. For bound states ($E < 0$), the equation admits separable solutions in spherical coordinates:

$$\psi_{nlm}(r,\theta,\phi) = R_{nl}(r) \cdot Y_{lm}(\theta,\phi)$$

The radial part is:

$$R_{nl}(r) = -\sqrt{\left(\frac{2}{na_0}\right)^3 \frac{(n-l-1)!}{2n[(n+l)!]}} \cdot e^{-\rho/2} \rho^l L_{n-l-1}^{2l+1}(\rho)$$

where $\rho = 2r/na_0$, $a_0 = 4\pi\epsilon_0\hbar^2/\mu e^2 \approx 0.529\,\text{Å}$ is the Bohr radius, and $L_{n-l-1}^{2l+1}$ are associated Laguerre polynomials.

The angular part is:

$$Y_{lm}(\theta,\phi) = (-1)^m \sqrt{\frac{2l+1}{4\pi}\frac{(l-m)!}{(l+m)!}} \, P_l^m(\cos\theta) \, e^{im\phi}$$

where $P_l^m$ are associated Legendre polynomials.

**Quantum numbers and their role:**

| Quantum number | Range | Physical meaning | Musical meaning |
|---|---|---|---|
| $n$ | $1, 2, 3, \ldots$ | Principal — energy level $E_n = -13.6/n^2$ eV | Register span, tempo class |
| $l$ | $0, 1, \ldots, n-1$ | Angular momentum — orbital shape (s,p,d,f) | Harmonic complexity, chord type |
| $m$ | $-l, \ldots, +l$ | Magnetic — orbital orientation | Voicing, pan position |

**The probability density:**

$$|\psi_{nlm}(r,\theta,\phi)|^2 = |R_{nl}(r)|^2 \cdot |Y_{lm}(\theta,\phi)|^2$$

The radial probability density (probability of finding the electron at distance $r$ from nucleus, integrated over angles) is:

$$P(r) = r^2 |R_{nl}(r)|^2$$

$P(r)$ has exactly $n-l$ peaks. For $l=n-1$ there is a single peak at $r \approx n^2 a_0$ (the circular orbit). For $l < n-1$, radial nodes create multiple concentric shells — each a distinct pitch register.

### Mapping System

The following mapping system adapts Fischman (2003) and Dzjaparidze (2018) for the UnitMatrix framework:

```
Quantum state (n,l,m) per section
         │
         ├── r²|R(r)|² ──► pitch (peak radii → note numbers)
         │                   radial nodes → register boundaries
         │
         ├── |Y(θ,φ)|² ──► harmony (l → chord type)
         │                   m → voicing/orientation
         │                   θ → chord inversion
         │
         ├── E_n = -13.6/n² ──► tempo (τ ∝ 1/ΔE)
         │                       spectral series → rhythm families
         │
         ├── selection rules ──► harmonic grammar
         │   (Δl=±1, Δm=0,±1)    allowed/forbidden transitions
         │
         └── time evolution ──► macro-form period T = h/ΔE
```

### Musical Elements Framework

**PITCH**: The radial probability $P(r) = r^2|R_{nl}(r)|^2$ is sampled at $K$ discrete radii $r_i$ linearly spaced from $0$ to $r_{\max} = 4n^2a_0$ (four times the classical radius, capturing 95%+ of probability). The peaks of $P(r)$ occur at radii that satisfy the recursion:

$$\frac{d}{dr}[r^2|R_{nl}(r)|^2] = 0$$

For $l=n-1$ (maximum angular momentum), there is one peak at $r = n^2 a_0$. For small $l$, the $n-l$ peaks are at radii approximately:

$$r_k \approx \frac{a_0}{2} \left(3n^2 - 2l(l+1) - (2k-1/2)^2\right), \quad k=1,\ldots,n-l$$

These peak positions map to MIDI note numbers via normalization: $r_{\min} \to \text{note}_{\min}$, $r_{\max} \to \text{note}_{\max}$ with a logarithmic (perceptual) mapping preserving the equal-tempered scale.

**RHYTHM**: Inter-onset intervals (IOIs) are proportional to the inverse energy spacing:

$$\text{IOI}_k = C / |E_{n_k} - E_{n_{k-1}}| = C / 13.6\,\text{eV} \cdot \frac{1}{|1/n_k^2 - 1/n_{k-1}^2|}$$

where $C$ is a calibration constant (typically 40–200 ms·eV). When $n$ is constant and $l$ changes (near-degenerate states), the small $\Delta E \approx 0$ produces long sustained notes or pauses. The spectral series concept:

- **Lyman series** ($n_f = 1$): largest $\Delta E$, producing the fastest note values (32nd/16th notes)
- **Balmer series** ($n_f = 2$): medium $\Delta E$ (eighth/quarter notes)
- **Paschen series** ($n_f = 3$): small $\Delta E$ (half/whole notes)
- **Brackett series** ($n_f = 4$): smallest $\Delta E$ (double whole notes/breves)

Quantum interference beats: when two eigenstates $\psi_i$ and $\psi_j$ are superposed, the probability density oscillates at frequency $\omega_{ij} = (E_i - E_j)/\hbar$. This maps to rhythmic accent patterns at period $T_{ij} = 2\pi/\omega_{ij}$.

**HARMONY**: The orbital shape $l$ directly corresponds to chord complexity:

- $l=0$ (s orbital): isotropic sphere → **unison/octave** — no angular structure, a single pitch register. The radial function $R_{n0}(r)$ is nodeless ($n-1$ radial nodes but angularly uniform). Harmony = a single sustained pitch or octave doubling.

- $l=1$ (p orbitals): three mutually perpendicular dumbbells oriented along $x$, $y$, $z$ axes → **triadic harmony**. The angular probability $|Y_{1m}|^2$ peaks at:
  - $m=0$: lobes along $\pm z$ (vertical) → root position
  - $m=\pm1$: torus in $xy$-plane → first/second inversion
  The ratio $|Y_{10}|^2 / |Y_{1\pm1}|^2$ at a given $(\theta,\phi)$ gives the triadic weighting (major/minor via $\phi$ offset).

- $l=2$ (d orbitals): four-lobed clover patterns → **seventh chords / extended harmony**. Five orientations ($m=-2,-1,0,1,2$) correspond to five voicing classes (root, 3rd, 5th, 7th, 9th). The nodal planes of d orbitals (where $Y_{2m}=0$) define chord-tone vs. non-chord-tone boundaries.

- $l=3$ (f orbitals): six-lobe patterns → **complex jazz/atonal sonorities**. The $m$ values give 7 distinct voicings per shell. Nodal surfaces are higher-order, producing dense interval-class distributions.

**STRUCTURE**: Macro-form is a sequence of quantum states:

$$\text{Form} = \langle (n_1,l_1,m_1), (n_2,l_2,m_2), \ldots, (n_M,l_M,m_M) \rangle$$

Transitions follow the quantum selection rules for electromagnetic radiation:

- $\Delta l = \pm 1$ — **harmonic grammar**: s↔p, p↔d, d↔f transitions are allowed; s↔s, p↔p, d↔d, s↔d are forbidden.
- $\Delta m = 0, \pm 1$ — **voicing grammar**: $m \to m$ (linear polarization) = same voicing; $m \to m\pm1$ (circular polarization) = voicing rotation.
- $\Delta n$ unrestricted — any $n$ jump is allowed given sufficient energy.

Allowed transitions = coherent harmonic progressions. Forbidden transitions ($\Delta l \neq \pm 1$) = abrupt, disorienting shifts (use sparingly for surprise/breakdown sections).

The time evolution of a superposition state:

$$\psi(t) = \sum_{k=1}^K c_k e^{-iE_k t/\hbar} \psi_k$$

gives **periodic revivals** at $T_{ij} = h/(E_i-E_j)$ — the composition naturally returns to its initial configuration at multiples of the revival period. This is a theorem-based rondo structure, not a designer's choice.

**TEXTURE**: Controlled by the number of superposed eigenstates $K$ and the probability threshold $p_{\min}$:

- $K=1$: monophonic or block-chord line.
- $K=2$: two-voice counterpoint with interference texture.
- $K=4$: SATB voicing.
- $K > 4$: complex polyphony / sound-mass.

The angular probability $|Y_{lm}(\theta,\phi)|^2$ mapped to $\phi$ produces pan positions: $m>0$ lobes lean right, $m<0\)$ lean left, $m=0$ centered. The nodal structure creates spatial separation: p orbitals produce antiphonal alternation (left-right-left-right), d orbitals produce four-corner spatial distribution, f orbitals produce complex surround texture.

### Python Implementation Sketch

```python
import numpy as np
from scipy.special import assoc_legendre, genlaguerre, factorial

def schrodinger_wavefunction(n, l, m, r, theta, phi):
    """Evaluate psi_nlm(r,theta,phi) on coordinate grids."""
    # Normalization
    a0 = 1.0  # Bohr radius in scaled units
    rho = 2 * r / (n * a0)
    
    # Radial part: R_nl(r)
    norm_r = np.sqrt((2/(n*a0))**3 * factorial(n-l-1) / (2*n*factorial(n+l)))
    L = genlaguerre(n-l-1, 2*l+1)(rho)
    R = norm_r * np.exp(-rho/2) * rho**l * L
    
    # Angular part: Y_lm(theta,phi)
    norm_a = np.sqrt((2*l+1) / (4*np.pi) * factorial(l-abs(m)) / factorial(l+abs(m)))
    P = assoc_legendre(l, abs(m))(np.cos(theta))
    Y = norm_a * P * np.exp(1j * m * phi)
    if m < 0:
        Y *= (-1)**m
    
    psi = R[:, np.newaxis, np.newaxis] * Y[np.newaxis, :, :]
    return psi

def sample_events(psi, threshold=0.1, n_events_max=1000):
    """Sample musical events from probability density |psi|^2."""
    prob = np.abs(psi)**2
    prob = prob / prob.sum()  # normalize
    
    # Flatten and sample
    flat = prob.ravel()
    n_grid = flat.size
    indices = np.random.choice(n_grid, size=min(n_events_max, n_grid),
                                replace=False, p=flat)
    
    # Convert indices back to (r,theta,phi) grid coordinates
    shape = prob.shape
    r_idx, th_idx, ph_idx = np.unravel_index(indices, shape)
    
    events = []
    for i in range(len(r_idx)):
        pitch = 40 + int(60 * r_idx[i] / shape[0])  # r → pitch
        onset = float(ph_idx[i]) / shape[2]          # phi → time
        vel = 40 + int(60 * th_idx[i] / shape[1])    # theta → velocity
        events.append({'pitch': pitch, 'onset': onset, 'velocity': vel,
                       'prob': flat[indices[i]]})
    
    return events

def quantum_schedule(sections):
    """
    Generate macro-form from quantum number schedule.
    sections: list of (n, l, m, C, p_min, K) tuples.
    """
    for sec in sections:
        n, l, m, C, p_min, K = sec
        # Base eigenstate
        coord = generate_coordinates(n)
        psi = schrodinger_wavefunction(n, l, m, 
              coord['r'], coord['theta'], coord['phi'])
        
        # Superpose K eigenstates for texture
        if K > 1:
            for k in range(1, K):
                n_k, l_k, m_k = vary_quantum(n, l, m, k)
                psi_k = schrodinger_wavefunction(n_k, l_k, m_k,
                        coord['r'], coord['theta'], coord['phi'])
                c_k = 1.0 / K
                psi = psi + c_k * psi_k
        
        events = sample_events(psi, threshold=p_min)
        yield sec_to_unitmatrix_cells(events, C)
```

### UnitMatrix Integration

**Voices**: Each voice corresponds to a distinct $(n,l,m)$ eigenstate trajectory or a component within a superposition. For a $V$-voice texture, set $V$ independent sequences $\{(n_v, l_v, m_v)_{s}\}_{s=1}^M$. Voice independence is guaranteed by wavefunction orthogonality: $\langle \psi_{nlm} | \psi_{n'l'm'} \rangle = \delta_{nn'}\delta_{ll'}\delta_{mm'}$ — no eigenstate leaks material into another.

Percussion voice: use $l=0$ (s-wave, isotropic) with $n$ only — the radial probability determines onset density and velocity. No angular structure means no harmonic content — pure rhythm.

**Sections**: Each section $s$ has quantum state $(n_s, l_s, m_s)$. The $n$ jump determines section-seam abruptness ($\Delta n$ large = cadence, $\Delta n$ small = elision). The $l$ transition follows $\Delta l = \pm 1$, giving a principled harmonic-grammar constraint. The $m$ transition provides voicing rotation at zero energy cost.

**Cell filling**: For cell $(v,s)$ with quantum state $(n,l,m)$, generate $N_{\text{events}}$ coordinate triples $(r_i,\theta_i,\phi_i)$ by inverse transform sampling from $|\psi|^2$. Sort by $\phi$ (azimuthal angle = time ordering). Map $r$ to MIDI pitch, $\theta$ to velocity, $\phi$ to onset time within the cell. This guarantees event count proportional to probability density — high-probability regions yield more or longer events.

### References

- Fischman, R. (2003). "Clouds, Pyramids, and Diamonds: Applying Schrödinger's Equation to Granular Synthesis and Compositional Structure." *Computer Music Journal* 27(2), 47–69. DOI: 10.1162/014892603322022664.
- Dzjaparidze, M. (2018). "Composing Music with Algorithms: Mapping the Schrödinger Equation to Obtain Musical Form and Function." EMMA thesis, Hogeschool voor de Kunsten Utrecht.
- Bain, R. (1990). "Algorithmic Composition, Quantum Mechanics, and the Musical Domain." *Proceedings of the 1990 International Computer Music Conference*, 105–108.
- Feynman, R. P., Leighton, R. B. & Sands, M. (1971). *The Feynman Lectures on Physics Vol. III: Quantum Mechanics*. Addison-Wesley.
- Delatour, T. (2000). "Quantum Mechanics and Music: A Synthesis." *Interface* 29(2), 119–138.
- Sturm, F. (2001). "Quantum Aspects of the Musical Mind." *Journal of New Music Research* 30(3), 45–67.