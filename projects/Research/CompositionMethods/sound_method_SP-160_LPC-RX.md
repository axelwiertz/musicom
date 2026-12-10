# Sound Production Method SP-160 — LPC Residual-Excited Cross-Synthesis (LPC-RX)

**ID:** SP-160 · **Acronym:** LPC-RX · **Layer:** absolute (sound production — Post-Processing / DSP) · **Candidate code path:** `sound/effects/lpc_cross_synthesis.py`

**Produce dispatch:** `produce(midi_path, method="SP-160", params={"carrier_source": "rendered.wav", "modulator_source": "resonance.wav", "lpc_order": 20, "frame_size": 2048, "hop_ratio": 0.5, "pre_emphasis": 0.97, "blend_ratio": 1.0, "dc_block": True})`

---

## Overview

LPC Residual-Excited Cross-Synthesis (LPC-RX) is a source-filter DSP technique that creates hybrid timbres by exchanging the excitation (residual) of one sound with the spectral envelope (all-pole LPC filter) of another. The technique exploits the fundamental property of Linear Predictive Coding: an audio signal can be decomposed into a spectrally flat residual (carrying pitch, transients, and noise microstructure) and an all-pole filter (carrying formants, resonances, and spectral envelope).

When the residual of sound A (the *carrier*) excites the LPC filter of sound B (the *modulator*), the output sounds like "A played through the body of B" — speech can sound like wind, a violin can sound like a bell, or a drum can sound like a resonant cavity. This is fundamentally different from spectral cross-synthesis (SP-031), which operates on magnitude STFT envelopes and discards phase, and from cepstral liftering (SP-061), which operates in the quefrency domain. LPC-RX preserves the full phase content and temporal microstructure of the carrier's residual.

---

## Mathematical Framework

### 1. LPC Analysis (Autocorrelation Method, Levinson-Durbin)

For a windowed frame $x_m[n] = w[n] \, x[n + mR]$ of length $N$ (Hann window), the LPC model assumes the current sample is a linear combination of $p$ past samples plus an excitation residual:

$$x_m[n] = \sum_{k=1}^{p} a_k x_m[n-k] + e_m[n]$$

**Step 1: Autocorrelation**

$$R[i] = \sum_{n=0}^{N-1-i} x_m[n] \, x_m[n+i], \quad i = 0, 1, \dots, p$$

**Step 2: Levinson-Durbin Recursion**

Initialize:
$$E^{(0)} = R[0]$$

For $i = 1, 2, \dots, p$:
$$k_i = \frac{R[i] - \sum_{j=1}^{i-1} a_j^{(i-1)} R[i-j]}{E^{(i-1)}}$$
$$a_i^{(i)} = k_i$$
$$a_j^{(i)} = a_j^{(i-1)} - k_i a_{i-j}^{(i-1)}, \quad j = 1, \dots, i-1$$
$$E^{(i)} = (1 - k_i^2) E^{(i-1)}$$

Final coefficients: $a_k = a_k^{(p)}$. The reflection coefficients $k_i$ must satisfy $|k_i| < 1$ for filter stability — clip them to $\pm 0.999$ if exceeded.

**Step 3: Residual Extraction**

The residual is the prediction error:
$$e_m[n] = x_m[n] - \sum_{k=1}^{p} a_k x_m[n-k]$$

For a well-modeled signal, $e_m[n]$ is spectrally flat (white). For voiced speech, it contains periodic impulses at the pitch period. For noisy/unvoiced signals, it resembles white noise.

### 2. Pre-Emphasis / De-Emphasis

The spectral tilt of natural sounds biases the LPC solution toward the high-energy low frequencies. A first-order pre-emphasis filter conditions the signal before analysis:

$$x'[n] = x[n] - \mu \, x[n-1], \quad \mu = 0.97$$

The de-emphasis filter after synthesis recovers the original spectral tilt:

$$y[n] = y'[n] + \mu \, y[n-1]$$

