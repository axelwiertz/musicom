---
type: instrument
family: Synth
name: Glass Harmonica
midi_program: 96
gms: "Glass Harmonica"
range_min: 36
range_max: 96
solo_range: [60, 88]
role: [lead, pad, counter, ethereal accent, drone, ornament]
synthesis: [phase_mod, modal]
---

# Glass Harmonica (Armonica)

Benjamin Franklin's 1761 glass harmonica (armonica) — a set of nested glass
bowls mounted on a horizontal spindle, rotated by a treadle and played with
moistened fingers. The friction of the finger on the glass rim produces a
pure, ethereal singing tone — the closest thing to a "voice of the angels"
ever devised by human hands.

> "Of all my inventions, the glass armonica has given me the greatest
> personal satisfaction." — Benjamin Franklin

## MIDI / GM

- **Program**: 96 (GM2 FX 1 — a free slot; GM never defined a glass harmonica
  patch. This is a **synthesis-only** instrument: all audio comes from the
  PhaseModSynth engine, never FluidSynth.)
- **Channel**: Melodic channel (0–8, 10–15)
- **RenderPipeline stem label**: `trackXX_Glass_Harmonica.wav` ✓
  (GM_PROGRAMS[96] = "Glass Harmonica"; no FluidR3 preset at program 96 —
  stem label is for MIDI export routing only)
- **SoundFont**: N/A — synthesised instrument. The GM stand-in program 96 is
  used exclusively for MIDI file program-change events so composition tools
  can route to the correct synthesis engine at render time.

## Range

The glass harmonica (armonica) was built in various sizes. Franklin's original
had 37 bowls spanning G3–G6 (55–91). Later makers expanded to 4+ octaves.
The synthesis engine extends playably from C2 (36) to C7 (96).

| Zone | MIDI | Pitches | Character & Register |
|---|---|---|---|
| Full range | 36–96 | C2–C7 | Full synthesis compass |
| Low | 36–53 | C2–F3 | Dark bowl thrum, sub-aqueous hum, drone bottom |
| Mid-low | 54–66 | F#3–F#4 | Warm glass hum, cello-like lower body |
| Mid-high | 67–79 | G4–G5 | The classic armonica singing register — pure, ethereal |
| High | 80–96 | Ab5–C7 | Glass resonance, angelic sparkle, shimmer top |

- **Sweet Spot**: 65–84 (F4–C6, ~698 Hz – ~1047 Hz) — fullest glassy ring,
  clearest partials, the "singing glass" band where the armonica speaks with
  maximum ethereal presence.
- **Solo Range**: 60–88 (C4–E6) — solo-pad focus, the bowed-glass ethereal band.

## Articulations

The glass harmonica is played with the fingertips, not a separate beater or
bow. All articulations are finger-on-glass gestures:

| Technique | Velocity | Duration | Character |
|---|---|---|---|
| Legato | 65–75 | 1.0 | Seamless finger slide between bowls — the default gesture |
| Sustain | 68–78 | 1.0 | Sustained finger press, held glass ring |
| Swell | 58–68 | 1.35 | Crescendo bloom — finger pressure builds from light touch |
| Marcato | 80–90 | 0.85 | Firm finger attack — brighter onset, focused tone |
| Staccato | 55–65 | 0.25 | Quick finger touch — short glass chirp, almost breath-like |
| Accent | 85–95 | 0.88 | Downbeat entrance — bright finger press, then sustain |
| Tremulant | 60–70 | 1.0 | Gentle finger pressure oscillation — ethereal flutter |
| Glissando | 65–75 | 1.2 | Finger sliding across adjacent bowls — liquid glass slide |
| Decay fade | 45–55 | 1.0 | Phrase-end taper — glass resonance receding into reverb |

## Timbre DNA

- **Harmonic spectrum**: Extreme fundamental dominance — the glass bowl
  suppresses nearly all upper partials. The 2nd partial (if audible) sits 20+ dB
  below the fundamental. This is the purest sustained tone in the instrument
  library, comparable to an ocarina but with even less harmonic development.
- **Envelope**: Slow attack (150–250 ms) — the player's finger must build
  friction pressure before the bowl speaks; there IS no instantaneous attack
  in a glass harmonica. Release is long (800–1200 ms) — the glass bowl rings
  for a second or more after the finger lifts.
