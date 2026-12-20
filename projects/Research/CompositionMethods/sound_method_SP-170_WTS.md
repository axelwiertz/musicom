# Wave Terrain Synthesis (WTS) — SP-170

**Method ID:** SP-170
**Layer:** absolute (Sound Production — Synthesis Engines)
**Candidate code path:** `sound/synthesis/wave_terrain.py`
**Integration Point:** `workflows.musicom_workflow.produce(method="SP-170")`

---

## 1. One-Line Summary

Wave Terrain Synthesis (WTS) generates audio by scanning a 2D height-field terrain $T(u,v)$ with a closed orbital trajectory $(u(t), v(t))$ at the fundamental frequency $f_0$, producing output $s(t) = T(u(t), v(t))$ — a 2D generalization of wavetable synthesis that decouples timbre into terrain topography × orbital geometry.

## 2. Source & Historical Context

- **Rich Gold (1978)**: First implementation — "terrain reader" for the interactive microcomputer network documented in Bischoff, Gold & Horton's "Music for an Interactive Network of Microcomputers" (*Computer Music Journal*).
- **Yasuhiro Mitsuhashi (1982)**: Formal mathematical treatment in "Audio Signal Synthesis by Functions of Two Variables" (*JAES* 30(10), 701–706). Defined the canonical terrain functions and orbital parameterization.
- **Aldo Borgonovo & Goffredo Haus (1986)**: Extended experimental criteria and results in "Sound Synthesis by Means of Two-Variable Functions" (*Interface* 15(1), 35–57).
- **Josep M. Comajuncosas**: Csound implementation — "Wave Terrain Synthesis with Csound" (*Csounds.com*).
- **Curtis Roads (1996)**: Comprehensive treatment in *The Computer Music Tutorial* (MIT Press).
- **Naman Soni / Infinite Devices (2026)**: Real-time WTS with DFT anti-aliasing, GPU terrain evaluation, 8-voice polyphony (*Infinite Devices Blog*).

## 3. Technical Mechanics

### 3.1 Core Equation

The output sample at time $t$ is the instantaneous height of the terrain function $T$ evaluated at the orbital position $(u(t), v(t))$:

$$s(t) = T\bigl(u(t), v(t)\bigr)$$

where $t \in [0, 1)$ is the normalized phase advancing at $f_0 / f_s$ per sample.

### 3.2 Terrain Functions

#### Analytic Terrains (closed-form, $\mathcal{O}(1)$ per evaluation)

Mitsuhashi's classic saddle surface:

$$T(u, v) = \cos(2\pi u) \cdot \sin(2\pi v) + 0.5 \cdot \sin(4\pi (u+v))$$

Other canonical terrains:

| Name | Function | Character |
|------|----------|-----------|
| Saddle | $\cos(2\pi u) \sin(2\pi v)$ | Warm, vocal-like, formant-rich |
| Cos-Sin sum | $\sin(2\pi u + \sin(2\pi v))$ | Bright, metallic, FM-like |
| Ripple | $J_0(10\sqrt{(u-0.5)^2+(v-0.5)^2})$ | Bessel-modulated, hollow |
| Fractal | Perlin/simplex noise $(u,v)$ | Organic, rough, noise-like |
| Polynomial | $(u-0.5)^3 - (v-0.5)^3$ | Sparse, sine-like, asymmetric |

#### Raster Terrains (image/texture, $\mathcal{O}(1)$ after preprocessing)

Any $W \times H$ pixel raster (photo, video frame, procedural texture, reaction-diffusion output) serves as terrain via bilinear interpolation:

$$f_x = u \cdot W - 0.5, \quad f_y = v \cdot H - 0.5$$
$$x_0 = \lfloor f_x \rfloor, \quad x_1 = x_0 + 1, \quad y_0 = \lfloor f_y \rfloor, \quad y_1 = y_0 + 1$$
$$t_x = f_x - x_0, \quad t_y = f_y - y_0$$
$$T(u,v) = (1-t_x)(1-t_y)c_{00} + t_x(1-t_y)c_{10} + (1-t_x)t_y c_{01} + t_x t_y c_{11}$$

Channel mapping options:
- **Luminance**: $0.299R + 0.587G + 0.114B$
- **Single channel**: Red, Green, Blue, or Alpha soloed
- **Edge magnitude**: $|Luminance - 0.5| \times 2$ (bright, metallic overtones)

