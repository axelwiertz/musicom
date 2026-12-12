---
type: instrument
family: Synth
name: Pad 8 (sweep)
midi_program: 95
gms: "Pad 8 (sweep)"
range_min: 36
range_max: 96
solo_range: [55, 84]
role: [pad, harmony, texture, drone, accent, fx, tension]
synthesis: [polysynth, phase_mod, additive]
---

# Pad 8 (sweep) (GM95)

## MIDI / GM

- **Program**: 95 (GM1 "Pad 8 (sweep)" — the classic FILTER-SWEEP SYNTH PAD:
  a saw/triangle oscillator stack with an envelope-controlled low-pass filter
  that opens (or closes) over time, creating a characteristic "sweeping"
  motion. The sound of the Roland Jupiter-8/Juno-60 "pad with filter env"
  presets, the Oberheim OB-X "Sweep Pad", and the Prophet-5 filter-sweep
  patches that defined 80s cinematic pads (Blade Runner, Terminator, John
  Carpenter scores). The "sweep" in the name IS the filter envelope — no
  other GM pad has a dedicated filter-sweep envelope as its primary identity).
- **Enum note**: `MidiInstrument` exposes only 10 instruments; 95 is NOT one of
  them. Use the raw GM number. The registry is the full KB.
- **Channel**: melodic channel (0–9). Channel 9 with program 95 would trigger
  the drum-kit map and the program-0 fallback label `Acoustic_Grand_Piano`
  (ch9 quirk — see timpani lesson).
- **FluidSynth**: `discover_soundfont()` → FluidR3_GM.sf2 preset 95 =
  **"Sweep Pad"** (verified from phdr — FluidR3 renames the GM "Pad 8 (sweep)"
  patch to "Sweep Pad"; cosmetic only, **no routing impact**). RenderPipeline
  stem label: GM_PROGRAMS[95] = "Pad 8 (sweep)" → sanitized
  `trackXX_Pad_8_sweep.wav` — matches STEM_LABEL "Pad_8_sweep", **no quirk**
  (parens are the only wrinkle: strip them, spaces → underscores).

## Range

| Zone | MIDI | Pitches | Register |
|------|------|---------|----------|
| Full range | 36–96 | C2–C7 | GM pad patch span (plays the whole keyboard; idiomatic writing band) |
| Low | 36–55 | C2–G3 | Dark sweep bottom — filter closed = warm sub rumble |
| Mid-low | 56–67 | G3–G4 | Lower body — sweep starts closed and opens through the mid body |
| Mid-high | 68–79 | G4–G5 | Upper body — the classic sweep register: filter opens to full brightness |
| High | 80–96 | G5–C7 | Shimmer top — thin sparkle, noise edge when filter is fully open |

## Articulations

| Technique | Velocity | Duration | Timbre |
|-----------|----------|----------|--------|
| Sweep | 74 | 1.0× | THE signature — slow filter open over the note duration; the default gesture |
| Sustain | 72 | 1.0× | Held chord with moderate filter envelope — the pad bed with gentle motion |
| Legato | 70 | 1.0× | Seamless voice crossfade — chord changes, filter retriggers per voice |
| Swell | 82 | 1.2× | Long crescendo with deep filter sweep — cinematic whole-bar bloom |
| Staccato | 64 | 0.25× | Short gate — filter barely opens, percussive muted stab |
| Marcato | 85 | 0.85× | Accented entrance — filter snaps open fast, then closes |
| Drone | 60 | 1.0× | Static held harmony — minimal filter motion, ambient bed |
| Accent | 88 | 0.8× | Hard entrance — filter opens fast and stays open |
| Rise | 76 | 1.3× | Extra-long slow filter open — the cinematic tension rise (the Blade Runner / Terminator sweep) |

## Timbre DNA

