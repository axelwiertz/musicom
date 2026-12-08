---
type: instrument
family: Synth
name: Lead 4 (chiff)
midi_program: 83
gms: "Lead 4 (chiff)"
range_min: 48
range_max: 96
solo_range: [60, 84]
role: [lead, melody, accent, ornament, texture, pad]
synthesis: [phase_mod, polysynth, additive, air_pipe]
---

# Lead 4 (Chiff Lead) — GM83

## MIDI / GM

- **Program**: 83 (GM1 "Lead 4 (chiff)"; Roland GS "Chiffer Lead", Yamaha XG
  "Chiff Lead"). The breathy, chiff-attack synth lead: a brief transient burst
  of wind/chiff noise followed by a mellow near-sine sustain — the sound of an
  organ pipe's initial breath before it speaks. Rich, airy, organic, with a
  pipe-like body and a distinctive "pfft" attack.

- **Enum note**: `structures/instrument.py` `MidiInstrument` exposes only 10
  instruments and has NO chiff-lead constant. Use the raw GM number 83 — the
  registry is the full KB.

- **Channel**: melodic channel (0–9). Channel 9 with program 83 would trigger
  the drum-kit map and the program-0 fallback label `Acoustic_Grand_Piano`
  (ch9 quirk).

- **FluidSynth**: `discover_soundfont()` → FluidR3_GM.sf2 preset 83 =
  **"Chiff Lead"** (verified by phdr scan). RenderPipeline stem label:
  GM_PROGRAMS[83] = "Lead 4 (chiff)" → sanitized
  `trackXX_Lead_4_chiff.wav` — matches STEM_LABEL "Lead_4_chiff" exactly,
  **no quirk** (the parens and space are sanitised to underscores; the
  FluidR3 name "Chiff Lead" is a cosmetic difference only, no routing impact).

- **GM83 vs GM80/GM81/GM82**: The Lead series forms a character progression
  from aggressive (square) → warm (saw) → mellow (calliope) → breathy (chiff).
  GM83 is the gentlest and most atmospheric of the four: where GM80 cuts,
  GM81 sings, GM82 whistles, GM83 *breathes*. The chiff transient is the key
  differentiator — no other Lead has a noise-based attack.

| Attribute | GM80 Lead 1 (square) | GM81 Lead 2 (sawtooth) | GM82 Lead 3 (calliope) | GM83 Lead 4 (chiff) |
|---|---|---|---|---|
| Waveform | Square (odd harmonics only) | Saw (all harmonics) | Near-sine (pipe tone) | Sine+noise (chiff attack) |
| Harmonic content | 1,3,5,7,9f only | All harmonics | Fundamental dominant | Fundamental + transient noise |
| Character | Hollow, aggressive, cutting | Warm, buzzy, singing | Mellow, pipe-like, smooth | Breathy, airy, chiffy |
| Attack | ~5 ms (instant) | ~8 ms (fast) | ~20 ms (valve opening) | ~10 ms (chiff transient + pipe) |
| Best for | Monosynth leads, 8-bit, riffs | Synth leads, prog solos, house saws | Carnival, fairground melodies | Ambient leads, breathy melodies, textures |
| Reverb tail | 1.8 s (tight) | 2.0 s (medium) | 2.0 s (fairground) | 2.2 s (hall bloom) |

## Range

| Zone | MIDI | Pitches | Register |
|---|---|---|---|
| Full range | 48–96 | C3–C7 | GM-patch idiomatic writing band |
| Low | 48–59 | C3–B3 | breathy floor — dark drone, atmospheric texture (chiff still audible as a puff) |
| Mid | 60–71 | C4–B4 | PRIMARY lead register — chiff melody, breathy lead lines, atmospheric phrases |
| High | 72–84 | C5–C6 | bright chiff top — transient shortest here, pipe dominates; cutting solo, ethereal melody |
| Top extension | 85–96 | C6–C7 | thin sparkle — chiff mostly gone, pipe shimmer remains; risers, air |

Empirical FluidR3 pitch sweep expectation: preset 83 audible across the full
keyboard (GM synth patches are full-keyboard patches — **no patch ceiling**).
The chiff character is strongest in the mid zone (60–84); below C3 the
transient degrades to a rattle; above C7 the body thins to a whistle.

## Articulations

| Technique | Velocity | Duration | Timbre |
|---|---|---|---|
| Chiff | 78 | 1.0 | THE signature — full chiff attack + pipe sustain (the default gesture) |
| Breath | 68 | 0.30 | chiff-only stab — the transient without the body: a breath puff |
| Pipe | 72 | 0.95 | smooth sustained — minimised chiff, pure pipe body (calliope-like) |
| Accent | 90 | 0.70 | hard chiff attack — the "whoosh-pfft" entrance, transient emphasised |
| Staccato | 70 | 0.25 | short chiff blip — quick breath puff with a touch of pipe body |
| Trill | 76 | 0.20 | rapid chiff notes — the transient speaks each time, percussive pitter-patter |
| Marcato | 86 | 0.85 | accented entrance — marcato chiff lead note |
| Sforzando | 95 | 0.35 | hard transient, quick decay — the chiff alone, no body |

