# REPORT — Glass Harmonica (Armonica)

**Date**: 2026-12-13
**Instrument**: Glass Harmonica (Armonica) — Benjamin Franklin, 1761
**Family**: Synth
**GM stand-in program**: 96 (free FX slot)
**Engine**: PhaseModSynth (sound/synthesis/phase_mod.py)
**Fallback**: ModalSynth (custom glass bowl modes)

---

## Timbre Identity

Benjamin Franklin's glass harmonica (armonica) is a set of nested glass bowls
mounted on a horizontal spindle, rotated by a treadle and played with moistened
fingers. The friction of the finger on the rotating glass rim produces a pure,
ethereal singing tone — the closest thing to a "voice of the angels" ever
devised.

**Physical model**: Rotating glass bowl excited by finger friction. The bowl
is a near-perfect resonator — glass has extremely low internal damping and
radiates very few upper partials. The result is a sustained tone that is
almost pure sinusoidal, with:
- Extreme fundamental dominance (93%+ of harmonic energy)
- Slow attack (150–250 ms finger pressure onset)
- Long release (800–1200 ms glass ring tail)
- Subtle phase-modulation shimmer (NOT vibrato — the glass "glitter" is a
  fixed spectral texture from weak PM sidebands)

## Why This Is Novel

No General MIDI patch exists for the glass harmonica. It has been approximated
by GM 92 "Pad 5 (bowed)" (bowed glass pad) but that is a synthetic pad, not
a physical-model armonica. The nearest GM cousins (9 Glockenspiel, 10 Music
Box, 11 Vibraphone, 8 Celesta) are all struck idiophones, not friction
glass bowls. This is the only sustained near-sine lead/pad in the KB.

## Synthesis Engine

**Primary**: `PhaseModSynth` (FDS-style phase modulation)

Parameters (FM_DEFAULTS):
- `carrier_shape`: "sine" — pure glass bowl fundamental
- `mod_shape`: "sine" — sine-on-sine PM for ethereal shimmer
- `mod_freq_ratio`: 1.0 — sidebands cluster at f0
- `mod_depth`: 0.5 — **shallowest in the KB** (ocarina 0.8, piccolo 1.2).
  Deeper values produce brassy/metallic tones that destroy the glass identity.
- `attack`: 0.18 s — slow finger-on-glass pressure building
- `decay`: 0.12 s — gentle settling after onset peak
- `sustain_level`: 0.88 — the bowl rings continuously
- `release`: 0.90 s — long glass resonance tail
- `volume`: 0.75 — headroom for ethereal shimmer

**Fallback**: `ModalSynth` with custom `GLASS_BOWL_MODES`:
- f0 at 1.00×, amplitude 1.0, decay 1.2 (dominant, slow)
- 2.76×, amplitude 0.08, decay 2.5 (very weak — glass plate mode)
- 5.40×, amplitude 0.03, decay 4.0 (barely audible)

## Range / Role / Articulations

| Aspect | Value |
|---|---|
| Range | 36–96 (C2–C7) |
| Sweet spot | 65–84 (F4–C6) |
| Solo range | 60–88 (C4–E6) |
| Role | lead, pad, counter, ethereal accent, drone, ornament |
| Articulations | legato, sustain, swell, marcato, staccato, accent, tremulant, glissando, decay_fade |

## GM Stand-In Program

Program **96** — first free slot in the GM2 FX range (96–103), verified as
unused by any existing instrument. Used exclusively for MIDI file
program-change routing; audio always comes from `PhaseModSynth.render_note()`,
never FluidSynth.

## Registration Proof

```
>>> from instrument_registry import GLASS_HARMONICA, by_name, by_program
>>> by_name("glass_harmonica")
<Instrument Glass Harmonica (family=Synth, program=96, range=36-96)>
>>> by_program(96)
<Instrument Glass Harmonica (family=Synth, program=96, range=36-96)>
>>> GLASS_HARMONICA.midi_program
96
>>> GLASS_HARMONICA.fm_defaults
{'carrier_shape': 'sine', 'mod_shape': 'sine', 'mod_freq_ratio': 1.0,
 'mod_depth': 0.5, 'attack': 0.18, 'decay': 0.12, 'sustain_level': 0.88,
 'release': 0.9, 'volume': 0.75}
```

Registry table row added at `registry.md`:
```
| Synth | Glass Harmonica | 96 | 36–96 | lead, pad, counter, ethereal accent, drone, ornament |
```

## Verification Numbers

**Single note (F5, MIDI 77, 698.5 Hz, 2.0 s through PhaseModSynth)**:

| Metric | Value | Status |
|---|---|---|
| Peak | 0.7494 (−2.51 dBFS) | ✓ > −30 dBFS |
| RMS | 0.3559 (−8.97 dBFS) | ✓ Audible |
| DC offset | 0.0000 | ✓ Removed |
| FFT peak | 698.50 Hz | ✓ = fundamental |
| Spectral centroid | 747.2 Hz | ✓ < 2.5× f0 |
| Fundamental dominance | **93.1%** | ✓ > 80% (purist tone in KB) |
| 2nd partial (h=2) | 6.8% | ✓ Weak (glass identity) |
| h=3 | 0.1% | ✓ Essentially absent |
| h≥4 | ≤0.0% | ✓ Below noise floor |
| 4–8 kHz buzz | **0.0%** | ✓ No comb-filtering |

**Identity confirmed**: The glass harmonica is the **purest sustained tone**
in the KB. The fundamental carries 93.1% of harmonic energy — higher than
the ocarina (estimated ~90%, the previous purest). Higher partials vanish
above h=2. This extreme fundamental dominance IS the glass identity.

**Motif**: F4–A4–C5–F5–C5–A4–F4 arpeggio rendered to
`Synth/glass_harmonica/motif.wav` (4.2 s, 370 KB, stereo-ready mono WAV).

## Quirks

- **Shallowest PM depth**: mod_depth 0.5 — the shallowest in the whole KB.
  Deeper values produce brassy/metallic tones.
- **No FluidR3 preset**: Program 96 is an FX slot with no SF2 mapping. Audio
  Is synthesis-only → all composition jobs must route through the
  PhaseModSynth engine path.
- **Sustained textue**: The armnica is NOT a percussion/stike instrument.
  It sustains continuously — composition should no use staccato at default
  gesture.
- **Channel**: Melodic chanel (0–9). Channel 9 wold trigger drum kit map.

## Files Created

```
Synth/glass_harmonica/
├── glass_harmonica.py       — Instrument constants (MIDI_PROGRAM, FM_DEFAULTS, etc.)
├── instrument.md              — Full research reference doc
├── motif.wav                  — Verification motf (4.2 s)
├── REPORT.md                  — This file
```

## Registry Changes

1. `instrument_registry.py`: Added to `_INSTRUMENT_ODULES` + `GLASS_HARMONICA` convenience constant
2. `registry.md`: Dated entry + registry table row
3. No database or sysem changes required