- **Harmonic content**: sawtooth/triangle stack with narrow detune (±2–4 cents),
  rich odd/even harmonics rolled off by the low-pass filter. The filter SWEEP
  is the defining motion — the sound starts warm/dark (filter closed) and
  opens to bright/full (filter open). The resonance peak (~3.2 kHz) creates
  a characteristic "whoosh" as it crosses the upper partials.
- **Attack**: 10–30 ms for the VCA (fast — the amp is always ready), but the
  FILTER envelope attack (0.2–0.5 s) creates the perceived slow rise. The
  filter attack time IS the primary expressive parameter.
- **Sustain**: indefinite while held (synthesizer — no physical decay); the
  filter envelope settles at a partially-open sustain level (0.45 of full),
  then the sound holds with a warm, slightly dark character.
- **Release**: 0.4–0.6 s for VCA; the filter closes during release (envelope
  release 0.6 s) for a smooth tail-off.
- **Vibrato**: not inherent (unlike halo pad's detune shimmer); sweep pad
  motion IS the filter envelope. LFO vibrato can be added for warmth but
  is not part of the core patch identity.
- **Character**: warm, evolving, cinematic, sweeping, tense, spacious. The
  sound of a slow filter opening over a held chord — the defining pad
  gesture of 80s sci-fi and cinematic synth music.

### GM95 vs GM88 (Pad 1 new-age) vs GM89 (Pad 2 warm) vs GM94 (Pad 7 halo)

| Attribute | GM88 Pad 1 new-age | GM89 Pad 2 warm | GM94 Pad 7 halo | GM95 Pad 8 sweep |
|-----------|-------------------|-----------------|-----------------|-------------------|
| Core | digital glass | round analog | bright shimmer | filter motion |
| Osc stack | sine/digital | triangle/saw | saw/triangle | saw/triangle |
| Filter | static | static | static | **envelope-swept** |
| Character | cold, glassy | warm, round | ethereal, bright | evolving, tense |
| Motion | none | none | detune shimmer | **filter sweep** |
| Best for | new-age, ambient | ballads, beds | cinematic, sci-fi | tension, risers, drama |

## Role in Arrangement

- **Pad/harmony**: slow-moving filter-sweep chord pads — the evolving
  cinematic bed for tension, drama, and build sections
- **Texture**: rising filter sweeps as FX elements (the "riser" pad);
  the filter envelope creates a natural crescendo feel
- **Accent/FX**: marcato filter-snaps, short sweep stabs, tension rises
- **Tension**: the sweep pad's primary role is building tension — a slow
  filter open over 2-4 bars creates the classic "something is coming" cue
- **Line-instrument quirk**: sweep pad is inherently a POLYPHONIC voice
  (chords are idiomatic — 3–4 note clusters in the mid register). The
  filter envelope applies per-voice or globally depending on the synth;
  composition jobs keep chord voicings in the mid register (55–79) for
  maximum sweep articulation. Avoid very low clusters (below C2) — the
  filter sweep is inaudible in the sub-bass mud.

### Pairings
- Cinematic tension: sweep pad + timpani (GM47) + tremolo strings (GM44)
- Sci-fi: sweep pad + halo pad (GM94) + bowed pad (GM92) + orchestra hit (GM55)
- 80s action: sweep pad + brass section (GM61) + synth brass 1 (GM62)
- Ambient riser: sweep pad + warm pad (GM89) + synth strings (GM50/51)

## Synthesis Engines (musicom)

1. **Polysynth** (`sound/synthesis/polysynth.py`, PolyVoice) — **primary**.
   The polyBLEP subtractive architecture IS the exact analog-pad model: saw/
   triangle osc stack (2 saws + triangle, narrow detune ±4c), 24dB low-pass
   VCF with envelope modulation (filter_env_amount 0.70 — the sweep depth IS
   the identity), filter ADSR (attack 0.30 / decay 0.80 / sustain 0.45 /
   release 0.60), VCA ADSR (attack 0.015 / sustain 0.90 / release 0.50),
   2 unison voices. The filter envelope parameters ARE the instrument.

2. **PhaseModSynth** (`sound/synthesis/phase_mod.py`) — FM alt with saw
   carrier + sine modulator, ratio 1.0, mod_depth 2.8 (between synth_brass_2
   2.5 and bowed_pad 2.0) for a warm PM-sweep character (FM_DEFAULTS).

3. **Additive** (`sound/synthesis/additive.py`) — harmonic-stack fallback
   with sweep-like partial rolloff: weights [1.0, 0.75, 0.55, 0.38, 0.25,
   0.15, 0.08, 0.04] (ADDITIVE_DEFAULTS). Cannot do true filter sweep but
   provides a warm evolving bed via per-partial amplitude envelopes.

## Production

- **Reverb**: hall 2.8–3.2 s — REVERB_TAIL 3.0 s; between synth_pad 3.2
  and halo 3.2: the sweep pad blooms in a hall but needs the filter motion
  to be clear (too much reverb smears the sweep articulation)
- **EQ**: cut ~300 Hz (saw stack + sub crowd the low-mid); boost ~3.2 kHz
  presence (the SWEEP peak — the filter resonance creates the characteristic
  "whoosh" as it crosses the upper partials); gentle 8.5 kHz air shelf
  for when the filter is fully open (less than halo's 9k +2.0 — sweep pad
  is warmer)
- **Pan**: center for composed stems; ±0.35 L/R spread on wide sweep
  doubles (the filter sweep is mono — width comes from detune, not stereo
  panning)
- **Layering**: idiomatic doubling is a unison with warm pad (GM89) for
  the "static + motion" hybrid (GM89 holds the bed, GM95 adds the filter
  movement). NEVER a second melodic patch on the same pitches without
  octave displacement (comb-filtering — the 2026-09-01 lesson).

## FluidSynth Behaviour

- **FluidR3_GM.sf2 preset 95** = "Sweep Pad" (cosmetic rename, no routing
  impact). Empirical sweep expectation: notes 36–96 all audible, strongest
  character in the mid-upper register (60–84). No gaps or dropouts.
- **TimGM6mb.sf2**: 6 MB fallback. GM95 = "Sweep Pad" — thin but present.
  Never hardcode TimGM6mb; always use `discover_soundfont()`.

## Verification

- GM95 → stem `trackXX_Pad_8_sweep.wav` (GM_PROGRAMS[95] = "Pad 8 (sweep)",
  FluidR3 preset 95 = "Sweep Pad" — cosmetic SF2 rename, no routing quirk)
- `by_name('pad 8 sweep')` → Pad 8 (sweep), `by_program(95)` → Pad 8 (sweep),
  `by_program(94)` → Pad 7 (halo) (distinct sibling), `in_sweet_spot(67)` = True,
  `in_sweet_spot(24)` = False
- Expected pitch sweep: preset 95 audible across full keyboard, no gaps
- Buzz check: solo pad chord passes the 4–8 kHz spectral gate
- Zero-drift: pad chord ends flush at BAR (terminal landmark)
- Engine smoke: polysynth saw-stack sweep note renders (peak > 0, sustain
  holds); filter envelope parameters verified

## Stem label / quirks

- GM_PROGRAMS[95] = "Pad 8 (sweep)" → sanitized stem `Pad_8_sweep`
  (space → underscore, parens stripped) — matches STEM_LABEL, **no routing quirk**
- FluidR3 preset 95 = "Sweep Pad" (cosmetic rename — no routing impact)
- Enum `MidiInstrument` has NO pad-8 constant — use raw GM 95;
  the registry is the full KB
- Channel quirk: melodic channel (0–9) — channel 9 triggers the drum map
- FluidR3 sweep-pad is a full-keyboard patch — never clips; the filter
  sweep speaks best when notes are ≥ 0.5 bar so the filter envelope has
  time to open