## Timbre DNA

- **Harmonic content**: The sustained body is a near-sine pipe tone (fundamental
  dominant, gentle upper rolloff at 1/n with n≥2) similar to the calliope (GM82)
  but with less harmonic energy. The magic is in the ATTACK: 30–80 ms of white
  noise / wind transient (the "chiff") that decays exponentially into the pipe
  body. Spectral analysis shows:
  - 0–30 ms: broad noise spectrum (500 Hz–12 kHz, peak 3–4 kHz)
  - 30–80 ms: noise decays, pipe fundamental emerges
  - 80 ms+: pure pipe tone (fundamental + 2–3 weak partials)
- **Attack**: 8–15 ms (the noise transient peaks fast, then the pipe speaks).
  This is faster than the calliope (20 ms) — the chiff is a percussive breath
  event before the pipe opens.
- **Chiff duration**: 50–80 ms (the transient's audible window; beyond that
  the noise is masked by the pipe body). Shorter in the high register (the
  pipe speaks faster), longer in the low register.
- **Decay/sustain**: indefinite while held (synthesizer — no physical decay);
  release 0.12–0.18 s — the pipe tone cuts off cleanly, the chiff already
  gone by then.
- **Vibrato**: LFO on pitch (0.5–1.5 Hz, shallow depth — the pipe vibrato,
  thinner than the saw's) gives a subtle wind shimmer; add LFO on filter for
  a moving "breath" animation.
- **Character**: breathy, airy, chiffy, organic, pipe-like, atmospheric;
  "the wind before the note", "the pipe's first breath", the gentlest Lead.

## Role in Arrangement

- **Lead** — breathy chiff lead in the G4–C6 sweet spot; cuts through a mix
  differently from the square/saw — the chiff transient provides rhythmic
  definition, the pipe body provides pitch
- **Melody** — atmospheric melodies, breathy hook figures, ethereal lines
- **Accent** — short chiff stabs, sfz breath hits, breathy downbeats
- **Ornament** — chiff trills (the transient for every note = percussive
  ornament), breath puffs
- **Texture** — atmospheric drone pads (held chiff notes), wind layers,
  breathy textures for ambient/film cues
- **Pad** — sustained chiff notes in the low/mid zone (48–71) produce a
  warm, airy pad that layers beautifully with strings or synth pads
- **NOT** a harmony/chord voice (the chiff transient is monophonic by nature
  — each new attack re-triggers the noise burst, so dense chords sound messy;
  use at most 2-note intervals); NOT a bass voice (the chiff body at C3–C4
  is warm but lacks the sub-bass weight of synth_bass_1/2)

### A/B: GM83 vs GM80 vs GM81 vs GM82

| Attribute | GM80 Lead 1 (square) | GM81 Lead 2 (sawtooth) | GM82 Lead 3 (calliope) | GM83 Lead 4 (chiff) |
|---|---|---|---|---|
| Waveform | Square (odd harmonics only) | Saw (all harmonics) | Near-sine (pipe tone) | Sine+noise (chiff attack) |
| Attack | ~5 ms (instant square) | ~8 ms (filter-rounded saw) | ~20 ms (valve opening) | ~10 ms (noise transient + pipe) |
| Character | Hollow, aggressive, cutting | Warm, buzzy, singing | Mellow, pipe-like, smooth | Breathy, airy, chiffy, atmospheric |
| Best for | Monosynth leads, 8-bit, riffs | Synth leads, prog solos, house saws | Carnival, fairground melodies | Ambient leads, breathy melodies, textures |
| Reverb tail | 1.8 s (tight) | 2.0 s (medium hall) | 2.0 s (fairground) | 2.2 s (hall bloom) |
| Texture role | Rhythm pulse, accent | Texture, pad layering | Atmosphere | DRONE, PAD, breath layer |
| Detune | 0 cents (pure monosynth) | 3 cents (slight, for warmth) | 0 cents (pure pipe) | 0.5 cents (subtle air shimmer) |

## Synthesis Engines (musicom)

1. **PhaseModSynth** (`sound/synthesis/phase_mod.py`) — **primary**.
   Sine carrier + sine modulator at ratio 1.0, depth 1.5. The chiff transient
   is modelled by gating a short noise burst into the attack envelope
   (attack 0.01 s, so the chiff speaks immediately before the pipe body
   settles into its steady tone). The sine-carrier recipe produces the pure
   pipe fundamental, distinct from the saw-carrier voices (brass, voice).
   FM_DEFAULTS carries the recipe.

2. **Polysynth** (`sound/synthesis/polysynth.py`, PolyVoice) — the
   sine + noise blend alternative: osc1 = sine (pipe body), osc2 = noise
   (chiff transient at 35% level gated in the attack). Filter at 6000 Hz
   with slight env open to let the chiff transient through. POLYSYNTH_DEFAULTS
   carries the recipe.

3. **Additive** (`sound/synthesis/additive.py`) — pipe-like harmonic stack:
   weights [1.0, 0.45, 0.25, 0.15, 0.08, 0.04] producing a warm, gentle
   pipe tone with quick rolloff (the chiff transient is not modelled in
   additive — use PhaseModSynth for the full chiff).

4. **AirPipe** (`sound/synthesis/air_pipe.py`) — physical model: a pressure-
   driven open flue pipe at pressure 0.5 (below the 0.75 overblow threshold).
   The physical chiff transient emerges naturally from the pipe mouth physics
   — the initial pressure surge before the standing wave stabilises. The
   closest model to the real organ-pipe chiff.

## Production

- **Reverb**: hall/plate 2.0–2.4 s — REVERB_TAIL 2.2 s; slightly longer than
  the square/saw leads (1.8–2.0 s) because the chiff lead's breathy character
  benefits from a hall bloom that extends the chiff transient's airy tail;
  too much (>2.6 s) washes the chiff into a shapeless whoosh
- **EQ**: cut ~350 Hz (low-mid pipe boxiness — less cut than the square's
  -2.0 dB because the chiff is airier and needs more warmth); boost ~3.5 kHz
  presence (the chiff-transient spectral peak — 2.5 dB brings out the breath);
  gentle ~9.5 kHz air shelf (2.0 dB — the chiff's wind/hiss noise has
  significant energy in the 8–12 kHz band)
- **Pan**: center for the lead; ±0.2 L/R spread on unison doubles (the chiff
  is atmospheric enough for gentle stereo widening)
- **Portamento**: glide time 0.08–0.20 s between notes is idiomatic — the
  chiff transient on each note redefined the portamento differently than the
  square/saw's clean slide; implement via MIDI pitch-bend controller events
- **Chiff envelope**: the critical parameter is the NOISE-TO-TONE crossfade
  time. 50–80 ms for the chiff to fade into the pipe body. Too short (<30 ms)
  = the chiff disappears into a plain sine; too long (>150 ms) = the note
  sounds like white noise before the tone arrives.

## Verification

- GM83 → stem `trackXX_Lead_4_chiff.wav` (GM_PROGRAMS[83] = "Lead 4 (chiff)",
  FluidR3 preset 83 = "Chiff Lead") — STEM_LABEL matches sanitized pipeline
  label, **no routing quirk**
- `by_name('lead 4')` → Lead 4 (chiff), `by_program(83)` → Lead 4 (chiff),
  `by_program(82)` → different instrument, `in_sweet_spot(72)` = True,
  `in_sweet_spot(36)` = False
- Expected pitch sweep: preset 83 audible across full keyboard, no gaps
- Buzz check: solo chiff note should pass the 4–8 kHz spectral gate
  (single voice, no comb-filtering — the chiff transient has broadband noise
  but should be <20% gate)
- Zero-drift: chiff note ends flush at BAR (terminal landmark)
- Engine smoke: PhaseModSynth chiff lead renders (peak > 0, chiff transient
  audible in attack); Polysynth sine+noise chiff lead renders

## Stem label / quirks

- GM_PROGRAMS[83] = "Lead 4 (chiff)" → sanitized stem `Lead_4_chiff`
  (space → underscore, parens stripped) — matches STEM_LABEL, **no routing
  quirk**
- FluidR3 preset 83 = "Chiff Lead" — cosmetic name difference from GM label
  ("Lead 4 (chiff)"), no routing impact
- Enum `MidiInstrument` has NO chiff-lead constant — use raw GM 83; the
  registry is the full KB
- Channel quirk: melodic channel (0–9) — channel 9 triggers the drum map
- FluidR3 synth leads are full-keyboard patches — never clips; keep fast
  chiff stabs ≥ 30 ms so the transient envelope speaks fully
- **Chiff envelope quirk**: the chiff character is lost if the note is too
  short (<30 ms) — the transient hasn't finished speaking before note-off.
  Minimum idiomatic duration for a chiff note: ~60 ms (the chiff window).
  For pure breath stabs (>30 ms, <60 ms) the transient alone is audible.
- **Monophonic nature**: the chiff transient re-triggers per note; rapid
  repeated notes in the same channel cause envelope re-triggering that
  sounds like machine-gunning. Use portamento/legato mode or space notes
  ≥100 ms apart for clean chiff articulation.