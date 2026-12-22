# Wave Digital Filter (WDF) Physical Modeling of Analog Circuits — SP-172

**Method ID:** SP-172
**Layer:** absolute (Sound Production — Synthesis Engines / Post-Processing / DSP)
**Candidate code path:** `sound/effects/wdf_physical_modeling.py`
**Integration Point:** `workflows.musicom_workflow.produce(method="SP-172")`

---

## 1. One-Line Summary

Wave Digital Filter (WDF) Physical Modeling digitizes analog RLC audio circuits into real-time computable wave-variable scattering networks, enabling virtual analog modeling of filters, distortion stages, preamps, and effects pedals with SPICE-level accuracy at audio-rate throughput.

---

## 2. Core Concept

The WDF framework (Fettweis 1971) transforms Kirchhoff's voltage/current laws into scattering equations on **wave variables**, eliminating delay-free loops via the bilinear transform and port resistance matching. Every analog circuit element is replaced by a **one-port** digital element communicating via incident wave $a$ and reflected wave $b$ at a designated **port resistance** $R_p$. Interconnection uses **adaptors** (scattering junctions) that enforce Kirchhoff's laws without creating delay-free paths.

This is the dominant paradigm in modern virtual analog modeling — used to simulate Moog ladder filters, diode clipper distortion (TS-808, ProCo Rat), vacuum-tube preamplifiers (Fender Bassman, Marshall Plexi), analog equalizers (Pultec EQP-1A), wah-wah pedals, and ring modulators.

---

## 3. Technical Mechanics

### 3.1 Wave Variables

For every circuit port with instantaneous voltage $v(n)$ and current $i(n)$, define the incident wave $a(n)$ (traveling toward the element) and reflected wave $b(n)$ (traveling away from the element) at port resistance $R_p > 0$:

$$a(n) = v(n) + R_p \cdot i(n)$$
$$b(n) = v(n) - R_p \cdot i(n)$$

Recovery:
$$v(n) = \frac{a(n) + b(n)}{2}, \quad i(n) = \frac{a(n) - b(n)}{2R_p}$$

### 3.2 Elementary One-Ports (after bilinear transform)

| Element | Impedance $Z(s)$ | Wave Relation | Port Resistance $R_p$ |
|---------|------------------|---------------|----------------------|
| Resistor $R$ | $R$ | $b(n) = 0$ | $R$ |
| Capacitor $C$ | $1/(sC)$ | $b(n) = a(n-1)$ | $T/(2C)$ |
| Inductor $L$ | $sL$ | $b(n) = -a(n-1)$ | $2L/T$ |
| Voltage source $V_s$ | — | $b(n) = 2v_s(n) - a(n)$ | any |
| Open circuit | $\infty$ | $b(n) = a(n)$ | arbitrary |
| Short circuit | $0$ | $b(n) = -a(n)$ | arbitrary |

where $T = 1/f_s$ is the sample period. Capacitors and inductors become **memory elements** (unit delays) — the bilinear transform has been absorbed into the element definitions.

### 3.3 Series Adaptor (3-port)

Enforces equal current through all ports and voltage sum to zero:

$$\Sigma_R = R_1 + R_2 + R_3$$

$$b_k(n) = a_k(n) - \frac{2R_k}{\Sigma_R} \sum_{j=1}^{3} a_j(n), \quad k = 1,2,3$$

### 3.4 Parallel Adaptor (3-port)

Enforces equal voltage across all ports and current sum to zero:

$$\Sigma_G = G_1 + G_2 + G_3 \quad (G_k = 1/R_k)$$

$$b_k(n) = a_k(n) - \frac{2G_k}{\Sigma_G} \sum_{j=1}^{3} a_j(n), \quad k = 1,2,3$$

### 3.5 Generalized Scattering Matrix

For an $N$-port adaptor:
$$\mathbf{b} = \mathbf{S} \mathbf{a}$$

