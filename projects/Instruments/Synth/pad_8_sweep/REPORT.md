# Pad 8 (sweep) (GM95) — Complete Research Report

## Instrument

| Field | Value |
|---|---|
| **Name** | Pad 8 (sweep) |
| **Family** | Synth |
| **GM Program** | 95 |
| **GM Name** | "Pad 8 (sweep)" |
| **MIDI Range** | C2–C7 (36–96) |
| **Sweet Spot** | C4–G5 (60–79) |
| **Solo Range** | G3–C6 (55–84) |
| **Role** | pad, harmony, texture, drone, accent, fx, tension |
| **Synthesis engine** | polysynth (primary), phase_mod (secondary), additive (tertiary) |
| **Stem label** | `Pad_8_sweep` (no quirk) |
| **FluidR3 preset** | `Sweep Pad` (cosmetic rename, no routing impact) |

## Description

Pad 8 (sweep) (GM95) is the classic filter-sweep synth pad — a saw/triangle
oscillator stack with an envelope-controlled low-pass filter that opens (or
closes) over time, creating a characteristic "sweeping" motion. The sound of
the Roland Jupiter-8/Juno-60 "pad with filter env" presets, the Oberheim OB-X
"Sweep Pad", and the Prophet-5 filter-sweep patches that defined 80s cinematic
pads (Blade Runner, Terminator, John Carpenter scores).

It completes the GM pad family: Pad 1 new-age (GM88), Pad 2 warm (GM89), Pad 3
polysynth (GM90), Pad 4 choir (GM91), Pad 5 bowed (GM92), Pad 6 metallic (GM93),
Pad 7 halo (GM94), Pad 8 sweep (GM95) — all eight now registered.

## Range Zones

| Zone | MIDI | Pitches |
|---|---|---|
| Low | 36–55 | C2–G3 — dark sweep bottom, filter closed = warm sub rumble |
| Mid-low | 56–67 | G3–G4 — lower body, sweep starts closed and opens |
| Mid-high | 68–79 | G4–G5 — upper body, classic sweep register: filter opens to full brightness |
| High | 80–96 | G5–C7 — shimmer top, thin sparkle when filter is fully open |

## Articulations

| Technique | Velocity | Duration | Character |
|---|---|---|---|
| sweep | 74 | 1.0× | Signature: slow filter open over the note duration |
| sustain | 72 | 1.0× | Held chord with moderate filter envelope |
| legato | 70 | 1.0× | Seamless voice crossfade, filter retriggers per voice |
| swell | 82 | 1.2× | Long crescendo with deep filter sweep — cinematic whole-bar bloom |
| staccato | 64 | 0.25× | Short gate — filter barely opens, percussive muted stab |
| marcato | 85 | 0.85× | Accented entrance — filter snaps open fast, then closes |
| drone | 60 | 1.0× | Static held harmony — minimal filter motion, ambient bed |
| accent | 88 | 0.8× | Hard entrance — filter opens fast and stays open |
| rise | 76 | 1.3× | Extra-long slow filter open — the cinematic tension rise |

## Synthesis

**Primary: PolySynth** (polyBLEP subtractive — the exact analog-pad architecture)
- osc1: saw, osc2: saw detuned +4c, osc3: triangle level 0.35
- Low-pass 1800 Hz, resonance 0.55, filter env amount 0.70
- Filter ADSR: attack 0.30s / decay 0.80 / sustain 0.45 / release 0.60
- VCA ADSR: attack 0.015s / decay 0.20 / sustain 0.90 / release 0.50
- 2 unison voices

**Secondary: PhaseModSynth** (FM alt)
- Saw carrier, sine modulator ratio 1.0, depth 2.8
- Attack 0.015s, release 0.50s, sustain level 0.85

**Tertiary: Additive** (harmonic stack)
- Weights [1.0, 0.75, 0.55, 0.38, 0.25, 0.15, 0.08, 0.04]
- Attack 0.015s, release 0.50s

## Production Defaults

| Parameter | Value |
|---|---|
| Reverb tail | 3.0 s (hall — between synth_pad 3.2 and halo 3.2; needs space but clear sweep articulation) |
| EQ body | 300 Hz cut −2.5 dB |
| EQ presence | 3200 Hz boost +2.5 dB (the SWEEP peak — filter resonance creates the characteristic whoosh) |
| EQ air | 8500 Hz shelf +1.5 dB |
| Pan | 0.0 (±0.35 spread on wide doubles) |

