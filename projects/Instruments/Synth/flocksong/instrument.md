---
type: instrument
family: Synth
name: Flocksong
midi_program: 120
gms: "Flocksong"
range_min: 36
range_max: 96
solo_range: [55, 88]
role: [pad, texture, drone, atmosphere, shimmer, fx]
synthesis: [boids_wavetable]
---

# Flocksong — Boid-Flock Swarm Pad

The Flocksong is an *electronic* timbre whose identity is the flocking
behaviour of virtual oscillators. It does not model any acoustic instrument —
it is a swarm of 16 "boids" moving across a grid of single-cycle waveforms.
The flocking rules (separation, alignment, cohesion) produce an ever-evolving,
organic choral-like texture that no static wavetable or sample-and-hold
random-walk can create.

> The Flocksong sounds like a choir of celestial voices that are never quite
> in the same place twice.

## MIDI / GM

- **Program**: 120 (GM2 free slot — never defined in General MIDI. This is a
  **synthesis-only** instrument: all audio comes from the BoidFlock engine,
  never FluidSynth.)
- **Channel**: Melodic channel (0–8, 10–15)
- **RenderPipeline stem label**: `trackXX_Flocksong.wav` ✓
  (GM_PROGRAMS[120] = "Flocksong"; no FluidR3 preset at program 120 — stem
  label is for MIDI export routing only)
- **SoundFont**: N/A — synthesised instrument. The GM stand-in program 120 is
  used exclusively for MIDI file program-change events so composition tools
  can route to the correct synthesis engine at render time.

## Range

| Zone | MIDI | Pitches | Character |
|------|------|---------|-----------|
| Full range | 36–96 | C2–C7 | Full synthesis compass |
| Low | 36–53 | C2–F3 | Dark drone, sub-aqueous rumble, swarm bottom |
| Mid-low | 54–66 | F#3–F#4 | Warm body, cello-like flock, lower shimmer |
| Mid-high | 67–79 | G4–G5 | Classic choral shimmer — the sweet spot core |
| High | 80–96 | Ab5–C7 | Airy sparkle, thin celestial top, diffuse cloud |

- **Sweet Spot**: 60–84 (C4–C6, ~262 Hz – ~1047 Hz) — richest flock texture,
  where the boid voices coalesce into a choral shimmer with maximum ethereal
  presence.
- **Solo Range**: 55–88 (G3–E6) — the focus band where the flock speaks
  with clarity and body.

## Articulations

The Flocksong is played through flocking presets that shape the swarm
behaviour, not traditional articulations:

| Technique | n_boids | Attractor | Detune | FM | Character |
|-----------|---------|-----------|--------|----|-----------|
| Celestial | 16 | lissajous | 12¢ | 0.12 | Calm floating flock — default ethereal shimmer |
| Swarm | 20 | figure8 | 18¢ | 0.25 | Dense active swarm — brighter, more motion |
| Drone | 12 | point | 8¢ | 0.08 | Steady drone — flock converges near centre |
| Nebula | 18 | drift | 15¢ | 0.20 | Slow drifting cloud — diffuse, evolving |
| Flare | 22 | spiral_in | 22¢ | 0.35 | Bright agitated flock — piercing, metallic |

## Timbre DNA

- **Spectral character**: The wavetable grid generates complex harmonic spectra
  that morph as boids move across the brightness (u) and formant (v) axes.
  The fundamental is always present but is not dominant — energy distributes
  across partials 1–16, giving a rich, reedy/choral quality.
- **Motion**: The flock never stops moving. Even in "drone" mode, individual
  boids drift within the attractor's vicinity, producing micro-fluctuations
  in timbre and stereo field that read as organic "breathing."
- **Stereo field**: Boids are panned by their grid v-coordinate, creating a
  wide, immersive soundstage that naturally widens with larger flocks.

## Synthesis

**Engine**: `BoidFlock` from `sound/synthesis/boids_wavetable.py`

Default parameters:

| Parameter | Value | Description |
|-----------|-------|-------------|
| n_boids | 16 | Number of oscillators (1–24) |
| grid_n | 7 | Wavetable grid edge (7×7 = 49 waveforms) |
| grid_harmonics | 48 | Harmonics per grid frame |
| attractor | "lissajous" | Attractor trajectory type |
| n_predators | 0 | No predators — calm flock |
| sep_radius | 0.18 | Separation radius in grid units |
| separation | 0.55 | Push-apart force between boids |
| alignment | 0.45 | Velocity-matching force |
| cohesion | 0.35 | Centroid-pull force |
| attractor_force | 0.12 | Attractor pull strength |
| detune_cents | 12.0 | Detune spread (±6¢ per boid) |
| fm_depth | 0.12 | Per-boid phase modulation depth |
| level | 0.85 | Output gain |
| seed | 7 | Deterministic placement seed |

## Production

| Parameter | Value | Description |
|-----------|-------|-------------|
| REVERB_TAIL | 3.0 s | Hall bloom — the flock needs space |
| EQ_BODY | 350 Hz / -2.5 dB | Cut low-mid drone buildup |
| EQ_PRESENCE | 3200 Hz / +3.0 dB | Boost choral shimmer presence |
| EQ_AIR | 8500 Hz / +2.5 dB | Celestial highshelf air |
| PAN | 0.0 | Centre (flock spreads naturally in stereo) |

## Role in Composition

The Flocksong is a **pad/texture/drone** voice. It excels at:

- **Sustained pads**: Long notes that evolve organically — the flock never
  repeats the exact same timbre twice.
- **Atmospheric drones**: Low-register sustained notes with a living,
  breathing quality.
- **Shimmer layers**: High-register ethereal textures that sit above a mix
  like a celestial halo.
- **FX transitions**: Swells and risers created by holding notes through
  chord changes.

Avoid using Flocksong for:
- **Rhythmic stabs or percussive lines** — the slow flocking motion needs
  time to develop.
- **Dense polyphonic chords** — use as a single-note pad or slow-moving
  harmonic voice (2–3 notes max); too many simultaneous flocks muddy the
  texture.
