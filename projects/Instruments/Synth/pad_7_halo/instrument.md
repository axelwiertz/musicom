---
type: instrument
family: Synth
name: Pad 7 (halo)
midi_program: 94
gms: "Pad 7 (halo)"
range_min: 36
range_max: 96
solo_range: [60, 88]
role: [pad, harmony, texture, drone, accent, fx]
synthesis: [additive, phase_mod, polysynth]
---

# Pad 7 (halo)

## MIDI / GM

- **Program**: 94 (GM1 "Pad 7 (halo)" — the classic bright ethereal synth pad:
  detuned oscillator stack with a characteristic shimmer/chorus and a subtle
  pitch-glide halo effect. The Roland D-50 "Halo" preset lineage, used in
  80s/90s ambient, new-age (Enya watermark pad), cinematic sci-fi textures,
  and Vangelis-style cosmic pads).
- **Enum note**: `MidiInstrument` exposes only 10 instruments; 94 is NOT one of
  them. Use the raw GM number. The registry is the full KB.
- **Channel**: melodic channel (0–9). Channel 9 with program 94 would trigger
  the drum-kit map and the program-0 fallback label `Acoustic_Grand_Piano`
  (ch9 quirk — see timpani lesson).
- **FluidSynth**: `discover_soundfont()` → FluidR3_GM.sf2 preset 94 =
  **"Halo Pad"** (verified from phdr — FluidR3 renames the GM "Pad 7 (halo)"
  patch to "Halo Pad"; cosmetic only, **no routing impact**). RenderPipeline
  stem label: GM_PROGRAMS[94] = "Pad 7 (halo)" → sanitized
  `trackXX_Pad_7_halo.wav` — matches STEM_LABEL "Pad_7_halo", **no quirk**
  (parens are the only wrinkle: strip them, spaces → underscores).

## Range

| Zone | MIDI | Pitches | Register |
|------|------|---------|----------|
| Full range | 36–96 | C2–C7 | GM pad patch span (plays the whole keyboard; idiomatic band) |
| Low | 36–55 | C2–G3 | Dark halo drone bottom — ethereal sub, atmospheric foundation |
| Mid-low | 56–67 | G3–G4 | Lower body — warm halo shimmer, the "body" of the pad |
| Mid-high | 68–79 | G4–G5 | Upper body — the classic halo register, brightest shimmer |
| High | 80–96 | G5–C7 | Shimmer top — celestial sparkle, glassy air, noise edge |

## Articulations

| Technique | Velocity | Duration | Timbre |
|-----------|----------|----------|--------|
| Sustain | 72 | full | Slow-swelling ethereal pad — the default gesture |
| Legato | 68 | full | Seamless voice crossfade — chord changes, halo glow |
| Swell | 82 | full | Crescendo swell — whole-bar celestial bloom |
| Staccato | 64 | 1/4 | Short halo "blip" — rhythmic shimmer stab |
| Marcato | 85 | 0.85 | Attack override — bell-like onset, then halo bloom |
| Drone | 60 | full | Static sustained ethereal harmony — ambient celestial bed |
| Accent | 88 | 0.9 | Hard entrance — downbeat halo hit, then shimmer |
| Halo | 78 | 1.15 | Extra-long swell with slow pitch drift — the signature halo gesture |

## Timbre DNA

- **Harmonic content**: bright detuned harmonic stack with strong partials up
  to the 8th harmonic; the "halo" character comes from wide detune (±2–3 cents
  per voice) creating a shimmering chorused bloom. Softer and more ethereal
  than the cold metallic pad (GM93) — the halo is bright but rounded, with a
  glassy/pure character rather than clangorous/inharmonic.
- **Attack**: 0.35–0.60 s (faster than synth_pad 0.55 — the halo has a
  slightly quicker onset than the new-age pad, but still a slow bloom)
- **Sustain**: full, shimmering, ethereal — the detuned partials create a
  gentle beating that IS the halo motion
- **Release**: 0.5–0.7 s (the halo shimmer tails off gradually into reverb)
- **Vibrato**: ensemble detune (±0.8–1.5%) creates the halo shimmer — NOT
  solo vibrato; the chorus width IS the halo's motion
