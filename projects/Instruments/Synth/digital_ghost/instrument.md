---
type: electronic
family: Synth
name: Digital Ghost
midi_program: 121
gms: "SFX"  # stand-in only; real audio = lfsr_voice
range_min: 48
range_max: 96
solo_range: [60, 84]
sweet_spot: [64, 79]
role: lead, counter, accent, fx, melody
synthesis: lfsr_voice
---

# Digital Ghost

## Overview

The **Digital Ghost** is a pitched-noise lead instrument powered by an
LFSR (linear-feedback shift register) oscillator clocked at audio rate.
Unlike any analog oscillator (periodic waveform) or FM (deterministic
sidebands), the LFSR generates a pseudo-random bit stream whose
*statistics* define the pitch — a fundamentally different sound: a
hollow, buzzing, retro-digital timbre like a haunted arcade machine.

## MIDI / GM

| Field | Value |
|---|---|
| Program | 121 (SFX stand-in — no GM patch at 121 produces this sound) |
| GM Name | Digital Ghost |
| Stem Label | Digital_Ghost |
| Bank | Melodic (not percussion channel 9) |

## Range

| Zone | MIDI | Description |
|---|---|---|
| Full | 48–96 (C3–C7) | Synthesis compass |
| Low | 48–60 (C3–C4) | Dark, grumbly, unstable noise character |
| Mid (sweet) | 60–79 (C4–G5) | Hollow, articulate buzz — best zone |
| High | 79–96 (G5–C7) | Thin, piercing digital shriek (noise character above F5) |

The 8-bit LFSR (period=255) tunes deterministically up to ~F5 (MIDI 77,
622.6 Hz) at os=8. Above F5, the clock exceeds the internal Nyquist limit
and the LFSR falls into noise character — the "ghost wail" — where pitch
becomes statistical rather than deterministic.

## Articulations

| Key | bits | staircase | tone (Hz) | Attack | Release | Description |
|---|---|---|---|---|---|---|
| ghost | 8 | 2 | 1500 | 8 ms | 150 ms | Default ghost — 8-bit LFSR, stepped DAC, gentle LP |
| hollow | 8 | 1 | 2500 | 5 ms | 100 ms | Bright hollow buzz — pure 2-level, less LP |
| dark | 10 | 2 | 800 | 20 ms | 300 ms | Dark noise — 10-bit LFSR, unstable, darker LP |
| scream | 8 | 1 | 4000 | 2 ms | 80 ms | Piercing digital scream — pure 2-level, high LP |
| pulse | 8 | 3 | 1200 | 4 ms | 60 ms | Pulsed stepped DAC — 3-level weighted, fast release |
| wail | 10 | 2 | 1800 | 30 ms | 400 ms | Slow wailing ghost — slow attack/release, medium LP |

## Synthesis

- **Engine**: `lfsr_voice` (`sound/synthesis/lfsr_voice.py`, `LFSRVoice`)
- **Register width**: 8 bits (period 255), max tunable ~F5 (622.6 Hz)
- **Staircase**: 2 (2-level R-2R DAC emulation — combines 2 consecutive
  bits as a weighted word)
- **Post-filter**: One-pole lowpass at 1500 Hz
- **Oversampling**: 8× (internal rate 352.8 kHz)

### Default parameters

```python
DIGITAL_GHOST_DEFAULTS = {
    "bits": 8,
    "staircase": 2,
    "tone": 1500.0,
    "amp": 0.75,
    "attack": 0.008,
    "release": 0.15,
    "os": 8,
    "seed": 0xACE1,
}
```

## Production

| Parameter | Value | Description |
|---|---|---|
| Reverb tail | 2.2 s | Medium hall for ghostly ambience |
| EQ Body | 400 Hz, −2.0 dB | Cut low-mid mud in the buzz |
| EQ Presence | 3000 Hz, +2.5 dB | Bring out hollow LFSR character |
| EQ Air | 8000 Hz, +1.5 dB | Digital shimmer |
| Pan | 0.0 | Centre |

## Spectral Signature

The LFSR produces a distinctive spectrum where harmonics are nearly
evenly spread across h1–h5 (each ~10–16% of total harmonic energy),
rather than the traditional h1-dominant rolloff. Spectral centroid
is high (6–7.3 kHz) due to the pseudo-random bit stream. The 4–8 kHz
band carries ~19–20% of total energy — the characteristic LFSR noise
buzz. This spectral profile is unlike any analog oscillator, FM voice,
or GM patch.

## Quirks

- **Tuning limit**: 8-bit LFSR only tunes deterministically up to F5
  (MIDI 77). Above that, pitch becomes statistical noise character.
- **Monophonic lead**: Works best as a single-note lead or sparse
  countermelody. Dense chords produce beating artefacts due to the
  pseudo-random phase relationships.
- **No FluidSynth fallback**: Program 121 has no SoundFont patch;
  audio comes exclusively from the LFSR synthesis engine.
- **Retro character**: The hollow, 2-level staircase DAC sound evokes
  8-bit arcade/console hardware (TIA, SID, NES) — pair with lo-fi
  production for authentic chiptune texture.