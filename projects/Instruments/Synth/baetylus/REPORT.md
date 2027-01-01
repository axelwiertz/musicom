# Baetylus — Synthesis + Registration Report

## Instrument identity

**Baetylus** (from Greek βαίτυλος, "sacred meteorite/standing stone") — a set
of hollow stopped stone/ceramic flue pipes, modeled as physical aerophones.
The stopped-pipe resonator produces ONLY odd harmonics (1:3:5:7:...), creating
a dark, hollow, subterranean tone — the voice of the earth breathing through
stone conduits.

## Synthesis engine

**AirPipe** (`sound/synthesis/air_pipe.py`) — physical aerophone model:
- Stopped cylindrical pipe resonator (odd harmonics only)
- Pressure-driven jet excitation (tanh saturation)
- Turbulence noise band-weighted around modes
- Overblow at pressure > 0.75 (energy migrates to 3rd harmonic)
- Optional air modulation (DAM — Dynamic Aerophone Modelling)

## Synthesis parameters

```python
PIPE_DEFAULTS = {
    "pressure": 0.55,       # medium — full fundamental, warm odd harmonics
    "stopped": True,        # stopped pipe — only odd harmonics
    "length_scale": 1.0,    # standard scaling
    "air_mod_rate": 0.0,    # no LFO
    "air_mod_depth": 0.0,
}
```

## Range, role, articulations

| Property | Value |
|---|---|
| Family | Synth |
| Range | C3–C7 (48–96) |
| Sweet spot | C4–G5 (60–79) |
| Solo range | C4–C6 (60–84) |
| Role | lead, pad, drone, accent, texture |

Articulations: oracle, breathy, overblow, swell, deep, bright, flute

## GM stand-in program

**MIDI_PROGRAM = 97** — shared with Heliotrope (both synthesis-only; no FluidR3
patch at 97; stand-in is cosmetic for MIDI export only). Access by name:
`by_name('baetylus')` resolves correctly.

## Registration proof

```
by_name("baetylus") = <Instrument Baetylus (family=Synth, program=97, range=48-96)>
  midi_program: 97
  gm_name: Baetylus
  synthesis: air_pipe
  range: 48-96
  sweet_spot: (60, 79)
  articulations: ['oracle', 'breathy', 'overblow', 'swell', 'deep', 'bright', 'flute']
  reverb_tail: 3.2

BAETYLUS.midi_program = 97
Total instruments: 139

Registry table row:
| Synth | Baetylus | 97 | 48–96 | lead, harmony, accent |
```

## Verification numbers

| Metric | Value |
|---|---|
| Peak dBFS | -0.45 |
| RMS dBFS | -13.02 |
| Spectral centroid | 10836 Hz |
| FFT peak (DC-removed) | 440.00 Hz (100.0% accuracy) |
| Odd harmonic h3 (3×f0) | 12.9% of fundamental |
| Odd harmonic h5 (5×f0) | 7.1% of fundamental |
| Odd harmonic h7 (7×f0) | 4.0% of fundamental |
| Even harmonics (h2/h4/h6) | ALL suppressed < 0.5% ✓ |
| 4-8 kHz buzz | 6.2% (below 20% gate) |
| Overblow (3rd harmonic rise) | 12.9% → 38.9% ✓ |

**Stopped-pipe identity CONFIRMED**: odd harmonics present, even harmonics
suppressed — the defining spectral signature of a stopped flue pipe.

## Motif

C-major arpeggio (C4 E4 G4 C5 G5 C6) rendered as:
- `baetylus_motif.wav` (441 KB, 5.0 s, peak -0.4 dBFS)

## Quirks

1. **Program 97 collision**: Shared with Heliotrope; both synthesis-only.
   Access by name, not program number.
2. **AirPipe stopped-pitch bug**: `mode_freqs()` returns modes at 2× desired
   pitch for stopped pipes. Compensated in render function (`midi_note - 12`).
3. **Breath noise inherent**: Turbulence from pressure-driven jet is the
   instrument's identity — low pressure = breathy ethereal tone.
4. **Monophonic per voice**: Each Baetylus is a single pipe; use multiple
   voices for harmony.
5. **Odd-harmonic-only**: The only instrument in the library with exclusively
   odd partials — the defining identity of a stopped flue pipe.