- **Spectral signature**: Near-sinusoidal fundamental with a subtle "shimmer"
  from phase modulation (PM) sidebands at very low amplitude — this is NOT
  vibrato but a spectral glitter that reads as "glass" rather than "pure
  oscillator". The PM depth is deliberately shallow (0.3–0.8) — deeper values
  (≥1.5) produce a brassy, metallic clang that destroys the glass identity.
- **Noise component**: A subtle friction noise at attack (finger moisture on
  rotating glass) adds a breath-like chiff below 2 kHz. This is essential to
  the identity — without it, the tone sounds like a sine-wave generator.

## Role in Arrangement

- **Lead / Melody**: High-ethereal top-line melody doubling voices or flutes
  an octave higher for an uncanny, angelic sheen. The armonica was Mozart's
  secret weapon for the supernatural in *Die Zauberflöte*.
- **Pad / Harmony**: Slow-moving chordal pads in the mid-high register — the
  armonica's ethereal wash fills a mix like a choir without words.
- **Countermelody**: Floating countermelody in the sweet spot (F4–C6) creates
  a "second voice" that hovers above the texture.
- **Ethereal accent**: Glass accents for supernatural punctuation — the
  armonica was the go-to instrument for ghost scenes in 18th/19th century opera.
- **Drone**: Low-register glass hum (C2–F3) provides a unique sub-aqueous drone.
- **Ornament**: Glissandi and tremulant figuration — the liquid glass slide is
  the armonica's most idiomatic ornament.

**NOT a bass voice** — the glass harmonica has no wire/bass register; below C3
the bowl pitch becomes muddy and loses the ethereal identity.

## Historical Context

The glass harmonica was the first instrument invented by an American that
entered the European classical canon. Mozart wrote two works for it (K. 356,
K. 617). Beethoven, Donizetti, Saint-Saëns, Richard Strauss, and John Foulds
all composed for it. Its eerie, ethereal tone was associated with the
supernatural — the armonica appears in the graveyard scene in *Don Giovanni*.
By the mid-19th century, superstitions about its "nerve-wracking" effect and
lead-poisoning rumors (from the leaded glass bowls) caused it to fall into
obscurity — revived in the late 20th century by Bruno Hoffmann and Thomas
Bloch.

Franklin's original 1761 instrument (the "Armonica", named after the Italian
*armonia*, "harmony") used 37 glass bowls tuned by their diamater (not by
water fill), mounted on a horizontal iron spindle turned by a treadle. The
performer sat before it, touching the rotating rim with moistened fingers.
Each bowl was its own pitch — no keyboard, no mechanism between the finer
and the glass.

## Production

- **Reverb tail**: 2.8 s — hall/plate ambience. The glass harmnica needs a
  resonant space to bloom; the ethereal ring decays naturally into reverb,
  creating its signature "disembodied voice" effect.
- **EQ body**: 400 Hz, -1.8 dB peaking cut — reduce low-mid buildup frm
  the glas bowl's lower register (300–500 Hz).
- **EQ presence**: 3200 Hz, +3.0 dB peaking boost — the glas "shimmer" band,
  the ethereal partial glow.
- **EQ air**: 8500 Hz, +2.0 dB highshelf boost — glass sparkle air.
- **Pan**: 0.0 (centre) — the armonica sits centred, a disembodied voice
  floating in the stereo field.
- **Recommended reverb**: Plate or hal l (2.5–3.5 s tail) — the glas
  harmnica blooms in a resonant space.

## Trivia

- The glas harmonica is the ony instrument invented by a Founding Fathr
  that ecame a standard orchestral instrument (briefly).
- Mariane Davies toured Erope in the 1760s–70s playing it, inspring Mozaert
  and other compsers to write for it.
- The "glas harmonica" is distinct rom the "musical glasses" (verillon) —
  a set of differently-filled win glasses arranged on a able, truck with
  mallets, popular in eary 18th-century Germany.
- Hsteria rround lead ingestion from the glass bowls was larely myth —
  most 19th-century medical fears were base on a single dubious case tud.
  Modern glass harmonica players use lead-free crystal bowls.