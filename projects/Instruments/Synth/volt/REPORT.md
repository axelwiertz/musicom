# Volt Arc — Singing Tesla Coil / Plasma Arc

**Date**: 2026-12-17  
**Agent**: musicom NOVEL-INSTRUMENT synth agent

## Instrument Identity

**Volt Arc** is a physical-electronic hybrid: it models the sound of a
high-voltage Tesla coil arc through ionized air. The plasma channel creates
a piercing, glassy tone with chaotic amplitude modulation and harmonic-rich
overtones. This is a real phenomenon (used in electronic music by artists
like ArcAttack, the "Singing Tesla Coil") that has no General MIDI equivalent.

**Why it does not exist in GM**: GM program 100 is "FX 1 (rain)" — an
unpitched effect. There is no pitched "singing Tesla coil" patch in any GM
soundfont. The timbre is purely electronic, created through through-zero
frequency modulation (TZFM) with dual wavetable banks.

## Timbre Identity

| Aspect | Description |
|---|---|
| **Physical model** | High-voltage electrical arc through air |
| **Electronic model** | Through-zero FM: carrier phase driven backwards by modulator |
| **Character** | Piercing, glassy, sizzling, chaotic |
| **Spectral signature** | Strong fundamental + inharmonic upper partials + noise band |
| **Sustain** | Continuous (arc holds while powered) |
| **Attack** | Near-instant (2 ms — arc ignites immediately) |

## Synthesis Engine

**Primary**: `tzfm.TZFMVoice` (through-zero FM oscillator)

The TZFM engine uses two wavetable banks (46 + 44 shapes). The carrier phase
is `carrier_cycles + depth * modulator`, so a negative modulator excursion
drives the phase backwards — genuine through-zero behaviour. This phase
reversal is the key to the glassy, chaotic arc timbre.

**Bank A** (hard/edgy): saw up, saw down, square, PWM, hard-sync sweeps,
harmonic stacks, folded shapes.  
**Bank B** (softer/spectral): saw-stack shades, octave-shifted stacks, rounded
pulses, formant-ish shapes.

### Default Synthesis Params

```python
TZFMParams(
    wave_a=1,       # saw up — edgy plasma
    wave_b=0,       # sine — clean carrier
    shape=0.3,      # mostly A with slight B blend
    tzfm="A->B",    # saw modulates sine (through-zero)
    depth=2.5,      # strong modulation → chaotic phase reversals
    ratio=2.5,      # inharmonic ratio → arc-like inharmonicity
    ringmod=0.15,   # subtle metallic edge
    bitcrush=0.05,  # slight digital sizzle
    crush_bits=8,
)
```

### Why These Params

- **wave_a=1 (saw up)**: The sawtooth's rich harmonic content models the
  chaotic energy of the plasma discharge.
- **wave_b=0 (sine)**: Pure sine carrier represents the resonant oscillation
  of the Tesla coil's LC circuit.
- **tzfm="A→B"**: The saw modulates the sine's phase, creating through-zero
  phase reversals that mimic arc instability.
- **depth=2.5**: Strong enough to produce multiple phase reversals per cycle,
  creating the characteristic glassy "tear" in the tone.
- **ratio=2.5**: Non-integer ratio produces inharmonic partials — no musical
  interval, just arc-like spectral chaos.
- **ringmod=0.15**: Adds metallic "crackle" — the sound of the discharge
  coupling with the air.
- **bitcrush=0.05**: Adds digital sizzle — the high-voltage switching noise.

## Range, Role, Articulations

### Range

| Zone | MIDI | Character |
|---|---|---|
| Low | 48–60 (C3–C4) | Thick, grumbly arc — bass plasma tones |
| Mid | 60–79 (C4–G5) | Sweet spot — bright, articulate arc |
| High | 79–96 (G5–C7) | Piercing, glassy top — extreme sizzle |

### Role

lead, accent, fx

### Articulations

| Name | Description | Key Params |
|---|---|---|
| `arc` | Bright sustained arc — the default plasma tone | A→B, depth=2.5, ratio=2.5, ringmod=0.15 |
| `spark` | Short crackling spark — fast attack, high ringmod | A→B, depth=3.5, ratio=3.0, ringmod=0.30 |
| `glow` | Warm glow discharge — lower depth, more sine | B→A, depth=1.5, ratio=1.0, ringmod=0.05 |
| `scream` | Piercing high-voltage scream — extreme depth | A→B, depth=5.0, ratio=4.0, ringmod=0.40 |
| `pulse` | Pulsed discharge — sub-harmonic pulsing feel | B→A, depth=1.8, ratio=0.5, ringmod=0.10 |

