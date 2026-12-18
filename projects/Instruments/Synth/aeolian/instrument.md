---
type: instrument
family: Synth
name: Aeolian
midi_program: 101
gms: "FX 1 (rain) — stand-in only; real audio from noise_resonator engine"
range_min: 48
range_max: 96
solo_range: "60–84 (C4–C6)"
role: "pad, texture, ethereal lead, accent"
synthesis: "noise_resonator (NoiseResonatorVoice)"
engine: "noise_resonator"
stand_in_program: 101
stand_in_name: "FX 1 (rain)"
---

# Aeolian — Wind Harp (Noise-Excited Resonator Instrument)

## MIDI / GM

| Field | Value |
|---|---|
| GM Program | 101 (FX 1 [rain] — stand-in) |
| GM Name | Aeolian |
| Stem Label | Aeolian |
| MIDI Channel | melodic (0–9) — channel 9 triggers the drum-kit map |

## Range

| Zone | MIDI | Note | Character |
|---|---|---|---|
| Low | 48–60 | C3–C4 | Dark, breathy, windy |
| Mid (sweet spot) | 60–84 | C4–C6 | Singing ethereal tone — the sweet spot |
| High | 79–96 | G5–C7 | Thin, airy, shimmering top |

## Articulations

| Name | Description | Params |
|---|---|---|
| wind | Smooth breathy wind — default aeolian tone | noise=white, res0=0.3, res1=0.5, cutoff=2000, q=1.2 |
| gust | Metallic gust — wind through metal strings | noise=metallic, res0=0.5, res1=0.7, cutoff=3500, q=2.0 |
| hollow | Dark hollow wind — low, rumbling | noise=brown, res0=0.2, res1=0.3, cutoff=1500, q=0.8 |
| bright | Bright shimmering wind — high ethereal | noise=blue, res0=0.4, res1=0.6, cutoff=5000, q=1.0 |
| pulse | Pulsing wind — AM-burst through strings | noise=frying, res0=0.3, res1=0.5, cutoff=2800, q=1.5 |

## Synthesis

### Engine: `noise_resonator` (`sound/synthesis/noise_resonator.py`)

The aeolian harp is modelled as noise-through-resonance:

1. **Noise source** — the "wind". 8 families available: white, pink, brown,
   blue, metallic (bandpassed ~3 kHz), frying (AM-burst), rainforest (blips),
   grain (sparse bursts).
2. **Two parallel resonators** — the "strings":
   - **Resonator 0** (VA oscillator): a detuned saw/square oscillator pair
     that tracks the note pitch. Acts as the string's fundamental + harmonic
     edge.
   - **Resonator 1** (harmonic stack): N partials with 1/n^rolloff rolloff.
     Acts as the string's body resonance.
3. **Bandpass filter** — shapes the wind's tonal character.
4. **Soft clipper** — gentle drive for tube-like warmth.

### Default parameters

```python
AEOLIAN_DEFAULTS = {
    "noise_kind": "metallic",       # wind through metal strings
    "res0_mode": "va",              # VA oscillator (string fundamental)
    "res0_param": 0.3,             # saw-ish, slight detune
    "res0_offset": 0.0,            # at pitch
    "res1_mode": "harmonic",        # harmonic stack (string body)
    "res1_param": 0.6,             # 8 partials, moderate rolloff
    "res1_offset": 0.0,            # at pitch
    "filter_mode": "bp",           # bandpass
    "cutoff": 2500.0,              # Hz — the wind's tonal centre
    "q": 1.5,                      # moderate resonance
    "drive": 0.3,                  # gentle soft-clip
    "expression": 0.8,             # wind intensity
}
```

## Production

| Parameter | Value |
|---|---|
| Reverb Tail | 2.8 s |
| EQ Body | 350 Hz / −2.0 dB |
| EQ Presence | 2800 Hz / +2.5 dB |
| EQ Air | 8000 Hz / +2.0 dB |
| Pan | 0.0 (centre) |

## Registration

Registered in `instrument_registry.py` as `AEOLIAN` convenience constant.
- `by_name("aeolian")` → Aeolian
- `by_program(101)` → Aeolian
- `in_sweet_spot(72)` = True
- `in_sweet_spot(30)` = False

## Quirks

1. **No FluidSynth patch**: GM101 has no FluidSynth preset that sounds like
   this instrument. The audio ALWAYS comes from the `noise_resonator` engine.
   Composition jobs must route through the synthesis pipeline, not FluidSynth.

2. **Wind character is noise-dependent**: the `noise_kind` parameter
   drastically changes the instrument's character — metallic for edgy wind,
   white for smooth, brown for dark, blue for bright. Choose per track.

3. **Monophonic line instrument**: noise-through-resonance produces a single
   pitch per voice. Dense chords muddy due to the noise source exciting
   multiple pitches simultaneously.

4. **Slow attack is inherent**: the wind takes time to excite the strings.
   Short staccato notes (< 0.2 s) may not fully develop. Use ≥ 0.3 s for
   sustained ethereal tones.

5. **No unison doubling**: never unison-double with another melodic patch on
   the same pitches (2026-09-01 comb-filter rule). Octaves or different zones
   are fine.

## References

- Aeolian harp: a stringed instrument played by the wind, known since
  antiquity (Aeolus, Greek god of winds). The wind passes over strings,
  creating vortex shedding that excites the string's natural frequencies.
- Expressive E Noisy: the noise-through-resonance synthesis paradigm this
  engine replicates (Sound On Sound, November 2026).
