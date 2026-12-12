---
type: instrument
family: Synth
name: Lead 6 (voice)
midi_program: 85
gms: "Lead 6 (voice)"
range_min: 36
range_max: 96
solo_range: [55, 84]
role: [lead, melody, solo, accent]
synthesis: [phase_mod]
---

# Lead 6 (voice) (GM85)

## MIDI / GM

- **Program**: 85 (GM1 "Lead 6 (voice)" — the formant/vocal lead patch; a
  synthetic voice-like lead with vowel-formant character, cousin of Synth Voice
  GM54 but lead-register and monophonic-solo oriented).
- **Enum note**: `MidiInstrument` exposes only 10; 85 is not one. Use the raw
  GM number; the registry is the full KB.
- **Channel**: melodic channel (0–9).
- **FluidSynth**: FluidR3 preset 85 renders clean. Stem label
  `trackXX_Lead_6_voice.wav` (parens stripped), **no quirk**.

## Range

| Zone | MIDI | Pitches |
|---|---|---|
| low | 36–55 | C2–G3 (dark "ooh") |
| mid_low | 56–67 | G3–G4 ("ah" body) |
| mid_high | 68–79 | G4–G5 (classic formant lead) |
| high | 80–96 | G5–C7 (thin "eeh") |

Sweet spot C4–C6 (60–84).

## Articulations

lead / staccato / legato / accent.

## Synthesis

PhaseModSynth (PM formant-lead). `FM_DEFAULTS`: saw carrier, sine mod,
ratio 2.0, depth 3.0. `SYNTHESIS_DEFAULTS["instrument"] = "lead_6_voice"`.

## Production

Reverb 1.8 s; EQ body −2.0 @300 Hz, presence +2.0 @3 kHz, air +1.0 @8 kHz.
