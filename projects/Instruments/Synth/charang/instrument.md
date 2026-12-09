---
type: instrument
family: Synth
name: Lead 5 (charang)
midi_program: 84
gms: "Lead 5 (charang)"
range_min: 48
range_max: 96
solo_range: [60, 84]
role: [lead, melody, accent, ornament, countermelody, texture]
synthesis: [phase_mod, polysynth, additive]
---

# Lead 5 (Charang) — GM84

## MIDI / GM

- **Program**: 84 (GM1 "Lead 5 (charang)"; Roland GS "Charang", Yamaha XG
  "Charang"). The bright, buzzy, fuzz-like synth lead — the most aggressive
  and cutting lead in the GM Lead series. Named after the *charango* (small
  Andean string instrument) but realised as a heavily waveshaped/distorted
  sawtooth tone: a saw core run through a clipper / fuzz stage that folds
  the waveform into a bright, buzzy, almost metallic buzz — the "angry bee"
  lead.

- **Enum note**: `structures/instrument.py` `MidiInstrument` exposes only 10
  instruments and has NO charang-lead constant. Use the raw GM number 84 —
  the registry is the full KB.

- **Channel**: melodic channel (0–9). Channel 9 with program 84 would trigger
  the drum-kit map and the program-0 fallback label `Acoustic_Grand_Piano`
  (ch9 quirk).

- **FluidSynth**: `discover_soundfont()` → FluidR3_GM.sf2 preset 84 =
  **"Charang"** (verified by phdr scan). RenderPipeline stem label:
  GM_PROGRAMS[84] = "Lead 5 (charang)" → sanitized
  `trackXX_Lead_5_charang.wav` — matches STEM_LABEL "Lead_5_charang" exactly,
  **no quirk** (the parens and space are sanitised to underscores; the
  FluidR3 name "Charang" is a cosmetic difference only, no routing impact).

- **GM84 vs the Lead series**: The five registered leads form a character
  progression from hollow → warm → mellow → breathy → **buzzy**:

| Attribute | GM80 Lead 1 (square) | GM81 Lead 2 (sawtooth) | GM82 Lead 3 (calliope) | GM83 Lead 4 (chiff) | GM84 Lead 5 (charang) |
|---|---|---|---|---|---|
| Waveform | Square (odd harmonics) | Saw (all harmonics) | Near-sine (pipe tone) | Sine+noise (chiff attack) | **Saw + waveshaping (fuzz)** |
| Harmonic content | 1,3,5,7,9f only | All harmonics | Fundamental dominant | Fundamental + transient noise | **All harmonics + foldover** |
| Character | Hollow, aggressive, cutting | Warm, buzzy, singing | Mellow, pipe-like, smooth | Breathy, airy, chiffy | **Bright, buzzy, fuzz-like, cutting** |
| Attack | ~5 ms (instant) | ~8 ms (fast) | ~20 ms (valve opening) | ~10 ms (chiff transient) | **~5 ms (instant fuzz)** |
| Best for | Monosynth leads, 8-bit | Synth leads, prog solos | Carnival, fairground | Ambient leads, textures | **Aggressive leads, fuzz riffs, piercing solos** |
| Reverb tail | 1.8 s (tight) | 2.0 s (medium) | 2.0 s (fairground) | 2.2 s (hall bloom) | **1.6 s (tight — fuzz is already wide)** |

## Range

| Zone | MIDI | Pitches | Register |
|---|---|---|---|
| Full range | 48–96 | C3–C7 | GM-patch idiomatic writing band |
| Low | 48–59 | C3–B3 | buzzy floor — dark fuzz drone, rhythm comp (the fuzz still cuts) |
| Mid | 60–71 | C4–B4 | PRIMARY lead register — charang melody, aggressive riffs, solos |
| High | 72–84 | C5–C6 | bright fuzz top — piercing lead, the "angry bee" zone, maximum cut-through |
| Top extension | 85–96 | C6–C7 | thin squeal — fuzz foldover creates inharmonic top; risers, squeals only |

Empirical FluidR3 pitch sweep expectation: preset 84 audible across the full
keyboard (GM synth patches are full-keyboard patches — **no patch ceiling**).
The fuzz character is strongest in the mid zone (60–84); below C3 the fuzz
thickens into a buzzy drone; above C7 the waveshaping foldover creates
inharmonic squeal.

## Articulations

| Technique | Velocity | Duration | Timbre |
|---|---|---|---|
| Lead | 82 | 1.0 | THE signature — sustained fuzz lead, the charang default |
| Fuzz | 88 | 0.90 | emphasised fuzz — extra waveshaping drive, buzzier |
| Staccato | 72 | 0.25 | short fuzz blip — aggressive, cutting stab |
| Accent | 96 | 0.70 | hard fuzz attack — the "buzzy" downbeat entrance |
| Squeal | 100 | 0.35 | pinch-squeal — high fuzz foldover, extreme brightness |
| Trill | 78 | 0.18 | rapid fuzz notes — each note fires with full fuzz attack |
| Marcato | 90 | 0.85 | accented entrance — marcato charang lead note |
| Sforzando | 98 | 0.30 | hard transient, quick cut — the fuzz stab alone |

