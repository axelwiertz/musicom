# Nova Glint — Nightly Instrument Report

**Date**: 2026-12-28
**Agent**: musicom NOVEL-INSTRUMENT synth agent

## Instrument Identity

**Nova Glint** — a through-zero FM (TZFM) instrument with an **irrational
carrier:modulator ratio** (1:φ ≈ 1:1.618 — the golden ratio), producing an
inharmonic bell-like spectrum that never settles into a pure harmonic series.
The timbre is a shimmering, stellar flash — part bright attack, part glowing
inharmonic decay.

The "Nova" name evokes a stellar explosion — a sudden bright flash followed by
a long, glowing decay. The "Glint" is the metallic shimmer of the inharmonic
sidebands.

**Role**: Shimmer lead / atmospheric texture / ethereal pad / accent
**GM stand-in**: Program 127 (last free GM2 SFX slot; audio comes from TZFMVoice)

## Engine

`TZFMVoice` (sound/synthesis/tzfm.py) — through-zero FM with dual wavetable
banks (46 + 44 shapes). The carrier's phase is offset by `depth × modulator[n]`.
Because the modulator waveform swings negative, the carrier phase instantaneously
reverses direction — genuine through-zero FM behaviour.

## Synthesis Parameters

### Defaults (TZFM_DEFAULTS)

```python
wave_a = 0              # Sine carrier — clean, lets sidebands define timbre
wave_b = 6              # Odd-harmonic stack — rich modulator
shape = 0.25            # Mostly A, touch of B for body
tzfm = "A->B"           # A modulated by B
depth = 1.5             # Moderate TZFM depth — complex but musical
ringmod = 0.1           # Subtle ring mod for metallic shimmer
bitcrush = 0.0          # Clean — no bitcrush
ratio = 1.618           # φ — golden ratio → inharmonic spectrum
amp = 0.8               # Output level
attack = 0.008          # Fast attack — the "glint" flash
release = 0.35          # Medium release — glowing decay
```

### Articulation presets

| Key | wa | wb | Depth | RM | Ratio | Atk | Rel | Character |
|---|---|---|---|---|---|---|---|---|
| glint | 0 | 6 | 1.5 | 0.10 | 1.618 | 0.008 | 0.35 | Default golden-ratio shimmer |
| shimmer | 0 | 14 | 2.0 | 0.15 | 1.732 | 0.015 | 0.50 | √3 ethereal shimmer |
| bright | 0 | 1 | 2.5 | 0.20 | 2.414 | 0.005 | 0.30 | Bright crystalline |
| dark | 0 | 6 | 0.8 | 0.05 | 1.000 | 0.020 | 0.50 | Dark warm harmonic |
| pulse | 0 | 20 | 3.0 | 0.30 | 2.000 | 0.002 | 0.15 | Pulsing percussive bell |
| drone | 0 | 6 | 0.5 | 0.00 | 1.618 | 0.050 | 0.80 | Steady minimal shimmer |
| edge | 0 | 1 | 4.0 | 0.35 | 1.618 | 0.003 | 0.20 | Aggressive metallic |

## Range / Role

| Zone | MIDI | Description |
|---|---|---|
| Low | C3–B3 (48–59) | Dark glimmer, warm body, sub-aqueous |
| Mid-low | C4–C5 (60–71) | Fundamental rich, sidebands present |
| Mid-high | C5–C6 (72–84) | **Sweet spot** — clearest shimmer, bell-like |
| High | C#6–C7 (85–96) | Glassy sparkle, fast-decay top |
| Solo | C4–E6 (60–88) | Clearest inharmonic articulation |

## Verification (real numbers)

Rendered A4 (440 Hz, MIDI 69) for 1.5 s at 44100 Hz using `nova_glint.render_note()`.

