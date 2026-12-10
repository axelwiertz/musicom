---
type: instrument
family: Synth
name: Pad 6 (metallic)
midi_program: 93
gms: "Pad 6 (metallic)"
range_min: 36
range_max: 96
solo_range: [60, 88]
role: [pad, harmony, texture, drone, accent, fx]
synthesis: [polysynth, additive, phase_mod]
---

# Pad 6 (metallic)

## MIDI / GM

- **Program**: 93 (GM1 "Pad 6 (metallic)" — the classic cold metallic synth pad:
  saw wave through a resonant bandpass filter, creating the iconic
  clangorous/ringing metallic character. Used in 90s trance/techno metallic
  gates, Blade Runner cold pads, dark ambient / industrial textures).
- **Enum note**: `MidiInstrument` exposes only 10 instruments; 93 is NOT one of
  them. Use the raw GM number. The registry is the full KB.
- **Channel**: melodic channel (0–9). Channel 9 with program 93 would trigger
  the drum-kit map and the program-0 fallback label `Acoustic_Grand_Piano`
  (ch9 quirk — see timpani lesson).
- **FluidSynth**: `discover_soundfont()` → FluidR3_GM.sf2 preset 93 =
  **"Metal Pad"** (verified from phdr — FluidR3 renames the GM "Pad 6 (metallic)"
  patch to "Metal Pad"; cosmetic only, **no routing impact**). RenderPipeline
  stem label: GM_PROGRAMS[93] = "Pad 6 (metallic)" → sanitized
  `trackXX_Pad_6_metallic.wav` — matches STEM_LABEL "Pad_6_metallic", **no
  quirk** (parens are the only wrinkle: strip them, spaces → underscores).

## Range

| Zone | MIDI | Pitches | Register |
|------|------|---------|----------|
| Full range | 36–96 | C2–C7 | GM pad patch span (plays the whole keyboard; idiomatic band) |
| Low | 36–55 | C2–G3 | Dark metallic drone bottom; inharmonic partials are muddy below C2 |
| Mid-low | 56–67 | G3–G4 | Lower body — warmer metallic, bell-like quality |
| Mid-high | 68–79 | G4–G5 | Upper body — the classic cold metallic register, clearest clang |
| High | 80–96 | G5–C7 | Shimmer top — icy ringing, steel sparkle, noise edge |

## Articulations

| Technique | Velocity | Duration | Timbre |
|-----------|----------|----------|--------|
| Sustain | 72 | full | Slow-swelling metallic pad — the default gesture |
| Legato | 68 | full | Seamless voice crossfade — chord changes |
| Swell | 82 | full | Crescendo swell — whole-bar metallic bloom |
| Staccato | 64 | 1/4 | Short pad "clang" — rhythmic metallic stab |
| Marcato | 85 | 0.85 | Attack override — bell-like onset, then ring |
| Drone | 60 | full | Static sustained metallic harmony — cold ambient bed |
| Accent | 88 | 0.9 | Hard entrance — downbeat metallic hit, then ring |
| Clang | 90 | 0.15 | Short metallic stab — percussive, gong-like, rhythmic accent |

## Timbre DNA

- **Harmonic content**: rich harmonic saw source filtered through a resonant
  bandpass at ~2400 Hz; the resonance peak IS the metallic character.
  Inharmonic stretching (2.01×, 3.02×, 4.04×) creates cold clangorous beating.
- **Attack**: 0.40–0.60 s (slow pad swell — the metallic partials bloom
  gradually, unlike a percussive struck-metal sound)
- **Sustain**: full, ringing, cold — the bandpass resonance sustains the
  metallic character indefinitely
- **Release**: 0.4–0.6 s (the metallic ring tails off into the reverb)
- **Vibrato**: not inherent; can be added via modulation (LFO→filter cutoff
  creates a "wobbling metal" effect)
