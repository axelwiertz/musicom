# Synth Brass 2 (GM63) — Complete Research Report

## Instrument

| Field | Value |
|---|---|
| **Name** | Synth Brass 2 |
| **Family** | Synth |
| **GM Program** | 63 |
| **GM Name** | "Synth Brass 2" |
| **MIDI Range** | C2–C7 (36–96) |
| **Sweet Spot** | G3–G5 (55–79) |
| **Solo Range** | C3–C6 (48–84) |
| **Role** | harmony, pad, lead, accent, countermelody, texture |
| **Synthesis engine** | polysynth (primary), phase_mod (secondary), additive (tertiary) |
| **Stem label** | `Synth_Brass_2` (no quirk) |
| **FluidR3 preset** | `Synth Brass 2` (exact match) |

## Description

Synth Brass 2 (GM63) is the softer/darker sibling of GM62 Synth Brass 1 — a
detuned saw stack through a lower-cutoff filter (2100 Hz vs 2800 Hz) with less
resonance (0.30 vs 0.45) and a slower attack envelope (0.04 s vs 0.015 s).
The mellow/smooth brass voice of 80s ballad pads and film-score beds; associated
with the Roland JX-8P / Juno-106 "Brass 2" patch ("JP8 brass" sound, Huey Lewis
"The Power of Love" brass swell/pad).

## Range Zones

| Zone | MIDI | Pitches |
|---|---|---|
| Low | 36–55 | C2–G3 — pad root zone, sustained chord bottoms |
| Mid | 56–71 | B3–C5 — workhorse band, pad chords, swell figures |
| High | 72–84 | C5–C6 — lead/swell top, round brass swells |
| Top extension | 85–96 | C6–C7 — thin sparkle swells, risers |

## Articulations

| Technique | Velocity | Duration | Character |
|---|---|---|---|
| swell | 72 | 1.2× | Signature: slower attack crescendo into sustain |
| sustain | 76 | 1.0× | Held chord — warm brass bed |
| stab | 88 | 0.35× | Short gate punch — less aggressive than GM62 |
| legato | 72 | 1.0× | Seamless lead crossfade |
| marcato | 85 | 0.75× | Accented entrance |
| staccato | 66 | 0.30× | Short gated 8ths — not cutting |
| sfz | 96 | 0.40× | Sforzando hit, hard accent then cut |
| rip | 88 | 0.25× | Rising gliss swell (fast chromatic run) |

## Synthesis

**Primary: PolySynth** (polyBLEP subtractive — the exact analog-brass architecture)
- osc1: saw, osc2: saw detuned +5c, osc3: square level 0.20
- Low-pass 2100 Hz, resonance 0.30, env amount 0.25
- ADSR: attack 0.04s / decay 0.25 / sustain 0.80 / release 0.40
- 2 unison voices

**Secondary: PhaseModSynth** (FM brass)
- Saw carrier, sine modulator ratio 1.0, depth 2.5
- Attack 0.04s, release 0.40s, sustain level 0.80

**Tertiary: Additive** (harmonic stack)
- Weights [1.0, 0.88, 0.65, 0.42, 0.25, 0.14, 0.08, 0.04]
- Attack 0.04s, release 0.40s

## Production Defaults