| Metric | Value |
|---|---|
| Peak | 0.950 |
| Peak dBFS | **−0.4 dBFS** |
| RMS | 0.382 (−8.4 dBFS) |
| DC offset | 0.000 (removed) |
| Spectral centroid | **5902 Hz** |
| FFT peak (after DC removal) | 440.0 Hz (fundamental dominant) |
| Fundamental (440 Hz) present | ✓ (amplitude 6015) |
| Inharmonic peaks in top 8 | **6/8** → **INHARMONIC** (bell-like, as designed) |
| Energy above 5 kHz | 3.5% |
| 4–8 kHz buzz | 2.2% |

### Spectral peaks (A4 = 440 Hz)

| Frequency | Ratio to f0 | Amplitude | Type |
|---|---|---|---|
| 272.0 Hz | 0.618× | 2125 | Inharmonic (folded φ−1 sideband) |
| 440.0 Hz | 1.000× | 6015 | **Fundamental** |
| 880.0 Hz | 2.000× | 656 | Harmonic (from carrier mix) |
| 984.0 Hz | 2.236× | 2878 | Inharmonic (√5 sideband) |
| 1696.0 Hz | 3.855× | 1892 | Inharmonic |
| 2408.0 Hz | 5.473× | 4649 | Inharmonic (strongest sideband) |
| 3119.3 Hz | 7.089× | 1532 | Inharmonic |
| 3999.3 Hz | 9.089× | 573 | Inharmonic |
| 4711.3 Hz | 10.708× | 612 | Inharmonic |
| 5423.3 Hz | 12.326× | 610 | Inharmonic |

The partial ratios are clearly inharmonic — none align with integer multiples
of the fundamental except the fundamental itself and a weak 2× from the carrier
blend. The 0.618 peak is the folded first lower sideband (f − φ·f = −0.618·f →
folded back as 0.618·f). The 2.236 peak is f + (φ−1)·f ≈ √5·f.

### Motif WAV

A C-major arpeggio (C4–E4–G4–C5) was rendered and written to
`nova_glint_motif.wav` in the instrument folder.

## Registration Proof

### instrument_registry.py entry added

```python
_INSTRUMENT_MODULES = {
    ...
    "Synth.nova_glint.nova_glint": "nova_glint",
}

# Convenience constant
NOVA_GLINT = ALL_INSTRUMENTS["nova_glint"]
```

### by_name resolution

```python
>>> from instrument_registry import by_name
>>> inst = by_name("nova_glint")
>>> inst
<Instrument Nova Glint (family=Synth, program=127, range=48-96)>
```

### by_program resolution

```python
>>> from instrument_registry import by_program
>>> inst = by_program(127)
>>> inst
<Instrument Nova Glint (family=Synth, program=127, range=48-96)>
```

### Collision check

Program 127 is free — confirmed no existing instrument claims it.

## Production Defaults

| Parameter | Value |
|---|---|
| Reverb tail | 2.8 s (hall) |
| EQ Body | 400 Hz −2.0 dB |
| EQ Presence | 3200 Hz +2.5 dB |
| EQ Air | 8000 Hz +2.0 dB |
| Pan | 0.0 (centre) |

## Quirks

1. **First TZFM instrument in the KB**: Nova Glint is the first instrument in
   the musicom library to use the Through-Zero FM engine (sound/synthesis/tzfm.py).
   It demonstrates a fundamentally different synthesis paradigm from the existing
   PhaseModSynth, Karplus-Strong, and ModalSynth instruments.
2. **Mono output**: Unlike the Aetherphone's stereo output, Nova Glint renders
   in mono. Stereo spread can be applied at the mix level.
3. **Golden-ratio sidebands**: The folded lower sideband at 0.618×f0 (272 Hz for
   A4) is a characteristic artifact of the golden-ratio TZFM — it adds a dark,
   sub-fundamental warmth that is part of the instrument's identity.
4. **Strongest partial may not be the fundamental**: At higher depths (>2.0),
   the upper sidebands can exceed the fundamental in amplitude. The default
   depth 1.5 keeps the fundamental dominant while still producing a clearly
   inharmonic spectrum.
5. **Clean high end**: Only 3.5% energy above 5 kHz — the Nova Glint is naturally
   band-limited. Use the `bright` articulation for more high-frequency content.
