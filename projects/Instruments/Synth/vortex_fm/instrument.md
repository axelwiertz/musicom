---
type: instrument
family: Synth
name: Vortex FM
midi_program: 99
gms: "Vortex FM"
range_min: 36
range_max: 96
solo_range: 55-84
role: pad, texture, lead, fx, drone, atmosphere
synthesis: sandbender_fm
---

# Vortex FM

## Overview

**Vortex FM** is a morphing 4-operator FM instrument whose algorithm cycles
through all five Sandbender routing topologies over the note's duration. Unlike
a static FM patch (DX7, TX81Z, etc.), the Vortex never settles on one
algorithm — it perpetually shifts from a bright serial stack through parallel
pairs, a folded tower, and back, producing a constantly evolving harmonic
spectrum.

The identity is a *cyclone of FM sidebands* — harmonics spiral outward as the
algorithm rotates, folding back in as the cycle completes. The result is a
swirling, prismatic timbre that no single-algorithm FM instrument produces.

## MIDI / GM

| Field | Value |
|---|---|
| GM Program | 123 (free SFX slot — never used as real patch) |
| GM Name | "Vortex FM" |
| Stem Label | `Vortex_FM` |
| Range | 36–96 (C2–C7) |
| Solo Range | 55–84 (G3–C6) |
| Sweet Spot | 60–79 (C4–G5) |

## Range

| Zone | MIDI | Character |
|---|---|---|
| Low | 36–53 (C2–F3) | Dark, rumbling vortex; folded harmonics blur into sub |
| Mid | 54–79 (F#3–G5) | Sweet zone — clearest algorithm morph, richest sidebands |
| High | 80–96 (G#5–C7) | Thin, piercing vortex top; fast algorithm cycling |

## Articulations

| Articulation | Ratios | Folder | Morph Speed | Character |
|---|---|---|---|---|
| `cyclone` | 1:2:3:5 | 1.5 sym | 0.5 | Default — balanced algorithm morph, moderate fold |
| `bright` | 1:3:7:2 | 2.5 asym | 0.7 | Bright piercing vortex — high ratios, asymmetric fold |
| `dark` | 1:1.5:2:4 | 0.8 soft | 0.3 | Dark, slow vortex — low ratios, pink noise bed |
| `spiral` | 1:2:4:8 | 2.0 sym | 1.0 | Fast spiral — octave ratios, clear sidebands |
| `metallic` | 1:2.3:4.1:6.8 | 3.0 asym | 0.6 | Metallic vortex — inharmonic ratios, metal noise |
| `sub` | 1:1:0.5:2 | 0.5 sym | 0.25 | Sub vortex — sub-octave heavy, bass-dominant |

## Synthesis

**Engine:** `SandbenderFM` (`sound/synthesis/sandbender_fm.py`)

The Sandbender engine provides:
- 4 operators with per-operator waveshaping (tri → sine → pulse)
- Arbitrary FM routing matrix (5 algorithms)
- Wavefolder (symmetric / asymmetric / soft)
- State-variable filter (LP/BP/HP)
- Low-pass gate (vactrol-ish asymmetric envelope)
- Noise bank (6 types)
- Sub-oscillator

Vortex FM extends this with **algorithm morphing** — the matrix interpolates
between all 5 algorithms over the note's duration, creating the swirling
"vortex" effect.

### Default parameters

| Parameter | Value | Description |
|---|---|---|
| `ratios` | (1.0, 2.0, 3.0, 5.0) | Harmonic operator frequency ratios |
| `shapes` | (0.5, 0.7, 0.3, 0.6) | Per-operator waveshaper morph |
| `levels` | (0.9, 0.7, 0.5, 0.8) | Operator output levels |
| `folder_amount` | 1.5 | Wavefolder drive |
| `folder_mode` | symmetric | Wavefolder mode |
| `filter_cutoff` | 7000 Hz | SVF lowpass cutoff |
| `lpg` | True | Low-pass gate enabled |
| `lpg_response` | 0.6 | LPG response curve |
| `morph_speed` | 0.5 | Algorithm cycling speed |

### Morph cycle

The 5 algorithms cycle in this order:
1. **stack4** — Serial 4-op stack (0→1→2→3): classic FM brass/bell
2. **pair_pair** — Parallel pairs (0→1, 2→3): bright dual-carrier
3. **three_into_one** — Three modulators into one carrier: complex bell
4. **tower** — Two modulators cascade into one carrier + independent mod
5. **two_carriers** — Two cross-modulated carrier pairs: glassy shimmer

## Production

| Parameter | Value | Description |
|---|---|---|
| Reverb Tail | 3.0 s | Medium hall for evolving sidebands |
| EQ Body | 350 Hz / -2.0 dB | Cut low-mid buildup |
| EQ Presence | 2800 Hz / +2.5 dB | Algorithm-morph shimmer band |
| EQ Air | 8000 Hz / +2.0 dB | Vortex sparkle |
| Pan | 0.0 | Centre |

## Usage Notes

- The vortex effect is strongest in the mid zone (C4–G5) where the sidebands
  are clearest
- Short notes (< 0.5 s) may not complete a full algorithm cycle — use longer
  durations for the full morphing effect
- The instrument works well as a pad, evolving texture, lead voice, or FX
  layer — not suitable for tight rhythmic parts
- Monophonic per voice (FM polyphony requires multiple instances)