### 3. Cross-Synthesis Filtering

The carrier residual $e_c[n]$ is passed through the modulator's all-pole synthesis filter:

$$H_m(z) = \frac{1}{1 - \sum_{k=1}^{p} a_k^{(m)} z^{-k}}$$

In the time domain (direct form II transposed):
$$y_m[n] = e_c[n] - \sum_{k=1}^{p} a_k^{(m)} y_m[n-k]$$

This is an IIR filter of order $p$. The filter state vector carries across frame boundaries to prevent clicks.

### 4. Overlap-Add Reconstruction

Frames are synthesized independently and overlap-added:

$$y[n] = \sum_m w[n - mR] \, y_m[n - mR]$$

The window $w[n]$ satisfies the constant overlap-add (COLA) condition:
$$\sum_m w[n - mR] = 1$$

For 50% overlap Hann window ($R = N/2$), COLA holds exactly.

### 5. Complexity

| Stage | Cost | Notes |
|-------|------|-------|
| Autocorrelation | $O(Np)$ | $N$ = frame size, $p$ = LPC order |
| Levinson-Durbin | $O(p^2)$ | $p \ll N$ typically |
| IIR synthesis | $O(N)$ per frame | Direct form II, $p$ multiply-adds per sample |
| Total | $O(Np + p^2)$ analysis, $O(N)$ synthesis | Real-time at 44.1 kHz with $N=2048$, $p=20$ |

---

## Python / NumPy Implementation Sketch

