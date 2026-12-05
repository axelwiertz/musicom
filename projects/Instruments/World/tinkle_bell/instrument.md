---
type: instrument
family: World
name: Tinkle Bell
midi_program: 112
gms: "Tinkle Bell"
range_min: 55
range_max: 96
solo_range: [72, 84]
role: [lead, melody, ornament, accent]
synthesis: [modal, karplus]
---

# Tinkle Bell

## MIDI / GM

- **Program**: 112 (GM2 "Tinkle Bell"; GM numbers are 0-based, so 112 is the
  113th entry)
- **Channel**: melodic channel (0–9). The GM112 patch is **pitched** — each
  played note is a single bell tone. NOT channel 9: channel 9 triggers the
  drum-kit map and the `Acoustic_Grand_Piano` program-0 fallback stem label
  (timpani/taiko lesson).
- **FluidSynth**: `discover_soundfont()` → FluidR3_GM.sf2 preset 112 =
  "Tinker Bell" (⚠ **QUIRK**: SF2 spells it "Tinker" vs GM2 spec "Tinkle" —
  cosmetic only, no routing impact). RenderPipeline stem label:
  `GM_PROGRAMS[112] = "Tinkle Bell"` → `trackXX_Tinkle_Bell.wav` — matches
  exactly, **no pipeline quirk**.
- GM neighbours: 111 Shanai (shenai, double-reed raga lead), 113 Agogo
  (paired Afro-Brazilian bells, timeline voice), 114 Steel Drums (steelpan),
  115 Woodblock (dry wooden knock). Tinkle Bell is the high sparkle single-bell
  voice; 113 Agogo is its paired low-bell cousin; 114 Steel Drums is the
  chromatic pitched-pan voice.

## Range

Sounding pitch. Real instrument: a generic "tinkle bell" — the GM2 spec defines
a single small handheld bell, high and bright, ringing 0.5–1.5 s. The FluidR3
patch plays a clean bell tone on every note, usable across a wide range.

| Zone | MIDI | Pitches | Register |
|---|---|---|---|
| Full range | 55–96 | G3–C7 | GM patch span (pitched bell) |
| Low | 55–69 | G3–A4 | larger bell in the lower patch: rounder, slower decay |
| Middle (core) | 70–79 | A#4–G5 | brightest full ring, idiomatic ornament register |
| High | 80–96 | G#5–C7 | tiny high bell: thin bright tick, fast decay |

Practical writing range is C5–C6 (72–84); the sweetest sparkle is D5–A5
(74–82). Below G3 the patch loses pitch centre; above C7 the bell thins to a
faint tick.

## Articulations

Tinkle Bell is a **single struck bell** — one note at a time, no two-note
chords or alternating rolls (unlike the paired Agogo).

| Technique | Velocity | Duration | Timbre |
|---|---|---|---|
| Open (free ring) | 82–96 | 0.8× | full bell sustain — melodic notes, downbeat accents |
| Damped (muted) | 55–68 | 0.15× | hand-choked ring — dry click, staccato ornaments |
| Accent (hard strike) | 100–110 | 0.7× | brightest sparkle — cuts through a mix |
| Ghost | 35–48 | 0.10× | barely-there tick — fills space without ringing |
| Rim (edge strike) | 78–90 | 0.08× | thin metallic ping — sharpest attack, no body ring |

## Timbre DNA

- **Harmonic content**: bright metallic bell — strong fundamental in the
  soprano/alto register, with inharmonic upper partials (near ~2.7×, ~5.4×,
  ~8.9× like other struck metal idiophones). Much thinner than a church bell
  (no minor-third tierce, no long tail); higher and shorter than agogo (no
  low paired bell).
- **Attack**: ~1–2 ms — a hard mallet/stick on a small metal bell; the click
  is part of the sound but less percussive than woodblock.
- **Decay**: ~0.5–1.5 s free ring; high notes die faster than mid notes.
  Muting cuts to a dry click.
- **Release**: natural decay (no damper) — the bell rings until the energy
  dissipates or the player stops it by hand.
- **Vibrato**: NONE native — the bell's pitch is fixed per note; any vibrato
  is MIDI pitch-bend on a sustained note (the SF2 patch may support it).