## Timbre DNA

- **Harmonic content**: A sawtooth core (all harmonics at 1/n) run through a
  **waveshaping clipper** that folds the waveform. The result is a dense
  spectrum with significant energy from the fundamental through to ~8 kHz
  where the foldover creates inharmonic partials. The fuzz character is
  strongest in the 2–6 kHz band — the "buzzy" band that cuts through a mix
  without being harsh sibilance.
- **Attack**: 3–8 ms (instant fuzz — the fastest in the Lead series). The
  waveshaper fires immediately with no envelope delay; the fuzz is present
  from note-on.
- **Fuzz character**: The defining trait — the sawtooth is clipped/folded so
  the waveform flattens at the peaks, creating the buzzy/fuzzy sound. The
  foldover generates additional partials above the normal sawtooth series,
  contributing to the bright, cutting quality.
- **Decay/sustain**: indefinite while held (synthesizer — no physical decay);
  release 0.10–0.18 s — the fuzz cuts off fast; long release tails would
  smear the aggressive character.
- **Vibrato**: LFO on pitch (2.0–4.0 Hz, moderate depth — the fuzz vibrato
  is wider and faster than other leads, contributing to the "angry" quality);
  add LFO on filter cutoff for a "wobbling fuzz" effect.
- **Character**: bright, buzzy, fuzz-like, aggressive, cutting, piercing,
  "angry bee", "overdriven saw", the most aggressive Lead.

## Role in Arrangement

- **Lead** — sustained fuzz lead in the G4–C6 sweet spot; cuts through a
  dense mix better than any other lead — the fuzz has presence without
  piercing sibilance
- **Melody** — aggressive melody lines, fuzz riffs, hook figures (power
  metal, industrial, synthwave lead)
- **Accent** — fuzz stabs, sfz hits, buzzy downbeats
- **Ornament** — fuzz trills (each note = a fresh fuzz burst), squeals
- **Countermelody** — second fuzz line an octave above the lead; the
  harmonics stack into a dense wall
- **Texture** — fuzz drone (held notes in the low zone produce a rumbling
  fuzz bed), riser elements, aggressive pads
- **NOT** a harmony/chord voice (the fuzz waveshaping intermodulates heavily
  on chords — 2–3 note intervals are OK, dense chords turn to mush); NOT a
  bass voice (use synth_bass_1/2 for sub-bass); NOT a mellow/gentle voice
  (the fuzz is always present)

### A/B: GM84 vs the Lead series

| Attribute | GM80 Lead 1 (square) | GM81 Lead 2 (sawtooth) | GM82 Lead 3 (calliope) | GM83 Lead 4 (chiff) | GM84 Lead 5 (charang) |
|---|---|---|---|---|---|
| Waveform | Square (odd harmonics) | Saw (all harmonics) | Near-sine (pipe tone) | Sine+noise (chiff attack) | **Saw + waveshaping (fuzz)** |
| Attack | ~5 ms (instant square) | ~8 ms (filter-rounded saw) | ~20 ms (valve opening) | ~10 ms (noise transient) | **~5 ms (instant fuzz)** |
| Character | Hollow, aggressive, cutting | Warm, buzzy, singing | Mellow, pipe-like, smooth | Breathy, airy, chiffy | **Bright, buzzy, fuzz-like, cutting** |
| Cut-through | High (odd-harmonic edge) | Medium (warm saw) | Low (mellow pipe) | Medium (chiff transient) | **Very High (fuzz foldover)** |
| Best for | Monosynth leads, 8-bit | Synth leads, prog solos | Carnival, fairground melodies | Ambient leads, textures | **Aggressive leads, fuzz riffs, piercing solos** |
| Reverb tail | 1.8 s (tight) | 2.0 s (medium hall) | 2.0 s (fairground) | 2.2 s (hall bloom) | **1.6 s (tight — fuzz is already wide)** |

## Synthesis Engines (musicom)

1. **PhaseModSynth** (`sound/synthesis/phase_mod.py`) — **primary**.
   Saw carrier + sine modulator at ratio **3.0**, depth **4.5** — the HIGHEST
   mod depth in the synth lead set (square 1.5, saw 2.2, calliope 1.8, chiff
   1.5). The high ratio and depth create the signature fuzz/buzz via phase
   modulation foldover — the carrier saw is phase-modulated at a high ratio,
   generating the dense, buzzy spectrum. Attack 0.005 s (instant fuzz gate).
   FM_DEFAULTS carries the recipe.

