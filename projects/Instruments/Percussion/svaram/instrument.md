---
type: instrument
family: Percussion
name: Svaram
midi_program: 96
gm: Svaram
range_min: 36
range_max: 96
solo_range: 48–84
role: pad, accent, harmony
synthesis: struck_bar (StruckBar free-free bar physical model)
---

# Svaram — Tibetan Singing Bowl

A physically-modeled struck bronze singing bowl — a thick-walled metal vessel
idiophone. The bowl's characteristic timbre comes from its strongly inharmonic
partial structure (free-free bar ratios 1:2.76:5.40:8.93:13.34:...), a very
long sustained ring (8–20+ seconds), beating from near-degenerate mode pairs,
and a "shimmering" upper partial cloud that slowly evolves over the decay.

## MIDI / GM

| Property | Value |
|---|---|
| Program | 96 (GM FX — "Glass Harmonica" stand-in) |
| GM Name | Svaram |
| Stem Label | Svaram |
| SoundFont | N/A — audio always from StruckBar engine |

The stand-in program 96 is used **only** for MIDI export identification.
There is no FluidR3 singing-bowl preset at 96; audio always comes from the
StruckBar synthesis engine. The FX slot is chosen because it will never
conflict with a real GM melodic instrument patch.

## Range

| Register | MIDI | Note | Character |
|---|---|---|---|
| Low | 36–47 | C2–B2 | Dark bowl thrum, sub-aqueous bloom; fundamental dominates |
| Mid-low | 48–59 | C3–B3 | Warm bowl hum, rich fundamental + first overtone |
| Mid-high | 60–79 | C4–G5 | Classic singing bowl register; clearest bowl ring |
| High | 80–96 | G#5–C7 | Bowl sparkle, bell-like chime; upper partials dominate |

**Sweet spot**: G3–G5 (55–79) — fullest bowl shimmer, richest partials.
**Solo range**: C3–C6 (48–84) — the instrument is most articulate here.

## Articulations

| Articulation | Velocity | Duration Factor | Description |
|---|---|---|---|
| legato | 72 | 1.0 | Medium mallet, full ring — default |
| strike | 85 | 0.95 | Firm mallet attack — brighter onset |
| muted | 48 | 0.30 | Hand-damped bowl — thuddy, dark attack |
| accent | 92 | 0.90 | Strong downbeat entrance — bright bowl percussion |
| swell | 60 | 1.40 | Soft mallet, let ring — bloom from quiet to full |
| rim_circle | 68 | 1.60 | Continuous rim rubbing — sustained singing tone |
| edge | 78 | 0.50 | Strike near rim edge — emphasises upper partials |
| dead_stroke | 44 | 0.15 | Bowl pressed into resonance bed — dry thump |
| roll | 66 | 0.06 | Rapid alternating mallet — tremolo shimmer |

## Synthesis

**Primary engine**: StruckBar (`sound/synthesis/struck_bar.py`)

**Why StruckBar**: The Svaram singing bowl is a struck metal idiophone — the
free-free bar physical model accurately reproduces the inharmonic partial
ratios of a bronze vessel. The `metal` material provides the right amplitude
profile (strong fundamental, progressively weaker overtones) and decay
profile (slower for low modes, faster for high modes).

**Parameter rationale**:
- `material='metal'` — bronze bowl damping characteristics
- `decay=0.08` — extremely low decay multiplier gives effective rates of
  0.4–1.28, producing a 10+ second ring (the singing bowl's identity)
- `detune=25.0` — high cents spread creates near-degenerate mode pairs
  that beat at ~0.5–4 Hz, producing the characteristic bowl pulsation
- `num_modes=12` — all 12 inharmonic partials for the richest spectrum

**Fallback**: ModalSynth/ResonatorBank with custom bowl mode ratios if a
different partial structure is desired.

## Production

| Parameter | Value | Rationale |
|---|---|---|
| Reverb tail | 3.6 s | Longest in percussion set — the bowl needs space for 10+ s ring |
| EQ body | 280 Hz, −2.5 dB | Cut low-mid buildup from dense lower-mode cluster |
| EQ presence | 3200 Hz, +3.0 dB | Boost the bowl shimmer band |
| EQ air | 8000 Hz, +2.5 dB | High-shelf sparkle for evolving upper partials |
| Pan | 0.0 | Centre — the bowl sits centred in the stereo field |

## Quirks

- **Long duration notes**: The bowl rings for 10+ seconds. Composition jobs
  should use appropriate note lengths (4–8 s for full effect). Shorter notes
  (staccato) work but lose the sustained character.
- **Monophonic character**: While the bowl can be struck in chords, its
  sustained ring creates dense clusters. Best used as a single-note pad or
  accent voice.
- **Beating**: The detune parameter creates natural amplitude beating.
  At 220 Hz, beat rate is ~0.7–5 Hz depending on mode pair — idiomatic and
  characteristic.
- **GM stand-in collision**: Program 96 is shared with Glass Harmonica
  (also a novel instrument). Both use synthesis engines, not FluidSynth,
  so there is no patch conflict in rendering.
