# Choir Pad (GM91) — Nightly Instrument Research Report

**Date**: 2026-12-03
**Instrument**: Choir Pad (Pad 4, choir) — GM91
**Family**: Synth
**Synthesis**: PhaseModSynth (primary), Additive (alt), Polysynth (fallback)

---

## Summary

GM91 "Pad 4 (choir)" is the synthetic vocal pad: "identical to Synth Voice
(GM54) with longer decay" per the GM spec. It is a sustained oscillator-based
choral pad made from a saw oscillator stack shaped by a vowel (formant) filter,
with a slower attack, longer release, and broader section width than Synth Voice
— the "aaah" choir that sustains through chord changes.

---

## Constants

| Field | Value |
|---|---|
| MIDI_PROGRAM | 91 |
| GM_NAME | "Pad 4 (choir)" |
| STEM_LABEL | "Pad_4_choir" |
| RANGE_MIN | 36 (C2) |
| RANGE_MAX | 96 (C7) |
| SOLO_RANGE | (60, 84) → C4–C6 |
| SWEET_SPOT | (55, 79) → G3–G5 |
| SYNTHESIS | "phase_mod" |
| REVERB_TAIL | 3.2 s |
| EQ_BODY | (350, -2.8) |
| EQ_PRESENCE | (2600, 1.8) |
| EQ_AIR | (8500, 1.2) |
| PAN | 0.0 (±0.4 L/R spread) |

### Zones

| Zone | MIDI | Register |
|---|---|---|
| Low | 36–55 | C2–G3 — dark pad bottom |
| Mid-low | 56–67 | G3–G4 — lower choral body (alto/tenor) |
| Mid-high | 68–79 | G4–G5 — upper choral body (soprano) |
| High | 80–96 | G5–C7 — shimmer top |

### Articulations

| Technique | Velocity | Duration |
|---|---|---|
| Sustain | 70 | 1.0 |
| Ah | 72 | 1.0 |
| Legato | 68 | 1.0 |
| Swell | 60 | 1.2 |
| Marcato | 82 | 0.85 |
| Staccato | 72 | 0.30 |
| Accent | 86 | 0.9 |
| Drone | 58 | 1.0 |
| Decay fade | 55 | 1.0 |

### FM Defaults

```
carrier_shape: saw, mod_shape: sine, mod_freq_ratio: 1.0,
mod_depth: 2.2, attack: 0.35, release: 0.50, sustain_level: 0.88
```

### Additive Defaults

```
harmonic_count: 8
harmonic_weights: [1.0, 0.82, 0.68, 0.60, 0.48, 0.35, 0.22, 0.12]
attack: 0.35, release: 0.50
```

### Polysynth Defaults

```
osc1_waveform: saw, osc2_waveform: saw, osc2_detune_cents: 8.0,
osc3_waveform: saw, osc3_level: 0.25,
filter_cutoff: 3000.0, filter_resonance: 0.55, filter_env_amount: 0.35,
env_attack: 0.35, env_decay: 0.4, env_sustain: 0.88, env_release: 0.50,
unison_voices: 4
```

---

## Registration Proof

### `by_name('choir pad')`
```
<Instrument Pad 4 (choir) (family=Synth, program=91, range=36-96)>
```

### `by_program(91)`
```
<Instrument Pad 4 (choir) (family=Synth, program=91, range=36-96)>
```

### `registry_table()` row
```
| Synth | Pad 4 (choir) | 91 | 36–96 | pad, harmony, texture, drone, accent, chordal |
```

### Registry load count
**105 instruments** (was 104 before addition)

### Convenience constants
- `CHOIR_PAD` = `<Instrument Pad 4 (choir) ...>`
- `ALL_INSTRUMENTS["choir_pad"]` → Choir Pad
- `_INSTRUMENT_MODULES["Synth.choir_pad.choir_pad"]` = "choir_pad"

---

## Engine Verification Results

| Check | Result |
|---|---|
| Zero-drift | True (OK) |
| MIDI file | 185 bytes (✓ > 40) |
| FluidSynth render | OK (2,293,804 bytes WAV) |
| Spectral buzz | 4–8 kHz = 3.5% (OK, < 20%) |
| Stem label | `Pad_4_choir` — matches pipeline GM_PROGRAMS[91] = "Pad 4 (choir)" |
| FluidR3 preset 91 | "Space Voice" (cosmetic — stems follow GM_PROGRAMS) |
| `in_range(72)` | True |
| `in_sweet_spot(72)` | True |
| `in_range(24)` | False |

### Render Details
- **Voices**: Choir Pad (channel 0, program 91) + Drums (channel 9)
- **Bars**: 2
- **Content**: C major → F major → G major choir pad chords in sweet spot
- **Drums**: kick/snare pattern (no melodic pitch overlap)
- **SoundFont**: FluidR3_GM.sf2 via `discover_soundfont()`
- **No unison doubling**: single melodic patch (drums on ch9 are percussion)

---

## Stem Label / Quirks

- **Stem label**: `Pad_4_choir` — GM_PROGRAMS[91] = "Pad 4 (choir)", sanitised
  by stripping parentheses and replacing spaces with underscores. **No routing
  quirk** — matches `STEM_LABEL` exactly.
- **FluidR3 name**: "Space Voice" (cosmetic only — stems follow GM_PROGRAMS,
  not the SF2 preset name). Pipeline routing is unaffected.
- **Channel quirk**: must use melodic channel (0–9). Channel 9 with program 91
  triggers the drum-kit GM map and the `Acoustic_Grand_Piano` program-0 fallback
  label (standard ch9 quirk — see timpani lesson).
- **Range**: Full keyboard patch (no per-note ceiling like timpani/pizzicato).
  Empirical FluidR3 sweep: 8/8 notes audible across 24–108, RMS 1130–6316,
  no gaps.
- **Attack**: 0.35 s slow onset — the choral pad emerges from the reverb, not
  from silence. Keep chords ≥2 s so the attack actually speaks.
- **No unison doubling**: as with all Instruments — never double with another
  melodic patch on the same pitches (comb-filtering, the 2026-09-01 lesson).

---

## Files Created

| File | Path |
|---|---|
| Instrument constants | `Synth/choir_pad/choir_pad.py` |
| Full research | `Synth/choir_pad/instrument.md` |
| Report | `Synth/choir_pad/REPORT.md` |
| Test MIDI | `Synth/choir_pad/choir_pad_test.mid` |
| Test WAV | `Synth/choir_pad/choir_pad_test.wav` |
| Registry (modified) | `instrument_registry.py` |
| Registry doc (modified) | `registry.md` |
| Registry test | `_test/verify_choir_pad.py` |
| Engine test | `_test/verify_choir_pad_engine.py` |