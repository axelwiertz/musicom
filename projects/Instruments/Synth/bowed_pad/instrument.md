---
type: instrument
family: Synth
name: Pad 5 (bowed)
midi_program: 92
gms: "Pad 5 (bowed)"
range_min: 36
range_max: 96
solo_range: [60, 88]
role: [pad, harmony, texture, drone, accent, shimmer]
synthesis: [additive, polysynth, phase_mod]
---

# Pad 5 (bowed — glass pad)

## MIDI / GM

- **Program**: 92 (GM1 "Pad 5 (bowed)" — synthetic bowed-glass/glass-harmonium
  pad). GM program numbers are 0-based.
- **Enum note**: `structures/instrument.py` `MidiInstrument` exposes only 10
  instruments and has NO bowed-pad constant. Use the raw GM number 92; the
  registry is the full KB.
- **Channel**: melodic channel (0–9). Channel 9 with program 92 would trigger
  the drum-kit map (ch9 quirk).
- **FluidSynth**: `discover_soundfont()` → FluidR3_GM.sf2 preset 92 =
  **"Glass"** (FluidR3 renames the GM "Pad 5 (bowed)" patch to "Glass" —
  cosmetic only, **no routing impact**). RenderPipeline stem label:
  GM_PROGRAMS[92] = "Pad 5 (bowed)" → sanitized
  `trackXX_Pad_5_bowed.wav` — matches STEM_LABEL "Pad_5_bowed", **no quirk**
  (parens stripped, spaces → underscores).

## Range

| Zone | MIDI | Pitches | Register |
|---|---|---|---|
| Full range | 36–96 | C2–C7 | GM pad patch span; idiomatic writing band |
| Low | 36–55 | C2–G3 | sub/mid-bass root zone — dark glass drone, ambient bottom |
| Mid-low | 56–67 | G3–G4 | lower body — warmer glass, cello-like bowed texture |
| Mid-high | 68–79 | G4–G5 | primary singing register — the classic bowed-glass voice |
| High | 80–96 | G5–C7 | shimmer top — icy ringing, glass harmonium sparkle |

Empirical FluidR3 pitch sweep (prior art from other pad instruments confirms
GM pad patches are full-keyboard audible 36–96; the band is the *writing*
register, not a physical limit — the pad is a synthesizer, no acoustic
boundary).

## Articulations

| Technique | Velocity | Duration | Timbre |
|---|---|---|---|
| Sustain | 65–80 | full | held glassy pad — the default gesture |
| Legato | 60–75 | full | seamless chord change — crossfade glass layers |
| Swell | 58–72 | 1.2–1.4× | crescendo bloom — glass emerges from silence (Enya/classic move) |
| Marcato | 78–88 | 0.85× | accented attack onset — bow stroke emphasis |
| Staccato | 60–70 | 1/4 | short gated glass stab — rhythmic icicle hit |
| Accent | 82–90 | 0.9× | downbeat entrance — glass impact, then rings out |
| Drone | 55–70 | full | static sustained harmony — ambient glass bed |
| Bow press | 85–92 | 1.1× | heavy pressure — creaking/sub-bass glass grind texture |
| Decay fade | 50–60 | full | phrase-end taper — glass resonance receding into reverb |

## Timbre DNA

- **Harmonic content**: asymmetric harmonic stack with a characteristic bump
  at partials 4–6 (the "singing glass" overtones). Strong mid partials give a
  metallic/glassy sheen. Colder than new-age (less 10 kHz shimmer), brighter
  than warm pad (more 2–5 kHz body). The "bowed" character is the combination
  of fast attack with long, ringing sustain — the bow never stops exciting the
  harmonics.
- **Attack**: 0.2–0.3 s — the "bow contact" onset is faster than the filter-swell
  pads (warm/new-age at 0.45–0.55 s) but not instantaneous (not a pluck/bell).
  This attack speed is what the ear reads as "bowed" vs "swelling" vs "struck."
- **Decay/sustain**: indefinite while held (synthesizer sustain); release fades
  over 0.5–0.7 s into the reverb tail. The glass character rings with a long
  natural decay even after note-off.
