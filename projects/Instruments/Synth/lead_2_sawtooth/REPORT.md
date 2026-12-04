# Lead 2 (Sawtooth Wave) — GM81 — Nightly Instrument Research Report

## Instrument Identity

- **GM Program**: 81
- **GM Name**: "Lead 2 (sawtooth)"
- **Family**: Synth
- **Waveform**: Pure sawtooth (all harmonics at 1/n amplitude)
- **Character**: Warm, buzzy, singing, full — the classic analog polysynth lead (Prophet-5, Jupiter-8, OB-X)

The sawtooth sibling of Lead 1 (square, GM80 — hollow, odd-harmonics-only, aggressive) and Lead 3 (calliope, GM82 — mellow pipe/sine). The sawtooth is the FULLEST of the three: all harmonics (even+odd) produce a warm, singing tone that cuts through a mix without the aggressive edge of the square wave.

## MIDI Range

| Parameter | Value |
|---|---|
| Range Min | 36 (C2) |
| Range Max | 96 (C7) |
| Solo Range | 60–84 (C4–C6) |
| Sweet Spot | 64–79 (E4–G5) |

### Register Zones

| Zone | MIDI | Pitches | Description |
|---|---|---|---|
| Low | 36–59 | C2–B3 | saw floor — drone, bass line, pad root |
| Mid | 60–71 | C4–B4 | PRIMARY lead register — saw melody, arpeggios, riff lines |
| High | 72–84 | C5–C6 | bright lead top — cutting synth solo, octave-doubled lines |
| Top Extension | 85–96 | C6–C7 | thin sparkle — risers, squeaks |

## Role in Arrangement

Lead, melody, accent, ornament, countermelody, texture

NOT a harmony/pad voice (use synth_pad GM88 or warm_pad GM89). NOT a bass voice (synth_bass_1/2 are more idiomatic).

## Articulations

| Technique | Velocity | Duration Factor |
|---|---|---|
| lead | 78 | 1.0 |
| legato | 72 | 0.95 |
| staccato | 68 | 0.25 |
| accent | 96 | 0.70 |
| portamento | 70 | 1.2 |
| pulse | 75 | 0.6 |
| trill | 76 | 0.18 |
| marcato | 90 | 0.85 |
| sfz | 100 | 0.35 |

## Synthesis Engine

**Primary**: Polysynth (polyBLEP subtractive) — two slightly detuned saws at 3¢ for analog warmth

### Polysynth Defaults

| Parameter | Value |
|---|---|
| osc1_waveform | saw |
| osc2_waveform | saw |
| osc2_detune_cents | 3.0 |
| filter_cutoff | 8000.0 Hz |
| filter_resonance | 0.20 |
| env_attack | 0.008 s |
| env_decay | 0.20 s |
| env_sustain | 0.80 |
| env_release | 0.25 s |

**Fallback**: PhaseModSynth (FM saw: saw carrier, sine mod, ratio 1.5, depth 1.8)
**Fallback**: Additive (10-partial all-harmonic stack: 1.0, 0.5, 0.33, 0.25, 0.20, 0.17, 0.14, 0.12, 0.11, 0.10)

## Production Defaults

| Parameter | Value |
|---|---|
| REVERB_TAIL | 2.0 s (medium hall) |
| EQ_BODY | 300 Hz, −1.5 dB |
| EQ_PRESENCE | 3.5 kHz, +2.5 dB |
| EQ_AIR | 9 kHz, +1.5 dB highshelf |
| PAN | 0.0 (centre) |

## Constants (lead_2_sawtooth.py)

```python
MIDI_PROGRAM = 81
GM_NAME = "Lead 2 (sawtooth)"
STEM_LABEL = "Lead_2_sawtooth"
RANGE_MIN = 36
RANGE_MAX = 96
SOLO_RANGE = (60, 84)
SWEET_SPOT = (64, 79)
ZONES = {"low": (36, 59), "mid": (60, 71), "high": (72, 84), "top_extension": (85, 96)}
ARTICULATIONS = {"lead": (78, 1.0), "legato": (72, 0.95), "staccato": (68, 0.25), ...}
SYNTHESIS = "polysynth"
REVERB_TAIL = 2.0
EQ_BODY = (300, -1.5)
EQ_PRESENCE = (3500, 2.5)
EQ_AIR = (9000, 1.5)
PAN = 0.0
```

## Registration Proof

Registry table row:
```
| Synth | Lead 2 (sawtooth) | 81 | 36–96 | lead, melody, accent, ornament, countermelody, texture |
```

Verification:
- `by_name("lead 2 sawtooth")` → `<Instrument Lead 2 (sawtooth) (family=Synth, program=81, range=36-96)>`
- `LEAD_2_SAWTOOTH` → same Instrument object
- `LEAD_2_SAWTOOTH.midi_program` = 81
- `LEAD_2_SAWTOOTH.family` = "Synth"
- `LEAD_2_SAWTOOTH.in_sweet_spot(72)` = True
- `LEAD_2_SAWTOOTH.in_sweet_spot(24)` = False
- `LEAD_2_SAWTOOTH.synthesis` = "polysynth"
- `LEAD_2_SAWTOOTH.stem_label` = "Lead_2_sawtooth"

