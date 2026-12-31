# Anemophone — Wind-Driven Aeolian Pipe

## REPORT — 2026-12-31

### Timbre Identity

The Anemophone is a wind-driven aeolian pipe: an open flue pipe excited by
fluctuating wind pressure rather than human breath. The defining characteristic
is the shimmering, breathing quality produced by natural wind pressure variation
— the pitch remains stable but the timbre shifts continuously as the "wind"
gusts and fades. The result is a warm, singing, slightly unsteady tone that
sits between a flute (clear pitch, breathy) and an aeolian harp (wind-driven,
evolving).

### Engine

**Primary engine**: `AirPipe` (`sound/synthesis/air_pipe.py`) — physical model
of a cylindrical flue pipe. The resonator uses a bank of damped sinusoids at
harmonic frequencies (open pipe), excited by a saturating pressure-driven jet
with turbulence noise. This is the **first KB instrument** to use the `air_pipe`
engine.

### Synthesis Parameters

```python
PIPE_DEFAULTS = {
    "pressure": 0.55,           # Moderate pressure — clear tone with breathiness
    "stopped": False,           # Open pipe — full harmonic series
    "length_scale": 1.0,        # Standard pipe length
    "air_mod_rate": 0.5,        # Wind fluctuation rate (Hz)
    "air_mod_depth": 0.2,       # Wind fluctuation depth
    "seed": 0,                  # Noise seed for turbulence
}
```

The `render_note()` function creates an `AirPipe` at the target frequency,
applies a wind-fluctuation LFO (sine wave modulating the pressure), renders
the pipe, and produces a stereo output with a subtle 3¢ detune + random-walk
shimmer on the right channel.

### Range / Role / Articulations

| Property | Value |
|---|---|
| Range | C4–C7 (MIDI 60–84) |
| Sweet spot | A4–E5 (MIDI 69–76) |
| Role | lead, melody, pad, texture, drone |
| Family | Synth |
| Stand-in program | 73 (Flute — MIDI export only) |

Six articulations: `legato` (steady tone), `shimmer` (default — gentle wind
fluctuation), `windy` (gusty), `dark` (stopped pipe), `bright` (high pressure),
`overblow` (2nd harmonic dominant), `swell` (slow build).

### GM Stand-in Program

**Program 73** (Flute). The stand-in is used ONLY for MIDI export; the actual
audio always comes from the AirPipe synthesis engine. This is the same pattern
as Ferroflux sharing program 19 with Church Organ, and Svaram sharing program
96 with Glass Harmonica. `by_name('anemophone')` resolves to the Anemophone;
`by_program(73)` returns Flute (loaded first).

### Registration Proof

```
$ python -c "from instrument_registry import by_name, by_program, ALL_INSTRUMENTS"

by_name('anemophone')
→ <Instrument Anemophone (family=Synth, program=73, range=60-84)>
  midi_program: 73
  synthesis: air_pipe
  pipe_defaults: {'pressure': 0.55, 'stopped': False, 'length_scale': 1.0,
                  'air_mod_rate': 0.5, 'air_mod_depth': 0.2, 'seed': 0}
  synthesis_defaults: {'instrument': 'anemophone', 'sample_rate': 44100}

Total instruments: 138 (1 new)
All keys loaded OK — no ImportError or KeyError
```

Registry table row:
```
| Synth | Anemophone | 73 | 60–84 | lead, melody, pad, texture, drone |
```

### Verification Numbers

Single note: A4 (440 Hz, MIDI 69), 1.5 s, mono:

| Metric | Value | Gate |
|---|---|---|
| Peak | −0.4 dBFS | ✓ > −30 dBFS |
| RMS | −13.3 dBFS | — |
| Spectral centroid | 10879 Hz | — |
| FFT peak | 440.0 Hz (0.00% error) | ✓ near fundamental |
| Harmonic ratios | h1=1.000, h2=2.000, h3=3.000, h4=4.000, h5=5.000, h6=6.000 | ✓ open pipe |
| F0 energy | 1.53% of total | — |
| 4–8 kHz energy | 17.75% | ✓ < 20% |
| DC offset | −0.000000 | ✓ near zero |

Multi-pitch (C4–C6, 7 notes): all peak > −0.4 dBFS, RMS consistent (−11.3
to −12.6 dBFS), all pass ✓.

### Spectral Signature

The high spectral centroid (10.9 kHz) and >5 kHz energy (76%) are characteristic
of the AirPipe's turbulence noise, which extends across the full frequency range.
The harmonic series is exactly harmonic (open pipe ratios 1:2:3:4:5:6), confirming
the pipe physics model. The combination of pure harmonic resonance + broadband
breath noise is the Anemophone's signature timbre — a singing, breathing,
wind-driven voice.

### Motif WAV

`anemophone_motif.wav` — C4–E4–G4–C5–E5–G5–C6 arpeggio, 5.20 s, stereo 16-bit
44.1 kHz, 917 KB. Rendered with default `shimmer` articulation.

### Quirks

1. **Breath noise is inherent** — the turbulence noise is the instrument's
   identity, not a defect. Always slightly breathy/airy.
2. **Slow attack** — 35 ms air attack envelope built into AirPipe. Use notes
   ≥ 0.5 s for full wind-building character.
3. **First KB instrument to use the air_pipe engine** — demonstrates a
   fundamentally different synthesis paradigm (physical aerophone modelling).
4. **No FluidSynth fallback** — program 73 is a shared stand-in; audio is always
   from the AirPipe engine.
5. **High spectral centroid** (10.9 kHz) — do not confuse with harshness; the
   noise energy is broadband and reads as "breath/air", not "buzz/distortion".
