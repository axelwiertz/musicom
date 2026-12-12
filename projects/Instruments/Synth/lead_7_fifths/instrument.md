---
type: instrument
family: Synth
name: Lead 7 (fifths)
midi_program: 86
gms: "Lead 7 (fifths)"
range_min: 36
range_max: 96
solo_range: [48, 79]
role: [lead, melody, solo, accent]
synthesis: [polysynth]
---

# Lead 7 (fifths) (GM86)

## MIDI / GM

- **Program**: 86 (GM1 "Lead 7 (fifths)" — parallel-fifth lead; plays the note
  plus a fifth above, the medieval-organum / power-chord lead). The fifth
  stacking is the whole identity.
- **Enum note**: raw GM number (registry is the full KB).
- **Channel**: melodic channel (0–9).
- **FluidSynth**: FluidR3 preset 86 renders clean. Stem label
  `trackXX_Lead_7_fifths.wav`, **no quirk**.

## Range

| Zone | MIDI | Pitches |
|---|---|---|
| low | 36–55 | C2–G3 |
| mid_low | 56–67 | G3–G4 |
| mid_high | 68–79 | G4–G5 (fifth-stack lead) |
| high | 80–96 | G5–C7 |

Sweet spot G3–G5 (55–79).

## Articulations

lead / staccato / legato / accent (power-chord stab).

## Synthesis

Polysynth. `POLYSYNTH_DEFAULTS`: osc2 detuned **+700 cents** (the parallel
fifth). `SYNTHESIS_DEFAULTS["instrument"] = "lead_7_fifths"`.

## Production

Reverb 1.5 s; EQ body −2.0 @250 Hz, presence +2.5 @2.8 kHz, air +1.0 @7.5 kHz.
