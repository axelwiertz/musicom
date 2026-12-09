# Charang (Lead 5, GM84) — Nightly Instrument Research Report

**Date**: 2026-12-09
**Instrument**: Lead 5 (charang) — GM84
**Family**: Synth
**Files**: `Synth/charang/instrument.md`, `Synth/charang/charang.py`, `_test/verify_charang.py`

---

## Summary

GM84 "Lead 5 (charang)" is the bright, buzzy, fuzz-like synth lead — the most
aggressive and cutting lead in the GM Lead series. Named after the *charango*
(small Andean string instrument) but realised as a heavily waveshaped/distorted
sawtooth tone: a saw core run through a clipper / fuzz stage that folds the
waveform into a bright, buzzy, almost metallic buzz — the "angry bee" lead.

## Constants

| Field | Value |
|---|---|
| MIDI_PROGRAM | 84 |
| GM_NAME | "Lead 5 (charang)" |
| STEM_LABEL | "Lead_5_charang" |
| RANGE_MIN | 48 (C3) |
| RANGE_MAX | 96 (C7) |
| SOLO_RANGE | (60, 84) — C4–C6 |
| SWEET_SPOT | (67, 84) — G4–C6 |
| SYNTHESIS | "phase_mod" (PhaseModSynth primary) |
| REVERB_TAIL | 1.6 s (shortest in Lead series) |
| EQ_BODY | (350, -2.0) |
| EQ_PRESENCE | (3500, 3.5) — THE charang EQ move |
| EQ_AIR | (9000, 1.5) |
| PAN | 0.0 |

### Zones

| Zone | MIDI | Register |
|---|---|---|
| Low | 48–59 | C3–B3 — buzzy floor, dark fuzz drone |
| Mid | 60–71 | C4–B4 — PRIMARY lead register |
| High | 72–84 | C5–C6 — bright fuzz top, piercing lead |
| Top extension | 85–96 | C6–C7 — thin squeal, risers only |

### Articulations

| Technique | Velocity | Duration | Character |
|---|---|---|---|
| lead | 82 | 1.0 | sustained fuzz lead — THE signature |
| fuzz | 88 | 0.90 | emphasised fuzz — extra waveshaping drive |
| staccato | 72 | 0.25 | short fuzz blip — aggressive, cutting |
| accent | 96 | 0.70 | hard fuzz attack — buzzy downbeat |
| squeal | 100 | 0.35 | pinch-squeal — extreme brightness |
| trill | 78 | 0.18 | rapid fuzz notes |
| marcato | 90 | 0.85 | accented entrance |
| sfz | 98 | 0.30 | hard transient, fast cut |

### Synthesis Defaults

**FM_DEFAULTS** (PhaseModSynth primary):
```python
{
    "carrier_shape": "saw",
    "mod_shape": "sine",
    "mod_freq_ratio": 3.0,      # HIGH — PM sidebands spread across spectrum
    "mod_depth": 4.5,            # HIGHEST in Lead series — the PM foldover IS the fuzz
    "attack": 0.005,             # instant fuzz gate
    "release": 0.15,
    "sustain_level": 0.85,
}
```

**POLYSYNTH_DEFAULTS** (subtractive alternative):
```python
{
    "osc1_waveform": "saw",
    "osc2_waveform": "saw",
    "osc2_detune_cents": 3.0,     # narrow detune — tight focused fuzz
    "filter_cutoff": 8000.0,      # high — let the fuzz through
    "filter_resonance": 0.20,
    "env_attack": 0.005,          # instant fuzz gate
    "env_release": 0.15,
    "unison_voices": 1,           # 1 = pure fuzz lead
    "saturation": 0.70,           # soft-clip waveshaping = THE fuzz
}
```

## Registration Proof

Verified through `instrument_registry.py`:

