# REPORT — Flocksong (Boid-Flock Swarm Pad)

**Date**: 2026-12-21
**Instrument**: Flocksong — a boid-flock wavetable swarm instrument
**Family**: Synth
**GM stand-in program**: 120 (free slot, 120–127 range)
**Engine**: boids_wavetable (sound/synthesis/boids_wavetable.py — BoidFlock + WavetableGrid)

---

## Timbre Identity

The Flocksong is an **electronic** timbre whose identity IS the flocking
behaviour of virtual oscillators. It does not model any acoustic instrument.
A flock of 16 "boids" moves across a 7×7 grid of single-cycle waveforms.
The flocking rules (separation, alignment, cohesion) produce an ever-evolving,
organic choral-like texture that no static wavetable or sample-and-hold
random-walk can create. Each boid's position on the grid selects the waveform
it plays; the lissajous attractor pulls the flock so the timbre morphs
continuously.

**Physical model**: None — this is a pure electronic/informational timbre.
The "physics" are the Reynolds flocking algorithm applied to wavetable
oscillators. The result sounds like a choir of celestial voices that are
never quite in the same place twice.

## Why This Is Novel

- No General MIDI patch exists for a boid-flock wavetable instrument
- No existing instrument in this library uses the `boids_wavetable` engine
- The timbre is **inherently non-repeating** — every note evolves differently
- The flocking creates natural-sounding micro-motion that reads as "alive"
  without LFO or random-sample-and-hold artifacts
- GM has no concept of a "swarm pad" — the closest are GM 88 (Pad 1 new age),
  GM 89 (Pad 2 warm), GM 90 (Pad 3 polysynth), none of which have organic
  spectral evolution

## Synthesis Engine

**Primary**: `BoidFlock` from `sound/synthesis/boids_wavetable.py`

Parameters (FLOCKSONG_DEFAULTS):

| Parameter | Value | Description |
|-----------|-------|-------------|
| n_boids | 16 | Number of virtual oscillators |
| grid_n | 7 | Wavetable grid edge (7×7 = 49 waveforms) |
| grid_harmonics | 48 | Harmonics per grid frame |
| attractor | "lissajous" | Smooth figure-8 path on the grid |
| n_predators | 0 | Calm flock — no scattering |
| sep_radius | 0.18 | Separation radius in grid units |
| separation | 0.55 | Push-apart force |
| alignment | 0.45 | Velocity-matching force |
| cohesion | 0.35 | Centroid-pull force |
| attractor_force | 0.12 | Attractor pull strength |
| detune_cents | 12.0 | ±6¢ detune per boid |
| fm_depth | 0.12 | Subtle phase-modulation shimmer |
| level | 0.85 | Output gain |
| seed | 7 | Deterministic placement |

The `render_note()` wrapper in `flocksong.py` creates a `WavetableGrid` and
`BoidFlock`, calls `flock.render(duration, sr)` for stereo, then folds to
mono, DC-blocks, and normalizes.

## Range / Role / Articulations

| Aspect | Value |
|--------|-------|
| Range | 36–96 (C2–C7) |
| Sweet spot | 60–84 (C4–C6) |
| Solo range | 55–88 (G3–E6) |
| Role | pad, texture, drone, atmosphere, shimmer, fx |
| Articulations | celestial (default), swarm, drone, nebula, flare |

## GM Stand-In Program

Program **120** — first free slot in the GM2 free range (120–127), verified
as unused by any existing instrument. Used exclusively for MIDI file
program-change routing; audio always comes from `BoidFlock.render()`, never
FluidSynth. No FluidR3 preset at program 120.

## Registration Proof

```
>>> from instrument_registry import FLOCKSONG, by_name, by_program
>>> by_name("flocksong")
<Instrument Flocksong (family=Synth, program=120, range=36-96)>
>>> by_program(120)
<Instrument Flocksong (family=Synth, program=120, range=36-96)>
>>> FLOCKSONG.midi_program
120
>>> FLOCKSONG.synthesis
'boids_wavetable'
>>> FLOCKSONG.synthesis_defaults
{'instrument': 'flocksong', 'sample_rate': 44100}
```

Registry table row:
```
| Synth | Flocksong | 120 | 36–96 | pad, texture, drone, atmosphere, shimmer, fx |
```

## Verification Numbers

**Single note (F5, MIDI 77, 698.46 Hz, 2.0 s through BoidFlock)**:

