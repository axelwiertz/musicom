# Pad 7 (halo) — Instrument Research Report

**Date**: 2026-12-11
**Instrument**: Pad 7 (halo) — GM94
**Family**: Synth
**Research Type**: Full (web + empirical)

---

## Instrument Identity

GM94 "Pad 7 (halo)" is the classic bright ethereal synth pad — a detuned
harmonic stack with wide chorus and a characteristic shimmer/glow. The Roland
D-50 "Halo" preset lineage: used in 80s/90s ambient, new-age (Enya watermark
pads), cinematic sci-fi textures, and Vangelis-style cosmic pads.

The halo sits between the cold metallic pad (GM93) and the sweep pad (GM95):
it is bright but NOT cold (unlike metallic), and static but NOT moving (unlike
sweep). The "halo" character comes from wide detune (±1.5% per voice) creating
a shimmering chorused bloom.

---

## MIDI / GM

| Property | Value |
|----------|-------|
| MIDI Program | 94 |
| GM Name | Pad 7 (halo) |
| MidiInstrument enum | NOT exposed (only 10 instruments) |
| Channel | Melodic (0–9) — NOT ch9 (drum map) |
| RenderPipeline stem label | `trackXX_Pad_7_halo.wav` |
| Pipeline GM_PROGRAMS[94] | "Pad 7 (halo)" ✓ |
| FluidR3 preset 94 | "Halo Pad" (cosmetic rename, no routing impact) |

**Stem label quirk**: None. GM_PROGRAMS[94] = "Pad 7 (halo)" sanitizes to
`Pad_7_halo` (parens stripped, spaces → underscores). STEM_LABEL = `Pad_7_halo`
matches exactly. FluidR3 preset 94 = "Halo Pad" — cosmetic SF2 rename only.

---

## Range

| Zone | MIDI | Pitches | Register |
|------|------|---------|----------|
| Full range | 36–96 | C2–C7 | GM pad patch span (plays the whole keyboard) |
| Low | 36–55 | C2–G3 | Dark halo drone bottom — ethereal sub |
| Mid-low | 56–67 | G3–G4 | Lower body — warm halo shimmer |
| Mid-high | 68–79 | G4–G5 | Upper body — the classic halo register, brightest shimmer |
| High | 80–96 | G5–C7 | Shimmer top — celestial sparkle, glassy air |

**Sweet spot**: 65–84 (D4–C6) — fullest halo shimmer, clearest ethereal bloom.
**Solo range**: 60–88 (C4–E6) — solo-pad focus.

---

## Role

pad, harmony, texture, drone, accent, shimmer

Primary roles:
- **Pad**: slow-moving ethereal chord pads — bright celestial atmospheric bed
- **Harmony**: sustained chords under a lead
- **Texture**: shimmering drone, celestial wash
- **Drone**: static foundation with the low zone (36–55)
- **Accent**: marcato entrances, downbeat hits that bloom
- **NOT**: a rhythm/percussive voice, NOT a lead line

---

## Synthesis Engine

**Primary**: Additive (`sound/synthesis/additive.py`)
- Bright detuned harmonic stack with widest chorus of any pad
- `ADDITIVE_HARMONICS.pad_halo` = [1.0, 0.72, 0.55, 0.42, 0.30, 0.20, 0.12, 0.07]
- attack 0.40 s, detune ±0.015 (1.5%), stack 4 voices, release 0.6 s

**Secondary**: PhaseModSynth (`sound/synthesis/phase_mod.py`)
- saw carrier, sine modulator, ratio 1.0, mod_depth 2.2
- Between warm_pad 1.5 and bowed_pad 2.0 — moderate depth for ethereal shimmer

**Tertiary**: Polysynth (`sound/synthesis/polysynth.py`)
- saw/triangle stack, filter_cutoff 2000 Hz, resonance 0.6
- Between warm_pad 1400 and bowed_pad 2000 — bright but not cold

---

## Articulations

| Technique | Velocity | Duration | Timbre |
|-----------|----------|----------|--------|
| sustain | 72 | 1.0 | Slow-swelling ethereal pad |
| legato | 68 | 1.0 | Seamless voice crossfade |
| swell | 82 | 1.0 | Crescendo swell — celestial bloom |
| staccato | 64 | 0.25 | Short halo "blip" — rhythmic shimmer stab |
| marcato | 85 | 0.85 | Bell-like onset, then halo bloom |
| drone | 60 | 1.0 | Static sustained ethereal harmony |
| accent | 88 | 0.9 | Hard entrance — downbeat halo hit |
| halo | 78 | 1.15 | Extra-long swell — the signature halo gesture |

---

## Production Defaults

| Parameter | Value |
|-----------|-------|
| Reverb tail | 3.2 s (between synth_pad 3.2 and warm_pad 3.0) |
| EQ body | 350 Hz, -2.5 dB peaking cut |
| EQ presence | 3500 Hz, +2.5 dB peaking boost |
| EQ air | 9000 Hz, +2.0 dB highshelf |
| Pan | 0.0 (center; ±0.4 L/R spread on wide swells) |

---

## Verification Results

| Check | Result |
|-------|--------|
| Zero-drift | ✅ True (OK) |
| MIDI size | 75 bytes (≥ 40 ✓) |
| WAV size | 1,879,596 bytes (≥ 40 ✓) |
| Spectral buzz (4–8 kHz) | 11.0% (OK, ≤ 20%) |
| Stem label match | ✅ "Pad_7_halo" |
| FluidR3 preset 94 | ✅ "Halo Pad" |
| by_name('pad 7 (halo)') | ✅ <Instrument Pad 7 (halo), program=94> |
| by_program(94) | ✅ <Instrument Pad 7 (halo), program=94> |
| PAD_7_HALO constant | ✅ midi_program=94 |
| in_sweet_spot(72) | ✅ True |
| in_sweet_spot(24) | ✅ False |

---

## Quirks

1. **No stem quirk**: GM_PROGRAMS[94] = "Pad 7 (halo)" → `Pad_7_halo` stem label
   (parens stripped, spaces → underscores). FluidR3 preset 94 = "Halo Pad" —
   cosmetic rename only, **no routing impact**.

2. **Channel quirk**: melodic channel (0–9) with program 94 — channel 9 would
   trigger the drum-kit map and the `Acoustic_Grand_Piano` program-0 fallback
   label (timpani lesson).

3. **MidiInstrument enum**: `MidiInstrument` exposes only 10 instruments; 94 is
   NOT one of them. Use the raw GM number. The registry is the full KB.

4. **Additive engine quirk**: `apply_overtones` leaves `self.frequency` at the
   top partial, so `get_adsr_weights`' grid interval shrinks and decay rates are
   PER-GRID-STEP — use `decay_S ≈ 1e-4` (not 1e-3) to hold a long chord.

---

## File Manifest

| File | Path |
|------|------|
| instrument.md | `Synth/pad_7_halo/instrument.md` |
| Python constants | `Synth/pad_7_halo/pad_7_halo.py` |
| Verification script | `_test/verify_pad_7_halo.py` |
| MIDI test | `_test/pad_7_halo_test.mid` |
| WAV test | `_test/pad_7_halo_test.wav` |
| This report | `Synth/pad_7_halo/REPORT.md` |
| Registry proof | `instrument_registry.py` (PAD_7_HALO constant) |