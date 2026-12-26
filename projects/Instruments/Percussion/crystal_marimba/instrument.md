---
type: instrument
family: Percussion
name: Crystal Marimba
midi_program: 125
gm: Crystal Marimba
range_min: 48
range_max: 96
solo_range: 60–88
role: accent, melody, harmony
synthesis: struck_bar (StruckBar free-free bar physical model)
---

# Crystal Marimba

## MIDI / GM

| Property | Value |
|---|---|
| Program | 125 (GM2 SFX slot — "Bird Tweet" stand-in) |
| GM Name | Crystal Marimba |
| Stem Label | Crystal_Marimba |
| SoundFont | N/A — audio always from StruckBar engine |

The stand-in program 125 is used **only** for MIDI export identification.
There is no FluidR3 preset at 125; audio always comes from the StruckBar
synthesis engine. The SFX slot is chosen because it will never conflict with
a real GM instrument patch.

## Range

| Register | MIDI | Note | Character |
|---|---|---|---|
| Low | 48–59 | C3–B3 | Dark glass thrum, sub-aqueous bloom; fundamental dominates |
| Mid-low | 60–71 | C4–B4 | Warm glass hum, rich fundamental + first overtone |
| Mid-high | 72–83 | C5–B5 | Classic crystal singing register; clearest glassy ring |
| High | 84–96 | C6–C7 | Glass sparkle, bell-like chime; upper partials dominate |

**Sweet spot**: F4–C6 (65–84) — fullest crystalline shimmer, richest partials.
**Solo range**: C4–E6 (60–88) — the instrument is most articulate here.

## Articulations

| Articulation | Velocity | Duration Factor | Description |
|---|---|---|---|
| legato | 72 | 1.0 | Medium mallet, full ring — default |
| strike | 82 | 0.95 | Firm mallet attack — brighter onset |
| staccato | 60 | 0.20 | Quick strike, immediate damp — short chirp |
| accent | 92 | 0.85 | Strong downbeat entrance — bright glass percussion |
| roll | 68 | 0.08 | Rapid alternating mallet — tremolo shimmer |
| muted | 48 | 0.30 | Hand-damped bar — thuddy, dark attack |
| swell | 58 | 1.25 | Soft mallet, let ring — bloom from quiet to full |
| harmonics | 76 | 1.0 | Edge strike at nodal point — emphasises upper partials |
| dead_stroke | 44 | 0.12 | Bar pressed into resonance bed — dry thump |

## Synthesis

**Primary engine**: StruckBar (`sound/synthesis/struck_bar.py`)

**Why StruckBar**: The Crystal Marimba is a free-free bar struck at its
centre — the exact physics StruckBar models. The 'glass' material preset
provides the characteristic high-mode energy (bright, shimmering tone) and
slow decay rates (glass has extremely low internal damping). The inharmonic
partial ratios of a free-free bar (1 : 2.76 : 5.40 : 8.93 : 13.35 : ...)
give the instrument its bell-like, crystalline character, distinct from the
harmonic series of a marimba's rosewood bars or the rubbed glass of a glass
harmonica.

**Parameters**:

| Parameter | Value | Rationale |
|---|---|---|
| material | "glass" | Glass amp_profile (high-mode energy) + decay_profile (slow decay) |
| decay | 4.0 | Moderate overall multiplier — glass rings longer than wood but shorter than a bell |
| detune | 3.0 cents | Natural warmth from non-identical bar geometries |
| num_modes | 10 | Rich spectral content across the audible range |
| velocity | 1.0 | Normalised (StruckBar peak-normalises internally) |

**Fallback engines**:
- ModalSynth with custom `GLASS_BAR_MODES` (impulse-excited resonator bank
  at free-free bar ratios) — covers the struck idiophone case.
- Karplus-Strong (plucked waveguide) — NOT appropriate: a struck glass bar
  is not a plucked string; KS would produce harmonic partials, which is the
  wrong partial structure for a free-free bar.

## Production

| Parameter | Value | Rationale |
|---|---|---|
| Reverb tail | 2.4 s | Medium hall — glass bars need space to bloom but the bar's own ring is already long |
| EQ Body | 450 Hz, -2.0 dB | Reduce low-mid boxiness from lower modes |
| EQ Presence | 3600 Hz, +3.5 dB | Bright partial glow — the crystal shimmer band |
| EQ Air | 9000 Hz, +2.5 dB | Glass sparkle air — more than rubbed glass harmonica |
| Pan | 0.0 | Centre — clear percussive voice |

## Reference

- Fletcher, N.H. & Rossing, T.D. (1998). *The Physics of Musical Instruments*.
  Springer. Chapter 4: Bars and Plates.
- Rossing, T.D. (2000). *Science of Percussion Instruments*. World Scientific.
  Chapter 5: Glass Instruments.
- StruckBar module: `/opt/data/repos/musicom/sound/synthesis/struck_bar.py`
