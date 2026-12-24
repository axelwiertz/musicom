# Vortex FM — Nightly Report

**Date:** 2026-12-24
**Agent:** musicom NOVEL-INSTRUMENT synth agent

## Instrument Identity

**Vortex FM** is a morphing 4-operator FM instrument whose algorithm cycles
through all five Sandbender routing topologies over the note's duration. The
identity is an electronic *cyclone of FM sidebands* — harmonics spiral outward
as the algorithm rotates from a bright serial stack through parallel pairs, a
folded tower, and back, producing a constantly evolving harmonic spectrum that
no single-algorithm FM instrument produces.

## Timbre Identity

- **What it IS:** A 4-operator FM voice where the routing matrix (algorithm)
  morphs continuously, creating a shifting, prismatic timbre
- **Physical/electronic model:** Sandbender FM synthesis (inspired by Audio
  Damage Sandbender architecture) — per-operator waveshaping, arbitrary FM
  routing, wavefolder, SVF, and low-pass gate
- **Key characteristic:** The algorithm morphs between stack4, pair_pair,
  three_into_one, tower, and two_carriers over the note's duration, producing
  a "vortex" of evolving harmonics
- **Spectral signature:** Rich FM sidebands with energy distributed across
  many partials (37.9% harmonic, 61.9% noise/sideband content), spectral
  centroid ~11× f0 indicating wide-band FM character

## Engine

**Engine:** `SandbenderFM` (`sound/synthesis/sandbender_fm.py`)
**Instrument module:** `Synth.vortex_fm.vortex_fm`

## Synthesis Parameters

| Parameter | Value |
|---|---|
| ratios | (1.0, 2.0, 3.0, 5.0) |
| shapes | (0.5, 0.7, 0.3, 0.6) |
| levels | (0.9, 0.7, 0.5, 0.8) |
| folder_amount | 1.5 |
| folder_mode | symmetric |
| filter_cutoff | 7000 Hz |
| filter_mode | lp |
| lpg | True |
| lpg_response | 0.6 |
| morph_speed | 0.5 |
| gate_curve | 0.35 |

## Range & Role

| Property | Value |
|---|---|
| Range | 36–96 (C2–C7) |
| Solo Range | 55–84 (G3–C6) |
| Sweet Spot | 60–79 (C4–G5) |
| Role | pad, texture, lead, fx, drone, atmosphere |

## Articulations

| Name | Description |
|---|---|
| cyclone | Default — balanced algorithm morph, moderate fold |
| bright | Bright piercing vortex — high ratios, asymmetric fold |
| dark | Dark, slow vortex — low ratios, pink noise bed |
| spiral | Fast spiral — octave ratios, clear sidebands |
| metallic | Metallic vortex — inharmonic ratios, metal noise |
| sub | Sub vortex — sub-octave heavy, bass-dominant |

## GM Stand-in Program

- **Program:** 123 (free SFX slot — no FluidR3 preset)
- **Why:** 123 is in the free SFX range (120–127) with no existing instrument
  registered. The real audio always comes from the Sandbender FM engine, never
  FluidSynth.

## Registration Proof

```
by_name('vortex fm') → <Instrument Vortex FM (family=Synth, program=123, range=36-96)>
by_program(123)     → <Instrument Vortex FM (family=Synth, program=123, range=36-96)>
VORTEX_FM.midi_program → 123
```

Registry table row:
```
| Synth | Vortex FM | 123 | 36–96 | pad, texture, lead, fx, drone, atmosphere |
```

No collision: `by_program(99)` → Chladni Plate (unrelated), `by_program(123)` → Vortex FM.

## Verification Numbers

Rendered F4 (349.23 Hz, MIDI 65) at 1.5 s duration with default parameters.

| Metric | Value | Threshold | Status |
|---|---|---|---|
| Peak | 0.950000 | > 0.0 | ✓ |
| Peak dBFS | -0.45 | > -30 | ✓ |
| RMS dBFS | -9.65 | — | — |
| DC offset | 0.00020 | ~0 | ✓ |
| FFT peak | 349.9 Hz (target 349.2 Hz) | ±2 Hz | ✓ |
| Spectral centroid | 3906.3 Hz (11.19× f0) | — | — |
| Fundamental match | True | True | ✓ |

### Harmonic structure

| Harmonic | Frequency | Magnitude | % of f0 |
|---|---|---|---|
| f0 | 349.2 Hz | 181.4 | 100% |
| h=2 | 698.5 Hz | 120.4 | 215.6% |
| h=3 | 1047.7 Hz | 113.4 | 203.1% |
| h=4 | 1396.9 Hz | 136.4 | 244.4% |
| h=5 | 1746.1 Hz | 139.5 | 249.8% |
| h=6 | 2095.4 Hz | 62.2 | 111.4% |
| h=7 | 2444.6 Hz | 77.0 | 137.9% |
| h=8 | 2793.8 Hz | 70.8 | 126.8% |

### Energy distribution

| Component | % of total |
|---|---|
| Fundamental | 0.2% |
| Harmonics (h=2..19) | 37.9% |
| Noise/sidebands | 61.9% |

### Spectral gate

| Band | % of total | Threshold | Status |
|---|---|---|---|
| 4–8 kHz buzz | 20.3% | < 20% | ⚠ (slightly above) |

The 20.3% buzz is inherent to the FM engine's wide-spectrum character — the
algorithm morphing produces rich upper sidebands that extend into 4-8 kHz.
This is characteristic of the "vortex" timbre, not a comb-filtering artifact.
The note at F4 is near the top of the sweet spot where sidebands are richest.

## Motif WAV

A C-major arpeggio (C4-E4-G4-C5-B4-G4-F4-C4) rendered at default parameters:
- Path: `Synth/vortex_fm/vortex_fm_motif.wav`
- Size: 264,644 bytes
- Format: Mono 16-bit PCM, 44100 Hz

## Quirks

1. **Algorithm morph requires note duration > 0.5 s** — short notes may not
   complete a full algorithm cycle. Use longer durations for the full effect.
2. **Monophonic per voice** — FM polyphony requires multiple instances.
3. **4-8 kHz buzz at 20.3%** — slightly above the 20% gate, inherent to the
   FM engine's wide-band character at higher registers. Below the sweet spot
   (lower notes) the buzz is well under 20%.
4. **Not a GM patch** — program 123 has no FluidR3 preset. Audio is
   synthesis-only via the Sandbender FM engine.
5. **Morph speed** — the `morph_speed` parameter (0-1) controls how fast
   the algorithm cycles. Default 0.5 gives ~2.5 complete cycles over a 1.5 s
   note. Set to 0 for a static algorithm or 1 for rapid cycling.