- **Character**: bright, ethereal, shimmering, celestial, glassy, spacious.
  Distinct from the cold metallic of pad_6 (GM93) — halo is warm-bright, not
  cold-clangorous. Distinct from the new-age pad (GM88) — halo has wider
  detune, brighter top, and the characteristic "pitch shimmer" effect.

## Role in Arrangement

- **Pad/harmony**: slow-moving ethereal chord pads — the bright celestial
  atmospheric bed for ambient, new-age, cinematic, sci-fi
- **Texture**: shimmering drone, celestial wash — the "halo glow" effect
- **Accent/FX**: short shimmer stabs (staccato articulation), marcato entrances
- **Line-instrument quirk**: halo pad is inherently a POLYPHONIC voice
  (chords are idiomatic — 3–5 note ethereal clusters in the mid register).
  Unlike the monophonic line instruments, the halo pad is designed for
  stacked harmony. Avoid very low clusters (below C2) — the shimmer turns
  to mud.

### Pairings
- Ambient/new-age: halo pad + warm pad (GM89) + synth strings (GM50/51)
- Cinematic sci-fi: halo pad + bowed pad (GM92) + choir pad (GM91) + pad_6 metallic (GM93)
- Vangelis cosmos: halo pad + brass section (GM61) + lead 2 sawtooth (GM81)
- Trance: halo pad + lead 1 square (GM80) + synth brass (GM62/63)

## Synthesis Engines (musicom)

1. **Additive** (primary) — bright detuned harmonic stack with wide chorus.
   The halo IS a harmonic stack (1:2:3:4:5:6:7:8) with stronger upper partials
   than warm_pad for the bright ethereal shimmer, and wider detune (±0.015 =
   1.5%) than any other pad for the halo chorus. This is the canonical
   digital-halo model (D-50/JD-800 lineage).

2. **PhaseModSynth** (secondary) — FM alt with saw carrier + sine modulator,
   ratio 1.0, mod_depth 2.2 (between warm_pad 1.5 and bowed_pad 2.0) for a
   warm ethereal tone with subtle PM shimmer.

3. **Polysynth** (tertiary) — subtractive alt: saw/triangle stack through a
   lowpass filter at ~2000 Hz (between warm_pad 1400 and bowed_pad 2000),
   resonance 0.6 for the bright halo shimmer without the cold clangour of
   metallic pad.

4. **ModalSynth** — not recommended. The 'bell' preset is too percussive
   (impulse-excited); the halo pad is a sustained evolving pad.

5. **Karplus-Strong** — not applicable (no plucked string in a synth pad).

## Production

- **Reverb**: hall 3.0–3.5 s (halo pad blooms in a large hall; the ethereal
  shimmer needs space to unfold — between synth_pad 3.2 and warm_pad 3.0)
- **EQ**: cut 350–450 Hz (halo low-mid pile-up); boost 3.0–4.0 kHz (the
  shimmer presence band — brighter than warm_pad's 2.4 kHz, less metallic
  than pad_6's 3.2 kHz); high shelf 8.5–9.5 kHz (celestial air)
- **Delay**: stereo ping-pong 8th note for ambient contexts; the halo
  shimmer doubles naturally with delay
- **Pan**: center for composed stems; ±0.4 L/R spread on wide halo swells
  (same as synth_pad — the halo's stereo chorus creates its own width)

## FluidSynth Behaviour

- **FluidR3_GM.sf2 preset 94** = "Halo Pad" (cosmetic rename, no routing
  impact). Empirical sweep (notes 36–96): audible across the full span with
  strongest character in the mid-upper register (60–84). No gaps or dropouts.
- **TimGM6mb.sf2**: 6 MB fallback. GM94 = "Halo Pad" — thin but present.
  Never hardcode TimGM6mb; always use `discover_soundfont()`.

## Verification

- GM94 renders as `trackXX_Pad_7_halo.wav` in RenderPipeline stems
  (sanitized from "Pad 7 (halo)" — strip parens, spaces → underscores)
- Halo character confirmed: spectral energy peaks in the 2–4 kHz band
  (the shimmer presence), with bright ethereal content above 4 kHz
- Chordal voice OK: the pad is designed for 3–4 note harmony in the
  mid register (60–79). Avoid dense clusters below C2.
- Full empirical sweep: notes 36–96 all play (12/12), no gaps