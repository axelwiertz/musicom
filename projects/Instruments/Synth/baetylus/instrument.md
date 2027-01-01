---
type: synth aerophone
family: Synth
name: Baetylus
midi_program: 97
gm_name: Baetylus
range_min: 48
range_max: 96
solo_range: 60–84
role: lead, pad, drone, accent, texture
synthesis: air_pipe
---

# Baetylus — Ritual Stopped-Stone Flue Pipes

## MIDI / GM

| Field | Value |
|---|---|
| MIDI Program | 97 (stand-in — free FX slot) |
| GM Name | Baetylus |
| Stem Label | Baetylus |
| GM patch | None (synthesis-only; no FluidR3 preset at 97) |

## Range

| Register | MIDI | Description |
|---|---|---|
| Low | 48–59 (C3–B3) | Dark, breathy, cavernous — subterranean stone chamber |
| Mid (sweet) | 60–79 (C4–G5) | Full oracular voice — warmest odd-harmonic richness |
| High | 79–96 (G5–C7) | Ethereal, reedy, almost flute-like |

Solo focus: C4–C6 (60–84). Sweet spot: C4–G5 (60–79).

## Articulations

| Articulation | Pressure | Stopped | Length Scale | Air Mod | Description |
|---|---|---|---|---|---|
| oracle | 0.55 | True | 1.0 | off | Default — full fundamental, warm odd harmonics |
| breathy | 0.30 | True | 1.0 | 1.8 Hz / 0.15 | Ethereal whisper — low pressure, slight air flutter |
| overblow | 0.85 | True | 1.0 | off | Energy shifts to 3rd harmonic (12th above fundamental) |
| swell | 0.65 | True | 1.0 | 3.5 Hz / 0.30 | AM vibrato on the air supply |
| deep | 0.50 | True | 1.25 | off | Longer pipes — darker fundamental, subterranean |
| bright | 0.70 | True | 0.85 | off | Shorter pipes — richer upper odd harmonics |
| flute | 0.60 | False | 1.0 | off | Open pipe mode — full harmonic series, brighter tone |

## Synthesis

**Engine**: AirPipe (`sound/synthesis/air_pipe.py`)

The AirPipe engine models a physical flue pipe:
- **Resonator**: Stopped cylindrical pipe → only odd harmonics (1:3:5:7:...)
- **Jet drive**: Saturating pressure→velocity (tanh nonlinearity)
- **Turbulence noise**: Band-weighted around each mode, scaled by pressure
- **Overblow**: Above pressure 0.75, energy migrates from fundamental to 2nd mode (3rd harmonic for stopped pipes)
- **End correction**: Kinsler & Frey unflanged pipe correction

Default parameters:

```python
PIPE_DEFAULTS = {
    "pressure": 0.55,       # medium — full fundamental, warm odd harmonics
    "stopped": True,        # stopped pipe — only odd harmonics
    "length_scale": 1.0,    # standard scaling
    "air_mod_rate": 0.0,    # no LFO
    "air_mod_depth": 0.0,
}
```

## Production

| Parameter | Value |
|---|---|
| Reverb tail | 3.2 s (stone hall) |
| EQ body | 280 Hz / -2.0 dB (reduce low-mid buildup) |
| EQ presence | 2400 Hz / +2.5 dB (odd-harmonic oracular band) |
| EQ air | 7500 Hz / +2.0 dB (breath shimmer) |
| Pan | 0.0 (centre) |

## Identity

The Baetylus is a set of hollow stopped stone/ceramic flue pipes, named after
the ancient Greek βαίτυλος (baitylos) — a sacred meteorite or standing stone
believed to be the dwelling of a god. The instrument produces a dark, hollow,
subterranean tone: the voice of the earth breathing through stone conduits.

The key innovation is **pressure-as-expression**: the performer's breath pressure
continuously morphs the timbre:
- **Low pressure** (p=0.25–0.40): Breathy, ethereal, wind-through-cavern
- **Medium pressure** (p=0.45–0.65): Full fundamental blooms with warm odd-harmonic
  richness — the oracular voice
- **High pressure** (p>0.75): Overblow — energy shifts to the 3rd harmonic (an
  octave+fifth above), a dramatic spectral shift like the oracle's voice rising

The stopped-pipe geometry (only odd partials 1:3:5:7) distinguishes it from
every open-flue and reed instrument in the library — it is the only instrument
whose partial series consists exclusively of odd harmonics.

## Quirks

1. **Synthesis-only**: No FluidR3 patch at program 97; audio always from AirPipe.
2. **Pressure is continuous**: Composition jobs can express pressure curves as
   per-note parameter overrides; the default (p=0.55) gives the oracular tone.
3. **Monophonic per voice**: Each Baetylus voice is a single pipe — use multiple
   voices for harmony.
4. **Stopped-pipe identity**: The odd-harmonic structure is the defining character.
   The "flute" articulation (open pipe, stopped=False) is available as a variant
   but changes the instrument's identity.