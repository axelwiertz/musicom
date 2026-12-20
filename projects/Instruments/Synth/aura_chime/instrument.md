---
type: instrument
family: Synth
name: Aura Chime
midi_program: 103
gms: false
range_min: 48
range_max: 96
solo_range: 60-84
role: pad, texture, drone, atmosphere, shimmer
synthesis: noise_resonator (NoiseResonatorVoice — noise-excited VA resonators)
---

# Aura Chime — Crystalline Shimmer Pad

## MIDI / GM

| Field | Value |
|---|---|
| GM Program | 103 (stand-in — free GM FX slot) |
| GM Name | Aura Chime |
| Stem Label | `Aura_Chime` |
| GM SoundFont | N/A — this is a synthesis-only instrument. Program 103 is a stand-in for MIDI export only. |
| Is GM instrument | No — novel timbre invented by synthesis |

## Range

| Register | MIDI | Note | Character |
|---|---|---|---|
| Low | 48–59 | C3–B3 | Dark, rumbling, more noise-like |
| Mid (sweet spot) | 64–79 | E4–G5 | The "singing" register — clearest crystalline pitch, richest shimmer |
| High | 80–96 | G#5–C7 | Glassy shimmer, thinner texture |
| Solo range | 60–84 | C4–C6 | The idiomatic pad band |
| Full range | 48–96 | C3–C7 | Wide pad compass |

## Articulations

| Name | Parameters | Description |
|---|---|---|
| shimmer | white noise, ±0.3 semitone detune, 4 kHz LP, drive 0.20 | Default crystalline shimmer |
| bright | white noise, ±0.15 semitone, 6 kHz LP, drive 0.30 | Brighter, less detune |
| dark | pink noise, ±0.5 semitone, 2.5 kHz LP, drive 0.15 | Darker, more detune |
| evolving | white noise, ±0.8 semitone, 3.5 kHz LP, drive 0.25 | Wide detune — slow phase evolution |
| breathy | white noise, ±0.2 semitone, 3 kHz LP, drive 0.10 | More noise character |
| glass | metallic noise, ±0.1 semitone, 5 kHz LP, drive 0.15 | Metallic noise for glassy edge |

## Synthesis

**Engine:** `NoiseResonatorVoice` from `sound/synthesis/noise_resonator.py`

**Architecture:** White noise → 3× VA (sawtooth) resonators with ±0.3 semitone detuning → 12 dB/oct lowpass filter at 4 kHz → soft clipper (drive 0.20)

**Design rationale (source-filter theory):**
- **Source:** White noise provides broadband excitation across the full spectrum. Unlike a pitched oscillator, noise has no inherent periodicity — the periodicity comes entirely from the resonators, creating a unique "breathing" texture where the pitch is always slightly veiled by the noise floor.
- **Filter:** Three VA sawtooth oscillators, each tuned to the note frequency with ±0.3 semitone detuning. The sawtooth wave provides a rich harmonic series (all integer partials). The detuning creates a thick chorus effect — the beating between the three oscillators produces the characteristic "shimmer."
- **Resonance:** The lowpass filter at 4 kHz with Q=0.707 (Butterworth) provides a gentle rolloff, taming the high-end noise while preserving the crystalline character in the 2–4 kHz presence band.

**Why noise + resonator instead of a conventional subtractive synth?**
The noise excitation means there is no oscillator reset transient — the sound emerges from the noise floor, creating an organic "breathing" attack rather than a sharp transient. This is the key identity: the Aura Chime is never fully static; it's always evolving slightly, like wind through a crystal forest.

**Verification (MIDI 69 = A4 = 440 Hz, 1.5 s):**
| Metric | Value |
|---|---|
| Peak dBFS | -6.8 |
| RMS dBFS | -20.6 |
| Spectral centroid | 3408 Hz |
| FFT peak (DC-removed) | 432 Hz (≈1× f0) |
| 2nd partial | 880 Hz (≈2× f0, mag 403) |
| 3rd partial | 1320 Hz (≈3× f0, mag 253) |
| Harmonic partial % | >90% (clean harmonic series) |

## Production

| Parameter | Value | Rationale |
|---|---|---|
| Reverb tail | 2.5 s | Medium hall — shimmer needs space to bloom |
| EQ Body | 400 Hz, -2.0 dB | Reduce low-mid mud from noise buildup |
| EQ Presence | 3500 Hz, +2.5 dB | The crystalline shimmer band |
| EQ Air | 8000 Hz, +1.5 dB | Air and sparkle |
| Pan | Center | Mono pad — space comes from reverb |

## Usage Notes

- **Best used as:** Atmospheric pad, shimmer texture, drone layer, ethereal background
- **Not for:** Percussive stabs, bass lines, or fast melodic runs (the noise-excited attack is slow)
- **Voice allocation:** Polyphonic — 4–6 voices recommended for rich chordal pads
- **Dynamic range:** Expression (0–1) controls the noise gate depth — higher expression = more oscillator character relative to noise
- **Mix tip:** The Aura Chime occupies the 2–4 kHz presence band — pair with darker instruments (cello, bassoon) for contrast, or with glass harmonica for a crystalline doubling