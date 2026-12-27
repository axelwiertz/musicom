# Aetherphone — Nightly Instrument Report

**Date**: 2026-12-27
**Agent**: musicom NOVEL-INSTRUMENT synth agent

## Instrument Identity

**Aetherphone** — a phase-modulation synthesis instrument with an **irrational
carrier:modulator ratio** (1:√3 ≈ 1:1.732), producing an inharmonic bell-like
spectrum that never settles into a pure harmonic series.  The timbre is a
shimmering, ethereal, glassy pad — like light refracting through a slowly
rotating crystal.

The "Aether" name evokes the 19th-century luminiferous aether: an intangible
medium that carries light waves.  The Aetherphone's timbre is similarly
intangible — a luminous, evolving shimmer that supports harmony without
dominating it.

**Role**: Shimmer pad / atmospheric texture / ethereal layer
**GM stand-in**: Program 126 (free GM2 SFX slot; audio comes from PhaseModSynth)

## Engine

`PhaseModSynth` (sound/synthesis/phase_mod.py) — carrier wavetable
phase-modulated by a modulator sine wave at an irrational frequency ratio.

## Synthesis Parameters

### Defaults (AETHERPHONE_DEFAULTS)

```python
carrier_shape = "sine"       # Pure carrier — PM sidebands define timbre
mod_shape = "sine"           # Clean modulator
mod_freq_ratio = 1.732       # √3 — irrational → inharmonic spectrum
mod_depth = 3.0              # Moderate PM depth
volume = 0.8                 # Output level
attack = 0.15                # Slow attack — ethereal emergence
decay = 0.3                  # Moderate decay
sustain_level = 0.80         # High sustain — pad-like
release = 0.5                # Long release — bloom
shimmer_rate = 0.3           # LFO rate (Hz) for mod depth wobble
shimmer_depth = 0.3          # LFO depth (fraction of mod_depth)
spread_cents = 6.0           # Stereo detune (cents) — ethereal width
```

### Articulation presets

| Key | Ratio | Depth | Attack | Sustain | Shimmer | Character |
|---|---|---|---|---|---|---|
| shimmer | 1.732 | 3.0 | 0.15 | 0.80 | 0.3 Hz | Default bell-like shimmer |
| bright | 2.414 | 3.5 | 0.08 | 0.85 | 0.4 Hz | Crystalline, more sidebands |
| dark | 1.414 | 2.0 | 0.25 | 0.75 | 0.2 Hz | Warm, gentle shimmer |
| glass | 1.618 | 4.0 | 0.05 | 0.90 | 0.5 Hz | Glass chime, bright attack |
| drone | 1.732 | 1.5 | 0.40 | 0.95 | 0.15 Hz | Steady, pure, minimal shimmer |
| pulse | 2.0 | 5.0 | 0.01 | 0.70 | 1.2 Hz | Pulsing bell, fast shimmer |

## Range / Role

| Zone | MIDI | Description |
|---|---|---|
| Low | C2–F3 (36–53) | Dark sub-aether, rumbling |
| Mid-low | F#3–F#4 (54–66) | Warm body, clear fundamental |
| Mid-high | G4–G5 (67–79) | **Sweet spot** — richest shimmer |
| High | G#5–C7 (80–96) | Glassy sparkle, fast decay |
| Solo | G3–E6 (55–88) | Clearest inharmonic articulation |

## Verification (real numbers)

Rendered A4 (440 Hz, MIDI 69) for 1.5 s at 44100 Hz.

| Metric | Value |
|---|---|
| Peak | 0.947 |
| Peak dBFS | **−0.5 dBFS** |
| RMS | 0.349 (−9.1 dBFS) |
| DC offset | 0.000 (removed) |
| Spectral centroid | **2038 Hz** |
| FFT peak (after DC removal) | 1088 Hz (strongest sideband) |
| Fundamental (440 Hz) present | ✓ (amplitude 2421) |
| Harmonic deviation | **0.285** → **INHARMONIC** (bell-like, as designed) |
| Energy above 5 kHz | 0.1% |

### Spectral peaks (A4 = 440 Hz)

| Frequency | Ratio to f0 | Amplitude |
|---|---|---|
| 322.7 Hz | 0.733 | 606 |
| 440.0 Hz | 1.000 | 2421 |
| 1084.0 Hz | 2.464 | 2743 |
| 1088.0 Hz | 2.473 | 2814 |
| 1202.0 Hz | 2.732 | 553 |
| 1846.0 Hz | 4.195 | 2387 |
| 1852.7 Hz | 4.211 | 2572 |
| 1964.0 Hz | 4.464 | 2745 |
| 1970.7 Hz | 4.479 | 2494 |
| 2608.0 Hz | 5.927 | 1253 |
| 2726.0 Hz | 6.195 | 2387 |
| 3370.7 Hz | 7.661 | 537 |
| 3488.0 Hz | 7.927 | 1253 |

The partial ratios are clearly inharmonic — none align with integer multiples
of the fundamental. The 0.733 peak is the folded first lower sideband
(f − √3·f = −0.732·f → folded back as 0.732·f).

## Registration Proof

### instrument_registry.py entry added

```python
_INSTRUMENT_MODULES = {
    ...
    "Synth.aetherphone.aetherphone": "aetherphone",
}

# Convenience constant
AETHERPHONE = ALL_INSTRUMENTS["aetherphone"]
```

### by_name resolution

```python
>>> from instrument_registry import by_name
>>> inst = by_name("aetherphone")
>>> inst
<Instrument Aetherphone (family=Synth, program=126, range=36-96)>
```

### by_program resolution

```python
>>> from instrument_registry import by_program
>>> inst = by_program(126)
>>> inst
<Instrument Aetherphone (family=Synth, program=126, range=36-96)>
```

### Collision check

Program 126 is free — confirmed no existing instrument claims it.

## Production Defaults

| Parameter | Value |
|---|---|
| Reverb tail | 3.2 s (large hall) |
| EQ Body | 350 Hz −2.0 dB |
| EQ Presence | 3200 Hz +3.0 dB |
| EQ Air | 8500 Hz +2.5 dB |
| Pan | 0.0 (centre) |

## Quirks

1. **Spectral centre not at fundamental**: The strongest FFT peak is at ~1088 Hz
   (the first upper PM sideband region), not at 440 Hz. This is correct and
   expected for an irrational-ratio PM instrument — the Bessel-function energy
   distribution favours sidebands over the carrier at this depth.
2. **Low energy above 5 kHz**: Only 0.1% of energy is above 5 kHz. The PM
   sidebands roll off naturally. Use the `bright` articulation (ratio 2.414)
   for more high-frequency content.
3. **Stereo output**: The render_note function returns stereo (n, 2) by default.
   For mono use, call `render_note_mono()` or average channels.
4. **Folded lower sideband**: The peak at 322.7 Hz (ratio 0.733) is the folded
   first lower sideband from the irrational ratio — a characteristic artifact
   that adds to the bell-like character.