2. **Polysynth** (`sound/synthesis/polysynth.py`, PolyVoice) — the
   subtractive alternative: saw core + ±3-cent detuned saw (narrower detune
   than the warm pad — the charang is a tight, focused fuzz, not a wide pad)
   + **waveshaping stage** (saturation 0.70 soft-clip). Filter at 8,000 Hz
   (high — let the fuzz through) with resonance 0.20. Fast ADSR (attack
   0.005 s, release 0.15 s). POLYSYNTH_DEFAULTS carries the recipe.

3. **Additive** (`sound/synthesis/additive.py`) — dense all-harmonic stack
   with strong upper partials to simulate the fuzz foldover:
   weights [1.0, 0.85, 0.72, 0.60, 0.50, 0.40, 0.30, 0.22, 0.15, 0.10]
   — a SAW-like stack with SLOWER rolloff than a natural saw (the fuzz
   keeps upper partials stronger). Attack 0.005 s, release 0.15 s.

## Production

- **Reverb**: room/plate 1.4–1.8 s — REVERB_TAIL **1.6 s** (the SHORTEST
  in the Lead series). The fuzz character is inherently wide and aggressive;
  a long reverb tail would smear the cutting attack and turn the fuzz into
  a muddy wash. Keep it tight — the fuzz IS the ambience.
- **EQ**: cut ~350 Hz (−2.0 dB) — fuzz energy piles up in the low-mid from
  the waveshaping foldover; boost **3.5 kHz (+3.5 dB)** — THE charang EQ
  move: the fuzz/buzz band lives in the 3–4 kHz region where the foldover
  creates maximum cutting presence; gentle 9 kHz air shelf (+1.5 dB) —
  the top foldover partials extend to 8–10 kHz but need only subtle lift
  (the fuzz is already bright).
- **Pan**: center for the lead voice; ±0.25 L/R spread on unison doubles
  (the charang is aggressive enough for moderate stereo widening; hard
  panning makes the fuzz sound disconnected from the centre).
- **Portamento**: glide time 0.04–0.10 s between notes — the fuzz lead
  benefits from a quick monosynth-style slide (think Van Halen / Gary
  Moore / power-metal leads); implement via MIDI pitch-bend or fast
  chromatic runs.
- **Compression**: the fuzz waveshaping already compresses the dynamic
  range — the charang has ~6–8 dB of natural dynamic range vs 12–15 dB
  for a clean saw. Additional compression is rarely needed; if used, keep
  ratio ≤ 2:1 and threshold high.

## Verification

- GM84 → stem `trackXX_Lead_5_charang.wav` (GM_PROGRAMS[84] = "Lead 5 (charang)",
  FluidR3 preset 84 = "Charang") — STEM_LABEL matches sanitized pipeline
  label, **no routing quirk**
- `by_name('charang')` → Lead 5 (charang), `by_program(84)` → Lead 5 (charang),
  `by_program(83)` → different instrument, `in_sweet_spot(72)` = True,
  `in_sweet_spot(36)` = False
- Expected pitch sweep: preset 84 audible across full keyboard, no gaps
- Buzz check: solo charang note should pass the 4–8 kHz spectral gate
  (single voice, no comb-filtering — the fuzz foldover creates broadband
  energy but should be <20% gate)
- Zero-drift: charang note ends flush at BAR (terminal landmark)
- Engine smoke: PhaseModSynth charang fuzz lead renders (peak > 0, fuzz
  character audible); Polysynth saw + waveshaping charang renders

## Stem label / quirks

- GM_PROGRAMS[84] = "Lead 5 (charang)" → sanitized stem `Lead_5_charang`
  (space → underscore, parens stripped) — matches STEM_LABEL, **no routing
  quirk**
- FluidR3 preset 84 = "Charang" — cosmetic name difference from GM label
  ("Lead 5 (charang)"), no routing impact
- Enum `MidiInstrument` has NO charang-lead constant — use raw GM 84; the
  registry is the full KB
- Channel quirk: melodic channel (0–9) — channel 9 triggers the drum map
- FluidR3 synth leads are full-keyboard patches — never clips; keep fuzz
  stabs ≥ 20 ms so the waveshaping transient speaks fully
- **Fuzz intermodulation quirk**: the charang's waveshaping creates strong
  intermodulation distortion on chords — 2-note intervals (thirds, sixths)
  are OK, 3+ note chords turn into a buzzy mush. Write single-note leads,
  octave-doubled lines, or power-interval dyads. NOT a chord/pad voice.
- **Brightness quirk**: the fuzz foldover generates significant energy in
  the 6–10 kHz band — spectral buzz check values will be higher than the
  square/saw leads but should remain <20% gate on a solo render (the fuzz
  is the identity, not comb-filtering). Production EQ may cut 6–8 kHz if
  the mix is dense.