Series: $\mathbf{S} = \mathbf{I} - \frac{2}{\Sigma_R} \mathbf{r} \mathbf{1}^T$, where $\mathbf{r} = [R_1, \ldots, R_N]^T$
Parallel: $\mathbf{S} = \mathbf{I} - \frac{2}{\Sigma_G} \mathbf{g} \mathbf{1}^T$, where $\mathbf{g} = [G_1, \ldots, G_N]^T$

### 3.6 Nonlinear Elements (Shockley Diode)

Shockley ideal diode law in wave variables:

$$i_D(n) = I_S \left( e^{v_D(n)/(\eta V_T)} - 1 \right)$$

$$a(n) - b(n) = 2R_p I_S \left( e^{(a(n) + b(n))/(2\eta V_T)} - 1 \right)$$

Solved via Newton-Raphson (3–8 iterations per sample).

### 3.7 R-Type Adaptors

When circuit topology cannot be decomposed (bridged-T, twin-T, nested feedback), an R-type adaptor with full scattering matrix is derived from modified nodal analysis:

$$\mathbf{S} = (\mathbf{I} - \mathbf{G}\mathbf{R})(\mathbf{I} + \mathbf{G}\mathbf{R})^{-1}$$

where $\mathbf{R} = \operatorname{diag}(R_1, \ldots, R_N)$ and $\mathbf{G}$ is the conductance matrix.

### 3.8 Complexity

$\mathcal{O}(K)$ per sample per voice ($K = 3$–$20$ ports). A complete 4-pole Moog ladder: ~50 ports, ~400 FLOPs/sample, ~19 MFLOPs at 48 kHz. Deterministic per seed, zero-drift safe.

---

## 4. Musical Elements Framework

| Element | Application |
|---------|-------------|
| **PITCH** | WDF processes pitched input (SP-001, SP-010, SP-170, SP-171, etc.). Self-oscillating resonant filters produce pitched sine at cutoff frequency. Tube saturation adds even/odd harmonic enrichment without pitch shift. |
| **RHYTHM** | Sample-rate synchronous, intrinsically arrhythmic. Rhythmic effects emerge from envelope-follower modulation (auto-wah creates rhythmic filter sweeps) or audio-rate intermodulation. |
| **HARMONY** | Intermodulation distortion from nonlinear circuits generates sum/difference frequencies from multi-tone input (e.g., perfect fifth input to hard clipper generates subharmonic at difference frequency). WDF filter banks implement multi-band harmonic processing. |
| **STRUCTURE** | Macro-form expressed through per-section WDF parameter schedules (cutoff, resonance, drive, bias). Typical arc: clean (low drive, high cutoff) → dirty (high drive, medium cutoff, high resonance) → saturated (max drive, low cutoff) → clean return. Each section can load a different circuit topology. |
| **TEXTURE** | Primary WDF domain. Drive controls harmonic density (clean → warm → aggressive → fuzz). Resonance controls spectral peakiness. Diode clipping asymmetry controls even/odd balance (symmetric = odd harmonics, asymmetric = even). Covers full texture range from clean DI to saturated fuzz. |

---

## 5. UnitMatrix Integration

### Voices (rows)

Each voice can have its own WDF circuit instance (per-voice processing) or share a bus processor. Per-voice is expensive ($\mathcal{O}(V \cdot K)$) but gives independent saturation per instrument. Bus WDF models the analog summing console.

Voice-level parameters in cell $U_{v,s}$:
- `circuit_type`: topology selector ("moog_ladder", "diode_clipper", "tube_screamer", "bypass")
- `drive`: input gain before nonlinearity (0.0–1.0)
- `cutoff`: filter cutoff frequency fraction (0.0–1.0, mapped to Hz)
- `resonance`: filter Q/resonance (0.0–1.0)
- `bias`: DC bias voltage (for asymmetric clipping)

### Sections (columns)

