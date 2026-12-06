# REPORT: Pad 5 (bowed) — GM 92 | Synth Family

## Instrument Identity

- **Name**: Pad 5 (bowed)
- **Family**: Synth
- **GM Program**: 92
- **GM Name**: "Pad 5 (bowed)"
- **Stem Label**: "Pad_5_bowed" (GM_PROGRAMS[92] = "Pad 5 (bowed)" → parens
  stripped, spaces → underscores)
- **Range**: 36 (C2) – 96 (C7)
- **Sweet Spot**: 65–84 (D4–C6)
- **Solo Range**: 60–88 (C4–E6)

## Description

The classic GM "Pad 5 (bowed)" synthetic bowed-glass/glass-harmonium pad — a
detuned oscillator stack with a metallic/glassy attack and long ringing
sustain. The characteristic sound evokes bowed glass, a glass harmonium, or a
bowed vibraphone with infinite sustain. It is the GLASSY/COLD sibling of the
pad family: where pad_1 new-age is digital air, pad_2 warm is round analog,
pad_4 choir is vocal wash, pad_5 bowed is metallic shimmer.

## Range Zones

| Zone | MIDI | Pitches | Character |
|---|---|---|---|
| Low | 36–55 | C2–G3 | dark glass drone, ambient bottom |
| Mid-low | 56–67 | G3–G4 | warmer glass, cello-like bowed texture |
| Mid-high | 68–79 | G4–G5 | primary singing register — classic bowed-glass voice |
| High | 80–96 | G5–C7 | icy shimmer, glass harmonium sparkle |

## Articulations

| Technique | Velocity | Duration |
|---|---|---|
| sustain | 70 | 1.0 |
| legato | 68 | 1.0 |
| swell | 62 | 1.3 |
| marcato | 80 | 0.85 |
| staccato | 64 | 0.25 |
| accent | 86 | 0.9 |
| drone | 58 | 1.0 |
| bow_press | 88 | 1.1 |
| decay_fade | 52 | 1.0 |

## Synthesis Engine: Additive (primary)

- **Engine**: `sound/synthesis/additive.py` SoundWave — detuned harmonic stack
- **Recipe**: `bowed_glass` — asymmetric with bump at partials 4–6
- **Defaults**: attack=0.25s, detune=0.010, stack=4, release=0.65,
  sustain_level=0.92, decay_S=5e-5

### Secondary: Polysynth (triangle-bell core, filter 3600 Hz)
### Tertiary: PhaseModSynth (triangle carrier, shallow mod depth 1.2)

## Production Defaults

| Parameter | Value |
|---|---|
| Reverb tail | 3.0 s (hall) |
| EQ Body | 300 Hz, −2.5 dB |
| EQ Presence | 3 kHz, +2.5 dB |
| EQ Air | 9 kHz, +1.5 dB |
| Pan | 0.0 (center) |

## Stem Label Quirks

- GM_PROGRAMS[92] = "Pad 5 (bowed)" → sanitised to `Pad_5_bowed`
- FluidR3_GM.sf2 preset 92 = "Glass" — ⚠ **FluidR3 cosmetic rename**
  (GM spelling "Pad 5 (bowed)" vs FluidR3 "Glass"). Cosmetic only — stem
  labels follow GM_PROGRAMS list, NOT SF2 phdr names. **No routing impact**.

## Registration Proof

```
$ python instrument_registry.py
...
=== Pad 5 (bowed, GM92) ===
  BOWED_PAD.midi_program = 92 (should be 92)
  by_name('bowed pad') = <Instrument Pad 5 (bowed) (family=Synth, program=92, range=36-96)>
  by_name('Pad 5 (bowed)') = <Instrument Pad 5 (bowed) (family=Synth, program=92, range=36-96)>
  by_program(92) = <Instrument Pad 5 (bowed) (family=Synth, program=92, range=36-96)>
  BOWED_PAD.in_sweet_spot(74) = True
  BOWED_PAD.in_sweet_spot(30) = False
  BOWED_PAD.stem_label = 'Pad_5_bowed'
  BOWED_PAD.synthesis = 'additive'
  BOWED_PAD.zones = {'low': (36, 55), 'mid_low': (56, 67), 'mid_high': (68, 79), 'high': (80, 96)}
  BOWED_PAD.articulations = ['sustain', 'legato', 'swell', 'marcato', 'staccato', 'accent', 'drone', 'bow_press', 'decay_fade']
```

