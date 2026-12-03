---
type: instrument
family: Synth
name: Choir Pad
midi_program: 91
gms: "Pad 4 (choir)"
range_min: 36
range_max: 96
solo_range: [60, 84]
role: [pad, harmony, texture, drone, accent, chordal]
synthesis: [phase_mod, additive, polysynth]
---

# Choir Pad (Pad 4, choir — GM91)

## MIDI / GM

- **Program**: 91 (GM1 "Pad 4 (choir)"; Roland GS "St. Choir", Yamaha XG
  "Choir"). The synthetic vocal pad: identical to Synth Voice (GM54) but
  with a longer decay, slower attack, and smoother upper partials — the
  "aaah" choir that sustains through chord changes (Vangelis *Blade Runner*
  "Memories of Green", Tangerine Dream *Phaedra*, Jean-Michel Jarre
  *Zoolook* choir-pad layers).
- **Identity**: A synth choir pad made from oscillator stacks + formant
  filter, NOT sampled human voices (contrast GM52 "Choir Aahs" — real
  singers). GM91 is the SYNTHETIC choral pad; GM54 "Synth Voice" is the
  lead-voice sibling; GM52 is the sampled-chorus sibling.
- **Enum note**: `structures/instrument.py` `MidiInstrument` exposes only 10
  instruments and has NO syntchoir pad constant. Use the raw GM number 91 —
  the registry is the full KB.
- **Channel**: melodic channel (0–9). Channel 9 with program 91 would trigger
  the drum-kit map and the ch9 program-0 fallback label `Acoustic_Grand_Piano`
  (ch9 quirk — see timpani lesson).
- **FluidSynth**: `discover_soundfont()` → FluidR3_GM.sf2 preset 91 =
  **"Space Voice"** (verified from phdr — FluidR3 names the GM "Pad 4
  (choir)" patch "Space Voice"; cosmetic only, **no routing impact**;
  preset 90 = "Polysynth", preset 92 = "Bowed Glass"). RenderPipeline
  stem label: GM_PROGRAMS[91] = "Pad 4 (choir)" → sanitized
  `trackXX_Pad_4_choir.wav` — matches STEM_LABEL "Pad_4_choir", **no quirk**
  (parens stripped, spaces → underscores).

## Range

| Zone | MIDI | Pitches | Register |
|---|---|---|---|
| Full range | 36–96 | C2–C7 | GM-patch idiomatic writing band |
| Low | 36–55 | C2–G3 | dark pad bottom — chord roots, drone beds (mud below C2) |
| Mid-low | 56–67 | G3–G4 | lower choral body — alto/tenor pad zone |
| Mid-high | 68–79 | G4–G5 | upper choral body — soprano pad zone |
| High | 80–96 | G5–C7 | shimmer top — air, sparkle, ambient top |

Empirical FluidR3 pitch sweep (RMS, velocity 90, notes 24–108 step 12):
preset 91 audible **8/8 notes, no gaps** (RMS 1130–6316 across the whole
span — a full-keyboard patch with no ceiling). Like all GM synth pads,
preset 91 plays the full MIDI keyboard without per-note limits. Range
36–96 is the idiomatic *writing* band, NOT a physical limit.

## Articulations

| Technique | Velocity | Duration | Timbre |
|---|---|---|---|
| Sustain | 65–78 | full | THE default — held choral pad, slow breathy onset |
| Ah | 68–80 | full | sustained open-vowel pad (synth-voice legacy gesture) |
| Legato | 62–75 | full | seamless chord change crossfade — the choral wash |
| Swell | 55–68 | 1.2× | crescendo on a held chord — filter opens, blooms in (Jarre move) |
| Marcato | 78–88 | 0.85× | harder onset — accented entrance |
| Staccato | 68–76 | 0.3× | short gated blip — rhythmic choral stab |
| Accent | 82–90 | 0.9× | downbeat hit then bloom — the "ah!" entrance |
| Drone | 54–65 | full | static sustained harmony — ambient choral bed |
| Decay fade | 52–60 | full | phrase-end taper — recedes into reverb |

## Timbre DNA

- **Harmonic content**: saw oscillator stack with moderate detune (the synth
  "section" width wider than synth voice — 8 vs 6 cents), vowel formants
  imposed by a resonant filter, measured spectral centroid between synth_pad
  and synth_voice — warmer and less piercing than Synth Voice (the choir
  blends, the voice cuts). FluidR3: the "Space Voice" patch has a distinctive
  breathy onset with a slow-release LFO.
- **Attack**: 0.2–0.5 s — "choral breath": the choir emerges from the reverb,
  not from silence. Slower than Synth Voice (0.05–0.3 s), matching the "longer
  decay" identity.