**Note**: `by_program(81)` returns the Singing Saw (Vocal family) first because the voice-like family is loaded earlier in the module dict. The `LEAD_2_SAWTOOTH` convenience constant always resolves to the correct Synth-family instrument.

## Verification Results

### Engine Test (UnitMatrixComposer)

- **Composer**: UnitMatrixComposer(bpm=120, ticks_per_beat=480, beats_per_bar=4)
- **Matrix**: 2 voices × 1 section (Lead 2 Sawtooth + Drums on ch9)
- **Voice 0**: Lead 2 Sawtooth, program=81, channel=0 — sustained E4 (64) note at velocity 78, full bar
- **Voice 1**: Drums, program=0, channel=9 — kick+snare+hat 8th-note pattern
- **Zero-drift**: ✓ OK
- **MIDI file**: `/opt/data/projects/Instruments/_test/lead_2_sawtooth_test.mid` (144 bytes)
- **File size check**: > 40 bytes ✓

### Audio Render (FluidSynth via discover_soundfont())

- **SoundFont**: FluidR3_GM.sf2 (via `discover_soundfont()`)
- **Render mode**: SOLO — instrument track only (track 1, first voice), per 2026-09-01 comb-filter fix
- **WAV file**: `/opt/data/projects/Instruments/_test/lead_2_sawtooth_test.wav` (787,756 bytes)
- **File size check**: > 40 bytes ✓

### Spectral Buzz Check

- **4–8 kHz buzz energy**: 1.2% (threshold: 20%)
- **Result**: ✓ PASS (no comb-filtering)

### Stem Label Verification

- **Pipeline GM_PROGRAMS[81]** = "Lead 2 (sawtooth)"
- **Sanitized stem label**: "Lead_2_sawtooth"
- **STEM_LABEL constant**: "Lead_2_sawtooth"
- **Match**: ✓

### SF2 Preset Verification

- **FluidR3 preset 81**: "Saw Wave" (cosmetic — differs from GM label "Lead 2 (sawtooth)", no routing impact)
- **FluidR3 preset 80 (sibling)**: "Square Lead" ✓

### RenderPipeline Stem Render

- **Stem files rendered**: 2
  - `track00_Lead_2_sawtooth.wav` (759,596 bytes) ✓
  - `track01_Drums.wav` (787,756 bytes)

### Polysynth Engine Smoke Test

- **PolyVoice** (polyBLEP subtractive, sample_rate=22050)
- **Note**: E4 (329.63 Hz), duration 2.0 s
- **Peak**: 1.079 (> 0.01 ✓)
- **Sustain RMS (1.0–1.5 s)**: 0.3332 (> 0.001 ✓)

## Stem Label / Quirks

- **Stem label**: `Lead_2_sawtooth` — matches pipeline GM_PROGRAMS[81] = "Lead 2 (sawtooth)" sanitized (spaces→underscores, parens stripped) ✓
- **No routing quirk**: STEM_LABEL matches pipeline sanitized label exactly
- **FluidR3 preset 81**: "Saw Wave" — cosmetic SF2 name, no routing impact
- **Enum note**: `MidiInstrument` has NO saw-lead constant — use raw GM 81; the registry is the full KB
- **Channel quirk**: melodic channel (0–9) — channel 9 triggers the drum map
- **Program sharing**: Singing Saw (Vocal family) also uses program 81 — `by_program(81)` returns singing_saw first; use `by_name("lead 2 sawtooth")` or `LEAD_2_SAWTOOTH` constant for correct resolution
- **FluidR3 synth leads**: full-keyboard patches — never clips; keep fast staccato stabs ≥ 30 ms

## Files Created

| File | Path |
|---|---|
| instrument.md | `Synth/lead_2_sawtooth/instrument.md` |
| Constants | `Synth/lead_2_sawtooth/lead_2_sawtooth.py` |
| Report | `Synth/lead_2_sawtooth/REPORT.md` |
| Verify script | `_test/verify_lead_2_sawtooth.py` |
| MIDI test | `_test/lead_2_sawtooth_test.mid` |
| WAV test | `_test/lead_2_sawtooth_test.wav` |
| Stems dir | `_test/stems_lead_2_sawtooth/` |
| Reg verify | `_test/verify_registration_lead_2.py` |

## Registry Modifications

- **instrument_registry.py**: Added `"Synth.lead_2_sawtooth.lead_2_sawtooth": "lead_2_sawtooth"` to `_INSTRUMENT_MODULES`; added `LEAD_2_SAWTOOTH = ALL_INSTRUMENTS["lead_2_sawtooth"]` convenience constant; added role entry in `registry_table()` for "lead 2 (sawtooth)"
- **registry.md**: Added dated "Lead 2 (sawtooth) added" changelog entry; removed GM81 from remaining sibling candidates list
- **Registry key count**: Now **106 keys** (was 105)