## Family Comparison: GM Pads

| Attribute | GM88 Pad 1 new-age | GM89 Pad 2 warm | GM94 Pad 7 halo | GM95 Pad 8 sweep |
|---|---|---|---|---|
| Core | digital glass | round analog | bright shimmer | filter motion |
| Osc stack | sine/digital | triangle/saw | saw/triangle | saw/triangle |
| Filter | static | static | static | **envelope-swept** |
| Character | cold, glassy | warm, round | ethereal, bright | evolving, tense |
| Motion | none | none | detune shimmer | **filter sweep** |
| Best for | new-age, ambient | ballads, beds | cinematic, sci-fi | tension, risers, drama |

## Registration Proof

```
  PAD_8_SWEEP.midi_program = 95 (should be 95)
  by_name('pad_8_sweep') = <Instrument Pad 8 (sweep) (family=Synth, program=95, range=36-96)>
  by_name('Pad 8 (sweep)') = <Instrument Pad 8 (sweep) (family=Synth, program=95, range=36-96)>
  by_program(95) = <Instrument Pad 8 (sweep) (family=Synth, program=95, range=36-96)>
  by_program(94) = <Instrument Pad 7 (halo) (family=Synth, program=94, range=36-96)> (distinct sibling)
  PAD_8_SWEEP.in_sweet_spot(67) = True
  PAD_8_SWEEP.in_sweet_spot(24) = False
  PAD_8_SWEEP.stem_label = 'Pad_8_sweep'
  PAD_8_SWEEP.synthesis = 'polysynth'
```

Registry table row:
```
| Synth | Pad 8 (sweep) | 95 | 36–96 | pad, harmony, texture, drone, accent, fx, tension |
```

Convenience constant: `PAD_8_SWEEP`

## Verification Results

| Check | Result |
|---|---|
| Zero-drift | True (OK) |
| MIDI size | 162 bytes (> 40 ✓) |
| WAV size (solo) | 1,870,636 bytes (> 40 ✓) |
| Spectral buzz (4–8 kHz) | 2.9% (OK, ≤ 20%) |
| Stem label (pipeline GM_PROGRAMS[95]) | `Pad 8 (sweep)` → safe `Pad_8_sweep` ✓ |
| FluidR3 preset 95 | `Sweep Pad` (cosmetic rename — no routing impact ✓) |
| FluidR3 preset 94 | `Halo Pad` (sibling) ✓ |
| RenderPipeline stems | `track00_Pad_8_sweep.wav` (1,870,636 B) + `track01_Drums.wav` (787,756 B) ✓ |
| PolySynth C4 peak | 1.193 (audible ✓) |
| PolySynth sustain | sustain_rms 0.2425 (holds, not fast decay ✓) |

## Quirks

- **No stem quirk**: GM_PROGRAMS[95] = "Pad 8 (sweep)" → safe name `Pad_8_sweep`
- **No SF2 quirk**: FluidR3 preset 95 = "Sweep Pad" (cosmetic rename, no routing impact)
- **Channel**: melodic channel 0–9 (NOT channel 9 — ch9 triggers drum map)
- **No MidiInstrument enum**: use raw GM 95; registry is the full KB
- **Filter envelope quirk**: the sweep IS the identity — composition jobs must keep notes ≥ 0.5 bar so the filter envelope has time to open
- **No unison doubling**: all tests rendered SOLO (one voice, one track) per the 2026-09-01 comb-filter rule. Drums on ch9 for context only
- **Completes the pad family**: Pads 1-8 (GM88-95) all now registered — no more pad candidates remain

## Files Created

- `/opt/data/repos/musicom/projects/Instruments/Synth/pad_8_sweep/instrument.md`
  (10,174 bytes) — full research reference
- `/opt/data/repos/musicom/projects/Instruments/Synth/pad_8_sweep/pad_8_sweep.py`
  (8,331 bytes) — importable constants
- `/opt/data/projects/Instruments/_test/verify_pad8.py`
  (7,894 bytes) — verification script

## Registry Updated

- `instrument_registry.py`: module path `Synth.pad_8_sweep.pad_8_sweep` → `pad_8_sweep`,
  convenience constant `PAD_8_SWEEP` added
- `registry.md`: full changelog entry appended, Registry table row added

## Report Path

This file: `/opt/data/projects/Instruments/Synth/pad_8_sweep/REPORT.md`
