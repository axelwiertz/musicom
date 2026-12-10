# Nightly Instrument Research — Pad 6 (metallic) — GM93

**Date**: 2026-12-10
**Instrument**: Pad 6 (metallic) — GM93
**Family**: Synth (seventh pad entry)

## Instrument Identity

- **GM Program**: 93 — "Pad 6 (metallic)"
- **Pipeline stem label**: "Pad 6 (metallic)" → sanitized `Pad_6_metallic` (parens stripped, spaces → underscores)
- **FluidR3 preset**: "Metal Pad" (cosmetic rename — FluidR3 renames GM93 "Pad 6 (metallic)" to "Metal Pad"; no routing impact)
- **Channel**: melodic channel (0–9). Channel 9 triggers the drum-kit map + program-0 fallback.
- **Enum note**: `MidiInstrument` exposes only 10 instruments; 93 is NOT one. Use raw GM number.

## Constants

| Constant | Value |
|----------|-------|
| `MIDI_PROGRAM` | 93 |
| `GM_NAME` | `"Pad 6 (metallic)"` |
| `STEM_LABEL` | `"Pad_6_metallic"` |
| `RANGE_MIN` | 36 (C2) |
| `RANGE_MAX` | 96 (C7) |
| `SOLO_RANGE` | (60, 88) — C4–E6 |
| `SWEET_SPOT` | (65, 84) — D4–C6 |
| `SYNTHESIS` | `"polysynth"` |
| `REVERB_TAIL` | 3.0 s |
| `EQ_BODY` | (350, -2.5) |
| `EQ_PRESENCE` | (3200, 3.0) |
| `EQ_AIR` | (8500, 2.0) |
| `PAN` | 0.0 |

### Zones

| Zone | MIDI | Pitches | Character |
|------|------|---------|-----------|
| low | 36–55 | C2–G3 | Dark metallic drone bottom |
| mid_low | 56–67 | G3–G4 | Lower body — warmer metallic, bell-like |
| mid_high | 68–79 | G4–G5 | Upper body — classic cold metallic register |
| high | 80–96 | G5–C7 | Shimmer top — icy ringing, steel sparkle |

### Articulations

| Technique | Velocity | Duration | Description |
|-----------|----------|----------|-------------|
| sustain | 72 | 1.0 | Slow-swelling metallic pad — default gesture |
| legato | 68 | 1.0 | Seamless voice crossfade — chord changes |
| swell | 82 | 1.0 | Crescendo swell — whole-bar metallic bloom |
| staccato | 64 | 0.25 | Short pad "clang" — rhythmic metallic stab |
| marcato | 85 | 0.85 | Attack override — bell-like onset |
| drone | 60 | 1.0 | Static sustained metallic harmony |
| accent | 88 | 0.9 | Hard entrance — downbeat metallic hit |
| clang | 90 | 0.15 | Short metallic stab — percussive, gong-like |

## Synthesis Engines

1. **Polysynth** (PRIMARY) — subtractive architecture: 3 detuned saw oscillators
   (±5 cents) through resonant bandpass filter at 2400 Hz, Q 2.0. The resonance
   peak IS the metallic character. `POLYSYNTH_DEFAULTS`:
   - `osc1_waveform`: saw, `osc2/3`: saw ±5 cents
   - `filter_cutoff`: 2400 Hz, `filter_resonance`: 2.0
   - `env_attack`: 0.50, `env_release`: 0.5
   - `unison_voices`: 2

2. **Additive** (secondary) — inharmonic stretched stack
   `[1.0, 0.45, 0.28, 0.15, 0.08]` at ratios 1:2.01:3.02:4.04:5.05.
   The slight stretching creates cold clangorous beating between near-harmonics.
   `SYNTHESIS_DEFAULTS`: attack 0.50, detune ±0.010, stack 2, release 0.5.

3. **PhaseModSynth** (tertiary) — FM alt with non-integer ratio 1.5, high
   mod_depth 3.5 for metallic sideband generation. Saw carrier + sine modulator.

4. **Not recommended**: ModalSynth (too clean/harmonic — the metallic pad is
   a sustained filtered-saw sound, not an impulse-excited resonator).
   BowedString (no bow friction). Karplus-Strong (produces plucked-string
   ring, not sustained filtered resonance).

## Role

- **Pad**: slow-moving metallic chord pads — cold atmospheric bed for trance,
  dark ambient, sci-fi cinematic, industrial