```python
import numpy as np
from scipy.linalg import solve_toeplitz
from scipy.signal import lfilter

def levinson_durbin(R, order):
    """Solve Yule-Walker equations via Levinson-Durbin recursion.
    
    Args:
        R: autocorrelation array R[0..order]
        order: LPC order p
    Returns:
        a: LPC coefficients [a1..ap]
        E: residual variance
        k: reflection coefficients
    """
    a = np.zeros(order + 1)
    a[0] = 1.0
    E = R[0]
    k = np.zeros(order)
    
    for i in range(1, order + 1):
        # Compute reflection coefficient k_i
        sum_k = R[i]
        for j in range(1, i):
            sum_k += a[j] * R[i - j]
        k[i - 1] = -sum_k / E
        
        # Update filter coefficients (a is [1, a1, a2, ...])
        a_new = a.copy()
        for j in range(1, i):
            a_new[j] = a[j] + k[i - 1] * a[i - j]
        a_new[i] = k[i - 1]
        a = a_new
        
        # Update residual energy
        E = E * (1 - k[i - 1]**2)
        
        # Stability check
        if abs(k[i - 1]) >= 1.0:
            k[i - 1] = 0.999 * np.sign(k[i - 1])
            E = 0  # reset energy on instability
            
    return a[1:], E, k  # return [a1..ap]

def lpc_analysis(x, order=20, pre_emp=0.97):
    """LPC analysis on a single frame.
    
    Args:
        x: input frame (1D array)
        order: LPC order
        pre_emp: pre-emphasis coefficient
    Returns:
        a: LPC coefficients (length order)
        residual: prediction error
        E: residual variance
    """
    # Pre-emphasis
    x = lfilter([1, -pre_emp], [1], x)
    
    # Autocorrelation
    N = len(x)
    R = np.correlate(x, x, mode='full')[N-1:N+order]
    
    # Solve for LPC coefficients
    a, E, _ = levinson_durbin(R, order)
    
    # Residual (prediction error)
    residual = lfilter(a, [1], x)
    
    return a, residual, E

def lpc_cross_synthesis(carrier, modulator, order=20, 
                         frame_size=2048, hop_ratio=0.5,
                         pre_emp=0.97, blend=1.0):
    """LPC Residual-Excited Cross-Synthesis.
    
    Args:
        carrier: carrier audio (1D array) — provides residual
        modulator: modulator audio (1D array) — provides LPC filter
        order: LPC analysis order
        frame_size: analysis window size
        hop_ratio: overlap ratio (0.5 = 50% overlap)
        pre_emp: pre-emphasis coefficient
        blend: blend ratio (0=carrier, 1=full cross-synthesis)
    Returns:
        output: cross-synthesized audio
    """
    hop = int(frame_size * hop_ratio)
    
    # Create Hann window
    window = np.hanning(frame_size)
    # Normalize for COLA at 50% overlap
    window = window / np.sqrt(hop_ratio * frame_size)
    
    # Number of frames
    n_frames = int(np.ceil(len(carrier) / hop)) + 2
    output_len = (n_frames - 1) * hop + frame_size
    output = np.zeros(output_len)
    filter_state = np.zeros(order)  # IIR state across frames
    
    for i in range(n_frames):
        start = i * hop
        # Extract carrier frame
        c_frame = np.zeros(frame_size)
        if start < len(carrier):
            end = min(start + frame_size, len(carrier))
            c_frame[:end - start] = carrier[start:end]
        
        # Extract modulator frame
        m_frame = np.zeros(frame_size)
        if start < len(modulator):
            end = min(start + frame_size, len(modulator))
            m_frame[:end - start] = modulator[start:end]
        
        # Skip silent frames
        if np.max(np.abs(c_frame)) < 1e-10 or np.max(np.abs(m_frame)) < 1e-10:
            if blend > 0:
                filter_state = np.zeros(order)  # reset state on silence
            continue
        
        # Window both
        c_win = c_frame * window
        m_win = m_frame * window
        
        # LPC analysis on modulator (get filter coefficients)
        a_mod, _, _ = lpc_analysis(m_win, order, pre_emp)
        
        # LPC analysis on carrier (get residual)
        _, residual_carrier, _ = lpc_analysis(c_win, order, pre_emp)
        
        # Cross-synthesis: filter carrier residual through modulator's LPC filter
        # Direct form II transposed: y[n] = x[n] - sum(a[k] * y[n-k])
        syn_frame = np.zeros(frame_size)
        state = filter_state.copy()
        for n in range(frame_size):
            y = residual_carrier[n] - np.dot(a_mod, state)
            syn_frame[n] = y
            state = np.roll(state, 1)
            state[0] = y
        
        filter_state = state  # carry state to next frame
        
        # De-emphasis
        syn_frame = lfilter([1], [1, -pre_emp], syn_frame)
        
        # Blend with original carrier
        if blend < 1.0:
            syn_frame = blend * syn_frame + (1 - blend) * c_win
        
        # Overlap-add
        output[start:start + frame_size] += syn_frame * window
    
    # Normalize
    peak = np.max(np.abs(output))
    if peak > 0:
        output = output / peak * 0.95
    
    return output[:len(carrier)]


# Example usage
if __name__ == "__main__":
    import soundfile as sf
    
    # Load carrier (e.g., speech) and modulator (e.g., wind texture)
    carrier, sr = sf.read("speech.wav")
    modulator, _ = sf.read("wind.wav")
    
    # Cross-synthesize: speech through wind's spectral envelope
    output = lpc_cross_synthesis(
        carrier, modulator,
        order=20, frame_size=2048, hop_ratio=0.5,
        pre_emp=0.97, blend=1.0
    )
    
    sf.write("speech_wind_cross.wav", output, sr)
```

---

## Musical Elements Framework

### PITCH
The carrier's fundamental frequency and pitch contour are fully preserved in the residual (the pitch pulses in $e_c[n]$ survive the LPC inverse filtering). The modulator's filter does not alter the carrier's pitch — it only shapes the spectral envelope. This means the output pitch = carrier pitch × modulator spectral envelope. For formant-preserving pitch shifting, resample the residual before synthesis.

### RHYTHM
The carrier's temporal envelope — attack transients, rhythmic onsets, duration, noise bursts — is fully contained in the residual. LPC inverse filtering is linear and time-invariant within each frame, so onset timing is preserved exactly. The modulator's filter has no temporal effect beyond its impulse response ringing (which can add a slight "tail" or "bloom" to each transient).

