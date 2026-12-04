---
type: instrument
family: Synth
name: Lead 2 (sawtooth)
midi_program: 81
gms: "Lead 2 (sawtooth)"
range_min: 36
range_max: 96
solo_range: [60, 84]
role: [lead, melody, accent, ornament, countermelody, texture]
synthesis: [polysynth, phase_mod, additive]
---

# Lead 2 (Sawtooth Wave) — GM81

## MIDI / GM

- **Program**: 81 (GM1 "Lead 2 (sawtooth)"; Roland GS "Saw Lead", Yamaha XG
  "SawWave"). The classic analog polysynth sawtooth-wave lead: a pure
  sawtooth oscillator (all harmonics, even+odd, at 1/n amplitude) with mild
  low-pass filtering — the warm, buzzy, singing tone that defines 80s synth-
  pop leads, prog-rock solos (Rush's "Tom Sawyer", Yes's "Owner of a Lonely
  Heart"), house/techno saw leads, and every analog polysynth voice
  (Prophet-5, Jupiter-8, Oberheim OB-X).

- **Enum note**: `structures/instrument.py` `MidiInstrument` exposes only 10
  instruments and has NO saw-lead constant. Use the raw GM number 81 — the
  registry is the full KB.

- **Channel**: melodic channel (0–9). Channel 9 with program 81 would trigger
  the drum-kit map and the program-0 fallback label `Acoustic_Grand_Piano`
  (ch9 quirk).

- **FluidSynth**: `discover_soundfont()` → FluidR3_GM.sf2 preset 81 =
  **"Sawtooth Wave"** (verified from phdr). RenderPipeline stem label:
  GM_PROGRAMS[81] = "Lead 2 (sawtooth)" → sanitized
  `trackXX_Lead_2_sawtooth.wav` — matches STEM_LABEL "Lead_2_sawtooth" exactly,
  **no quirk** (FluidR3 preset 81 = "Sawtooth Wave" — cosmetic label
  difference only, no routing impact).

- **GM81 vs GM80 vs GM82**: Where GM80 Lead 1 (square) is the hollow,
  aggressive odd-harmonic wave (8-bit, Kraftwerk robot voice) and GM82 Lead 3
  (calliope) is the mellow pipe/sine lead (circus, fairground), GM81 is the
  FULLEST, WARMEST of the three — all harmonics at 1/n, the singing
  polysynth lead that sits perfectly between aggressive and mellow.

## Range

| Zone | MIDI | Pitches | Register |
|---|---|---|---|
| Full range | 36–96 | C2–C7 | GM-patch idiomatic writing band |
| Low | 36–59 | C2–B3 | saw floor — drone, bass line, pad root (rumble below C2) |
| Mid | 60–71 | C4–B4 | PRIMARY lead register — saw melody, arpeggios, riff lines |
| High | 72–84 | C5–C6 | bright lead top — cutting synth solo, octave-doubled lines |
| Top extension | 85–96 | C6–C7 | thin sparkle — risers, squeaks |

Empirical FluidR3 pitch sweep expectation: preset 81 audible across the full
keyboard (GM synth patches are full-keyboard patches — **no patch ceiling**).

## Articulations

| Technique | Velocity | Duration | Timbre |
|---|---|---|---|
| Lead | 78 | 1.0 | THE signature — sustained saw note, the polysynth lead voice |
| Legato | 72 | 0.95 | smooth note-to-note — envelope doesn't retrigger (classic monosynth legato) |
| Staccato | 68 | 0.25 | short blip — rhythmic saw stab, arpeggiated riff |
| Accent | 96 | 0.70 | hard attack — downbeat punch, lead entrance |
| Portamento | 70 | 1.2 | glide note — the polysynth legato slide (pitch-bend in MIDI) |
| Pulse | 75 | 0.6 | rhythmic saw gate — gated by envelope for rhythmic riffs |
| Trill | 76 | 0.18 | rapid octave/key trill — the polysynth ornament |
| Marcato | 90 | 0.85 | accented entrance — marcato lead note |
| Sforzando | 100 | 0.35 | hard accent, then fast cut |

## Timbre DNA

- **Harmonic content**: pure sawtooth wave = all harmonics at 1/n amplitude
  (1f:1.0, 2f:0.5, 3f:0.33, 4f:0.25, 5f:0.20, 6f:0.17, 7f:0.14, 8f:0.12,
  9f:0.11, 10f:0.10...). This is the FULLEST harmonic spectrum in the Synth
  Lead family — the presence of even harmonics gives the saw its warm,
  "singing" character, distinct from the hollow odd-only square wave.
  The 2–4 kHz all-harmonic cluster provides the signature warm cutting edge.
- **Attack**: 5–10 ms (sub-millisecond saw transient) — the sawtooth starts
  instantly, slightly slower than the square's 2–5 ms due to the filter
  rounding the initial transient.
- **Decay/sustain**: indefinite while held (synthesizer — no physical decay);
  release 0.20–0.30 s — the filter closes gradually, producing a gentle
  tail.
- **Vibrato**: LFO on pitch (0.5–2.0 Hz, moderate depth) is idiomatic —
  the classic polysynth pitch vibrato; LFO on filter cutoff for "wah" animation.
- **Character**: warm, buzzy, singing, full, instantly analogue; "the Prophet-5
  sound", "the Jupiter-8 brass", "the OB-X pad lead".

## Role in Arrangement

- **Lead** — sustained polysynth saw lead in the E4–G5 sweet spot; the
  archetypal single-note line that cuts through a dense mix (the default
  role; warmer and less aggressive than the square lead)
- **Melody** — synth-pop melody, arpeggiated riff lines, hook figure
- **Accent** — short saw stabs, sfz hits, staccato downbeats
- **Ornament** — trills, portamento glides, pitch-bend sweeps
- **Countermelody** — a second saw line an octave or interval above the
  main lead (doubling with octave displacement only — NEVER a second patch
  on the same pitches)
- **Texture** — rhythmic pulse gates, gated sequence lines, filter sweeps
- **NOT** a harmony/pad voice (the pure saw is too present for warm sustained
  pads — use synth_pad GM88 or warm_pad GM89 for that); NOT a bass voice
  (the saw sub-bass is usable but synth_bass_1/2 are more idiomatic for
  bass lines)

### A/B: GM81 vs GM80 vs GM82

| Attribute | GM81 Lead 2 (sawtooth) | GM80 Lead 1 (square) | GM82 Lead 3 (calliope) |
|---|---|---|---|
| Waveform | Saw (all harmonics) | Square (odd harmonics only) | Near-sine (pipe tone) |
| Harmonic content | All 1,2,3,4,5,6,7,8,9,10f | Odd 1,3,5,7,9f only | Fundamental dominant |
| Character | Warm, buzzy, singing, full | Hollow, aggressive, cutting | Mellow, pipe-like, smooth |
| Attack | ~8 ms (fast, filter-rounded) | ~5 ms (instant, raw) | ~20 ms (valve opening) |
| Best for | Synth leads, prog solos, house saws | Monosynth leads, chiptune, riffs | Carnival melody, fairground tunes |
| Reverb tail | 2.0 s (medium hall) | 1.8 s (tight) | 2.0 s (fairground) |
| Detune | 3 cents (slight, for warmth) | 0 cents (pure monosynth) | 0 cents (pure pipe) |

## Synthesis Engines (musicom)

1. **Polysynth** (`sound/synthesis/polysynth.py`, PolyVoice) — **primary**.
   The polyBLEP subtractive architecture IS the analog sawtooth polysynth:
   a sawtooth oscillator (osc1, slight 3-cent detune on osc2 for analog
   warmth — the two-saw recipe is the classic polysynth trick), moderate
   filter cutoff (8000 Hz — let the saw's natural warmth through but round
   the edge), slight resonance (0.20), fast ADSR (attack 0.008 s / decay 0.20
   / sustain 0.80 / release 0.25), 1 unison voice. POLYSYNTH_DEFAULTS
   carries the recipe.

2. **PhaseModSynth** (`sound/synthesis/phase_mod.py`) — the FM saw
   alternative: saw carrier, sine modulator, ratio 1.5, depth 1.8, attack
   0.008 s, release 0.25, sustain 0.80 (FM_DEFAULTS). Produces a slightly
   PWM-like moving saw wave.

3. **Additive** (`sound/synthesis/additive.py`) — all-harmonic sawtooth-wave
   stack: weights [1.0, 0.5, 0.33, 0.25, 0.20, 0.17, 0.14, 0.12, 0.11, 0.10]
   reproducing the ideal sawtooth spectrum (10 partials, all harmonics).

## Production

- **Reverb**: hall/plate 1.8–2.2 s — REVERB_TAIL 2.0 s; slightly longer than
  the square lead (1.8 s) because the saw's fuller harmonic content benefits
  from a touch more room bloom; too much (>2.4 s) washes out the saw's
  singing clarity
- **EQ**: cut ~300 Hz (low-mid saw mud — slightly less cut than the square
  because the saw is warmer and wants more body); boost ~3.5 kHz presence
  (the saw-tooth bite band — all-harmonic cluster at 3–4 kHz is the warm
  cutting character); gentle 9 kHz air shelf (1.5 dB — the saw has more
  natural HF than the square)
- **Pan**: center for the lead; ±0.15 spread on unison doubles (the saw is
  warm enough for gentle stereo widening)
- **Portamento**: glide time 0.05–0.15 s between notes is idiomatic for the
  polysynth lead; implement via MIDI pitch-bend controller events
- **Filter sweep**: LFO on the filter cutoff (0.5–2.0 Hz, moderate depth)
  creates the moving, animated "wah" sound — the classic polysynth filter
  modulation

## Verification

- GM81 → stem `trackXX_Lead_2_sawtooth.wav` (GM_PROGRAMS[81] = "Lead 2 (sawtooth)",
  FluidR3 preset 81 = "Sawtooth Wave") — STEM_LABEL matches sanitized pipeline
  label, **no routing quirk**
- `by_name('lead 2')` → Lead 2 (sawtooth), `by_program(81)` → Lead 2 (sawtooth),
  `by_program(80)` → different instrument, `in_sweet_spot(72)` = True,
  `in_sweet_spot(24)` = False
- Expected pitch sweep: preset 81 audible across full keyboard, no gaps
- Buzz check: solo sawtooth note should pass the 4–8 kHz spectral gate
  (single voice, no comb-filtering)
- Zero-drift: saw note ends flush at BAR (terminal landmark)
- Engine smoke: polysynth saw lead renders (peak > 0, sustain holds);
  PhaseModSynth saw note renders

## Stem label / quirks

- GM_PROGRAMS[81] = "Lead 2 (sawtooth)" → sanitized stem `Lead_2_sawtooth`
  (space → underscore, parens stripped) — matches STEM_LABEL, **no routing
  quirk**
- FluidR3 preset 81 = "Sawtooth Wave" — cosmetic name difference from GM label
  ("Lead 2 (sawtooth)"), no routing impact
- Enum `MidiInstrument` has NO saw-lead constant — use raw GM 81; the
  registry is the full KB
- Channel quirk: melodic channel (0–9) — channel 9 triggers the drum map
- FluidR3 synth leads are full-keyboard patches — never clips; keep fast
  staccato stabs ≥ 30 ms so the envelope speaks fully