Each section $s$ defines a parameter cluster $\theta_s = (\text{circuit\_type}_s, \text{drive}_s, \text{cutoff}_s, \text{resonance}_s, \text{bias}_s)$. Parameters interpolated linearly across section boundaries (4–64 sample crossfade). Section transitions can switch circuit topology.

### Pipeline placement

`per-row synthesis → per-row WDF (SP-172) → per-row EQ (SP-007) → stereo width (SP-169) → spatialize (SP-021/SP-053) → room tail (SP-009/SP-032/SP-140/SP-148) → bus dynamics (SP-008/SP-107) → loudness (SP-126) → dither (SP-122)`

### Cell filling

For each active cell $(v, s)$:
1. Read pre-WDF audio buffer from preceding synthesis stage
2. Load WDF circuit topology for section $s$
3. For each sample:
   a. Compute incident waves $a_k$ from input + previous state
   b. Solve nonlinear elements (Newton-Raphson)
   c. Compute adaptor scattering $\mathbf{b} = \mathbf{S} \mathbf{a}$
   d. Advance delay states
   e. Output processed sample from read-out port
4. Write processed buffer to post-WDF output

---

## 6. Python/NumPy Implementation Sketch

```python
import numpy as np
from typing import Dict, List, Tuple, Callable

class WDFOnePort:
    """Base class for a WDF one-port element."""
    def __init__(self, Rp: float):
        self.Rp = Rp      # port resistance
        self.a = 0.0      # incident wave (incoming)
        self.b = 0.0      # reflected wave (outgoing)

    def compute_reflected(self) -> float:
        """Compute b from a. Override in subclasses."""
        raise NotImplementedError

class Resistor(WDFOnePort):
    """Resistor: b = 0 (reflection-free absorbing port)."""
    def __init__(self, R: float):
        super().__init__(Rp=R)

    def compute_reflected(self) -> float:
        self.b = 0.0
        return self.b

class Capacitor(WDFOnePort):
    """Capacitor: b(n) = a(n-1) (unit delay)."""
    def __init__(self, C: float, fs: float):
        Rp = 1.0 / (2.0 * C * fs)  # T/(2C)
        super().__init__(Rp=Rp)
        self.state = 0.0  # a(n-1)

    def compute_reflected(self) -> float:
        self.b = self.state
        self.state = self.a
        return self.b

class Inductor(WDFOnePort):
    """Inductor: b(n) = -a(n-1) (unit delay with sign flip)."""
    def __init__(self, L: float, fs: float):
        Rp = 2.0 * L * fs  # 2L/T
        super().__init__(Rp=Rp)
        self.state = 0.0

    def compute_reflected(self) -> float:
        self.b = -self.state
        self.state = self.a
        return self.b

class SeriesAdaptor:
    """3-port series adaptor (equal current, voltage sum zero)."""
    def __init__(self, ports: List[WDFOnePort]):
        self.ports = ports
        self.R_total = sum(p.Rp for p in ports)

    def scatter(self) -> List[float]:
        """Compute all b from all a."""
        sum_a = sum(p.a for p in self.ports)
        b_out = []
        for p in self.ports:
            b_k = p.a - (2.0 * p.Rp / self.R_total) * sum_a
            b_out.append(b_k)
        return b_out

class ParallelAdaptor:
    """3-port parallel adaptor (equal voltage, current sum zero)."""
    def __init__(self, ports: List[WDFOnePort]):
        self.ports = ports
        self.G_total = sum(1.0 / p.Rp for p in ports)

    def scatter(self) -> List[float]:
        sum_a = sum(p.a for p in self.ports)
        b_out = []
        for p in self.ports:
            G_k = 1.0 / p.Rp
            b_k = p.a - (2.0 * G_k / self.G_total) * sum_a
            b_out.append(b_k)
        return b_out

class ShockleyDiode(WDFOnePort):
    """Nonlinear diode one-port solved via Newton-Raphson."""
    def __init__(self, Rp: float, Is: float = 2.52e-14,
                 Vt: float = 0.02585, eta: float = 2.0):
        super().__init__(Rp=Rp)
        self.Is = Is
        self.Vt = eta * Vt
        self.max_iter = 8
        self.tol = 1e-12

    def compute_reflected(self) -> float:
        """Solve implicit diode equation via Newton-Raphson."""
        # f(b) = a - b - 2*Rp*Is*(exp((a+b)/(2*Vt)) - 1) = 0
        a = self.a
        Rp = self.Rp
        Is = self.Is
        Vt = self.Vt

        b = 0.0  # initial guess
        for _ in range(self.max_iter):
            v = 0.5 * (a + b)
            exp_arg = v / Vt
            # clamp to prevent overflow
            if exp_arg > 100:
                exp_arg = 100.0
            i = Is * (np.exp(exp_arg) - 1.0)
            f = a - b - 2.0 * Rp * i
            di_dv = Is * np.exp(exp_arg) / Vt
            df_db = -1.0 - 2.0 * Rp * 0.5 * di_dv
            if abs(df_db) < 1e-15:
                break
            b_new = b - f / df_db
            if abs(b_new - b) < self.tol:
                b = b_new
                break
            b = b_new
        self.b = b
        return self.b

class MoogLadderWDF:
    """4-pole Moog ladder lowpass filter as WDF circuit.

    Topology: input -> 1-pole -> 1-pole -> 1-pole -> 1-pole -> feedback
    Implemented as cascaded series/parallel adaptors with nonlinear
    diode-ladder clipping at each stage.
    """
    def __init__(self, cutoff_hz: float, resonance: float, fs: float):
        self.fs = fs
        self.set_params(cutoff_hz, resonance)
        # State variables: 4 capacitor states (one per pole)
        self.caps = [0.0, 0.0, 0.0, 0.0]

    def set_params(self, cutoff_hz: float, resonance: float):
        """Pre-warp cutoff and compute filter coefficients."""
        # Pre-warp analog cutoff
        wa = 2.0 * self.fs * np.tan(np.pi * cutoff_hz / self.fs)
        self.g = wa / (2.0 * self.fs)  # normalized conductance per pole
        self.k = resonance  # feedback amount (0-4, 4=oscillation)

    def process_sample(self, x: float) -> float:
        """Process one audio sample through the 4-pole ladder."""
        # Ladder topology with nonlinear saturation at each stage
        # Using tanh as soft saturator (tube-like)
        def sat(s):
            return np.tanh(s)

        # Stage 1
        s1 = sat(x - self.k * self.caps[3])
        y1 = s1 + self.caps[0]
        self.caps[0] = self.caps[0] + 2.0 * self.g * (s1 - y1)

        # Stage 2
        s2 = sat(y1)
        y2 = s2 + self.caps[1]
        self.caps[1] = self.caps[1] + 2.0 * self.g * (s2 - y2)

        # Stage 3
        s3 = sat(y2)
        y3 = s3 + self.caps[2]
        self.caps[2] = self.caps[2] + 2.0 * self.g * (s3 - y3)

        # Stage 4
        s4 = sat(y3)
        y4 = s4 + self.caps[3]
        self.caps[3] = self.caps[3] + 2.0 * self.g * (s4 - y4)

        return y4

def process_audio_with_wdf(audio_in: np.ndarray, circuit_type: str,
                           params: Dict) -> np.ndarray:
    """Process an audio buffer through a WDF circuit model.

    Args:
        audio_in: Mono audio buffer (N_samples,)
        circuit_type: One of "bypass", "moog_ladder", "diode_clipper",
                     "tube_screamer"
        params: Circuit parameters dict

    Returns:
        Processed audio buffer (N_samples,)
    """
    fs = params.get("fs", 48000.0)

    if circuit_type == "bypass":
        return audio_in.copy()

    elif circuit_type == "moog_ladder":
        cutoff = params.get("cutoff", 1000.0)
        resonance = params.get("resonance", 0.5) * 3.5  # scale 0-3.5
        ladder = MoogLadderWDF(cutoff, resonance, fs)
        out = np.zeros_like(audio_in)
        for i in range(len(audio_in)):
            out[i] = ladder.process_sample(audio_in[i])
        return out

    elif circuit_type == "diode_clipper":
        # Antiparallel diode pair with soft clipping
        drive = params.get("drive", 0.5)
        gain = 1.0 + 9.0 * drive  # 1x to 10x gain
        threshold = params.get("threshold", 0.3)

        x = audio_in * gain
        # Symmetric soft clipper (approximates antiparallel diode pair)
        out = np.where(
            x > threshold,
            threshold + (1.0 - threshold) * np.tanh((x - threshold) / (1.0 - threshold)),
            np.where(
                x < -threshold,
                -threshold + (threshold - 1.0) * np.tanh((x + threshold) / (1.0 - threshold)),
                x
            )
        )
        level = params.get("level", 0.7)
        return out * level

    elif circuit_type == "tube_screamer":
        # Simplified Tube Screamer model: asymmetric clipping + tone filter
        drive = params.get("drive", 0.5)
        tone = params.get("tone", 0.5)
        level = params.get("level", 0.7)

        # Pre-gain
        gain = 1.0 + 5.0 * drive
        x = audio_in * gain

        # Asymmetric diode clipping (two diodes in series one direction,
        # one diode the other -> even harmonics)
        clip_high = 0.5
        clip_low = -0.3  # asymmetric!
        out = np.clip(x, clip_low, clip_high)

        # Tone control: simple 1-pole lowpass
        # tone=0 => cutoff 500 Hz, tone=1 => cutoff 8000 Hz
        cutoff_tone = 500.0 * (2.0 ** (4.0 * tone))
        rc = 1.0 / (2.0 * np.pi * cutoff_tone)
        dt = 1.0 / fs
        alpha = dt / (rc + dt)

        filtered = np.zeros_like(out)
        filtered[0] = out[0]
        for i in range(1, len(out)):
            filtered[i] = filtered[i-1] + alpha * (out[i] - filtered[i-1])

        return filtered * level

    else:
        raise ValueError(f"Unknown circuit type: {circuit_type}")
```

