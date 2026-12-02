---
type: instrument
family: Synth
name: Lead 1 (square)
midi_program: 80
gms: "Lead 1 (square)"
range_min: 36
range_max: 96
solo_range: [60, 84]
role: [lead, melody, accent, ornament, countermelody, texture]
synthesis: [polysynth, phase_mod, additive]
---

# Lead 1 (Square Wave) — GM80

## MIDI / GM

- **Program**: 80 (GM1 "Lead 1 (square)"; Roland GS "Square Lead", Yamaha XG
  "SquareWave"). The classic analog monosynth square-wave lead: a pure
  square-wave oscillator (odd-harmonic-rich, hollow, cutting) with minimal
  filtering — the raw oscillator tone that defines 80s synth-pop leads,
  video-game chiptune, and the archetypal monosynth solo voice (Minimoog,
  ARP Odyssey, SH-101, Prophet-5 square patch).

- **Enum note**: `structures/instrument.py` `MidiInstrument` exposes only 10
  instruments and has NO square-lead constant. Use the raw GM number 80 — the
  registry is the full KB.

- **Channel**: melodic channel (0–9). Channel 9 with program 80 would trigger
  the drum-kit map and the program-0 fallback label `Acoustic_Grand_Piano`
  (ch9 quirk).

- **FluidSynth**: `discover_soundfont()` → FluidR3_GM.sf2 preset 80 =
  **"Square Wave"** (verified from phdr). RenderPipeline stem label:
  GM_PROGRAMS[80] = "Lead 1 (square)" → sanitized
  `trackXX_Lead_1_square.wav` — matches STEM_LABEL "Lead_1_square" exactly,
  **no quirk** (FluidR3 preset 80 = "Square Wave" — cosmetic label
  difference only, no routing impact).

- **GM80 vs GM81**: Where GM81 Lead 2 (sawtooth) is the brassier, buzzier saw
  sibling (even+odd harmonics, fuller, smoother), GM80 is the hollow,
  aggressive square — odd harmonics only, leaner tone, the classic "8-bit"
  and "synth-pop monosynth" sound. GM82 Lead 3 (calliope) is the mellow pipe
  cousin.

## Range

| Zone | MIDI | Pitches | Register |
|---|---|---|---|
| Full range | 36–96 | C2–C7 | GM-patch idiomatic writing band |
| Low | 36–59 | C2–B3 | sub/square floor — drone, bass line, pad root (mud below C2) |
| Mid | 60–71 | C4–B4 | PRIMARY lead register — square melody, arpeggios, riff lines |
| High | 72–84 | C5–C6 | bright lead top — cutting synth solo, chiptune melody |
| Top extension | 85–96 | C6–C7 | thin sparkle — risers, squeaks |

Empirical FluidR3 pitch sweep expectation: preset 80 audible across the full
keyboard (GM synth patches are full-keyboard patches — **no patch ceiling**).

## Articulations

| Technique | Velocity | Duration | Timbre |
|---|---|---|---|
| Lead | 80 | 1.0 | THE signature — sustained square note, the monosynth lead voice |
| Staccato | 68 | 0.25 | short blip — 8-bit game, arpeggiated riff |
| Accent | 96 | 0.70 | hard attack — downbeat punch, lead entrance |
| Portamento | 72 | 1.2 | glide note — the monosynth legato slide (pitch-bend in MIDI) |
| Pulse | 75 | 0.6 | rhythmic square gate — gated by envelope for rhythmic riffs |
| Trill | 76 | 0.18 | rapid octave/key trill — the monosynth ornament |
| Marcato | 90 | 0.85 | accented entrance — marcato lead note |
| Sforzando | 100 | 0.35 | hard accent, then fast cut |

## Timbre DNA

- **Harmonic content**: pure square wave = odd harmonics only at 1/n amplitude
  (1f:1.0, 3f:0.33, 5f:0.20, 7f:0.14, 9f:0.11...). This is the LEANEST,
  most HOLLOW waveform in the Synth family — no even harmonics means the
  tone is "empty" in the middle, cutting straight through a mix. The 3–4 kHz
  odd-harmonic cluster provides the signature biting edge.
- **Attack**: 2–5 ms (sub-millisecond square transient) — the square wave
  starts instantly, the fastest attack in the Synth family (faster than
  sawtooth brass stabs ~15 ms).
- **Decay/sustain**: indefinite while held (synthesizer — no physical decay);
  release 0.15–0.25 s — clean cutoff, no ringing tail.
- **Vibrato**: LFO on pitch (0.5–2.0 Hz, moderate depth) is idiomatic —
  the classic monosynth pitch vibrato; LFO on pulse-width for PWM
  animation.
- **Character**: hollow, aggressive, cutting, lean, instantly analogue; "the
  video-game sound", "the monosynth howl", "the Kraftwerk robot voice".

## Role in Arrangement

- **Lead** — sustained monosynth square lead in the G4–C6 sweet spot; the
  archetypal single-note line that cuts through a dense mix (the default
  role)
