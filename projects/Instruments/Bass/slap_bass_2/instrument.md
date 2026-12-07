---
type: instrument
family: Bass
name: Slap Bass 2
midi_program: 37
gms: "Slap Bass 2"
range_min: 24
range_max: 84
solo_range: [36, 60]
role: [bass, rhythm, groove, accent, ornament, lead]
synthesis: [karplus, phase_mod, modal]
---

# Slap Bass 2

## MIDI / GM

- **Program**: 37 (GM "Slap Bass 2", 0-indexed — matches the RenderPipeline
  `GM_PROGRAMS[37]`; FluidR3 preset 37 = **"Pop Bass"** — the SF2 uses the
  performance-nickname "Pop Bass" rather than the GM "Slap Bass 2" label,
  cosmetic only, **no routing impact**). NOT in
  `structures/instrument.py` `MidiInstrument` enum (10 only) — use raw
  `program=37` in `add_voice`.
- **Channel**: any melodic channel (0–9). Monophonic in practice — one note
  at a time (slap/pop alternation is a single-note technique; double-stops
  and chords are NOT idiomatic).
- **FluidSynth**: `discover_soundfont()` → FluidR3_GM.sf2 preset 37 =
  **"Pop Bass"** (phdr-verified: FluidR3 data chunk preset listing confirmed
  "Pop Bass" at bank 0, preset 37). RenderPipeline stem label:
  `GM_PROGRAMS[37] = "Slap Bass 2"` → sanitized
  `trackXX_Slap_Bass_2.wav` — matches, **no quirk** (STEM_LABEL =
  `Slap_Bass_2`).
- **Identity**: Slap Bass 2 is the rounder, less aggressive sibling of
  Slap Bass 1 (GM36). Same instrument — electric bass with slap/pop technique
  — but voiced with a warmer fundamental, less fretboard clack, and a softer
  mid-forward punch. In FluidR3 it is labeled "Pop Bass", reflecting the
  finger-pop emphasis: the popped harmonic is more prominent and the thumb
  thump is rounder. GM specification describes Slap Bass 2 as having a
  "rounder sound" compared to Slap Bass 1's aggressive punch — ideal for
  softer funk, R&B, reggae, pop and neo-soul where the slap attack needs to
  sit in the pocket without cutting too hard. Players: the rounder voice
  suits Marcus Miller (smooth slapped fills), Pino Palladino (neo-soul pop)
  and the "New Jack Swing" bass of the late 80s (Jimmy Jam & Terry Lewis
  productions).
- Same instrument as Electric Bass (finger) GM33 — same body/strings/pickups,
  DIFFERENT performance technique (high action + aggressive right hand).
  GM36 "Slap Bass 1" is the brighter/aggressive sibling. GM35 Fretless is
  the frets-pulled electric; GM38/39 are the oscillator voices.

## Range

| Zone | MIDI | Pitches | Register |
|---|---|---|---|
| Full range (GM patch) | 24–84 | C1–C6 | Patch span (plays 21+, hard ceiling at 84) |
| Sub (open/pedal) | 24–35 | C1–E2 | Low thumb thump, felt > heard, single notes only |
| Slap zone (primary) | 36–55 | C2–G3 | Thumb slaps on E/A/D strings — the funk 16th-note groove |
| Pop zone | 56–72 | G3–C5 | Popped harmonics on D/G strings — bright snap, octave pops |
| High | 73–84 | C#5–C6 | Thin treble, exposed fills only (patch ceiling at 84) |

Practical 4-string bass tuned E1–G4: 28–67. Standard tuning
E1–A1–D2–G2 = 28, 33, 38, 43. The GM patch (FluidR3) sounds convincingly
across 21–84 (A0–C6). The money zone is 33–55 (A1–G3) — the E/A/D
strings where the thumb slap speaks; pops add the 56–72 sparkle.

## Articulations

| Technique | Velocity | Duration | Timbre |
|---|---|---|---|
| Slap (thumb) | 80–100 | 0.25–0.45 | String smacks fretboard — rounder thump than Slap Bass 1 (less clack) |
| Pop (finger) | 88–108 | 0.18–0.35 | String snapped back — harmonic-rich bright click, THE signature of this patch |
| Fingerstyle | 65–80 | 0.8–1.0 | Normal pluck — connecting/ballad notes |
| Ghost / dead note | 30–50 | 0.1–0.2 | Left-hand damp — no pitch, the groove filler |
| Hammer-on | 55–75 | 0.5–0.7 | Left-hand hammer — connected 16th runs |
| Pull-off | 55–75 | 0.4–0.6 | Left-hand pull-off — descending 16th runs |
| Staccato | 60–80 | 0.2–0.3 | Tight damped pluck — dry, cutting |
| Accent | 90–105 | 0.3–0.4 | Emphatic downbeat slap — the "1" lands hard |

## Timbre DNA