```python
by_name('charang')         → <Instrument Lead 5 (charang) (family=Synth, program=84, range=48-96)>
by_name('Lead 5 (charang)') → <Instrument Lead 5 (charang) (family=Synth, program=84, range=48-96)>
by_program(84)              → <Instrument Lead 5 (charang) (family=Synth, program=84, range=48-96)>
by_program(83)              → <Instrument Lead 4 (chiff) (family=Synth, program=83, range=48-96)> (distinct)
in_sweet_spot(72)           → True
in_sweet_spot(36)           → False
stem_label                  → 'Lead_5_charang'
synthesis                   → 'phase_mod'
```

**registry_table() row**:
```
| Synth | Lead 5 (charang) | 84 | 48–96 | lead, harmony, accent |
```

**Convenience constant**: `CHARANG` → `ALL_INSTRUMENTS["charang"]`

## Verification Results

| Check | Result |
|---|---|
| Zero-drift validate | True (OK) |
| MIDI export | 120 bytes ✓ (>40) |
| FluidSynth WAV (solo) | 750,636 bytes ✓ (>40) |
| Spectral buzz (4–8 kHz) | 3.4% (OK, <20% gate) |
| Stem label match | "Lead_5_charang" ✓ |
| Pipeline GM_PROGRAMS[84] | "Lead 5 (charang)" ✓ |
| FluidR3 preset 84 | "Charang" (cosmetic difference only) |

## Quirks Found

1. **No pipeline quirk**: GM_PROGRAMS[84] = "Lead 5 (charang)" → sanitized
   `Lead_5_charang` — matches STEM_LABEL exactly. No routing quirk.

2. **SF2 cosmetic name**: FluidR3 preset 84 = "Charang" (one word, no "Lead 5"
   prefix). Cosmetic only — stems labelled from GM_PROGRAMS.

3. **Fuzz intermodulation quirk**: The charang's waveshaping creates strong
   intermodulation distortion on chords. 2-note intervals (thirds, sixths) are
   OK. 3+ note chords turn into a buzzy mush. Write single-note leads,
   octave-doubled lines, or power-interval dyads. NOT a chord/pad voice.

4. **Brightness quirk**: The fuzz foldover generates significant energy in the
   6–10 kHz band — measured 3.4% at 4–8 kHz (well under the 20% gate on a solo
   render). The fuzz is the identity, not comb-filtering. Production EQ may cut
   6–8 kHz if the mix is dense.

5. **No enum constant**: `MidiInstrument` has no charang-lead constant — use
   raw GM 84; the registry is the full KB.

6. **Channel quirk**: Melodic channel (0–9) — channel 9 would trigger the
   drum-kit map.

## Role in Arrangement

- **Lead** — sustained fuzz lead in G4–C6 sweet spot; cuts through a dense mix
  better than any other lead — the fuzz has presence without piercing sibilance
- **Melody** — aggressive melody lines, fuzz riffs, hook figures (power metal,
  industrial, synthwave lead)
- **Accent** — fuzz stabs, sfz hits, buzzy downbeats
- **Ornament** — fuzz trills, squeals
- **Countermelody** — second fuzz line an octave above
- **Texture** — fuzz drone, riser elements
- **NOT** harmony/chord voice, NOT bass voice

## Production Defaults

- **Reverb**: 1.6 s (shortest in Lead series — fuzz IS the ambience)
- **EQ**: cut 350 Hz (−2.0 dB), boost 3.5 kHz (+3.5 dB — fuzz/buzz band),
  air shelf 9 kHz (+1.5 dB)
- **Pan**: center (0.0)

## Files Created

| File | Path |
|---|---|
| instrument.md | `Synth/charang/instrument.md` |
| Constants | `Synth/charang/charang.py` |
| Verify script | `_test/verify_charang.py` |
| Registry update | `instrument_registry.py` (+ module entry + CHARANG constant) |
| Registry doc | `registry.md` (changelog + table row added) |
| This report | `Synth/charang/REPORT.md` |
| MIDI output | `_test/charang_test.mid` |
| WAV output | `_test/charang_test.wav` |
