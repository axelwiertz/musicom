---
type: instrument
family: Synth
name: Synth Brass 2
midi_program: 63
gms: "Synth Brass 2"
range_min: 36
range_max: 96
solo_range: [48, 84]
role: [harmony, pad, lead, accent, countermelody, texture]
synthesis: [polysynth, phase_mod, additive]
---

# Synth Brass 2 (GM63)

## MIDI / GM

- **Program**: 63 (GM1 "Synth Brass 2"; Roland GS "Synth Brass 2", Yamaha XG
  "SynthBrass2"). The softer/darker analog synth brass sibling: a detuned saw
  stack through a **lower-cutoff filter with less resonance** and a slower
  attack envelope — the mellow/smooth brass voice of 80s ballad pads and
  film-score beds (Roland JX-8P / Juno-106 "Brass 2" patch — the "JP8 brass"
  sound, famously the brass swell from Huey Lewis "The Power of Love"
  brass/pad). Rounder, warmer, and more blendable than the aggressive stab
  voice of GM62 Synth Brass 1.
- **Enum note**: `structures/instrument.py` `MidiInstrument` exposes only 10
  instruments and has NO synth-brass constant. Use the raw GM number 63 — the
  registry is the full KB.
- **Channel**: melodic channel (0–9). Channel 9 with program 63 would trigger
  the drum-kit map and the program-0 fallback label `Acoustic_Grand_Piano`
  (ch9 quirk).
- **FluidSynth**: `discover_soundfont()` → FluidR3_GM.sf2 preset 63 =
  **"Synth Brass 2"** (verified from phdr). RenderPipeline stem label:
  GM_PROGRAMS[63] = "Synth Brass 2" → sanitized
  `trackXX_Synth_Brass_2.wav` — matches STEM_LABEL "Synth_Brass_2" exactly,
  **no quirk** (FluidR3 preset 63 = "Synth Brass 2" — same label).
- **GM63 vs GM62**: Where GM62 stabs punch (fast attack ~15 ms, filter cutoff
  ~2800 Hz, resonance 0.45, per-note filter env 0.35), GM63 swells
  (attack ~40 ms, cutoff ~2100 Hz, resonance 0.30, filter env 0.25) — slower
  gate, rounder top, the "soft brass pad" of the GM pair.

## Range

| Zone | MIDI | Pitches | Register |
|---|---|---|---|
| Full range | 36–96 | C2–C7 | GM-patch idiomatic writing band |
| Low | 36–55 | C2–G3 | pad root zone — sustained chord bottoms, warm bed (mud below C2) |
| Mid | 56–71 | B3–C5 | workhorse band — brass-pad chords, swell figures, ensemble body |
| High | 72–84 | C5–C6 | lead/swell top — round brass line, smooth top |
| Top extension | 85–96 | C6–C7 | thin sparkle swells, risers |

Empirical FluidR3 pitch sweep expectation: preset 63 audible across the full
keyboard (GM synth patches are full-keyboard patches — **no patch ceiling**).

## Articulations

| Technique | Velocity | Duration | Timbre |
|---|---|---|---|
| Swell | 72 | 1.2× | THE signature — slower attack crescendo swelling into sustain |
| Sustained pad | 76 | 1.0 | held chord — the mellow brass bed, round and warm |
| Stab | 88 | 0.35 | shorter gate than GM62 — still punchy but less aggressive |
| Legato | 72 | 1.0 | seamless lead crossfade — smooth synth brass lead |
| Marcato | 85 | 0.75 | accented entrance — downbeat swell emphasis |
| Staccato | 66 | 0.30 | short gated 8ths — rhythmic comp (less cutting than GM62) |
| Sforzando | 96 | 0.40 | hard accent, then cut — film-score sfz brass hit |
| Rip | 88 | 0.25 | rising gliss swell — brass rise (fast chromatic run in SF2) |

## Timbre DNA

- **Harmonic content**: sawtooth stack with slight detune (warm section width),
  strong fundamental + rich odd/even harmonics, rolled off by the **lower**
  low-pass filter (~2100 Hz) compared to GM62 (2800 Hz). The mid "brass honk"
  band is ~1.8–2.4 kHz — lower and rounder than GM62's 2.8 kHz.
  Measured expected (FluidR3, solo): spectral centroid C4 ≈ 1500 Hz,
  C6 ≈ 2900 Hz — darker than GM62 across the board.
- **Attack**: 20–50 ms — slower gate than GM62 (15 ms), the defining
  difference: GM63 swells, GM62 punches.
- **Decay/sustain**: indefinite while held (synthesizer — no physical
  decay); release 0.3–0.6 s — longer than GM62, the pad ring-out.
- **Vibrato**: LFO on filter/pitch (0.5–1.0 Hz, subtle), identical to GM62;
  usually absent on stabs, gentle on sustained pads.
