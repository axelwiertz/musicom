# Sound Production Method SP-152 — Triode Vacuum Tube Preamplifier Modeling (TVTPM)

**Layer:** absolute (Post-Processing / DSP)

**Candidate code path:** `sound/effects/tube_preamp.py`

**One-line description:** Models a Class-A common-cathode triode vacuum tube gain stage via the Koren five-parameter nonlinear equations ($\mu$, $K_p$, $K_{g1}$, $K_{vb}$, $E_x$), solved with Newton-Raphson iteration in the plate-load algebraic loop, producing frequency-dependent saturation with dominant 2nd harmonic (4:1 even/odd ratio at moderate drive) and program-dependent dynamic compression from power-supply sag.

---

## Technical Mechanics

### 1. Koren Triode Plate Current Model

The Koren model (1996) describes the triode plate current $I_p$ as a function of plate voltage $V_p$ and grid voltage $V_g$ with five tube-specific parameters:

$$a = \frac{1}{\mu} + \frac{V_g}{\sqrt{K_{vb} + V_p^2}}$$
$$b = K_p \cdot a$$
$$E_1 = \frac{V_p}{K_p} \cdot \ln(1 + e^{b})$$
$$I_p = \frac{E_1^{E_x}}{K_{g1}} \cdot \frac{1 + \operatorname{sgn}(E_1)}{2}$$

The $\ln(1+e^x)$ construction is a smooth approximation of $\max(0, x)$, providing gradual turn-on (asymmetric 2nd harmonic) rather than an abrupt switch at cutoff.

### 2. Grid Current Model (Dempwolf formulation)

When the grid swings positive relative to the cathode, grid current flows — a critical source of asymmetric clipping:

$$I_g = G_g \cdot \left(\frac{1}{C_g} \cdot \ln(1 + e^{C_g V_g})\right)^\xi + I_{g0}$$

Typical 12AX7 parameters: $G_g = 1.5 \times 10^{-4}$, $C_g = 4$, $\xi = 1.5$, $I_{g0} = 10^{-9}$.

### 3. Common-Cathode Stage Algebraic Loop

The tube is loaded by a plate resistor $R_L$ and B+ supply $V_{BB}$:

$$V_p = V_{BB} - I_p(V_p, V_g) \cdot R_L$$

This is a nonlinear algebraic equation in $V_p$ because $I_p$ depends on $V_p$. Solve per sample via Newton-Raphson:

$$F(V_p) = V_p - V_{BB} + I_p(V_p, V_g) \cdot R_L$$
$$F'(V_p) = 1 + R_L \cdot \frac{\partial I_p}{\partial V_p}$$

where:

$$\frac{\partial I_p}{\partial V_p} = \frac{E_x \cdot E_1^{E_x-1}}{K_{g1}} \cdot \frac{\partial E_1}{\partial V_p}$$

$$\frac{\partial E_1}{\partial V_p} = \frac{\ln(1+e^b)}{K_p} + \frac{V_p}{K_p} \cdot \frac{e^b}{1+e^b} \cdot K_p \cdot \left( -\frac{V_g \cdot V_p}{(K_{vb}+V_p^2)^{3/2}} \right)$$

Iterate: $V_p^{(k+1)} = V_p^{(k)} - F(V_p^{(k)}) / F'(V_p^{(k)})$

Convergence in 3–5 iterations. Damped steps ($\alpha=0.5$) for the first 3 iterations when far from solution.

### 4. Output Voltage

$$V_{out} = V_p = V_{BB} - I_p(V_p, V_g) \cdot R_L$$

The output is inverted relative to input (common-cathode topology): positive grid swing → more plate current → more voltage drop across $R_L$ → lower $V_{out}$.

### 5. Frequency-Shaping Filters

Three single-pole filters model the reactive elements:

**Cathode bypass** (shelving low-frequency cut, with gain boost above $f_c$):

$$H_c(s) = \frac{R_k + 1/sC_k}{R_k} \quad\Rightarrow\quad H_c(z) = \frac{b_0 + b_1 z^{-1}}{1 + a_1 z^{-1}}$$

where $f_c = 1/(2\pi R_k C_k)$.

**Miller capacitance** (lowpass from $C_M = C_{gp}(1+A_v)$):

$$f_{3dB} = \frac{1}{2\pi R_s C_M}, \quad C_M = C_{gp}\left(1 + \frac{V_{BB} - V_{pq}}{V_{T}}\right)$$

Implemented as a one-pole lowpass: $y[n] = \alpha x[n] + (1-\alpha) y[n-1]$, $\alpha = 1 - e^{-2\pi f_c/f_s}$.

**Coupling capacitor** (DC-blocking highpass):

$$H_o(s) = \frac{sR_{in}C_o}{1 + sR_{in}C_o} \quad\Rightarrow\quad H_o(z) = \frac{b_0(1 - z^{-1})}{1 + a_1 z^{-1}}$$

### 6. Power Supply Sag

The B+ supply voltage drops under heavy current draw:

