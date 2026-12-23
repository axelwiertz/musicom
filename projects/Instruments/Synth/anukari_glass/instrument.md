---
type: instrument
family: Synth
name: Anukari Glass
midi_program: 122
gms: "GM FX slot 1 (stand-in only; real audio = anukari_modal engine)"
range_min: 48
range_max: 96
solo_range: 60-84
role: "accent, lead, pad, harmony, texture"
synthesis: anukari_modal
---

# Anukari Glass

A physically-modelled instrument consisting of a struck metal bar coupled to a passive bell resonator. The bar provides the glassy, metallic attack with inharmonic bar partial ratios (1 : 2.756 : 5.404 : 8.933); energy couples through 3D space to the bell, whose own inharmonic ratios (1 : 2.03 : 2.71 : 4.13 : 5.42) bloom in the sustain. The result is a timbre that morphs over time — part struck glass, part ringing bell.

## MIDI / GM

| Field | Value |
|---|---|
| MIDI Program | 122 (GM FX 1 stand-in — no real GM instrument) |
| GM Name | Anukari Glass |
| Stem Label | Anukari_Glass |
| Why 122? | Programs 96–121 are occupied. 122–127 are free FX slots. 122 is the first free. |

## Range

| Zone | MIDI Notes | Character |
|---|---|---|
| Low | 48–59 (C3–B3) | Darker, bar-dominant, less bell bloom |
| Mid | 60–79 (C4–G5) | Sweet zone, clear bar attack + bell ring |
| High | 80–96 (G#5–C7) | Glassy shimmer, faster decay |

**Solo range**: C4–C6 (60–84) — the coupled partials are clearest here.
**Sweet spot**: E4–G5 (64–79) — richest bar+bell interaction.

## Articulations

| Key | Bar Damping | Bell Damping | Coupling | Brightness | Description |
|---|---|---|---|---|---|
| `ring` | 0.8 | 0.25 | 0.30 | 0.7 | Default — balanced bar+bell ring |
| `bright` | 1.2 | 0.40 | 0.35 | 0.9 | Brighter attack, more coupling |
| `dark` | 0.6 | 0.20 | 0.20 | 0.4 | Darker, less coupling, more bar |
| `bell` | 1.5 | 0.15 | 0.45 | 0.8 | Bell-dominant: soft bar, loud bell |
| `tap` | 0.5 | 0.40 | 0.15 | 0.5 | Quick tap: fast decay, minimal bell |
| `sustain` | 0.7 | 0.12 | 0.30 | 0.6 | Long sustain: minimal bell damping |

## Synthesis

**Engine**: `AnukariScene` from `sound/synthesis/anukari_modal.py`

Two `ResonatorObject` instances in a 3D scene:
- **Bar** (kind=`"bar"`, excite=`"strike"`): at fundamental frequency, provides the attack.
- **Bell** (kind=`"bell"`, excite=`"silent"`): at 2× fundamental, purely passive — rings from coupled energy.

The coupling field uses inverse-square distance: `gain = 1 / (1 + (d/r)²)`. With the bar at (0,0,0) radius 0.8 and the bell at (0.8, 0.3, 0) radius 0.5, the coupling gain is approximately 0.88 before the `coupling_scale` multiplier.

Default parameters:
```python
{
    "bar_damping": 0.8,        # bar decay rate (1/s)
    "bell_damping": 0.25,      # bell decay rate — much lower for long ring
    "coupling_scale": 0.30,    # energy transfer scale
    "coupling_delay": 48,      # inter-object delay (samples)
    "brightness": 0.7,         # mode brightness rolloff
    "master_lp": 8000.0,       # master lowpass cutoff (Hz)
    "velocity": 1.0,           # strike velocity
    "bell_ratio": 2.0,         # bell pitch relative to fundamental (×2 = octave up)
    "sample_rate": 44100,
}
```

## Production

| Parameter | Value |
|---|---|
| Reverb Tail | 3.0 s (medium hall) |
| EQ Body | 350 Hz, -1.5 dB |
| EQ Presence | 3200 Hz, +2.5 dB |
| EQ Air | 7500 Hz, +1.5 dB |
| Pan | Centre |