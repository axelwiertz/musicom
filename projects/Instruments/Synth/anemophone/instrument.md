---
type: instrument
family: Synth
name: Anemophone
midi_program: 73
gms: "FX 5 (Brightness) — stand-in"
range_min: 60
range_max: 84
solo_range: [67, 79]
role: [lead, melody, pad, texture, drone]
synthesis: [air_pipe]
---

# Anemophone — Wind-Driven Aeolian Pipe

## MIDI / GM

- **Program**: 100 (GM stand-in — Flute). The stand-in is used ONLY
  for MIDI export; the actual audio always comes from the AirPipe physical
  modelling engine (`sound/synthesis/air_pipe.py`), never FluidSynth.
- **Channel**: melodic channel (0–9).
- **Stem label**: `Anemophone` — matches STEM_LABEL, no quirk.

## Range

| Zone | MIDI | Pitches | Register |
|---|---|---|---|
| Full range | 60–84 | C4–C7 | Synthesised compass (engine plays any pitch in range) |
| Low | 60–66 | C4–F#4 | Warm, breathy lower register — the "calm wind" zone |
| Mid | 67–76 | G4–E5 | Primary voice — clearest singing tone, **sweet spot** |
| High | 77–84 | F5–C7 | Bright, shimmering upper register — gusty top |

## Articulations

| Technique | Pressure | Stopped | Air mod rate/depth | Timbre |
|---|---|---|---|---|
| Legato | 0.50 | open | 0.0 / 0.0 | Pure, steady tone — minimal wind fluctuation |
| Shimmer | 0.55 | open | 0.5 / 0.20 | **Default** — gentle wind shimmer, warm singing tone |
| Windy | 0.60 | open | 1.2 / 0.35 | Gusty, breathing tone — strong wind fluctuation |
| Dark | 0.50 | stopped | 0.3 / 0.15 | Stopped pipe — dark, odd-harmonic timbre, muffled |
| Bright | 0.70 | open | 0.4 / 0.15 | Bright, clear — higher pressure, shorter pipe |
| Overblow | 0.85 | open | 0.6 / 0.10 | Overblown — 2nd harmonic dominates, intense |
| Swell | 0.45 | open | 0.0 / 0.0 | Slow swell — low pressure building up (long notes) |

## Synthesis

**Primary engine**: `AirPipe` (`sound/synthesis/air_pipe.py`).

### Physics

The AirPipe engine implements a cylindrical flue pipe:

- **Resonator**: Open or stopped cylindrical pipe. The fundamental is `f = c / (2L')`
  (open) or `c / (4L')` (stopped) where `L' = L + 0.61r` is the acoustic length
  with the classic end correction (Kinsler & Frey).
- **Jet drive**: The exciter is a flue jet driven by a pressure envelope feeding
  a saturating jet velocity `v = tanh(pressure * drive)`, plus turbulence noise
  scaled by pressure.
- **Overblow**: Above pressure 0.75, energy migrates to the 2nd mode — the
  characteristic behaviour of a real flue pipe pushed hard.

### Anemophone signal path

```
Pressure envelope → saturating jet → mode-bank resonator (open pipe)
    ↓
Turbulence noise (scaled by pressure) → mixed into each mode
    ↓
Wind fluctuation LFO (sine, rate=depth) → modulates pressure
    ↓
Right channel: subtle detune (3¢) + random-walk shimmer
```

### Spectrum

At A4 (440 Hz, MIDI 69):

| Metric | Value |
|---|---|
| Peak | −0.4 dBFS |
| RMS | −13.3 dBFS |
| Spectral centroid | 10879 Hz |
| FFT peak | 440.0 Hz (fundamental match ✓) |
| Harmonic series | h1=1.000, h2=2.000, h3=3.000, h4=4.000, h5=5.000, h6=6.000 |
| F0 energy | 0.7% of total spectral energy |
| 4–8 kHz energy | 17.7% (breath turbulence, within 20% gate) |

The high spectral centroid (10.9 kHz) is characteristic of a breathy aeolian
instrument: the turbulence noise from the pressure-driven jet extends across the
full frequency range, while the harmonic series is clearly present in the lower
spectrum. This combination of pure harmonic resonance + broadband breath noise
is the Anemophone's signature timbre — a singing, breathing, wind-driven voice.

### Articulation mapping

Articulations modify the pipe parameters directly:
- `shimmer` (default): open pipe, moderate pressure (0.55), gentle wind LFO
- `windy`: higher pressure + faster/deeper wind LFO for gusty character
- `dark`: stopped pipe (odd harmonics only) + lower pressure
- `bright`: higher pressure + shorter pipe (length_scale 0.9)
- `overblow`: pressure above overblow threshold (0.85) → 2nd harmonic dominates
- `swell`: low pressure with no wind modulation — use with long note durations

## Production

| Parameter | Value | Notes |
|---|---|---|
| Reverb tail | 2.8 s | Medium hall — wind shimmer blooms in space |
| EQ body | 400 Hz / −1.5 dB | Peaking cut — reduce boxiness in the low-mid |
| EQ presence | 3000 Hz / +2.5 dB | Peaking boost — breathy presence band |
| EQ air | 7000 Hz / +2.0 dB | High shelf — air for the wind shimmer |
| Pan | 0.0 | Centre |

## Writing quirks

1. **Breath noise is inherent** — the turbulence noise from the pressure-driven
   jet is the instrument's identity, not a defect. The Anemophone always sounds
   slightly breathy/airy, like wind through a pipe.
2. **Slow attack for natural wind** — the AirPipe has a 35 ms air attack envelope
   built in. Use notes ≥ 0.5 s for the full wind-building character; very short
   notes (< 0.2 s) will sound like puffs rather than sustained tones.
3. **Swell articulation** — start a note at low pressure (0.45) and crescendo by
   layering a second track at higher pressure for a wind-gust effect.
4. **Overblow is loud** — at pressure ≥ 0.75 the pipe overblows and the 2nd
   harmonic dominates. Use this sparingly for accents and climaxes.
5. **No FluidSynth fallback** — program 100 is an SFX slot in the GM standard;
   FluidR3_GM.sf2 has no musical patch at program 100. Audio is always from the
   AirPipe engine.
6. **First KB instrument to use the air_pipe engine** — the AirPipe physical
   model is unique among the instrument collection.