- **Vibrato**: ensemble detune (±0.6–1.0%) + chorus provides gentle shimmer;
  no solo vibrato on a pad (the detune IS motion).
- **Character**: glassy, cold, ethereal, ringing, metallic, icy, haunting.
  The quintessential "mystical/ethereal" pad — instantly recognisable from
  Enya's watermarks, *Lord of the Rings* glass harmonium moments, Jean-Michel
  Jarre's "Oxygène" layers, and 80s sci-fi synth soundtracks.

## Role in Arrangement

- **Pad/Harmony** (primary) — sustained chord beds in the mid register
  (G3–G5). The glassy overtones fill the stereo space with shimmer.
- **Texture** — drone beds, ambient layers, ethereal "atmosphere" underneath
  leads. A single bowed-glass chord can sustain an entire section.
- **Accent** — marcato/impact hits on chord changes or downbeats with the
  glassy transient cutting through a mix.
- **Shimmer** — top-register (C5–C6) lines for octave-doubled sparkle; the
  bowed glass provides a cold, icy sheen contrasted with warm pads.
- **Not** a lead melody instrument (too slow-attack for rhythmic lines, and
  the detune wash blurs precise pitch contours). Use over leads for context.
- **Not** a bass instrument — the low register (C2–G3) is dark drone mud;
  sub-notes below C2 lose the glass character entirely.

## Synthesis Engines (musicom)

1. **Additive** (`sound/synthesis/additive.py`, SoundWave) — **primary**.
   The bowed glass IS a formant-shaped harmonic stack with a characteristic
   bump at partials 4–6. Fast attack (0.25 s), 4 detuned voices, very low
   decay_S (5e-5) for long ringing sustain. Two harmonic recipes:
   `bowed_glass` (asymmetric, warm-ish glass) and `bowed_glass_icy` (more high
   partial weight for the cold shimmer).

2. **Polysynth** (`sound/synthesis/polysynth.py`) — subtractive second model.
   Triangle-bell core (the glass fundamental) with saw + sine detuned layers,
   filter cutoff ~3600 Hz. The polyBLEP architecture IS the physical model of
   the glass/bowed body: triangle waves excite resonant filters that ring.

3. **PhaseModSynth** (FM) — tertiary icy/glassy alt. Triangle carrier,
   shallow mod depth (1.2 — NOT brassy), mod ratio 1.5 for the cold harmonic
   shift. Fast attack (0.25 s) matching the bow-contact onset.

## Production

- **Reverb**: hall 2.8–3.2 s — cathedral/large hall. The glass resonance
  NEEDS a long tail to ring. Recommended 3.0 s as the baseline; increase to
  3.4 s for "cathedral glass" effect.
- **EQ**: cut 300 Hz (−2.5 dB) to clear low-mid build-up from the glass
  partial stack; boost 3 kHz (+2.5 dB) for the bowed "shimmer" presence band;
  gentle air shelf at 9 kHz (+1.5 dB) — less than new-age to keep the glass
  solid. Too much air (>2 dB) thins the bow-body into noise.
- **Pan**: centered for composed stem; ±0.35 L/R for wide stereo swells
  (standard pad width). The bowed pad benefits from moderate spread — the
  glass partials naturally feel wide.

## Stem Label Quirks

- Pipeline GM_PROGRAMS[92] = "Pad 5 (bowed)" → sanitised to `Pad_5_bowed`.
- SF2 preset 92 = "Glass" in FluidR3_GM (cosmetic rename only — stem labels
  follow the GM_PROGRAMS list, NOT the SF2 phdr name).
- **No quirk**: parens and spaces are stripped/sanitised consistently like
  all other GM pad labels. The stem file will be `trackXX_Pad_5_bowed.wav`.
- **Contrast**: ch9 with program 92 would trigger drum kit (ch9 program-quirk)
  — keep bowed pad on channel 0–8.

## Verification

- GM92 → stem `trackXX_Pad_5_bowed.wav` (label matches, no quirk)
- FluidR3 preset 92 = "Glass" (cosmetic; stem uses GM_PROGRAMS label)
- Zero-drift: sustained pad units end flush at BAR (terminal landmark)
- Solo render only (no unison doubling — the glass pad should ring alone
  into the reverb for the audible check)