### 3.3 Orbital Trajectories

All orbits are closed paths $(u(t), v(t))$ over $t \in [0, 1)$, repeating at $f_0$.

#### Elliptical / Circular

$$u(t) = c_x + r_x \cos(2\pi t)$$
$$v(t) = c_y + r_y \sin(2\pi t + 2\pi\phi)$$

- $r_x, r_y$: orbit radii (act like FM modulation index — small = sine-like, large = rich harmonics)
- $\phi$: phase offset (rotates the orbit's orientation)
- Circle when $r_x = r_y$, $\phi = 0$

#### Lissajous

$$u(t) = c_x + r_x \sin(2\pi t \cdot \text{ratioA} + 2\pi\phi)$$
$$v(t) = c_y + r_y \sin(2\pi t \cdot \text{ratioB})$$

- **Rational ratios** (3:2, 4:3, 5:4): closed orbits with harmonically related spectra
- **Irrational ratios** ($\sqrt{2}:1$, $\pi:2$): quasi-periodic orbits producing evolving, non-repeating timbres (drone/ambient)

#### Spiral

$$u(t) = c_x + r_x(1 - t) \cos(2\pi t \cdot \text{ratio})$$
$$v(t) = c_y + r_y(1 - t) \sin(2\pi t \cdot \text{ratio})$$

- Radius decays from $r$ to $0$ over one cycle
- Scans from outer terrain to inner — useful for morphing between terrain regions

#### Line Segment

$$u(t) = u_0 + (u_1 - u_0) \cdot t, \quad v(t) = v_0 + (v_1 - v_0) \cdot t$$

- Diagonal scan between two terrain points
- Can be used for terrain morph scanning

### 3.4 Anti-Aliasing

The terrain's spatial frequencies interact with orbital velocity. The effective spatial frequency along the orbit is:

$$f_{\text{spatial}} = \left\|\nabla T(u(t), v(t)) \cdot \frac{d}{dt}(u(t), v(t))\right\|$$

When $f_{\text{spatial}} > f_s/2$, aliasing occurs. Mitigation strategies:

1. **DFT Mip Pyramid**: Precompute $L$ downsampled terrain resolutions ($2^{-l}$ scale for $l = 0, \ldots, L-1$). Select level based on local orbital velocity $v_{\text{orbit}}(t) = \|\frac{d}{dt}(u,v)\|$:
   $$l(t) = \lfloor \log_2(v_{\text{orbit}}(t) / v_{\text{max}}) \rfloor$$
   Interpolate between adjacent mip levels.

2. **Spatial Lowpass**: Apply Gaussian blur to the terrain before scanning. Blur radius proportional to orbital velocity.

3. **Oversampling**: Render at $2\times$ or $4\times f_s$, lowpass-filter, decimate. Simple but computationally expensive.

### 3.5 Python/NumPy Implementation Sketch

```python
import numpy as np
from typing import Callable, Tuple

class WaveTerrainOscillator:
    """Wave Terrain Synthesis oscillator.

    Args:
        terrain: Callable T(u, v) -> float, or a 2D numpy array (raster)
        sample_rate: Audio sample rate in Hz
    """
    def __init__(self, terrain: Callable | np.ndarray, sample_rate: int = 48000):
        self.terrain = terrain
        self.sample_rate = sample_rate
        self.phase = 0.0
        self._is_raster = isinstance(terrain, np.ndarray)
        if self._is_raster:
            self.H, self.W = terrain.shape[:2]
            # Precompute mip pyramid if raster
            self._mips = [terrain]
            while max(self._mips[-1].shape) > 4:
                h, w = self._mips[-1].shape
                self._mips.append(
                    terrain[::2, ::2]  # simple downsample; use proper filter in production
                )

    def _eval_terrain(self, u: float, v: float) -> float:
        """Evaluate terrain at normalized (u, v) in [0, 1]."""
        if self._is_raster:
            # Bilinear interpolation
            fx = u * self.W - 0.5
            fy = v * self.H - 0.5
            x0 = int(np.floor(fx)) % self.W
            x1 = (x0 + 1) % self.W
            y0 = int(np.floor(fy)) % self.H
            y1 = (y0 + 1) % self.H
            tx = fx - np.floor(fx)
            ty = fy - np.floor(fy)
            c00 = self.terrain[y0, x0]
            c10 = self.terrain[y0, x1]
            c01 = self.terrain[y1, x0]
            c11 = self.terrain[y1, x1]
            return ((1-tx)*(1-ty)*c00 + tx*(1-ty)*c10 +
                    (1-tx)*ty*c01 + tx*ty*c11)
        else:
            return self.terrain(u, v)

    def render(self, frequency: float, duration: float,
               orbit: str = "circle",
               params: dict = None) -> np.ndarray:
        """Render waveform for given frequency and duration.

        Args:
            frequency: Fundamental frequency in Hz
            duration: Render duration in seconds
            orbit: One of "circle", "lissajous", "spiral", "line"
            params: Orbit parameters dict

        Returns:
            np.ndarray of shape (num_samples,)
        """
        if params is None:
            params = {}
        num_samples = int(self.sample_rate * duration)
        t = np.arange(num_samples) / self.sample_rate
        phase = (frequency * t) % 1.0  # normalized phase [0, 1)

        # Default params
        cx = params.get("cx", 0.5)
        cy = params.get("cy", 0.5)
        rx = params.get("rx", 0.4)
        ry = params.get("ry", 0.4)
        phi = params.get("phi", 0.0)

        if orbit == "circle":
            u = cx + rx * np.cos(2 * np.pi * phase)
            v = cy + ry * np.sin(2 * np.pi * phase + 2 * np.pi * phi)
        elif orbit == "lissajous":
            ratioA = params.get("ratioA", 3.0)
            ratioB = params.get("ratioB", 2.0)
            u = cx + rx * np.sin(2 * np.pi * phase * ratioA + 2 * np.pi * phi)
            v = cy + ry * np.sin(2 * np.pi * phase * ratioB)
        elif orbit == "spiral":
            ratio = params.get("ratio", 1.0)
            r_scale = 1.0 - phase  # decays to center
            u = cx + rx * r_scale * np.cos(2 * np.pi * phase * ratio)
            v = cy + ry * r_scale * np.sin(2 * np.pi * phase * ratio)
        elif orbit == "line":
            u0 = params.get("u0", 0.0)
            v0 = params.get("v0", 0.0)
            u1 = params.get("u1", 1.0)
            v1 = params.get("v1", 1.0)
            u = u0 + (u1 - u0) * phase
            v = v0 + (v1 - v0) * phase
        else:
            raise ValueError(f"Unknown orbit: {orbit}")

        # Wrap to [0, 1] for periodic terrain
        u = u % 1.0
        v = v % 1.0

        # Evaluate terrain at each sample
        output = np.array([self._eval_terrain(ui, vi) for ui, vi in zip(u, v)])
        return output


def saddle_terrain(u: float, v: float) -> float:
    """Mitsuhashi saddle terrain."""
    return np.cos(2 * np.pi * u) * np.sin(2 * np.pi * v)


# Usage example
if __name__ == "__main__":
    import sounddevice as sd

    osc = WaveTerrainOscillator(saddle_terrain, sample_rate=48000)

    # Circular orbit, A4 (440 Hz), 2 seconds
    wav = osc.render(440.0, 2.0, orbit="circle", params={"rx": 0.3, "ry": 0.3})
    wav = wav / np.max(np.abs(wav))  # normalize

    sd.play(wav, samplerate=48000)
    sd.wait()
```

## 4. Musical Elements Framework

| Element | Application |
|---|---|
| **PITCH** | Fundamental $f_0$ = orbital traversal rate. Orbit radius × terrain gradient controls harmonic content (small orbit over gentle terrain = fundamental-heavy; large orbit over steep terrain = rich harmonics). Pitch bends = orbital speed modulation. |
| **RHYTHM** | Inherently continuous — rhythm shaped by amplitude envelopes, orbital speed, and terrain amplitude features. Sharp terrain edges produce transient-like bursts. |
| **HARMONY** | Multi-voice WTS (multiple orbits over same/different terrains) produces harmonic intervals. Terrain morphing creates harmonic progression. Lissajous ratio harmonicity controls chord quality (rational = harmonic, irrational = inharmonic). |
| **STRUCTURE** | Macro-form via section-level terrain switching, orbit-type changes, parameter automation (radius, center, Lissajous ratios, phase). Form arc: sparse terrain → complex terrain → return. |
| **TEXTURE** | Primary axis: terrain roughness = spectral density (smooth = pure, fractal = noise). Orbit radius = spectral width. Lissajous ratios = harmonicity. Unison detuning = ensemble thickness. |

## 5. UnitMatrix Integration

**Voices (rows)**: Each voice has independent terrain $T_v(u,v)$, orbit type, and orbit parameters $(c_x, c_y, r_x, r_y, \phi, \text{ratioA}, \text{ratioB})$. Per-voice unison stacks (N orbits at slight detune offsets) produce thick textures. Voice independence is natural since each voice scans independently.

**Sections (columns)**: Each section defines terrain source (or morph target), orbit type, and parameter set. Section transitions interpolate orbit parameters (smooth morph) or switch terrain abruptly (contrast). Section duration in bars determines orbital cycle count at $f_0$.

**Cells (MusicUnit)**: Each cell receives MIDI note → $f_0$, velocity → orbit radius mapping, duration → output envelope gate. Multi-note cells stack multiple orbital scans.

**Render chain placement:**
```
per-row WTS (SP-170) → per-row EQ (SP-007) → stereo width (SP-169) → spatialize (SP-021/SP-053) → room tail (SP-009/SP-032) → bus dynamics (SP-008/SP-107) → loudness (SP-126) → dither (SP-122)
```

## 6. Comparison to Related Methods

| Method | Relationship |
|---|---|
| **SP-048 Commuted Synthesis** | Both physical-modeling-adjacent; CS uses impulse response convolution, WTS uses 2D terrain scanning |
| **SP-010 FM Synthesis** | FM uses operator feedback for spectra; WTS uses terrain topography × orbit geometry |
| **SP-024 Additive Mass LFO Synthesis** | Both build complex spectra from simpler components; WTS uses 2D rather than additive stacking |
| **SP-144 PADsynth** | Both generate wavetable-like content; PADsynth constructs 1D wavetables from harmonic profiles, WTS uses 2D terrain |
| **SP-043 Strange Attractor** | Both use trajectories in 2D/3D space; attractors are chaotic dynamical systems, WTS orbits are deterministic parametric curves |

## 7. Pitfalls

1. **Aliasing**: Terrain spatial frequencies + orbital velocity can exceed Nyquist. Mitigation: DFT mip pyramid, spatial lowpass, oversampling.
2. **DC offset**: Asymmetric terrains (non-zero mean over orbit path) produce DC. Mitigation: subtract orbital mean or use zero-mean symmetric terrains.
3. **Orbit closure**: Irrational Lissajous ratios produce quasi-periodic orbits (desirable for drones, unpredictable for pitched notes). Use rational ratios or synchronous orbit restart per note-on for pitched material.
4. **Terrain design complexity**: Timbre is emergent from terrain × orbit interaction — hard to predict without visual/auditory feedback. Start with Mitsuhashi analytic terrains before raster/fractal.
5. **Bilinear interpolation cost**: Large raster terrains (4K video) are expensive. Pre-downsample to 256×256 or use GPU evaluation.
6. **Multi-voice CPU load**: Each voice = independent terrain evaluation + orbital advancement. $V \cdot f_s$ evaluations/s. Use terrain caching + SIMD.
7. **Phase discontinuity on note transitions**: Orbit restart at $t=0$ can click. Mitigation: 5–10 ms ramp-in envelope or phase-continuous note transitions.

## 8. References

- Bischoff, J., Gold, R. & Horton, J. (1978). "Music for an Interactive Network of Microcomputers." *Computer Music Journal*.
- Mitsuhashi, Y. (1982). "Audio Signal Synthesis by Functions of Two Variables." *Journal of the Audio Engineering Society* 30(10), 701–706.
- Borgonovo, A. & Haus, G. (1986). "Sound Synthesis by Means of Two-Variable Functions: Experimental Criteria and Results." *Interface* 15(1), 35–57.
- Comajuncosas, J. M. "Wave Terrain Synthesis with Csound." *Csounds.com*.
- Roads, C. (1996). *The Computer Music Tutorial*. MIT Press.
- Soni, N. (2026). "Wave Terrain Synthesis Explained (Real-Time 3D Synth)." *Infinite Devices Blog*.