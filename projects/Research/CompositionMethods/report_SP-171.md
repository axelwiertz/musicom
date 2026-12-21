# Report: SP-171 — Pulse Width Modulation Synthesis (PWM)

## Metadata

| Field | Value |
|---|---|
| **Method ID** | SP-171 |
| **Method Name** | Pulse Width Modulation Synthesis (PWM) |
| **Layer** | absolute (Sound Production — Synthesis Engines) |
| **One-line description** | Generates audio from a pulse wave whose duty cycle $D$ is continuously modulated by LFO, envelope, or audio-rate source, sweeping harmonic null positions across the spectrum via the sinc envelope $|c_n| = |A \sin(n\pi D)/(\pi n)|$ |
| **Candidate code path** | `sound/synthesis/pwm_synthesis.py` |
| **Integration Point** | `workflows.musicom_workflow.produce(method="SP-171")` |
| **Next free SP ID** | 172 |
| **Date added** | 2026-12-21 |

## Summary Table Row

```
||| **SP-171** | Pulse Width Modulation Synthesis (PWM) | **Synthesis Engines** | Dynamic Pulse Wave / Classic Analog PWM Timbre | Generates audio from a pulse wave whose duty cycle $D$ is continuously modulated by LFO, envelope, or audio-rate source. Harmonic content follows the sinc envelope $|c_n| = |A \sin(n\pi D)/(\pi n)|$, sweeping null positions across the harmonic series as $D$ varies. PolyBLEP anti-aliasing at both rising and falling edges. $\mathcal{O}(1)$ per sample. Deterministic per seed, zero-drift safe. The classic "one-oscillator chorus" effect: a single PWM oscillator is psychoacoustically equivalent to two detuned sawtooth oscillators. Candidate: `sound/synthesis/pwm_synthesis.py`. |
```

## Line Count

| Measurement | Value |
|---|---|
| Before (methods_db.md) | 38815 lines |
| After (methods_db.md) | 39077 lines |
| Delta | +262 lines |
| Standalone file | 267 lines |

## Files Created

| File | Path |
|---|---|
| Standalone method | `/opt/data/projects/Research/CompositionMethods/sound_method_SP-171_PWM.md` |
| Report | `/opt/data/projects/Research/CompositionMethods/report_SP-171.md` |
| Detailed section | Appended to `methods_db.md` |

## Verification

- `wc -l methods_db.md`: 39077 lines ✓
- `grep "SP-171" methods_db.md`: 2 matches (summary row + detailed section) ✓
- Summary row inserted after SP-170 ✓
- Detailed section appended at end of file ✓

## Technical Mechanics Summary

### Core Equation
A pulse wave $p(t)$ with duty cycle $D$:
$$p(t) = \begin{cases} +A & 0 \le (t \bmod T) < DT \\ -A & DT \le (t \bmod T) < T \end{cases}$$

### Fourier Series
$$c_n = A \frac{\sin(n\pi D)}{\pi n}$$

The harmonic amplitude follows a $|\text{sinc}|$ envelope. Zeros occur at every $n = k/D$ for integer $k$. As $D$ varies, the null positions sweep across the harmonic series — this is the spectral mechanism of PWM.

### Anti-Aliasing (PolyBLEP)
Two PolyBLEP corrections per cycle (rising + falling edges):
$$y[n] = p_{\text{naive}}[n] + \text{blep}(\phi[n]) - \text{blep}((\phi[n] - D) \bmod 1)$$

The cubic polynomial correction (Tale 2009):
$$\text{blep}(t) = \begin{cases}
2(t/\Delta) - (t/\Delta)^2 - 1 & 0 \le t < \Delta \\
(t/\Delta - 1)^2 + 2(t/\Delta - 1) + 1 & 1-\Delta < t < 1 \\
0 & \text{otherwise}
\end{cases}$$

### Complexity
$\mathcal{O}(1)$ per sample per voice. Deterministic per seed, sample-count preserving, zero-drift safe.

### Key Properties
1. **Pitch stability**: $f_0$ is unaffected by modulation — a defining feature distinguishing PWM from FM
2. **Two-oscillator equivalence**: A PWM oscillator is mathematically equivalent to two detuned sawtooths
3. **Harmonic null sweeping**: Duty cycle change moves the $|\text{sinc}|$ zeros across the harmonic series
4. **DC offset**: $D \neq 0.5$ produces DC proportional to $D-0.5$ — must be filtered

## Quirks & Pitfalls Hit

1. **Patch double-pipe formatting**: The summary table rows have inconsistent leading pipe counts (`||`, `|||`, `||||`). SP-169/170 use `|||` (3 pipes). Matched that format.

2. **LaTeX backslash escaping**: The patch tool auto-double-escapes `\` to `\\` in LaTeX math expressions. Verified the patched row rendered correctly with single backslashes.

3. **Large file read**: `methods_db.md` is 39k+ lines / 4.7 MB. Used grep + offset pagination instead of full reads.

4. **End-of-file append**: Detailed sections are appended at the file end after the summary table. The file ends with GCBHC (a concrete composition method), not an SP method. SP-171's detailed section was appended after GCBHC's last pitfall.

5. **SP-170 duplication**: SP-170 "Wave Terrain Synthesis (WTS)" already exists as SP-022 in the summary table (same name, different ID). SP-171 is genuinely new — PWM is not covered by any existing method.

6. **No duplicate check needed**: Grepped for "Pulse Width Modulation", "PWM", "duty cycle" in the methods table — no existing entries.
