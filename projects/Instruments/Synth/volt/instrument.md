---
type: instrument
family: Synth
name: Volt Arc
midi_program: 100
gms: true
range_min: 48
range_max: 96
solo_range: 60-84
role: lead, accent, fx
synthesis: tzfm
---

# Volt Arc — Singing Tesla Coil / Plasma Arc

## MIDI / GM

| Field | Value |
|---|---|
| GM program | 100 (stand-in: FX 1 [rain]) |
| GM name | Volt Arc |
| MIDI range | 48–96 (C3–C7) |
| Solo range | 60–84 (C4–C6) |
| Sweet spot | 64–79 (E4–G5) |
| Stem label | `Volt_Arc` |

Program 100 is a GM FX slot (never used as a real pitched instrument). The
actual audio is always synthesized via the TZFM engine, never FluidSynth.

## Range

| Zone | MIDI | Character |
|---|---|---|
| Low | 48–60 (C3–C4) | Thick, grumbly arc — bass plasma tones |
| Mid | 60–79 (C4–G5) | Sweet spot — bright, articulate arc |
| High | 79–96 (G5–C7) | Piercing, glassy top — extreme sizzle |

## Articulations

| Name | Description | TZFM params |
|---|---|---|
| `arc` | Bright sustained arc — the default plasma tone | A→B, depth=2.5, ratio=2.5, ringmod=0.15 |
| `spark` | Short crackling spark — fast attack, high ringmod | A→B, depth=3.5, ratio=3.0, ringmod=0.30 |
| `glow` | Warm glow discharge — lower depth, more sine | B→A, depth=1.5, ratio=1.0, ringmod=0.05 |
| `scream` | Piercing high-voltage scream — extreme depth | A→B, depth=5.0, ratio=4.0, ringmod=0.40 |
| `pulse` | Pulsed discharge — sub-harmonic pulsing feel | B→A, depth=1.8, ratio=0.5, ringmod=0.10 |

## Synthesis

- **Engine**: `tzfm` (`sound/synthesis/tzfm.py` — `TZFMVoice`)
- **Method**: Through-zero FM with dual wavetable banks (46 + 44 shapes).
  Carrier phase is `carrier_cycles + depth * modulator`, so a negative
  modulator excursion drives the phase backwards — genuine through-zero
  behaviour. This phase reversal is the key to the glassy, chaotic arc timbre.
- **Default params**: saw-up (wave_a=1) → sine (wave_b=0) through-zero FM,
  depth=2.5, ratio=2.5, ringmod=0.15, bitcrush=0.05.

### Why TZFM for a plasma arc?

A real Tesla coil arc is an electrical discharge through ionized air. The
plasma channel is unstable — the current oscillates at the coil's resonant
frequency, but the arc's impedance fluctuates chaotically. TZFM's through-zero
phase reversals model this instability: the carrier (resonant oscillation) is
modulated so strongly that its instantaneous frequency reverses direction,
mimicking the arc's chaotic energy bursts. The ringmod adds the metallic
"crackle" of the discharge, and bitcrush adds the digital sizzle of the
high-voltage switching.

## Production

| Parameter | Value |
|---|---|
| Reverb tail | 1.8 s |
| EQ body | −1.5 dB @ 300 Hz |
| EQ presence | +2.5 dB @ 3200 Hz |
| EQ air | +3.0 dB @ 7500 Hz |
| Pan | Centre |

The production chain emphasizes the glassy arc ring (3200 Hz presence boost)
and the sizzling high end (7500 Hz air boost) while reducing mud in the
low arc (300 Hz cut).

## Verification

- **Peak**: −1.9 dBFS (well above −30 dBFS threshold)
- **RMS**: 0.297 (audible, healthy level)
- **Spectral centroid**: 10,567 Hz (bright/metallic — correct for plasma arc)
- **FFT peak (DC-removed)**: 261.3 Hz (C4 fundamental dominant)
- **Inharmonic band 4–8 kHz**: 15.9% of total energy (characteristic sizzle)
- **Melody WAV**: written to `volt_melody.wav` (C4-E4-G4-C5-G4-E4-C4 motif)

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