- **Character**: cold, metallic, clangorous, ringing, industrial, icy.
  Distinct from the glassy shimmer of bowed pad (GM92) — metallic is colder,
  more inharmonic, with a harder edge.

## Role in Arrangement

- **Pad/harmony**: slow-moving metallic chord pads — the cold atmospheric bed
  for trance, dark ambient, sci-fi cinematic, industrial
- **Texture**: metallic drone, sustained clangour — the "wall of metal" effect
- **Accent/FX**: short metallic stabs (clang articulation), rhythmic gate
  effects (the classic 90s trance metallic-gate pad)
- **Line-instrument quirk**: metallic pad is inherently a POLYPHONIC voice
  (chords are idiomatic — 3–4 note metallic clusters in the mid register).
  Unlike the monophonic line instruments, the metallic pad is designed for
  stacked harmony. Avoid very low clusters (below C2) — the metallic partials
  turn to mud.

### Pairings
- Trance/techno: metallic pad + synth brass (GM62/63) + lead 1 square (GM80)
- Dark ambient: metallic pad + taiko (GM116) + synth strings (GM50/51)
- Sci-fi cinematic: metallic pad + bowed pad (GM92) + choir pad (GM91) +
  orchestra hit (GM96)

## Synthesis Engines (musicom)

1. **Polysynth** (primary) — subtractive architecture: saw wave + resonant
   bandpass filter at 2400 Hz, Q 2.0. The resonance peak IS the metallic
   character. 3 detuned saw oscillators (5 cents spread) for the chorus width.
   This is the canonical analog metallic-pad model.

2. **Additive** (secondary) — custom inharmonic stretched partial stack
   (1:2.01:3.02:4.04) with moderate detune (±1.0%). The slight stretching
   creates the cold clangorous beating between near-harmonics.

3. **PhaseModSynth** (tertiary) — FM alt with non-integer ratio (1.5) and
   high mod_depth (3.5) for metallic sideband generation. Saw carrier +
   sine modulator.

4. **ModalSynth** — not recommended. The 'bell' preset is too clean (harmonic
   bell tones); the metallic pad is a sustained filtered-saw sound, not an
   impulse-excited resonator.

5. **BowedString** — not applicable (no bow friction in a synth pad).

6. **Karplus-Strong** — not recommended. KS produces plucked-string ring, not
   sustained filtered resonance.

## Production

- **Reverb**: hall 2.5–3.5 s (metallic pad blooms in a large hall; the cold
  character benefits from space without washing out the metallic edge)
- **EQ**: cut 300–400 Hz (metallic low-mid pile-up); boost 2.4–3.5 kHz (the
  metallic peak band — this IS the character); high shelf 8 kHz (icy shimmer)
- **Delay**: dotted 8th for ambient trance contexts; ping-pong delay for
  stereo width
- **Pan**: center for composed stems; ±0.5 L/R spread on wide metallic swells
  (wider than other pads — the metallic pad's cold width is part of its
  identity)

## FluidSynth Behaviour

- **FluidR3_GM.sf2 preset 93** = "Metal Pad" (cosmetic rename, no routing
  impact). Empirical sweep (notes 36–96): audible across the full span with
  strongest character in the mid-upper register (60–84). No gaps or dropouts.
- **TimGM6mb.sf2**: 6 MB fallback. GM93 = "Metal Pad" — thin, buzzy, but
  present. Never hardcode TimGM6mb; always use `discover_soundfont()`.

## Verification

- GM93 renders as `trackXX_Pad_6_metallic.wav` in RenderPipeline stems
  (sanitized from "Pad 6 (metallic)" — strip parens, spaces → underscores)
- Metallic character confirmed: spectral energy peaks in the 2–4 kHz band
  (the bandpass resonance), with cold inharmonic content above 4 kHz
- Chordal voice OK: the pad is designed for 3–4 note harmony in the
  mid register (60–79). Avoid dense clusters below C2.
- Full empirical sweep: notes 36–96 all play (12/12), no gaps