- **Melody** — 8-bit game melody, arpeggiated riff lines, hook figure
- **Accent** — short square blips, sfz hits, staccato downbeats
- **Ornament** — trills, portamento glides, pitch-bend squeals
- **Countermelody** — a second square line an octave or interval above the
  main lead (doubling with octave displacement only — NEVER a second patch
  on the same pitches)
- **Texture** — rhythmic pulse gates, gated sequence lines, PWM animation
- **NOT** a harmony/pad voice (the pure square is too hollow and aggressive
  for warm sustained pads — use synth_pad GM88 or warm_pad GM89 for that);
  NOT a bass voice (the square sub-bass is usable but the saw bass of
  synth_bass_1/2 is more idiomatic for bass lines)

### A/B: GM80 vs GM81 vs GM82

| Attribute | GM80 Lead 1 (square) | GM81 Lead 2 (sawtooth) | GM82 Lead 3 (calliope) |
|---|---|---|---|
| Waveform | Square (odd harmonics only) | Saw (even+odd harmonics) | Near-sine (pipe tone) |
| Harmonic content | 1,3,5,7,9f only | All harmonics | Fundamental dominant |
| Character | Hollow, aggressive, cutting | Full, buzzy, brassier | Mellow, pipe-like, smooth |
| Attack | ~5 ms (instant) | ~8 ms (fast) | ~20 ms (valve opening) |
| Best for | Monosynth leads, chiptune, riffs | Brass leads, synth bass, pads | Carnival melody, fairground tunes |
| Reverb tail | 1.8 s (tight) | 2.0 s (medium) | 2.0 s (fairground) |

## Synthesis Engines (musicom)

1. **Polysynth** (`sound/synthesis/polysynth.py`, PolyVoice) — **primary**.
   The polyBLEP subtractive architecture IS the analog square-wave monosynth:
   a square-wave oscillator (osc1, no detune — a single square is the whole
   identity), high filter cutoff (12000 Hz — let the square's natural edge
   through), slight resonance (0.15), fast ADSR (attack 0.005 s / decay 0.15
   / sustain 0.85 / release 0.20), 1 unison voice. POLYSYNTH_DEFAULTS
   carries the recipe.

2. **PhaseModSynth** (`sound/synthesis/phase_mod.py`) — the FM square
   alternative: square carrier, sine modulator, ratio 2.0, depth 1.5, attack
   0.005 s, release 0.20, sustain 0.85 (FM_DEFAULTS). Produces a slightly
   PWM-like moving square wave.

3. **Additive** (`sound/synthesis/additive.py`) — odd-harmonic square-wave
   stack: weights [1.0, 0.0, 0.33, 0.0, 0.20, 0.0, 0.14, 0.0, 0.11]
   reproducing the ideal square-wave spectrum.

## Production

- **Reverb**: hall/plate 1.6–2.0 s — REVERB_TAIL 1.8 s; shorter than the
  synth pads/brass (2.2–2.6 s) because the monosynth lead cuts best in a
  tighter space; too much room bloom washes out the hollow square edge
- **EQ**: cut ~350 Hz (low-mid square mud); boost ~3.5 kHz presence (the
  square-wave bite band — odd harmonics at ~3–4 kHz are the lead's cutting
  character); gentle 9 kHz air shelf — the square has its own rolloff
- **Pan**: center for the lead; ±0.15 spread on unison doubles (the square
  is aggressive enough without wide panning)
- **Portamento**: glide time 0.05–0.15 s between notes is idiomatic for the
  monosynth lead; implement via MIDI pitch-bend controller events
- **Pulse-width modulation**: LFO on the square wave's duty cycle (50% →
  10–90%) creates the moving, animated square sound (classic SH-101 PWM);
  implement in Polysynth via `osc1_pwm` if available, or via PhaseModSynth

## Verification

- GM80 → stem `trackXX_Lead_1_square.wav` (GM_PROGRAMS[80] = "Lead 1 (square)",
  FluidR3 preset 80 = "Square Wave") — STEM_LABEL matches sanitized pipeline
  label, **no routing quirk**
- `by_name('lead 1')` → Lead 1 (square), `by_program(80)` → Lead 1 (square),
  `by_program(81)` → different instrument, `in_sweet_spot(72)` = True,
  `in_sweet_spot(24)` = False
- Expected pitch sweep: preset 80 audible across full keyboard, no gaps
- Buzz check: solo square wave note should pass the 4–8 kHz spectral gate
  (single voice, no comb-filtering)
- Zero-drift: square note ends flush at BAR (terminal landmark)
- Engine smoke: polysynth square lead renders (peak > 0, sustain holds);
  PhaseModSynth square note renders

## Stem label / quirks

- GM_PROGRAMS[80] = "Lead 1 (square)" → sanitized stem `Lead_1_square`
  (space → underscore, parens stripped) — matches STEM_LABEL, **no routing
  quirk**
- FluidR3 preset 80 = "Square Wave" — cosmetic name difference from GM label
  ("Lead 1 (square)"), no routing impact
- Enum `MidiInstrument` has NO square-lead constant — use raw GM 80; the
  registry is the full KB
- Channel quirk: melodic channel (0–9) — channel 9 triggers the drum map
- FluidR3 synth leads are full-keyboard patches — never clips; keep fast
  staccato blips ≥ 30 ms so the envelope speaks fully