- **Decay/sustain**: indefinite while held (synthesizer); release 0.4–0.65 s —
  the long tail IS the identity (the pad's chords overlap into the next).
  This is the defining difference from Synth Voice (release 0.35).
- **Vibrato**: ensemble detune (±0.6–1.2%) + chorus, not solo vibrato; the
  "section width" (4 unison voices) provides natural movement. FluidR3
  "Space Voice" adds a slow LFO tremolo (~3 Hz, moderate depth).
- **Character**: warm, full, ambient, blended — the choral wash that supports
  a lead or fills the harmonic space. "Space Voice" in FluidR3 captures the
  ethereal quality: the choir floats, it does not attack.

## Role in Arrangement

- **Pad** (primary — the choral sustained layer under a lead; the default
  electronic choral bed)
- **Harmony** — sustained chords that fill the midrange; ideal for 3–5 note
  chord voicings in the sweet spot (G3–G5)
- **Texture** — atmospheric risers, whole-bar swells, ambient choral layers
- **Drone** — static foundation (ambient/minimal) with the low zone (36–55)
- **Accent** — marcato entrances, downbeat hits that bloom into the reverb
- NOT a percussive/rhythm voice, NOT a bass melodic voice — the choir pad
  is the harmonic canvas; melody moves need faster patches (Synth Voice
  GM54 or a lead synth)

## Synthesis Engines (musicom)

1. **PhaseModSynth** (`sound/synthesis/phase_mod.py`) — **primary**.
   The synth choral pad IS a formant-filtered saw oscillator stack:
   saw carrier + sine modulator at the fundamental (ratio 1.0) creates
   the vowel-like sideband stack. `FM_DEFAULTS` attack 0.35 s, release
   0.50 s, mod_depth 2.2 (between synth_pad 2.0 and synth_voice 2.6 —
   smoother, less edgy), sustain 0.88. The longer attack and release vs
   synth voice (0.25 / 0.35) produce the "longer decay, more ambient wash"
   that is the choir pad's identity.

2. **Additive** (`sound/synthesis/additive.py`, SoundWave) — alternative.
   Formant-weighted harmonic stack with `ADDITIVE_DEFAULTS.harmonic_weights`
   [1.0, 0.82, 0.68, 0.60, 0.48, 0.35, 0.22, 0.12] — rounder low-mid body
   and less piercing top than synth voice [1.0, 0.78, 0.62, 0.55, 0.40,
   0.28, 0.18, 0.10]. Attack 0.35 s, release 0.50 s.

3. **Polysynth** (`sound/synthesis/polysynth.py`) — polyBLEP subtractive
   alternative. 4 detuned saw voices (vs synth voice's 3 squares) with
   filter cutoff 3000 Hz (warmer than synth voice 3200), filter_resonance
   0.55 (gentler). The wider detune (8 vs 6 cents) and extra voice create
   the broader choral width.

## Production

- **Reverb**: hall/ambient 3.0–3.5 s — matches synth_pad (3.2 s), longer
  than synth_voice (2.8 s). The choral wash needs space to bloom; the
  choir pad IS sustained texture and benefits from the hall.
- **EQ**: cut ~350 Hz, -2.8 dB (wider than synth voice -2.5 — the 4-voice
  stack piles up low-mids faster); boost ~2.6 kHz, 1.8 dB (the vowel
  presence band, softer than synth voice 2.0 dB — the blend is warmer);
  highshelf +8.5 kHz, 1.2 dB (gentle air, less sizzle than synth voice
  1.5 dB — the pad is ambient, not present).
- **Pan**: center for the composed stem; ±0.4 L/R spread on wide stereo
  swells (matches synth_pad width — pads go wider than leads at ±0.3).
- **Layering**: idiomatic doubling is octaves (choir pad + synth voice 8va
  or 8vb) — never unison with another melodic patch on the same pitches
  (comb-filtering — the 2026-09-01 lesson). Two choir pads with
  complementary zones (55–67 + 68–79) create the classic choral depth.

## Verification

- GM91 → stem `trackXX_Pad_4_choir.wav` (GM_PROGRAMS[91] = "Pad 4 (choir)",
  sanitized; FluidR3 preset 91 = "Space Voice" — cosmetic SF2 name
  difference) — **no routing quirk**
- `by_name('choir pad')` → Choir Pad, `by_program(91)` → Choir Pad,
  `in_sweet_spot(72)` = True, `in_sweet_spot(24)` = False
- Empirical pitch sweep: preset 91 audible throughout 36–96 (8/8 notes,
  RMS 1130–6316, no gaps)
- Buzz check: solo chord render passes the 4–8 kHz spectral gate
  (single voice + single patch, no comb-filtering)
- Zero-drift: sustained chord ends flush at BAR (terminal landmark)
- Engine smoke: PhaseModSynth choral pad slow-attacks (onset RMS ≪ sustain
  RMS); the long release (~0.5 s) overlaps the bar seam as designed

## Stem label / quirks

- GM_PROGRAMS[91] = "Pad 4 (choir)" → sanitized stem `Pad_4_choir`
  (parens stripped, spaces → underscores) — matches STEM_LABEL, **no
  routing quirk**
- FluidR3 preset 91 = "Space Voice" (SF2 internal name ≠ GM label —
  cosmetic; the pipeline labels stems from GM_PROGRAMS, so stems say
  Pad_4_choir)
- Enum `MidiInstrument` has no choir-pad constant — the registry is the
  full KB; use raw GM 91
- The GM "Pad 4 (choir)" (91) vs "Synth Voice" (54) distinction: 54 = the
  lead voice with faster attack/shorter decay; 91 = the sustained choral
  pad with longer tail and slower onset
- Channel quirk: melodic channel (0–9) — channel 9 triggers the drum map
- FluidR3 pads are full-keyboard patches (no per-note ceiling) — never
  clips, but keep chords ≥2 s so the slow attack actually speaks