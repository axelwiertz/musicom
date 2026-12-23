# Anukari Glass — Nightly Synthesis Report

**Date**: 2026-12-23
**Instrument**: Anukari Glass
**Family**: Synth
**Role**: accent, lead, pad, harmony, texture

## Timbre Identity

A physically-modelled instrument consisting of a **struck metal bar** coupled to a **passive bell resonator** through a 3D coupling field (Anukari-1.1-style resonator network). The bar provides the metallic, glassy attack with inharmonic bar partial ratios (1 : 2.756 : 5.404 : 8.933); energy couples through space to the bell, whose own inharmonic ratios (1 : 2.03 : 2.71 : 4.13 : 5.42) bloom in the sustain. The result is a timbre that **morphs over time** — part struck glass, part ringing bell.

## Engine(s) Chosen

- **Primary**: `anukari_modal.AnukariScene` (sound/synthesis/anukari_modal.py)
- Two `ResonatorObject` instances:
  - **Bar** (kind=`"bar"`, excite=`"strike"`) — at fundamental frequency, impulse excitation
  - **Bell** (kind=`"bell"`, excite=`"silent"`) — at 2× fundamental, purely passive (resonant coupling only)

This is the **first instrument in the KB** to use the `anukari_modal` engine.

## Synthesis Parameters

```python
ANUKARI_DEFAULTS = {
    "bar_damping": 0.8,        # bar decay rate (1/s)
    "bell_damping": 0.25,      # bell decay rate — much lower for long ring
    "coupling_scale": 0.30,    # energy transfer scale between objects
    "coupling_delay": 48,      # inter-object delay in samples
    "brightness": 0.7,         # mode brightness rolloff (0-1)
    "master_lp": 8000.0,       # master lowpass cutoff (Hz)
    "velocity": 1.0,           # strike velocity
    "bell_ratio": 2.0,         # bell pitch ratio (×2 = octave up)
}
```

## Range / Role / Articulations

| Property | Value |
|---|---|
| Range | C3–C7 (48–96) |
| Solo Range | C4–C6 (60–84) |
| Sweet Spot | E4–G5 (64–79) |
| Role | accent, lead, pad, harmony, texture |
| Articulations | ring (default), bright, dark, bell, tap, sustain |

## GM Stand-in Program

**Program 122** (GM FX 1 slot). Reason: Programs 96–121 are occupied by existing instruments. 122–127 are free FX/SFX slots. 122 is the first free slot. The program number is a **MIDI export stand-in only** — the actual audio always comes from the anukari_modal engine, never FluidSynth.

## Registration Proof

```
by_name('anukari_glass') -> <Instrument Anukari Glass (family=Synth, program=122, range=48-96)>
by_program(122) -> <Instrument Anukari Glass (family=Synth, program=122, range=48-96)>
ANUKARI_GLASS -> <Instrument Anukari Glass (family=Synth, program=122, range=48-96)>
Program 122 collisions: NONE

Registry table row:
| Synth | Anukari Glass | 122 | 48–96 | lead, harmony, accent |
```

## Verification Numbers

Single note C5 (MIDI 72, 523.25 Hz), 1.5 s duration:

| Metric | Value |
|---|---|
| Peak amplitude | 0.950 |
| Peak dBFS | **−0.45 dB** |
| RMS | 0.216 |
| RMS dBFS | −13.32 dB |
| Spectral centroid | **812.6 Hz** |
| FFT peak (DC-removed) | **523.3 Hz** (= fundamental ✓) |

### Partial Structure

| Partial | Frequency | Ratio | Rel. Magnitude |
|---|---|---|---|
| 1 (fundamental) | 523.3 Hz | 1.00 | 0.0 dB |
| 2 (bar mode 1) | 1442.0 Hz | **2.76** | −15.9 dB |

The **2.76 ratio** confirms the bar's characteristic inharmonicity — a harmonic string would produce ratio 2.00. The bar's mode 1 at 2.76× fundamental is the classic struck-bar signature (ideal bar: 2.756).

## Quirks

1. **Bell coupling subtle**: The bell (at 2× fundamental, silent excitation) contributes energy primarily through the coupling field. Its partials are present but at lower amplitude than the bar's direct spectrum. Increasing `coupling_scale` (0.30 → 0.45) or decreasing `bell_damping` (0.25 → 0.15) emphasises the bell ring.
2. **Monophonic accent voice**: Best used for single-line melodies or sparse two-note intervals. Dense chords may produce comb-filtering artefacts.
3. **No FluidSynth fallback**: Program 122 has no FluidR3_GM.sf2 preset — this is a pure-synthesis instrument.
4. **First anukari_modal instrument**: New engine, no existing KB instruments use it.

## Files

- `Synth/anukari_glass/anukari_glass.py` — instrument constants + render_note
- `Synth/anukari_glass/instrument.md` — full instrument documentation
- `Synth/anukari_glass/REPORT.md` — this file
- `Synth/anukari_glass/anukari_glass_motif.wav` — C4–E4–G4–C5–E5–G5–C5 arpeggio motif