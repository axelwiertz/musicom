---
type: instrument
family: Synth
name: Ferroflux
midi_program: 19
gms: "Church Organ (stand-in)"
range_min: 36
range_max: 96
solo_range: [48, 84]
role: [bass, pad, texture, drone, lead, accent]
synthesis: [west_coast]
---

# Ferroflux — West Coast Wavefolded Bass/Pad

## MIDI / GM

- **Program**: 19 (GM stand-in — Church Organ). The stand-in is used ONLY for
  MIDI export; the actual audio always comes from the West Coast synthesis
  engine (`WestCoastVoice` in `sound/synthesis/west_coast.py`), never FluidSynth.
- **Channel**: melodic channel (0–9). Channel 9 with program 19 would trigger
  the drum-kit map.
- **Stem label**: `Ferroflux` — matches STEM_LABEL, no quirk.

## Range

| Zone | MIDI | Pitches | Register |
|---|---|---|---|
| Full range | 36–96 | C2–C7 | Synthesised compass (engine plays any pitch) |
| Low | 36–47 | C2–B2 | deep sub-bass, wavefolded rumble — roots/drone bottom |
| Mid-low | 48–59 | C3–B3 | bass body — h2/h3 fold dominance, the groove zone |
| Mid | 60–79 | C4–G5 | primary voice — clearest folded harmonics, sweet spot |
| High | 80–96 | G5–C7 | bright wavefolded top, glassy lead accents |

## Articulations

| Technique | Velocity | Duration | Timbre |
|---|---|---|---|
| Sustain | 65–80 | full | default sustained pad — continuous wavefold character |
| Bloom | 62–75 | 1.2× | slow swell — LPG opens gradually, like a vactrol |
| Stab | 85–95 | 0.3× | short percussive stab — fast LPG decay |
| Bass | 72–85 | 0.8× | bass note — tight LPG, focused low end |
| Drone | 55–68 | full | held drone — minimal fold, steady tone |
| Accent | 90–105 | 0.6× | hard accent — aggressive fold + fast attack |
| Ghost | 35–50 | 0.2× | ghost note — low velocity, short, muted |

## Synthesis

**Primary engine**: `WestCoastVoice` (`sound/synthesis/west_coast.py`).

### Signal path

```
Saw oscillator → Serge-style wavefolder (amount 1.5) → vactrol LPG (cutoff 3.5 kHz, decay 0.45)
```

### Spectrum

At C3 (130.81 Hz):
- F0 energy: 9.0% of total — strong fundamental for pitch tracking
- h2: 222% of f0 — the dominant partial, creates the "folded" body
- h3: 185% of f0 — secondary fold peak
- h4: 48% of f0
- Spectral centroid: ~1821 Hz — bright but not harsh
- 4–8 kHz energy: 0.0% — extremely clean, no high-frequency buzz

At G2 (98.0 Hz):
- F0 energy: 6.8%
- h2: 129%, h3: 182%, h4: 59%
- Centroid: 530 Hz — deep bass with fold character

The wavefolder at amount 1.5 folds the saw waveform at a moderate depth,
creating a spectrum where the 2nd and 3rd harmonics dominate. This produces
the instrument's signature: a warm, round fundamental with a complex,
slightly "buzzy" overtone structure — like a Buchla oscillator through a
vactrol module. The lowpass gate (LPG) gives each note a natural exponential
decay, the hallmark of West Coast synthesis.

### Articulation mapping

Articulations modify the engine parameters:
- `stab`/`accent`: higher wavefolder amount (2.0), faster LPG decay (0.7)
- `bass`: lower cutoff (2500 Hz), moderate decay (0.5)
- `bloom`: lower wavefolder (1.2), slower decay (0.3)
- `drone`: lowest wavefolder (1.0), lowest cutoff (2000 Hz), slowest decay (0.25)

## Production

| Parameter | Value | Notes |
|---|---|---|
| Reverb tail | 2.6 s | Medium hall — folded shimmer blooms in space |
| EQ body | 250 Hz / −2.5 dB | Peaking cut — reduce low-mid pile-up |
| EQ presence | 2800 Hz / +2.5 dB | Peaking boost — folded-harmonic presence |
| EQ air | 7000 Hz / +1.5 dB | High shelf — air for the folded top |
| Pan | 0.0 | Centre |

## Writing quirks

1. **Not a bass for sub-only lines** — the wavefolder creates strong h2/h3
   energy, so the Ferroflux reads as a "bright bass" or "folded pad", not a
   pure sub-bass. Pair with a real sub-bass (electric bass / synth bass 1)
   for deep low-end.
2. **Sustain is not a piano hold** — the LPG decay means the tone naturally
   fades. Re-articulate long chords every 2–4 bars for continuous presence.
3. **Wavefolder character changes with pitch** — at low notes (36–47) the
   fold is warm and round; at high notes (80+) the fold becomes glassy and
   metallic. This is the instrument's expressive strength.
4. **Monophonic per voice** — the engine is monophonic; use multiple tracks
   or unison for chords. Dense harmony may intermodulate through the
   wavefolder.
5. **No unison doubling** with another melodic patch on the same pitches
   (2026-09-01 comb-filter rule) — the wavefolded spectrum beats audibly
   against any pure harmonic source. Octaves or zone-splitting are fine.