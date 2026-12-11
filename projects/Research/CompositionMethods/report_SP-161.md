# Report SP-161 — Vector Synthesis (VS)

## Summary

| Field | Value |
|---|---|
| **Method ID** | SP-161 |
| **Acronym** | VS |
| **Method Name** | Vector Synthesis |
| **Layer** | absolute (sound production — Synthesis Engines) |
| **Candidate Code Path** | `sound/synthesis/vector_synthesis.py` |
| **One-Line Description** | Four-oscillator crossfade synthesis via 2D vector plane — bilinear interpolation of independent oscillators (wavetable/saw/pulse/sine/noise/PCM) controlled by joystick/LFO/envelope/automation trajectory |
| **Standalone File** | `sound_method_SP-161_VS.md` |
| **Report File** | `report_SP-161.md` |

## Summary Table Row Added

```
|| **SP-161** | Vector Synthesis (VS) | **Synthesis Engines** | Four-Source Crossfade / Animated Timbre Morphing | Bilinear interpolation of four independent oscillators (wavetable/saw/pulse/sine/noise/PCM) arranged at the corners of a 2D vector plane, controlled by joystick/LFO/envelope/automation trajectory. Equal-power crossfade $g_i=\sqrt{L_i}$ ensures constant perceived loudness during morphs. Per-oscillator independent pitch, waveform, and detune; post-mix resonant filter. $O(N)$ per sample ($N=4$ oscillators). Deterministic per seed, zero-drift safe. Candidate: `sound/synthesis/vector_synthesis.py`. |
```

## File Changes

| File | Before (lines) | After (lines) | Delta |
|---|---|---|---|
| `methods_db.md` | 35933 | 36043 | +110 |

## Detailed Section Appended

The following section was appended to `methods_db.md` under the "Sound Production Methods Framework" section (at the end of the SP summary table, before the detailed method sections):

```
# Vector Synthesis (Method SP-161)

### Source
Sequential Circuits Prophet VS (1986) — Dave Smith, Chris Meyer, Stanley Jungleib. "Introduction to Vector Synthesis," *Electronic Musician* November 1986. Korg Wavestation (1990). Yamaha SY22/TG33 (1991). Wikipedia: Vector synthesis.

### Layer
absolute (sound production — Synthesis Engines). Candidate code path: `sound/synthesis/vector_synthesis.py`.

### Description
Vector Synthesis is a crossfade-matrix synthesis method where four independent sound sources (oscillators, wavetables, noise, or PCM samples) are arranged at the corners of a 2D vector plane. A joystick, LFO, envelope generator, or automation curve drives an (X, Y) control point within this plane; the four source levels are computed from the point's coordinates via bilinear interpolation with equal-power normalization, and the weighted sum of the four sources produces the output signal. Continuous movement of the control point creates evolving, animated timbres that morph smoothly between source types.

### Technical Mechanics
- **Vector plane**: (x, y) ∈ [-1, 1]² with 4 oscillators at corners
- **Bilinear interpolation**: L_A = (1-x)(1+y)/4, L_B = (1+x)(1+y)/4, L_C = (1-x)(1-y)/4, L_D = (1+x)(1-y)/4
- **Equal-power crossfade**: g_i = √(L_i), output = Σ g_i · s_i[n]
- **Trajectory generation**: envelope mode (multi-breakpoint), LFO mode (independent x/y LFOs), automation curve, random walk
- **Per-oscillator**: independent waveform, pitch offset (semitones + cents), detune
- **Post-mix**: resonant lowpass filter (12/24 dB/oct), VCA ADSR, optional chorus
- **Complexity**: O(N) per sample (N=4), deterministic per seed, zero-drift safe

### Musical Elements Framework
- **PITCH**: Independent per-oscillator pitch offsets; vector morph blends pitch registers
- **RHYTHM**: LFO-rate vector motion animates timbre cyclically; audio-rate creates sidebands
- **HARMONY**: Four oscillators play intervals (root, P5, M3, octave); crossfade = chord morph
- **STRUCTURE**: Per-section vector trajectory IS the macro-form
- **TEXTURE**: Source type (saw/pulse/sine/noise/PCM) defines palette; vector position blends them

### UnitMatrix Integration
- **Rows**: Independent vector engines per voice
- **Columns**: Section defines trajectory type, per-oscillator parameters, filter
- **Cells**: Note events + per-cell vector start/end + oscillator overrides
- **Pipeline**: Source stage → filter/effects → spatialization → dynamics → loudness

### Pitfalls
1. Aliasing in wavetable oscillators (use PolyBLEP)
2. Equal-power vs linear crossfade confusion
3. Per-oscillator phase coherence (free-run vs phase-lock)
4. Vector trajectory quantization
5. DC offset from naive oscillators
6. Computational cost (4× voices oscillators)
```

## Technical Mechanics Summary

Vector Synthesis is a 2D morphing synthesis technique. Key equations:

- **Bilinear weights**: $L_A = (1-x)(1+y)/4$, $L_B = (1+x)(1+y)/4$, $L_C = (1-x)(1-y)/4$, $L_D = (1+x)(1-y)/4$ with $\sum L_i = 1$
- **Equal-power**: $g_i = \sqrt{L_i}$, $\sum g_i^2 = 1$
- **Output**: $y[n] = \sum_{i=1}^4 g_i \cdot \text{osc}_i(\phi_i[n])$
- **Phase**: $\phi_i[n+1] = \phi_i[n] + f_i/f_s \pmod 1$, $f_i = f_0 \cdot 2^{(p_i + d_i)/1200}$
- **Trajectory**: envelope (linear waypoint interpolation), LFO (sine/tri/square/S&H), automation curve, or random walk

The technique sits between wavetable synthesis (1D table scan) and additive synthesis (arbitrary partial weights). It is a 2D morph between four fixed sources, with the trajectory as the primary creative parameter. Historical implementations: Sequential Prophet VS (1986, wavetable sources + Curtis CEM3379 filter), Korg Wavestation (1990, wave sequence sources), Yamaha SY22/TG33 (1991, FM + PCM sources).

## Quirks / Pitfalls Hit

1. **Pipe prefix in summary table**: The SP-160 row originally had `||` prefix. After the first patch it got changed to `||||` (4 pipes). Required a second patch to restore `||`. The patch tool's fuzzy matching sometimes doesn't match as expected — must verify the exact number of pipe characters in the table row.

2. **Backslash escaping in LaTeX**: The summary table row contains `$g_i=\sqrt{L_i}$`. The patch tool may double-escape the backslash. Verified the file has the correct single-backslash version.

3. **File position tracking**: The detailed section was appended at line 35935 (after the last method's Pitfalls section at 35933). The summary table row was inserted between SP-160 (line 392) and the blank separator rows.

## Verification

- **Line count**: 35933 → 36043 (+110 lines)
- **Summary row**: `grep "SP-161" methods_db.md | head -1` → line 393: `|| **SP-161** | Vector Synthesis (VS) | ...`
- **Detailed section**: `grep "Method SP-161" methods_db.md` → line 35935: `# Vector Synthesis (Method SP-161)`
- **Standalone file**: `sound_method_SP-161_VS.md` (11,586 bytes)
- **Next free SP ID**: SP-162 (since SP-161 is now taken)