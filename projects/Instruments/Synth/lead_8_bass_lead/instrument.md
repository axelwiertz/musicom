---
type: instrument
family: Synth
name: Lead 8 (bass + lead)
midi_program: 87
gms: "Lead 8 (bass + lead)"
range_min: 24
range_max: 96
solo_range: [36, 84]
role: [lead, bass, melody, solo]
synthesis: [polysynth]
---

# Lead 8 (bass + lead) (GM87)

## MIDI / GM

- **Program**: 87 (GM1 "Lead 8 (bass + lead)" — layered bass+lead patch; a
  single voice spanning the full register with a bass foundation under the
  lead layer).
- **Enum note**: raw GM number (registry is the full KB).
- **Channel**: melodic channel (0–9).
- **FluidSynth**: FluidR3 preset 87 renders clean.

**Stem-label QUIRK**: `safe_name` sanitization only maps
space→`_`, strips `()`, maps `/`→`_` — the `+` survives. GM_PROGRAMS[87] =
"Lead 8 (bass + lead)" → stem label `trackXX_Lead_8_bass_+_lead.wav`
(STEM_LABEL = "Lead_8_bass_+_lead").

## Range

| Zone | MIDI | Pitches |
|---|---|---|
| bass | 24–47 | C1–B2 (bass layer) |
| low_mid | 48–59 | C3–B3 |
| lead | 60–84 | C4–C6 (lead layer) |
| top | 85–96 | C6–C7 |

Sweet spot C3–C5 (48–72) where the two layers balance.

## Articulations

lead / bass / staccato / legato / accent.

## Synthesis

Polysynth. `POLYSYNTH_DEFAULTS`: osc2 detuned **−1200 cents** (the sub-bass
layer). `SYNTHESIS_DEFAULTS["instrument"] = "lead_8_bass_lead"`.

## Production

Reverb 1.6 s; EQ body −2.0 @250 Hz, presence +2.0 @3 kHz, air +1.0 @8 kHz.