## GM Stand-in Program

- **Program**: 100 (GM "FX 1 [rain]")
- **Why 100**: Free slot in the GM FX block (96–103). Never used as a real
  pitched instrument. Verified free via `by_program(100)` → no collision.
- **Real audio**: Always from TZFM engine, never FluidSynth.

## Production Defaults

| Parameter | Value |
|---|---|
| Reverb tail | 1.8 s |
| EQ body | −1.5 dB @ 300 Hz |
| EQ presence | +2.5 dB @ 3200 Hz |
| EQ air | +3.0 dB @ 7500 Hz |
| Pan | Centre |

## Registration Proof

### `by_name('volt')` output
```
Name: Volt Arc
Family: Synth
Program: 100
Range: 48-96
Sweet spot: (64, 79)
Synthesis: tzfm
Synthesis defaults: {'instrument': 'volt', 'sample_rate': 44100, 'amp': 0.8, 'attack': 0.002, 'release': 0.1}
TZFM defaults: {'wave_a': 1, 'wave_b': 0, 'shape': 0.3, 'tzfm': 'A->B', 'depth': 2.5, 'ratio': 2.5, 'ringmod': 0.15, 'bitcrush': 0.05, 'crush_bits': 8}
Articulations: ['arc', 'spark', 'glow', 'scream', 'pulse']
Stem label: Volt_Arc
```

### `by_program(100)` output
```
Name: Volt Arc
Family: Synth
```

### Registry table row
```
| Synth | Volt Arc | 100 | 48–96 | lead, harmony, accent |
```

### Convenience constant
```python
VOLT = ALL_INSTRUMENTS["volt"]
# Usage: composer.add_voice("Volt Arc", program=VOLT.midi_program, channel=0)
```

## Verification Numbers

Test note: C4 (MIDI 60, 261.6 Hz), duration 1.5 s, sample rate 44100 Hz.

| Metric | Value | Threshold | Status |
|---|---|---|---|
| Peak | −1.9 dBFS | > −30 dBFS | **PASS** |
| RMS | 0.297 | > 0.001 | **PASS** |
| Spectral centroid | 10,567 Hz | > 800 Hz (bright) | **PASS** |
| FFT peak (DC-removed) | 261.3 Hz (C4 fundamental) | matches target | **PASS** |
| Partial 1 (261.6 Hz) | 3580.4 | — | — |
| Partial 2 (523.3 Hz) | 708.2 (19.8% of f0) | — | — |
| Partial 3 (784.9 Hz) | 554.3 (15.5% of f0) | — | — |
| Partial 4 (1046.5 Hz) | 513.3 (14.3% of f0) | — | — |
| Partial 5 (1308.1 Hz) | 167.5 (4.7% of f0) | — | — |
| Inharmonic band 4–8 kHz | 15.9% of total | — | characteristic sizzle |
| Length | 66,150 samples | — | — |

### Motif WAV

A C4-E4-G4-C5-G4-E4-C4 arpeggio was rendered and written to:
`Synth/volt/volt_melody.wav` (247 KB, 16-bit mono 44100 Hz)

## Quirks

1. **GM stand-in**: Program 100 (FX 1 [rain]) is a GM FX slot, not a real
   pitched instrument. The stand-in is for MIDI export only — actual audio
   always comes from TZFM synthesis.
2. **Monophonic line instrument**: The arc is a single continuous discharge.
   Dense chords produce comb-filtering artefacts; the instrument is best used
   for lead lines, accents, and sustained single notes.
3. **Extreme brightness**: The spectral centroid above 10 kHz means this
   instrument cuts through dense mixes easily. Use the `glow` articulation
   for a warmer, more blended sound.
4. **Fast attack**: The arc ignites almost instantly (2 ms attack). This makes
   it excellent for sharp accents and staccato lines.
5. **Third novel-invention instrument**: After Heliotrope (mass-spring, GM97)
   and BBD Glass (BBD resonator, GM98), Volt Arc (TZFM, GM100) is the third
   instrument in the KB whose timbre has no GM equivalent — created entirely
   through synthesis, not a SoundFont patch.

## File Structure

```
Synth/volt/
├── volt.py              # Instrument constants (MIDI_PROGRAM, SYNTHESIS, TZFM_DEFAULTS, etc.)
├── instrument.md        # Full instrument documentation
├── REPORT.md            # This file — verification report
├── volt_melody.wav      # Motif WAV (C4-E4-G4-C5-G4-E4-C4 arpeggio)
```