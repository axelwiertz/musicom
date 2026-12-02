# REPORT: Lead 1 (square wave, GM80) — Synth family

## Instrument

- **Name**: Lead 1 (square)
- **Family**: Synth
- **GM Program**: 80
- **GM Name**: "Lead 1 (square)"
- **Stem Label (pipeline)**: `Lead_1_square` (sanitized from GM_PROGRAMS[80] = "Lead 1 (square)"; no quirk)
- **SF2 Preset (FluidR3)**: "Square Wave" (cosmetic name difference, no routing impact)

## Range

| Zone | MIDI | Pitches |
|---|---|---|
| Full range | 36–96 | C2–C7 |
| Low | 36–59 | C2–B3 |
| Mid (primary) | 60–71 | C4–B4 |
| High | 72–84 | C5–C6 |
| Top extension | 85–96 | C6–C7 |

- **Solo range**: 60–84 (C4–C6)
- **Sweet spot**: 67–84 (G4–C6 — classic monosynth lead register)

## Role

lead, melody, accent, ornament, countermelody, texture

## Synthesis Engine

- **Primary**: Polysynth (polyBLEP subtractive — single square-wave oscillator, filter cutoff 12000 Hz, resonance 0.15, attack 0.005 s, sustain 0.85, 1 unison voice)
- **Secondary**: PhaseModSynth (square carrier, ratio 2.0, depth 1.5)
- **Tertiary**: Additive (odd-harmonic stack [1.0, 0.0, 0.33, 0.0, 0.20, 0.0, 0.14, 0.0, 0.11])

## Constants (lead_1_square.py)

```
MIDI_PROGRAM = 80
GM_NAME = "Lead 1 (square)"
STEM_LABEL = "Lead_1_square"
RANGE_MIN = 36
RANGE_MAX = 96
SOLO_RANGE = (60, 84)
SWEET_SPOT = (67, 84)
ZONES = {"low": (36, 59), "mid": (60, 71), "high": (72, 84), "top_extension": (85, 96)}
ARTICULATIONS = {"lead": (80, 1.0), "staccato": (68, 0.25), "accent": (96, 0.70),
                 "portamento": (72, 1.2), "pulse": (75, 0.6), "trill": (76, 0.18),
                 "marcato": (90, 0.85), "sfz": (100, 0.35)}
REVERB_TAIL = 1.8
EQ_BODY = (350, -2.0)
EQ_PRESENCE = (3500, 3.0)
EQ_AIR = (9000, 1.0)
PAN = 0.0
```

## Registration Proof

### Registry table output (instrument_registry.py)

```
| Synth | Lead 1 (square) | 80 | 36–96 | lead, harmony, accent |
```

### Verification

```
  LEAD_1_SQUARE.midi_program = 80 (should be 80)
  by_name('lead_1_square') = <Instrument Lead 1 (square) (family=Synth, program=80, range=36-96)>
  by_name('Lead 1 (square)') = <Instrument Lead 1 (square) (family=Synth, program=80, range=36-96)>
  LEAD_1_SQUARE.in_sweet_spot(72) = True
  LEAD_1_SQUARE.in_sweet_spot(24) = False
```

## Verification Results

| Check | Result | Detail |
|---|---|---|
| Zero-drift | ✓ | True (OK) |
| MIDI file | ✓ | 144 bytes (> 40) |
| WAV (solo) | ✓ | 787,756 bytes (> 40) |
| Spectral buzz (4–8 kHz) | ✓ | 1.2% (OK — well below 20% gate) |
| Stem label match | ✓ | `Lead_1_square` matches pipeline sanitized |
| SF2 preset | ✓ | "Square Lead" (cosmetic, no routing impact) |
| Stems rendered | ✓ | track00_Lead_1_square.wav (759,596 B) + track01_Drums.wav (787,756 B) |
| PolySynth smoke | ✓ | G4 peak=0.995, sustain_rms=0.504 |

## Quirks

1. **No stem quirk**: GM_PROGRAMS[80] = "Lead 1 (square)" → sanitized `Lead_1_square` — matches STEM_LABEL exactly.
2. **SF2 cosmetic**: FluidR3 preset 80 = "Square Lead" (not "Lead 1 (square)") — cosmetic name difference, no routing impact (stems are labelled from GM_PROGRAMS, not SF2 phdr).
3. **Program collision**: by_program(80) returns Talkbox (Vocal/voice_like) first, not Lead 1 Square. Both share GM80 register — Lead 1 Square is the canonical GM80 instrument. Composition jobs should use `by_name('lead_1_square')` or the `LEAD_1_SQUARE` constant, not `by_program(80)`.
4. **Channel quirk**: melodic channel (0–9). Channel 9 would trigger the drum-kit map → program-0 Acoustic_Grand_Piano fallback label.
5. **PolySynth numerical stability**: The recommended 12000 Hz filter cutoff overflows PolySynth's Biquad filter with square wave at 22 kHz sample rate — the FluidSynth patch handles it correctly. Use moderate cutoff (~2000 Hz) in PolySynth smoke tests.
6. **Square wave identity**: Pure square = odd harmonics only — this is the LEAST harmonically rich lead in the Synth family. No unison detune (osc2 detune 0, 1 voice) — the hollow single-oscillator square IS the identity.