$$V_{BB}(t) = V_{BB0} - I_{total}(t) \cdot R_{ps}$$

The sag recovery is modeled as a one-pole lowpass with time constant $\tau = R_{ps} C_{ps}$ (typically 40–100 ms). This creates program-dependent compression.

### 7. Python/NumPy Implementation Sketch

```python
import numpy as np

# Koren tube parameters: 12AX7
TUBE_12AX7 = {
    'mu': 100.0, 'Kp': 600.0, 'Kg1': 1060.0, 'Kvb': 300.0, 'Ex': 1.4
}

def koren_Ip(Vp, Vg, params):
    """Plate current from Koren model (vectorized)."""
    a = 1.0/params['mu'] + Vg / np.sqrt(params['Kvb'] + Vp**2)
    b = params['Kp'] * a
    E1 = (Vp / params['Kp']) * np.log(1 + np.exp(b))
    Ip = np.where(E1 > 0,
                  (E1**params['Ex']) / params['Kg1'],
                  0.0)
    return Ip

def koren_dIp_dVp(Vp, Vg, params):
    """Analytical derivative dIp/dVp."""
    mu, Kp, Kg1, Kvb, Ex = [params[k] for k in ['mu','Kp','Kg1','Kvb','Ex']]
    a = 1.0/mu + Vg / np.sqrt(Kvb + Vp**2)
    b = Kp * a
    eb = np.exp(b)
    sig = eb / (1 + eb)  # sigmoid(b)
    E1 = (Vp / Kp) * np.log(1 + eb)
    dE1_dVp = np.log(1+eb)/Kp + (Vp/Kp) * sig * Kp * (-Vg*Vp / (Kvb+Vp**2)**1.5)
    dIp_dE1 = Ex * np.where(E1 > 0, E1**(Ex-1)/Kg1, 0.0)
    return dIp_dE1 * dE1_dVp

def tube_stage(x, fs=44100, tube='12AX7', drive_db=0.0, V_BB=250.0,
               R_L=100e3, R_k=1.5e3, C_k=22e-6, C_o=0.022e-6,
               R_in=1e6, R_ps=0.0, C_ps=47e-6, oversample=2):
    """
    Full tube preamp stage processing.
    
    Parameters
    ----------
    x : ndarray, shape (N,) — input signal, normalized to ±1.0
    fs : float — sample rate (Hz)
    tube : str — tube type key
    drive_db : float — input gain before grid (dB)
    V_BB : float — B+ supply voltage (V)
    R_L : float — plate load resistor (Ω)
    R_k : float — cathode resistor (Ω)
    C_k : float — cathode bypass capacitor (F), 0 = no bypass
    C_o : float — coupling capacitor (F)
    R_in : float — next stage input resistance (Ω)
    R_ps : float — power supply impedance (Ω), 0 = no sag
    C_ps : float — power supply capacitance (F)
    oversample : int — oversampling factor (2 or 4)
    """
    params = TUBE_12AX7  # lookup table
    
    # Oversample
    if oversample > 1:
        x_os = _upsample(x, oversample)
    else:
        x_os = x.copy()
    
    fs_os = fs * oversample
    
    # Pre-gain: 0 dBFS → 2 Vpk
    drive_linear = 10**(drive_db / 20.0)
    Vgk_in = x_os * 2.0 * drive_linear
    
    # Bias voltage (self-bias via cathode resistor)
    V_bias = _compute_bias(params, V_BB, R_L, R_k)
    Vgk_in -= V_bias
    
    # Cathode bypass filter
    if C_k > 0:
        fc_k = 1.0 / (2 * np.pi * R_k * C_k)
        alpha_k = 1 - np.exp(-2 * np.pi * fc_k / fs_os)
        # Shelving filter implementation
        Vgk = _shelving_filter(Vgk_in, alpha_k)
    else:
        Vgk = Vgk_in
    
    # Miller capacitance lowpass
    C_gp = 1.7e-12  # 12AX7 grid-plate capacitance
    Av = 60  # approximate open-loop gain
    C_M = C_gp * (1 + Av)
    R_s = 1e5  # source impedance
    fc_M = 1.0 / (2 * np.pi * R_s * C_M)
    alpha_M = 1 - np.exp(-2 * np.pi * fc_M / fs_os)
    Vgk = _one_pole_lpf(Vgk, alpha_M)
    
    # Newton-Raphson solve per sample
    y = np.zeros_like(Vgk)
    Vp_prev = V_BB - R_L * 1e-3  # initial guess: ~1 mA
    
    for n in range(len(Vgk)):
        Vg = Vgk[n]
        Vp = Vp_prev
        
        for _ in range(10):
            Ip = koren_Ip(Vp, Vg, params)
            F = Vp - V_BB + Ip * R_L
            if abs(F) < 1e-9:
                break
            dF = 1.0 + R_L * koren_dIp_dVp(Vp, Vg, params)
            Vp -= F / dF
            Vp = np.clip(Vp, 0, V_BB)  # physical bounds
        
        y[n] = Vp
        Vp_prev = Vp
    
    # Coupling capacitor highpass
    fc_o = 1.0 / (2 * np.pi * R_in * C_o)
    alpha_o = 1 - np.exp(-2 * np.pi * fc_o / fs_os)
    y = _one_pole_hpf(y, alpha_o)
    
    # Normalize output to ±1.0
    V_pp = np.max(y) - np.min(y)
    if V_pp > 0:
        y = (y - np.mean(y)) / (V_pp / 2)
    
    # Downsample
    if oversample > 1:
        y = _downsample(y, oversample)
    
    return y


def _compute_bias(params, V_BB, R_L, R_k, tol=1e-6):
    """Solve for self-bias voltage via fixed-point iteration."""
    Vg = -1.0  # initial guess
    for _ in range(50):
        Vp = V_BB - koren_Ip(V_BB - Vg, Vg, params) * R_L
        Vg_new = -koren_Ip(Vp, Vg, params) * R_k
        if abs(Vg_new - Vg) < tol:
            break
        Vg = Vg_new
    return Vg


def _one_pole_lpf(x, alpha):
    y = np.zeros_like(x)
    for n in range(1, len(x)):
        y[n] = alpha * x[n] + (1 - alpha) * y[n-1]
    return y


def _one_pole_hpf(x, alpha):
    y = np.zeros_like(x)
    for n in range(1, len(x)):
        y[n] = alpha * (y[n-1] + x[n] - x[n-1])
    return y


def _shelving_filter(x, alpha):
    """First-order shelving highpass (low-cut)."""
    # Simplified: one-pole HPF with DC gain compensation
    return _one_pole_hpf(x, alpha)


def _upsample(x, factor):
    n = len(x)
    y = np.zeros(n * factor)
    y[::factor] = x
    # Simple linear interpolation
    for i in range(1, n * factor - 1):
        if i % factor != 0:
            t = (i % factor) / factor
            idx = i // factor
            y[i] = (1 - t) * x[idx] + t * x[min(idx+1, n-1)]
    return y


def _downsample(x, factor):
    # Anti-alias LPF before decimation
    fc = 0.45 / factor
    alpha = 1 - np.exp(-2 * np.pi * fc)
    x_lp = _one_pole_lpf(x, alpha)
    return x_lp[::factor]
```

