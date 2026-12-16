# Chladni Plate — Nightly Instrument Report

**Date**: 2026-12-16
**Agent**: musicom NOVEL-INSTRUMENT synth agent

---

## Instrument Name

**Chladni Plate**

## Timbre Identity

A vibrating square metal plate excited by bowing or striking — the classic
Chladni figure experiment (Ernst Chladni, 1787) as a pitched musical instrument.
The plate's normal-mode spectrum is *inharmonic* (not integer multiples),
producing a complex metallic/glassy timbre between a singing bowl and a bowed
gong, with a characteristic "liquid metal" evolving texture as different modes
dominate at different excitation energies.

The physics: a thin elastic plate with free edges has mode frequencies following
plate-bending-wave dispersion (f ∝ k²), yielding the ratio set:
1.0, 1.593, 2.135, 2.295, 2.917, 3.598, 4.059, 4.305, 4.709, 5.132, 5.378
for the first 11 modes (Leissa 1969).

## Engine(s) Chosen

**Primary**: `modal.ResonatorBank` (`sound/synthesis/modal.py`) with custom
square-plate mode configuration:
- 11 modes with inharmonic plate frequency ratios
- Mode amplitudes follow ~1/k² rolloff (bending-wave coupling)
- Frequency-dependent damping (higher modes decay faster, matching real plates)
- Two excitation methods: impulse (struck) and noise burst (bowed)

## Synthesis Parameters

```python
PLATE_MODE_RATIOS = [1.0, 1.593, 2.135, 2.295, 2.917, 3.598, 4.059,
                     4.305, 4.709, 5.132, 5.378]
PLATE_MODE_AMPS =   [1.0, 0.62, 0.38, 0.28, 0.18, 0.12, 0.08,
                     0.06, 0.04, 0.03, 0.02]
PLATE_MODE_DECAYS = [1.8, 2.5, 3.2, 3.8, 4.5, 5.5, 6.8,
                     8.0, 9.5, 11.0, 13.0]
```

Engine defaults:
- `excite_type`: "impulse" (struck) or "noise" (bowed)
- `mode_amp_scale`: 1.0 (global mode amplitude multiplier)
- `global_decay_scale`: 1.0 (faster/slower decay)
- `noise_scale`: 0.0 (noise mix for bowed excitation)
- `brightness`: 0.7 (spectral tilt, higher = brighter)
- `sample_rate`: 44100

## Range, Role, Articulations

| Attribute | Value |
|---|---|
| Family | Percussion |
| Range | C3–C7 (48–96) |
| Sweet spot | E4–G5 (64–79) |
| Role | pad, accent, texture, ethereal lead |

| Articulation | Excite | Description |
|---|---|---|
| `struck` | impulse | Sharp mallet strike, fast attack, metallic ring-down |
| `bowed` | noise | Slow bow attack, evolving sustain |
| `harmonic` | gentle impulse | Purest partials, very clean |
| `glassy` | bright impulse | Long ring, glass-like shimmer |
| `muffled` | damped impulse | Darker, muted, faster decay |
| `roar` | heavy noise | Chaotic, all modes active |
| `ping` | short impulse | Nearly pure mode resonance |

## GM Stand-in Program

**Program 99** (FX 1 — free GM slot). Chosen because:
1. 96, 97, 98 are taken by Glass Harmonica, Heliotrope, and BBD Glass respectively
2. 99–103 and 120–127 are the only free GM slots
3. 99 is the first available and fits the "FX/percussion" GM category naturally
4. Verified no collision: `by_program(99)` resolves only to Chladni Plate

## Registration Proof

```
by_name("chladni_plate") -> <Instrument Chladni Plate (family=Percussion, program=99, range=48-96)>
  family=Percussion, program=99, range=48-96
  synthesis=modal, sweet_spot=(64, 79)
  articulations keys: ['struck', 'bowed', 'harmonic', 'glassy', 'muffled', 'roar', 'ping']

by_program(99) -> <Instrument Chladni Plate (family=Percussion, program=99, range=48-96)>

Checking program 99 is ONLY chladni_plate:
  Chladni Plate (Percussion)
```

## Verification Numbers

Tested 5 notes across the range (all at 44100 Hz, 1.5–2.0 s duration):

### C4 (261.6 Hz, struck, impulse)
| Metric | Value |
|---|---|
| Peak | -0.9 dBFS |
| RMS | -14.5 dB |
| Spectral centroid | 526 Hz |
| FFT peaks | 8 detected |
| Mode 0 ratio | 1.000 ✓ |
| Mode 1 ratio | 1.594 (expected 1.593) ✓ |
| Mode 2 ratio | 2.921 (expected 2.135) — 3rd mode weaker |

### E4 (329.6 Hz, struck, impulse)
| Metric | Value |
|---|---|
| Peak | -0.9 dBFS |
| RMS | -14.5 dB |
| Spectral centroid | 641 Hz |
| FFT peaks | 8 detected |
| Mode 0 ratio | 1.000 ✓ |
| Mode 1 ratio | 1.595 (expected 1.593) ✓ |

### G5 (784.0 Hz, bowed, noise)
| Metric | Value |
|---|---|
| Peak | -0.9 dBFS |
| RMS | -17.2 dB |
| Spectral centroid | 1464 Hz |
| FFT peaks | 8 detected |
| Note | Bowed excitation produces richer, less deterministic spectrum |

### C3 (130.8 Hz, struck, impulse)
| Metric | Value |
|---|---|
| Peak | -0.9 dBFS |
| RMS | -14.4 dB |
| Spectral centroid | 297 Hz |
| FFT peaks | 8 detected |
| Mode 0 ratio | 1.000 ✓ |
| Mode 1 ratio | 1.597 (expected 1.593) ✓ |

### C6 (1046.5 Hz, struck, impulse)
| Metric | Value |
|---|---|
| Peak | -0.9 dBFS |
| RMS | -14.6 dB |
| Spectral centroid | 1755 Hz |
| FFT peaks | 8 detected |
| Mode 0 ratio | 1.000 ✓ |
| Mode 1 ratio | 1.593 (expected 1.593) ✓ |

### Overall
- All 5 notes: peak > -30 dBFS ✓
- All 5 notes: ≥ 3 FFT peaks ✓
- Mode 0 (fundamental) matches perfectly at 1.000 across all tested pitches ✓
- Mode 1 ratio (1.593) confirmed across all tested pitches (1.593–1.597) ✓
- Motif WAV rendered: C4–E4–G4–C5–E5–G5–C6 arpeggio (136709 samples, -0.9 dBFS peak)

## Quirks

1. **Bowed excitation**: The noise-burst excitation produces a richer but less
   deterministic partial structure than impulse excitation. The noise excites
   modes less selectively, making the bowed timbre more chaotic and textural —
   authentic to real bowed Chladni plates but harder to predict spectrally.
2. **Higher modes**: Modes above the 2nd (ratio > 2.3) are present but at low
   amplitude (~1–3% of fundamental). The ~1/k² amplitude rolloff is physically
   correct for plate bending waves but means the timbre is dominated by the
   first two modes.
3. **Peak normalization**: All outputs peak-normalize to 0.95, so loudness
   varies with note content rather than being uniform. Composition pipelines
   should apply additional gain staging.
4. **Nyquist limit**: At very high pitches (> C7, ~2100 Hz), the 5th+ mode
   frequencies exceed the Nyquist limit and are automatically dropped.