### HARMONY
The modulator's spectral envelope determines the harmonic/timbral character:
- **Voiced modulator** (vowels, instrument tones): the modulator's formant structure (vowel quality, instrument body resonance) is imposed on the carrier. A carrier speech residual through a violin modulator's filter sounds like "violin speech."
- **Inharmonic modulator** (bells, gongs, cymbals): the modulator's inharmonic spectral peaks produce metallic/bell-like coloring of the carrier's pitch.
- **Noise modulator** (wind, water, friction): the output inherits the modulator's spectral centroid and bandwidth, producing ethereal/ambient hybrid textures.

### STRUCTURE
Frame-by-frame LPC analysis allows time-varying modulator filters. A structured modulator trajectory (e.g., vowel sequence "ah→ee→oo" or instrument resonance morph "body→bell→plate") creates a macro-form arc. The carrier's structure (intro-verse-chorus) is preserved in the residual's temporal envelope.

### TEXTURE
The residual's noise content (frication, breath noise, bow scratch) is preserved. Texture ranges from:
- **Clean pitched**: impulsive residual (voiced speech, cello) through resonant modulator = clear pitched hybrid
- **Gritty/noisy**: turbulent residual (whisper, wind, cymbal) through modulator = rough/ethereal texture
- **Sparse**: low-energy residual through resonant modulator = ringing/plucked effect

---

## UnitMatrix Integration

### Pipeline Placement

```
[Per-voice synthesis (SP-001/029/141)]
    ↓  rendered WAV per voice
[LPC Cross-Synthesis (SP-160)]  ← modulator sources per voice
    ↓  cross-synthesized per voice
[Mix / Loudness (SP-126)]
    ↓
[Dither / Render (SP-122)]
```

### Rows (Voices)
Each UnitMatrix voice can have its own carrier-modulator pair:
- **Voice 0**: carrier = vocal, modulator = wind texture → "speaking wind"
- **Voice 1**: carrier = bass, modulator = bell resonance → "ringing bass"
- **Voice 2**: carrier = hi-hat, modulator = room reverb → "resonant percussion"

Per-voice LPC parameters (order $p$, pre-emphasis $\mu$, blend $\alpha$) are independent.

### Sections (Columns)
Sections define the modulator source selection. A section change can swap the modulator sample or adjust the blend ratio, creating a timbral arc:
- Section A: modulator = "ah" vowel, blend = 0.5
- Section B: modulator = "ee" vowel, blend = 1.0
- Section C: modulator = bell strike, blend = 0.8

### Cells (MusicUnit)
Each cell $U_{v,s}$ carries:
- `carrier_path`: path to rendered audio for this voice-section
- `modulator_path`: path to spectral template audio
- `lpc_order`: filter order $p$ (6–40)
- `frame_size`: analysis window in samples (512–4096)
- `pre_emphasis`: $\mu$ coefficient (0.9–0.99)
- `blend_ratio`: $\alpha \in [0,1]$ (0 = carrier only, 1 = full cross-synthesis)

---

## References

1. Atal, B. S., & Hanauer, S. L. (1971). "Speech analysis and synthesis by linear prediction of the speech wave." *The Journal of the Acoustical Society of America*, 50(2B), 637–655.
2. Markel, J. D., & Gray, A. H. (1976). *Linear Prediction of Speech*. Springer-Verlag.
3. Makhoul, J. (1975). "Linear prediction: A tutorial review." *Proceedings of the IEEE*, 63(4), 561–580.
4. Kim, H.-S. (2015). "Linear Predictive Coding is All-Pole Resonance Modeling." CCRMA, Stanford University. https://ccrma.stanford.edu/~hskim08/lpc/
5. Rabiner, L. R., & Schafer, R. W. (1978). *Digital Processing of Speech Signals*. Prentice-Hall.