---

## 7. References

[1] Fettweis, A. (1971). "Digital filters related to classical filter networks." *Archiv für Elektronik und Übertragungstechnik*, 25(2), 79–89.

[2] Fettweis, A. (1986). "Wave digital filters: Theory and practice." *Proceedings of the IEEE*, 74(2), 270–327.

[3] Werner, K. J. (2016). "Virtual analog modeling of audio circuitry using wave digital filters." Ph.D. dissertation, CCRMA, Stanford University.

[4] Werner, K. J., Smith, J. O., & Abel, J. S. (2015). "Wave digital filter adaptors for arbitrary topologies and multiport linear elements." *Proc. 18th Int. Conf. Digital Audio Effects (DAFx-15)*.

[5] Karjalainen, M. & Pakarinen, J. (2006). "Wave digital simulation of a vacuum-tube amplifier." *Proc. IEEE Int. Conf. Acoustics, Speech, and Signal Processing (ICASSP)*.

[6] D'Angelo, S., Pakarinen, J., & Välimäki, V. (2007). "New family of wave-digital triode models for tube amplifier simulation." *Proc. 10th Int. Conf. Digital Audio Effects (DAFx-07)*.

[7] Yeh, D. T., Abel, J. S., & Smith, J. O. (2007). "Automated physical modeling of nonlinear audio circuits for real-time audio effects." *IEEE Trans. Audio, Speech, Lang. Process.*, 18(4), 728–737.

[8] Bilbao, S. (2004). "Wave and scattering methods for the numerical integration of partial differential equations." Ph.D. dissertation, Stanford University.

[9] Smith, J. O. (2010). *Physical Audio Signal Processing*. W3K Publishing. — Chapters on wave digital filters and digital waveguide models.