Registry table row:
```
| Synth | Pad 5 (bowed) | 92 | 36–96 | pad, harmony, texture, drone, accent, shimmer |
```

## Verification Results

### Zero-drift
- **Result**: True (OK)
- UnitMatrixComposer: 2 voices, 1 section, 2 bars, bpm=100
- Voice 0: Bowed pad (chord C4-E4-G4 sustained + C5/G5 shimmer)
- Voice 1: Drum kick accent (ch9, GM36 kick, quarter-note pattern)
- No unison doubling (bug fix 2026-09-01) — only 1 melodic voice

### MIDI Export
- **Path**: `/opt/data/projects/Instruments/_test/bowed_pad_test.mid`
- **Size**: 141 bytes (> 40 ✓)

### FluidSynth WAV Render (Solo)
- **Path**: `/opt/data/projects/Instruments/_test/bowed_pad_test.wav`
- **Size**: 2,788,396 bytes (~2.8 MB, > 40 ✓)
- **SoundFont**: Via `discover_soundfont()` (FluidR3_GM.sf2 preferred)
- **Solo render**: Track 0 only (bowed pad), no unison doubling

### Spectral Buzz Check
- **Result**: 4-8kHz buzz energy = 1.4% (OK, well under 20% threshold)
- No comb-filtering artifacts (solo render = clean)

### Stem Labels (RenderPipeline)
- GM_PROGRAMS[92] = "Pad 5 (bowed)" ✓
- STEM_LABEL = "Pad_5_bowed" ✓

### Stem Render
- `track00_Pad_5_bowed.wav` (2,788,396 bytes) ✓
- `track01_Drums.wav` (1,199,916 bytes) ✓

## File Locations

| File | Path |
|---|---|
| Constants module | `/opt/data/projects/Instruments/Synth/bowed_pad/bowed_pad.py` |
| Research doc | `/opt/data/projects/Instruments/Synth/bowed_pad/instrument.md` |
| Verification script | `/opt/data/projects/Instruments/_test/verify_bowed_pad.py` |
| Test MIDI | `/opt/data/projects/Instruments/_test/bowed_pad_test.mid` |
| Test WAV | `/opt/data/projects/Instruments/_test/bowed_pad_test.wav` |
| Stems | `/opt/data/projects/Instruments/_test/stems_bowed_pad/` |
| Registry | `/opt/data/projects/Instruments/instrument_registry.py` |
| Registry changelog | `/opt/data/projects/Instruments/registry.md` |

## Quirks Discovered

1. **SF2 cosmetic rename**: FluidR3_GM.sf2 preset 92 is named "Glass" rather
   than "Pad 5 (bowed)" — but stem labels follow the GM_PROGRAMS list from
   pipeline.py (which correctly says "Pad 5 (bowed)"). No routing impact.
2. **Pad range quirk**: Like all GM synth pads, the patch plays the full
   keyboard with no acoustic range limit. The 36–96 band is the idiomatic
   WRITING register, not a physical limitation.
3. **Channel 9 quirk**: Program 92 on channel 9 triggers the drum-kit map
   and the program-0 fallback label — keep bowed pad on channel 0–8.
4. **Solo render mandatory**: The 2026-09-01 bug fix prohibits unison doubling
   (comb-filtering buzz). The verification script renders only the bowed pad
   track, with only percussion (kick drum, ch9) as accompaniment — a low bass
   note an octave+ below does NOT cause comb-filtering.

## Census Context

First instrument from the missing GM pad block (GM92–95) filled from the
2026-12-05 census. Registry now has 108 keys (was 107).

Candidates remaining: GM37 Slap Bass 2, GM83–87 Leads (chiff, charang, voice,
fifths, bass+lead), GM93–95 Pads (metallic, halo, sweep), GM96–103 FX block
(rain–sci-fi), GM118 Synth Drum, GM119 Reverse Cymbal, GM120–127 Sound FX.