## Role in Arrangement

- **Lead melody** (C5–C6 sweet spot) — a delicate high bell line, best in
  sparse arrangements (solo, duet with flute/violin).
- **Ornament** (core role) — quick high-register fills, grace notes, accent
  hits; tinkle bell is the sparkle voice in a World percussion section.
- **Accent** — downbeat hits, punctuation in rhythmic patterns (samba,
  samba-reggae, folk dance).
- **NOT** a bass voice, NOT a chord-sustain pad, NOT a rhythmic timeline
  (that is Agogo's job). Use tinkle bell for **colour** and **accent**, not
  for harmonic progression or groove.

## Synthesis Engine

### Primary: ModalSynth (`sound/synthesis/modal.py`)

```python
from sound.synthesis.modal import ModalSynth
synth = ModalSynth(preset="bell")  # stock inharmonic metal-bar preset
```

The 'bell' preset models an inharmonic struck-metal resonator with partials
at ~1, 2.76, 5.40, 8.93 times the fundamental and fast exponential decays.
This is the exact physical model for a small struck bell: a single impulse
excites a bank of damped sinusoidal modes.

For a custom Tinkle Bell bank (if the stock 'bell' feels too church-like):

```python
TINKLE_BELL_MODES = [
    (880.0, 1.00, 3.5),    # fundamental (A5 reference) — the bell's pitch
    (2428.0, 0.35, 5.0),   # ~2.76× — the strong inharmonic partner
    (4752.0, 0.12, 7.0),   # ~5.40× — the metallic ring partial
    (7858.0, 0.04, 9.0),   # ~8.93× — the high sparkle shimmer
]
```

### Fallback: Karplus-Strong (`sound/synthesis/karplus_strong.py`)

```python
from sound.synthesis.karplus_strong import karplus_strong
# loop_gain=0.9950, width=0.30 — short plucked waveguide, bell-like ring
```

The KS model treats the bell as a short struck waveguide — not a perfect
physical fit (a bell is not a string), but the loop_gain 0.9950 produces a
fast-decaying metallic ring that works as a fallback when ModalSynth is
unavailable. The ring sits between kalimba (0.9940, metal tines) and banjo
(0.9960, head snap), shorter than agogo's KS approximation.

## Production Defaults

| Parameter | Value | Reasoning |
|---|---|---|
| REVERB_TAIL | 1.4 s | small room — short bell ring, keep attack dry |
| EQ_BODY | 600 Hz, -1.5 dB | cut mid-body resonance; the bell has almost no body |
| EQ_PRESENCE | 4000 Hz, +2.0 dB | brighten metallic ring, bring out sparkle |
| EQ_AIR | 9000 Hz, +1.5 dB | subtle top-end lift for clarity |
| PAN | 0.0 | centre; +0.10–0.25 for stereo sparkle spread |

## FluidSynth / SF2 Behaviour

- **FluidR3_GM.sf2** preset 112 = "Tinkle Bell" — renders as a clean bright
  single bell tone with a fast attack and ~1 s decay. The patch is pitched
  and plays a bell tone on every MIDI note.
- **TimGM6mb.sf2** — unlikely to have a dedicated Tinkle Bell patch; the
  fallback may map to a generic bell or a default piano.
- **Always use `discover_soundfont()`** to resolve the SoundFont path —
  never hardcode TimGM6mb.

## Stem Label Quirks

- **Pipeline**: `GM_PROGRAMS[112]` = `"Tinkle Bell"` → sanitised
  `Tinkle_Bell` on disk → `trackXX_Tinkle_Bell.wav`. **No pipeline quirk.**
- **FluidR3 preset 112**: `"Tinker Bell"` — ⚠ **SF2 quirk**: FluidR3 spells
  it "Tinker Bell" (one-word, 'inker'), while the GM2 spec and pipeline use
  "Tinkle Bell" ('inkle'). Cosmetic only — stem labels come from GM_PROGRAMS,
  not SF2 preset names. No routing impact.

## References

- General MIDI 2 specification, program 112
- FluidR3_GM.sf2 phdr chunk: preset bank 0, program 112 = "Tinkle Bell"
- GM_PROGRAMS list in `sound/render/pipeline.py` (0-indexed, entry 112)