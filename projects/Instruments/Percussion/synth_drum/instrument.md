---
type: instrument
family: Percussion
name: Synth Drum
midi_program: 118
gms: "Synth Drum"
range_min: 36
range_max: 72
solo_range: [36, 60]
role: [rhythm, accent, percussion, bass]
synthesis: [drum606]
---

# Synth Drum (GM118)

## MIDI / GM

- **Program**: 118 (GM1 "Synth Drum" — pitched synthetic drum patch, the
  808/909-style synth tom/kick playable across a melodic range). NOT a drum-kit
  note; a melodic-channel voice.
- **Channel**: melodic channel (0–9) with program 118. Channel 9 triggers the
  drum-kit map and the program-0 `Acoustic_Grand_Piano` fallback label.
- **FluidSynth**: FluidR3 preset 118 renders clean. Stem label
  `trackXX_Synth_Drum.wav`, **no quirk**.

## Range

| Zone | MIDI | Pitches |
|---|---|---|
| sub | 36–43 | C2–G2 |
| low | 44–51 | G#2–Eb3 |
| mid | 52–60 | E3–C4 (punchy tom) |
| high | 61–72 | C#4–C5 |

Sweet spot E2–C4 (40–60).

## Articulations

hit / accent / ghost.

## Synthesis

DrumSynth606 (`DRUM606_DEFAULTS`: tone 0.5, decay 0.6, pitch 1.0, snap 0.4).
`SYNTHESIS_DEFAULTS["instrument"] = "synth_drum"`.

## Production

Reverb 1.0 s; EQ body −1.0 @200 Hz, presence +2.0 @4 kHz, air +0.5 @9 kHz.
