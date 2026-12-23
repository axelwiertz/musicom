# Research Report: Commuted Piano Synthesis (CPS) — SP-173

## Summary

| Field | Value |
|---|---|
| **Method ID** | SP-173 |
| **Method Name** | Commuted Piano Synthesis (CPS) |
| **Layer** | absolute (Sound Production — Synthesis Engines / Physical Modeling) |
| **One-Line Description** | Pre-convolves soundboard impulse response with a nonlinear velocity-dependent hammer force pulse into an aggregate excitation wavetable, then drives a dispersive digital waveguide string with it (Smith & Van Duyne 1995). |
| **Candidate Code Path** | `sound/synthesis/commuted_piano.py` |
| **Previous Highest SP** | SP-172 (Wave Digital Filter Physical Modeling) |
| **Next Free SP** | SP-175 (if composition method 174 is counted) or SP-173 (this is the first free sound production SP) |

## SP Summary Table Row Added

```
|| **SP-173** | Commuted Piano Synthesis (CPS) | **Synthesis Engines** | Physical Piano String / Hammer / Soundboard Timbre | Pre-convolves soundboard impulse response with a nonlinear velocity-dependent hammer force pulse into an aggregate excitation wavetable (Smith & Van Duyne 1995). Drives a dispersive digital waveguide string (allpass loop filter for stiffness, gain for loss) with the pre-computed table. Produces authentic piano timbre with inharmonic partials, velocity-dependent attack, and body resonance at $\mathcal{O}(N_{\text{allpass}}+2)$ per sample per voice. Candidate: `sound/synthesis/commuted_piano.py`. |
```

## Line Count

| Metric | Value |
|---|---|
| Lines before (methods_db.md) | 39427 |
| Lines after | 39523 |
| Delta | +96 lines |
| Standalone file | `sound_method_SP-173_CPS.md` (331 lines) |
| Report file | `report_SP-173.md` |

## Complete Section Text Appended

The following section was appended to the "Sound Production Methods Framework" section of `methods_db.md`, immediately after SP-172's detailed section:

```
### Source
Smith, J. O. III & Van Duyne, S. A. (1995). "Commuted Piano Synthesis." *Proceedings of the 1995 International Computer Music Conference*, Banff, pp. 335–342. — Smith, J. O. III (2010). "Physical Audio Signal Processing." W3K Publishing. https://ccrma.stanford.edu/~jos/pasp/ — Smith, J. O. III (2024). "MUS420 Lecture: Piano Synthesis." https://ccrma.stanford.edu/~jos/Piano/

### Layer
**absolute** — Sound Production (Synthesis Engines — Physical Modeling). Generates final audio samples directly from a physical model of the piano (strings, hammer, soundboard). No symbolic intermediate; the output is a waveform. Candidate code path: `sound/synthesis/commuted_piano.py`.

### Paradigm
**Physical Modeling** — the method directly simulates the acoustic physics of the struck string instrument: a nonlinear felt hammer excites a dispersive waveguide string, which couples to a resonant soundboard. Linearity of the body enables the commutation trick that makes polyphonic real-time operation feasible.

### Description
**Commuted Piano Synthesis (CPS)** is a digital waveguide-based physical modeling method that synthesizes piano tones by exploiting commutativity of linear, time-invariant (LTI) components. The piano model decomposes into three main subsystems: (1) a **nonlinear hammer** that applies a velocity-dependent force pulse to the string, (2) a **dispersive lossy string** modeled as a bidirectional digital waveguide with an allpass loop filter for stiffness dispersion and a gain for decay, and (3) a **soundboard/enclosure resonator** that radiates the string vibration as acoustic output.

The key insight — **commutation** — recognizes that the string and body are approximately LTI and therefore commute. This means the body impulse response can be pre-convolved with the hammer force pulse to form a single *aggregate excitation wavetable*. During synthesis, this wavetable is simply "played into" the string waveguide, eliminating the need for an expensive high-order body filter per note. This reduces a complete two-key piano to real-time operation on a single 25 MHz Motorola DSP56001.

### Technical Mechanics (Equations)

[Full equations in the methods_db.md section and standalone sound_method_SP-173_CPS.md]

### Musical Elements Framework

PITCH: Delay length L = f_s/f_0. Inharmonicity from allpass dispersion produces stretched octaves.
RHYTHM: MIDI velocity-driven. Velocity-dependent attack transient duration.
HARMONY: Polyphonic with sympathetic resonance via coupling matrix.
STRUCTURE: MIDI-defined macro-form. Body IR per section.
TEXTURE: Polyphony bound by CPU. Velocity-dependent timbral contrast.

### UnitMatrix Integration

Voices → independent CommutedPianoVoice instances.
Sections → body IR switching per section boundary.
Cell filling → excitation table lookup + waveguide update loop.

### Pitfalls

1. Hammer nonlinearity cannot be commuted — use velocity-indexed linearized tables.
2. Allpass dispersion filter design requires careful pole matching.
3. Fractional delay interpolation needed for accurate pitch.
4. Body IR quality dominates perceived realism.
5. Sympathetic resonance coupling is O(N^2) — use bus architecture for O(N).
6. Velocity layer interpolation to avoid audible stepping.
7. Memory footprint: ~30 MB for 88 notes × 8 velocity layers × 1 second wavetables.

## Quirks and Pitfalls Hit

1. **File structure complexity**: The methods_db.md has two separate summary tables (main composition methods table + SP summary table). SP-173 already existed in the main table as "Deep Energy-Based Model Composition (DEBMC)" with ID `**173**` (no SP- prefix). The SP summary table uses `**SP-NNN**` format. These are distinct numbering systems.

2. **LaTeX double-escape**: The `patch` tool double-escaped backslashes (`\\mathcal{O}` → `\\\\mathcal{O}`). Fixed manually with a second patch.

3. **Sed literal \n**: Using `sed -i '416a\\\n...'` inserted literal `\n` instead of a newline. Fixed with patch.

4. **No SP-173 standalone file existed**: Confirmed no `sound_method_SP-173*.md` or `report_SP-173*.md` files existed before this research.

5. **SP-172/IBC boundary**: SP-172's last pitfall was concatenated with IBC's `### Source` on the same line (formatting bug). Fixed with patch before inserting SP-173 content.

## Verification

- `wc -l /opt/data/projects/Research/CompositionMethods/methods_db.md`: 39523 lines
- Grep for `SP-173` in methods_db.md: confirmed present in both SP summary table (line 417) and detailed section
- Standalone file: `/opt/data/projects/Research/CompositionMethods/sound_method_SP-173_CPS.md` (331 lines)
- Report file: `/opt/data/projects/Research/CompositionMethods/report_SP-173.md`