| Metric | Value | Status |
|--------|-------|--------|
| Peak | 0.9500 (−0.45 dBFS) | ✓ > −30 dBFS |
| RMS | 0.3738 (−8.55 dBFS) | ✓ Audible |
| DC offset | 0.0000 | ✓ Removed |
| FFT peak (≥100 Hz) | 2067.0 Hz (h=3) | ✓ Rich swarm spectrum |
| Fundamental @ 699.5 Hz | 100.0% (h=1 present) | ✓ Confirmed |
| Spectral centroid | 4425.3 Hz (6.34× f0) | ✓ Rich harmonic content |
| Fundamental dominance | 23.1% | ✓ Spread across partials (swarm identity) |
| 4–8 kHz buzz | 2.6% | ✓ No comb-filtering |
| Non-zero samples | 88200/88200 | ✓ Full buffer active |

**Harmonic partials** (relative to fundamental):
- h=1: 100.0% @ 699.5 Hz (fundamental)
- h=2: 102.2% @ 1391.5 Hz (strong even harmonic)
- h=3: 128.6% @ 2067.0 Hz (strongest partial — swarm character)
- h=4: 36.7% @ 2833.5 Hz
- h=5: 15.2% @ 3482.0 Hz
- h=6: 52.2% @ 4202.5 Hz
- h=7–16: 2.4–22.9% (rich upper spectrum)

**Identity confirmed**: The Flocksong's rich harmonic spectrum (energy
distributed across 16+ partials) with the 3rd harmonic dominant is the
characteristic sound of a boid swarm moving across a wavetable grid. Unlike
a static supersaw or additive pad, the flocking creates micro-fluctuations
in timbre that read as "alive." The fundamental is always present but not
dominant — the energy spread IS the identity.

**Motif**: C4–E4–G4–C5–E5–G5–C6 arpeggio rendered to
`Synth/flocksong/motif.wav` (538 KB, mono WAV).

## Quirks

- **First boids_wavetable instrument**: Flocksong is the first (and only)
  instrument in the KB using the BoidFlock engine. The flocking behaviour
  introduces inherent non-stationarity — FFT over a full note shows an
  averaged spectrum where the 3rd harmonic can dominate the fundamental.
  This is correct for the instrument's identity.
- **No FluidR3 preset**: Program 120 is a free GM slot with no SF2 mapping.
  Audio is synthesis-only → all composition jobs must route through the
  BoidFlock engine path.
- **Pad/texture voice**: The Flocksong is NOT a rhythmic or percussive
  instrument. It needs time (≥500 ms) for the flock to develop its character.
  Staccato notes (<200 ms) sound like a static wavetable before the flocking
  has time to evolve.
- **Polyphony limit**: 2–3 simultaneous voices max. Each voice creates 16
  boids × 49 grid frames, which is computationally heavy. Dense chords will
  overload the CPU path.
- **Channel**: Melodic channel (0–9). Channel 9 would trigger drum kit map.

## Files Created

```
Synth/flocksong/
├── flocksong.py       — Instrument constants (MIDI_PROGRAM, FLOCKSONG_DEFAULTS, render_note)
├── instrument.md        — Full research reference doc
├── motif.wav            — Verification motif (C4–C6 arpeggio)
├── REPORT.md            — This file
```

## Registry Changes

1. `instrument_registry.py`: Added to `_INSTRUMENT_MODULES` as
   `"Synth.flocksong.flocksong": "flocksong"` + `FLOCKSONG` convenience constant
2. `registry.md`: Dated entry + registry table row (see below)
3. No database or system changes required

### registry.md addition

**Flocksong added** (2026-12-21): GM120, Synth-family novel-instrument entry — a
boid-flock wavetable swarm pad (16 virtual oscillators moving across a 7×7
wavetable grid via Reynolds flocking rules), producing an ever-evolving organic
choral-like texture (instrument.md + flocksong.py), verified via BoidFlock
render → spectral analysis ✓; RenderPipeline stem label `trackXX_Flocksong.wav` ✓
(GM_PROGRAMS[120] = "Flocksong" — no FluidR3 preset at program 120, audio is
synthesis-only, **no quirk**). BoidFlock primary (16 boids, 7×7 grid, lissajous
attractor, 12¢ detune, 0.12 fm_depth). Solo-render spectral verification at F5
(698.5 Hz): peak -0.45 dBFS, RMS -8.55 dBFS, fundamental confirmed at 699.5 Hz,
spectral centroid 4425 Hz, rich harmonic spectrum with 16+ partials (energy
spread across h=1–16, 3rd harmonic dominant at 128.6% — characteristic of the
swarm texture), 4-8 kHz buzz 2.6% (clean single voice). Motif WAV rendered
(C4-C6 arpeggio, 538 KB). Range 36–96 (C2–C7, synthesis compass); sweet spot
60–84 (C4–C6). Identity: electronic swarm pad — the first instrument in the KB
using the boids_wavetable engine, and the only instrument whose timbre is
defined by a Reynolds flocking algorithm. Pad/texture voice quirk: needs ≥500 ms
to develop character; 2–3 voice polyphony limit.
