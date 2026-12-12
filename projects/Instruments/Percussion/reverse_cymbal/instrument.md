---
type: instrument
family: Percussion
name: Reverse Cymbal
midi_program: 119
gms: "Reverse Cymbal"
range_min: 36
range_max: 84
solo_range: [48, 72]
role: [fx, tension, transition, accent, rise]
synthesis: [modal]
---

# Reverse Cymbal (GM119)

## MIDI / GM

- **Program**: 119 (GM1 "Reverse Cymbal" — the reversed-cymbal swell; a cymbal
  crash played backwards so amplitude ramps UP into a climax, the classic riser
  transition). A one-shot swell, NOT a pitched melodic voice.
- **Channel**: melodic channel (0–9) with program 119 (reverse envelope baked
  into the patch).
- **FluidSynth**: FluidR3 preset 119 renders the reversed swell. Stem label
  `trackXX_Reverse_Cymbal.wav`, **no quirk**.

## Range

| Zone | MIDI | Pitches |
|---|---|---|
| low | 36–47 | C2–B2 |
| mid | 48–60 | C3–C4 (riser core) |
| high | 61–84 | C#4–C6 |

Sweet spot G3–C5 (55–72).

## Articulations

swell / hit / long (whole-bar riser build).

## Synthesis

ModalSynth, `MODAL_PRESET = "bell"` (closest metallic bank); the reverse
amplitude is an articulation/production concern the GM patch handles natively.

## Production

Reverb 2.5 s; EQ body −3.0 @300 Hz, presence +2.5 @6 kHz, air +2.0 @10 kHz.