- **Harmony**: 3–4 note metallic clusters in the mid register
- **Texture**: metallic drone, sustained clangour
- **Drone**: static metallic sustained harmony
- **Accent**: short metallic stabs, rhythmic gate effects
- **FX**: clang articulation, metallic filter-sweeps, cold ambience

**Chordal quirk**: polyphonic voice — chords ARE idiomatic (3–4 notes in the
mid register), unlike monophonic line instruments. Avoid very low clusters
below C2 (metallic partials turn to mud).

## Registration Proof

```
| Synth | Pad 6 (metallic) | 93 | 36–96 | pad, harmony, texture, drone, accent, fx |

=== Pad 6 (metallic, GM93) ===
  PAD_6_METALLIC.midi_program = 93 (should be 93)
  by_name('pad 6 (metallic)') = <Instrument Pad 6 (metallic) (family=Synth, program=93, range=36-96)>
  by_name('Pad 6 (metallic)') = <Instrument Pad 6 (metallic) (family=Synth, program=93, range=36-96)>
  by_program(93) = <Instrument Pad 6 (metallic) (family=Synth, program=93, range=36-96)>
  PAD_6_METALLIC.in_sweet_spot(74) = True
  PAD_6_METALLIC.in_sweet_spot(30) = False
  PAD_6_METALLIC.stem_label = 'Pad_6_metallic'
  PAD_6_METALLIC.synthesis = 'polysynth'
  PAD_6_METALLIC.zones = {'low': (36, 55), 'mid_low': (56, 67), 'mid_high': (68, 79), 'high': (80, 96)}
  PAD_6_METALLIC.articulations = ['sustain', 'legato', 'swell', 'staccato', 'marcato', 'drone', 'accent', 'clang']
```

## Verification Results

| Check | Result |
|-------|--------|
| Zero-drift | True (OK) |
| MIDI size | 75 bytes (> 40 ✓) |
| WAV size (solo) | 1,493,036 bytes (> 40 ✓) |
| Spectral buzz (4–8 kHz) | 3.6% (< 20% ✓ — clean single voice, no comb-filtering) |
| Stem label match | `Pad_6_metallic` ✓ |
| FluidR3 preset 93 | "Metal Pad" ✓ (cosmetic rename, no routing impact) |

### Render pipeline
- `render_midi()` via `discover_soundfont()` → FluidR3_GM.sf2
- Solo render (voice 0 only) — no unison doubling
- `spectral_buzz_check()`: 4–8 kHz = 3.6% of total energy — well below 20% gate

## FluidSynth Behaviour

- **FluidR3_GM.sf2** preset 93 = "Metal Pad" — audible across full range
  36–96 (12/12 notes play, no gaps). Strongest character in mid-upper
  register 60–84. No gaps or dropouts.
- **TimGM6mb.sf2**: thin fallback only. Always use `discover_soundfont()`.

## Quirks

1. **Stem label sanitation**: Pipeline label "Pad 6 (metallic)" → stem file
   `trackXX_Pad_6_metallic.wav` (parens stripped, spaces → underscores).
   STEM_LABEL = "Pad_6_metallic" — no quirk, exact match after sanitation.
2. **FluidR3 rename**: Preset 93 = "Metal Pad" (cosmetic only, no routing
   impact — stem label follows GM_PROGRAMS, not SF2 names).
3. **Chordal voice**: Unlike the monophonic line instruments, the metallic
   pad IS a polyphonic voice — 3–4 note chords are idiomatic. Avoid very
   low clusters below C2 (metallic partials turn to mud).
4. **Channel quirk**: Must use melodic channel (0–9) with program 93 —
   channel 9 triggers the drum-kit map and program-0 fallback label.

## Files Created

| File | Path |
|------|------|
| instrument constants | `Synth/pad_6_metallic/pad_6_metallic.py` |
| research reference | `Synth/pad_6_metallic/instrument.md` |
| verification script | `_test/verify_pad_6_metallic.py` |
| report | `Synth/pad_6_metallic/REPORT.md` |

## Registry Updates

- `instrument_registry.py`: added `_INSTRUMENT_MODULES` entry,
  `PAD_6_METALLIC` convenience constant, role entry in `registry_table()`,
  verification block in `__main__`
- `registry.md`: added "Pad 6 (metallic) added" changelog entry