| Parameter | Value |
|---|---|
| Reverb tail | 2.6 s (hall/plate, longer than GM62's 2.2 — pads need room bloom) |
| EQ body | 300 Hz cut −2.5 dB |
| EQ presence | 2400 Hz boost +2.0 dB (round brass band, lower than GM62's 2800) |
| EQ air | 8000 Hz shelf +1.0 dB |
| Pan | 0.0 (±0.25 spread on wide doubles) |

## A/B Comparison: GM62 vs GM63

| Attribute | GM62 Synth Brass 1 | GM63 Synth Brass 2 |
|---|---|---|
| Attack | ~15 ms (fast gate) | ~40 ms (slow swell) |
| Filter cutoff | ~2800 Hz | ~2100 Hz |
| Resonance | 0.45 (peak honk) | 0.30 (round rolloff) |
| Filter env amount | 0.35 (per-note re-open) | 0.25 (gentle open) |
| Character | bright, aggressive, stab | warm, round, pad |
| Best for | funk/disco stabs, rhythmic comp | ballads, pads, smooth leads |
| Reverb tail | 2.2 s | 2.6 s (longer) |

## Registration Proof

```
  SYNTH_BRASS_2.midi_program = 63 (should be 63)
  by_name('synth brass 2') = <Instrument Synth Brass 2 (family=Synth, program=63, range=36-96)>
  by_name('Synth Brass 2') = <Instrument Synth Brass 2 (family=Synth, program=63, range=36-96)>
  by_program(63) = <Instrument Synth Brass 2 (family=Synth, program=63, range=36-96)>
  by_program(62) = <Instrument Synth Brass 1 (family=Synth, program=62, range=36-96)> (distinct: synth brass 1)
  SYNTH_BRASS_2.in_sweet_spot(67) = True
  SYNTH_BRASS_2.in_sweet_spot(24) = False
  SYNTH_BRASS_2.stem_label = 'Synth_Brass_2'
  SYNTH_BRASS_2.synthesis = 'polysynth'
```

Registry table row:
```
| Synth | Synth Brass 2 | 63 | 36–96 | harmony, pad, lead, accent, countermelody, texture |
```

Convenience constant: `SYNTH_BRASS_2`

## Verification Results

| Check | Result |
|---|---|
| Zero-drift | True (OK) |
| MIDI size | 162 bytes (> 40 ✓) |
| WAV size (solo) | 792,108 bytes (> 40 ✓) |
| Spectral buzz (4–8 kHz) | 1.5% (OK, ≤ 20%) |
| Stem label (pipeline GM_PROGRAMS[63]) | `Synth Brass 2` → safe `Synth_Brass_2` ✓ |
| FluidR3 preset 63 | `Synth Brass 2` — exact match ✓ |
| FluidR3 preset 62 | `Synth Brass 1` (sibling) ✓ |
| RenderPipeline stems | `track00_Synth_Brass_2.wav` (792,108 B) + `track01_Drums.wav` (787,756 B) ✓ |
| PolySynth C4 peak | 0.776 (audible ✓) |
| PolySynth sustain | sustain_rms 0.225 (holds, not fast decay ✓) |

## Quirks

- **No stem quirk**: GM_PROGRAMS[63] = "Synth Brass 2" → safe name `Synth_Brass_2`
- **No SF2 quirk**: FluidR3 preset 63 = "Synth Brass 2" (exact match)
- **Channel**: melodic channel 0–9 (NOT channel 9 — ch9 triggers drum map)
- **No MidiInstrument enum**: use raw GM 63; registry is the full KB
- **Attack quirk**: 0.04 s attack is slower than GM62 — do NOT use for crisp
  16th-note funk stabs; this is the pad face
- **No unison doubling**: all tests rendered SOLO (one voice, one track) per
  the 2026-09-01 comb-filter rule. Drums on ch9 for context only

## Files Created

- `/opt/data/repos/musicom/projects/Instruments/Synth/synth_brass_2/instrument.md`
  (8,688 bytes) — full research reference
- `/opt/data/repos/musicom/projects/Instruments/Synth/synth_brass_2/synth_brass_2.py`
  (6,518 bytes) — importable constants
- `/opt/data/repos/musicom/projects/Instruments/_test/verify_synth_brass_2.py`
  (6 KB) — verification script

## Registry Updated

- `instrument_registry.py`: module path added, convenience constant added,
  verification block added (now **103 keys**)
- `registry.md`: full entry appended with all proof

## Report Path

This file: `/opt/data/repos/musicom/projects/Instruments/Synth/synth_brass_2/REPORT.md`