- **Harmonic content**: two-layer voice — (1) the low thump: strong
  fundamental in the 60–200 Hz band (the strings are slapped into the
  fretboard for maximum body energy transfer — NOT as aggressively as
  Slap Bass 1, giving a rounder, warmer core); (2) the snap: moderate
  fretboard clack with 1.5–3 kHz energy — less piercing than Slap Bass 1's
  2–4 kHz band. The pop octave-partial is more prominent than the slap
  thump — "Pop Bass" is an accurate nickname.
- **Attack**: fast but rounder than Slap Bass 1 — the slap attack is ~3–6 ms
  (compared to Slap Bass 1's 1–3 ms), the pop attack is ~3–7 ms. The rounder
  attack is what distinguishes "Slap Bass 2" — the aggressor has been
  dialled back.
- **Decay**: moderate ring — players mute less aggressively than Slap Bass 1
  (0.5–1.5 s). The `loop_gain` 0.9965 sits between Slap Bass 1's tight
  0.9955 and electric bass's open 0.9970 — rounder sustains but still
  percussive.
- **Noise**: less fretboard clack than Slap Bass 1 — the EQ and loop gain
  reflect a voice that pops more than it smacks.
- **Character**: warm, round, popping — the pocket-oriented sibling. Ideal
  for R&B, neo-soul, reggae, and pop where the bass must slap without
  dominating the mix.

## Role in Arrangement

- **Bass** (primary): slap bass lines, root-fifth groove, the rhythmic
  foundation — locks with the kick, rounder than Slap Bass 1.
- **Rhythm**: 16th-note funk grooves, octave-pop fills, ghost-note
  subdivisions — less aggressive, better for laid-back grooves.
- **Groove**: syncopated offbeat pops + muted 16ths — the warm funk engine.
- **Accent**: downbeat slaps, sfz hits, phrase punctuation — rounder and
  more blendable.
- **Ornament**: hammer-on/pull-off 16th runs, ghost-note chattering.
- **Lead** (rare, idiom): pop-focused solos in the 56–72 pop zone.
- NOT a harmony/pad voice (monophonic — one note at a time, never ask the
  composer for a 3-note "slap chord"); NOT a warm fingerstyle voice (that
  is GM33); NOT a sub-only voice (the pop IS the identity).

## Synthesis Engines (musicom)

1. **Karplus-Strong** (`sound/synthesis/karplus_strong.py`, SP-011) —
   **primary**. Plucked waveguide is the exact physical model: the string
   vibration of a slapped electric-bass string. `loop_gain` 0.9965 (moderate
   ring — rounder than Slap Bass 1's tight 0.9955 but shorter than electric
   bass's 0.9970), `lowpass_hz` 5200 (slightly darker than Slap Bass 1's
   5500 — less fretboard clack), `excitation` "slap" with
   `noise_component` 0.03 (less clack transient than Slap Bass 1's 0.05).

2. **PhaseModSynth** (`sound/synthesis/phase_mod.py`) — secondary. Sine
   carrier + sine modulator, ratio 2.0 (the pop's octave-ish snap
   sideband), depth 2.0 (shallower than Slap Bass 1's 2.2 — rounder pop),
   attack 0.005 s (slightly softer pluck). A cheap bright pluck
   approximation; not idiomatic for the thump.

3. **ModalSynth** (`sound/synthesis/modal.py`) — weak fallback. `'string'`
   preset (harmonic stack, no string/fretboard physics).

## Production

- **Reverb**: tight room 1.3 s — rounder than Slap Bass 1's 1.2 s; the
  warmer pop voice benefits from a touch more ambience. Between slap_bass_1
  1.2 and electric_bass 1.4.
- **EQ**: body cut 250 Hz (-2.0 dB) — less aggressive than Slap Bass 1's
  -2.5, the rounder thump doesn't need as much low-mid clearing. Presence
  boost 2800 Hz (+2.5 dB vs Slap Bass 1's +3.0 — less snap, more pocket).
  Air shelf 8000 Hz (+1.0 dB vs Slap Bass 1's +1.5 — the rounder voice
  doesn't need the shimmer).
- **Pan**: center (0.0) — bass is universally mono/centered.

## Quirks

- **Stem label**: no quirk — `GM_PROGRAMS[37] = "Slap Bass 2"` → sanitized
  `trackXX_Slap_Bass_2.wav` (pipeline and FluidR3 both route correctly).
  FluidR3 internally calls preset 37 "Pop Bass" — cosmetic only, **no routing
  impact**.
- **Monophonic**: this is a single-note bass voice. Avoid writing chords.
- **Percussive range**: the punch lives in the 33–55 pocket. Above C5 (72)
  the patch thins rapidly. Below C1 (24) the patch is silent.
- **Channel**: use melodic channel (0–9). Channel 9 triggers the drum-kit
  map and the `Acoustic_Grand_Piano` program-0 fallback label.