- **Character**: warm, round, smooth, blendable; "the mellow brass pad" —
  the electronic brass section of 80s ballad/synth-pop (Huey Lewis "The Power
  of Love" brass pad, Van Halen "Jump" brass swell, film-score stings).

## Role in Arrangement

- **Harmony/pad** — sustained brass-pad chords, warm mid-register beds;
  the default voice: smooth, blendable, fills without cutting
- **Lead** — round synth-brass leads (doubled at the octave for width);
  smooth high-register top lines (72–84)
- **Accent** — sfz hits, marcato downbeats, brass swells
- **Countermelody** — long-note counterlines under a brighter lead
- **Texture** — layering under string pads or acoustic brass to add
  synthetic warmth (the classic "hybrid synth/acoustic brass wall")
- **NOT** a stab-by-stab comp voice (use GM62 for funk/disco horn stabs;
  GM63's attack is too slow for crisp 16th-note comping); NOT a bass
  voice; NOT an acoustic-brass substitute

### A/B: GM62 vs GM63

| Attribute | GM62 Synth Brass 1 | GM63 Synth Brass 2 |
|---|---|---|
| Attack | ~15 ms (fast gate) | ~40 ms (slow swell) |
| Filter cutoff | ~2800 Hz | ~2100 Hz |
| Resonance | 0.45 (peak honk) | 0.30 (round rolloff) |
| Filter env amount | 0.35 (per-note re-open) | 0.25 (gentle open) |
| Character | bright, aggressive, stab | warm, round, pad |
| Best for | funk/disco stabs, rhythmic comp | ballads, pads, smooth leads |
| Reverb tail | 2.2 s | 2.6 s (longer — pads breathe) |

## Synthesis Engines (musicom)

1. **Polysynth** (`sound/synthesis/polysynth.py`, PolyVoice) — **primary**.
   The polyBLEP subtractive architecture IS the analog brass: saw osc stack
   (osc2 detuned +5 cents — narrower than GM62's 7 cents for a rounder
   blend), thin square sub for body, 24dB multimode low-pass (cutoff ~2100 Hz
   — lower than GM62 2800 Hz — resonance 0.30, per-note filter env 0.25),
   ADSR attack 0.04 s / decay 0.25 / sustain 0.80 / release 0.40, 2 unison
   voices. POLYSYNTH_DEFAULTS carries the recipe.
2. **PhaseModSynth** (`sound/synthesis/phase_mod.py`) — the FM brass
   alternative: saw carrier, sine modulator ratio 1.0, depth **2.5** (more
   gentle than GM62 3.2 — the rounder sibling), attack 0.04 s, release 0.40,
   sustain 0.80 (FM_DEFAULTS).
3. **Additive** (`sound/synthesis/additive.py`) — harmonic-stack fallback
   with darker rolloff: weights [1.0, 0.88, 0.65, 0.42, 0.25, 0.14, 0.08,
   0.04] — darker top than GM62 (ADDITIVE_DEFAULTS).

## Production

- **Reverb**: hall/plate 2.4–2.8 s — REVERB_TAIL 2.6 s; longer than GM62
  2.2 s (the pad face wants a bigger room bloom than the stab face), close
  to brass_section 2.5 (the full acoustic brass hall)
- **EQ**: cut ~300 Hz (saw stack + square sub crowd the low-mid); boost
  ~2.4 kHz presence (the round brass band — lower than GM62's 2.8 kHz);
  gentle 8 kHz air shelf — darker top, never harsh
- **Pan**: center for the composed stem; ±0.25 L/R spread on wide
  brass-pad doubles (narrower than GM62 — pads sit in the centre)
- **Layering**: idiomatic doubling is a unison with GM62 Synth Brass 1
  for the "full brass wall" (GM62 stabs on top, GM63 fills the body) —
  but **NEVER** a second patch on the same pitches without octave displacement
  (comb-filtering — the 2026-09-01 lesson). Synth brass 2 + synth bass
  root-octave below is the classic electronic brass-pad stack.

## Verification

- GM63 → stem `trackXX_Synth_Brass_2.wav` (GM_PROGRAMS[63] = "Synth Brass 2",
  FluidR3 preset 63 = "Synth Brass 2" — labels match exactly) — **no quirk**
- `by_name('synth brass 2')` → Synth Brass 2, `by_program(63)` → Synth Brass 2,
  `by_program(62)` → Synth Brass 1 (distinct sibling), `in_sweet_spot(67)` = True,
  `in_sweet_spot(24)` = False
- Expected pitch sweep: preset 63 audible across full keyboard, no gaps
- Buzz check: solo pad chord passes the 4–8 kHz spectral gate (darker profile
  than GM62, even less risk of buzz)
- Zero-drift: pad chord ends flush at BAR (terminal landmark)
- Engine smoke: polysynth saw-stack brass note renders (peak > 0, sustain
  holds); PhaseModSynth pad note renders

## Stem label / quirks

- GM_PROGRAMS[63] = "Synth Brass 2" → sanitized stem `Synth_Brass_2`
  (space → underscore, no parens) — matches STEM_LABEL, **no routing quirk**
- FluidR3 preset 63 = "Synth Brass 2" — exact match
- Enum `MidiInstrument` has NO synth-brass constant — use raw GM 63;
  the registry is the full KB
- Channel quirk: melodic channel (0–9) — channel 9 triggers the drum map
- FluidR3 synth-brass presets are full-keyboard patches — never clips;
  keep swells ≥ 0.5 bar so the slower attack speaks fully