### 8. Tube Parameter Reference

| Tube | $\mu$ | $K_p$ | $K_{g1}$ | $K_{vb}$ | $E_x$ | $g_m$ (mA/V) | $r_p$ (kΩ) | Application |
|------|-------|-------|-----------|----------|-------|-------------|------------|-------------|
| 12AX7 | 100 | 600 | 1060 | 300 | 1.4 | 1.6 | 62.5 | High-gain preamp (Fender, Marshall, Vox) |
| 12AU7 | 20 | 400 | 1100 | 400 | 1.3 | 2.2 | 9.1 | Low-gain driver, phase inverter |
| 12AT7 | 70 | 500 | 1300 | 350 | 1.4 | 4.5 | 15.6 | Medium-gain, reverb driver |
| ECC88 | 33 | 300 | 1200 | 300 | 1.5 | 12.5 | 2.6 | Hi-fi preamp, microphone |
| 6DJ8 | 33 | 200 | 1500 | 200 | 1.5 | 12.5 | 2.6 | Compact hi-fi equivalent |

### 9. Computational Cost

- Koren equation evaluation: ~15 FLOPs
- Grid current: ~10 FLOPs
- NR iteration (3–5 iters): ~100–170 FLOPs per sample
- Filters (3 one-pole): ~15 FLOPs per sample
- Total: ~150–200 FLOPs per sample per voice
- With 2× oversampling: ~300–400 FLOPs per original sample per voice
- For 16 voices at 44.1 kHz: ~212–282 MFLOPs — well within CPU budget for offline render, marginal for real-time on a single core. Use lookup table for real-time.

---

## References

1. Koren, N. (1996). "Improved vacuum tube models for SPICE simulations." *Glass Audio* 8(5), 8–15.
2. Karjalainen, M. et al. (2006). "Wave digital simulation of a vacuum-tube amplifier." *Proc. DAFx-06*, Montreal, 11–16.
3. Pakarinen, J. & Karjalainen, M. (2010). "Enhanced wave digital triode model for real-time tube amplifier emulation." *IEEE Trans. Audio, Speech, Lang. Process.* 18(4), 738–746.
4. Dempwolf, M. & Zölzer, U. (2011). "A physically-motivated triode model for circuit simulations." *Proc. DAFx-11*, Paris.
5. Leach, W. M. (1995). "SPICE models for vacuum-tube amplifiers." *J. Audio Eng. Soc.* 43(3), 131–139.
6. Yeh, D. T. (2009). "A review of digital techniques for modeling vacuum-tube guitar amplifiers." *Computer Music Journal* 33(2), 85–100.
7. Cohen, I. & Helie, T. (2012). "Measures and models of real triodes, for the simulation of guitar amplifiers." *Proc. DAFx-12*, York.