---
type: pitched percussion
family: Percussion
name: Chladni Plate
midi_program: 99
gms: false
range_min: 48
range_max: 96
solo_range: 60–84
role: pad, accent, texture, ethereal lead
synthesis: modal (ResonatorBank with custom plate mode ratios)
---

# Chladni Plate

## Overview

The Chladni Plate is a physical-model pitched percussion instrument based on
Ernst Chladni's vibrating plate experiments (1787). A thin square or rectangular
metal plate is excited by bowing or striking, producing complex modal vibration
patterns (Chladni figures) that can be visualized with sand or powder.

As a musical instrument, the Chladni plate produces a timbre between a singing
bowl and a bowed gong — metallic, glassy, and complex — with a characteristic
"liquid metal" evolving texture as different normal modes dominate at different
excitation energies and bowing positions.

## MIDI / GM

- **Stand-in GM program**: 99 (FX 1 — free GM slot; actual audio comes from
  the modal resonator engine, never a SoundFont patch)
- **GM compat**: false — this is a novel instrument, not a GM mapping
- **Registration key**: `chladni_plate`

## Range

| Zone | MIDI | Pitch | Character |
|---|---|---|---|
| Low | 48–59 | C3–B3 | Dark, rumbling, more noise-like; lowest modes dominate |
| Mid (sweet) | 60–79 | C4–G5 | Clear metallic pitch, richest partial structure |
| High | 80–96 | G#5–C7 | Glassy shimmer, fast decay; highest modes prominent |

**Sweet spot**: E4 (64) – G5 (79) — the bowed plate sings most clearly here.

## Articulations

| Name | Excite | Description |
|---|---|---|
| `struck` | Impulse | Sharp mallet strike — classic plate hit, fast attack, metallic ring-down |
| `bowed` | Noise | Slow bow attack — evolving sustain, modes activate progressively |
| `harmonic` | Gentle impulse | Light touch — purest partials, very clean tone |
| `glassy` | Impulse (bright) | Long ring, glass-like shimmer, high brightness |
| `muffled` | Impulse (damped) | Damped plate — darker, muted, faster decay |
| `roar` | Noise (heavy) | Heavy bow pressure — chaotic, all modes active, aggressive |
| `ping` | Impulse (short) | Very short clean ping — nearly pure mode resonance |

## Synthesis

**Engine**: `modal.ResonatorBank` (`sound/synthesis/modal.py`)

The resonator bank is configured with the first 11 mode frequencies of a
square plate with free edges (Leissa 1969, Leissa & Narita 1980), using
Poisson's ratio ν = 0.3 (typical for steel/brass):

```
Mode ratios: 1.0, 1.593, 2.135, 2.295, 2.917, 3.598, 4.059, 4.305, 4.709, 5.132, 5.378
```

These ratios are *inharmonic* — no integer multiples — producing the
characteristic metallic, non-pure-tone timbre. Mode amplitudes follow a
~1/k² rolloff, and decay rates increase with mode number (frequency-dependent
damping, matching real metal plates).

**Excitation**:
- **Struck** (`impulse`): A unit impulse (delta) excites all modes
  simultaneously — sharp attack followed by modal ring-down. This produces
  the classic "hit a metal plate" sound.
- **Bowed** (`noise`): A shaped noise burst (0.15× duration) excites the
  modes. The noise models the bow's stick-slip friction, producing a slower
  attack and evolving sustain as different modes are excited progressively.

**Key parameters**:
- `brightness` (0–1): Spectral tilt — higher values reduce high-mode rolloff,
  producing a brighter, more metallic sound
- `mode_amp_scale`: Global amplitude scaling across all modes
- `global_decay_scale`: Speeds up or slows down all decay rates

## Production

| Parameter | Value | Description |
|---|---|---|
| Reverb tail | 3.0 s | Long hall — the plate needs space to ring |
| EQ body | 300 Hz, -3.0 dB | Cut low-end rumble from the lowest plate modes |
| EQ presence | 2800 Hz, +3.5 dB | Boost the metallic shimmer band |
| EQ air | 9000 Hz, +2.0 dB | High-shelf for air and sparkle |
| Pan | Center | |

## References

- Chladni, E. F. F. (1787). *Entdeckungen über die Theorie des Klanges*.
- Leissa, A. W. (1969). *Vibration of Plates*. NASA SP-160.
- Leissa, A. W. & Narita, Y. (1980). "Vibrations of completely free shallow
  shells of rectangular planform." *Journal of Sound and Vibration*.
- anukari_modal.py validation set — plate mode ratios verified against
  published literature.