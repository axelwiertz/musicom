# Aura Chime — Crystalline Shimmer Pad

**Nightly instrument invention — 2026-12-20**

## Instrument Identity

**Name:** Aura Chime
**Family:** Synth (nineteenth entry)
**Role:** pad, texture, drone, atmosphere, shimmer, fx
**GM stand-in program:** 103 (free GM FX slot — no GM instrument uses this number)
**GM_NAME:** "Aura Chime"
**STEM_LABEL:** `Aura_Chime`

**Timbre identity:** A crystalline shimmer pad — white noise exciting three slightly detuned VA (sawtooth) resonators through a lowpass filter. The noise modulation creates a unique "breathing" / evolving texture that reads as neither string, brass, nor voice. The ±0.3 semitone detuning between the three resonators produces a thick chorus effect — each harmonic has three closely-spaced peaks, creating the characteristic "crystalline shimmer."

**Physical/electronic metaphor:** Wind through a crystal forest — the noise source is the wind, the VA resonators are the tuned crystal structures, and the lowpass filter is the atmospheric damping.

## Engine Selection

**Primary engine:** `NoiseResonatorVoice` from `sound/synthesis/noise_resonator.py`

**Engine architecture (Noisy-style noise-through-resonance):**
- **Noise source:** White noise (broadband, full-spectrum excitation)
- **3× Resonators:** VA (sawtooth) mode, each tuned to the note frequency with ±0.3 semitone detuning
- **Filter:** 12 dB/oct lowpass at 4 kHz (Butterworth Q=0.707)
- **Drive:** 0.20 (soft clipper, minimal saturation)
- **Seed:** 42

**Why this engine over alternatives:**
- NoiseResonatorVoice is the *only* engine that combines noise excitation with pitched resonators — this is the exact paradigm for a "breathing" evolving texture
- PolyVoice (subtractive) would produce a static sawtooth without the noise-veiled attack
- PhaseModSynth (FM) would produce a brighter, more metallic tone
- ModalSynth (resonator bank) would produce a struck/percussive character
- The noise excitation is essential to the identity — the attack emerges organically from the noise floor rather than having an abrupt oscillator reset

## Synthesis Parameters

```python
NOISE_RESONATOR_DEFAULTS = {
    "noise_kind": "white",
    "n_resonators": 3,
    "filter_mode": "lp",
    "filter_slope": 12,
    "cutoff": 4000.0,
    "q": 0.707,
    "drive": 0.20,
    "seed": 42,
    "resonator_modes": ["va", "va", "va"],
    "resonator_params": [0.30, 0.30, 0.30],
    "pitch_offsets_semi": [0.0, 0.3, -0.3],
}

SYNTHESIS_DEFAULTS = {
    "instrument": "aura_chime",
    "noise_kind": "white",
    "n_resonators": 3,
    "filter_mode": "lp",
    "filter_slope": 12,
    "cutoff": 4000.0,
    "q": 0.707,
    "drive": 0.20,
    "seed": 42,
    "sample_rate": 44100,
}
```

## Range and Articulations

| Register | MIDI | Notes |
|---|---|---|
| Full range | 48–96 | C3–C7 |
| Solo range | 60–84 | C4–C6 |
| Sweet spot | 64–79 | E4–G5 |
| Low zone | 48–59 | C3–B3 — dark, rumbling |
| Mid zone | 60–79 | C4–G5 — clearest shimmer |
| High zone | 80–96 | G#5–C7 — glassy, thinner |

| Articulation | noise_kind | Detune | Cutoff | Drive | Expression |
|---|---|---|---|---|---|
| shimmer | white | ±0.30 | 4 kHz | 0.20 | 0.9 |
| bright | white | ±0.15 | 6 kHz | 0.30 | 0.9 |
| dark | pink | ±0.50 | 2.5 kHz | 0.15 | 0.8 |
| evolving | white | ±0.80 | 3.5 kHz | 0.25 | 0.7 |
| breathy | white | ±0.20 | 3 kHz | 0.10 | 0.5 |
| glass | metallic | ±0.10 | 5 kHz | 0.15 | 0.8 |

## Registration Proof

```
by_name('aura_chime')  → <Instrument Aura Chime (family=Synth, program=103, range=48-96)>
by_program(103)        → <Instrument Aura Chime (family=Synth, program=103, range=48-96)>
AURA_CHIME             → <Instrument Aura Chime (family=Synth, program=103, range=48-96)>
```

Registry table row: `| Synth | Aura Chime | 103 | 48–96 | pad, texture, drone, atmosphere, shimmer, fx |`

No program collision: slot 103 confirmed free before registration (checked via `check_programs.py`).

## Verification Numbers

**Single note: A4 (MIDI 69 = 440 Hz, 1.5 s duration)**

| Metric | Value |
|---|---|
| Peak | 0.456 |
| Peak dBFS | -6.8 |
| RMS | 0.088 |
| RMS dBFS | -21.1 |
| DC offset (after removal) | 0.0 |
| FFT peak (DC-removed) | 432 Hz (≈0.98× f0 — slight detuning pulls it) |
| Spectral centroid | 3408 Hz |

**Top 10 spectral peaks (DC-removed, Hann window):**

| # | Freq (Hz) | Ratio to f0 | Magnitude | Identity |
|---|---|---|---|---|
| 1 | 432.0 | 0.98× | 504.6 | Fundamental (resonator 0) |
| 2 | 447.3 | 1.02× | 472.0 | Fundamental (detuned resonator 1) |
| 3 | 895.3 | 2.03× | 411.8 | 2nd harmonic |
| 4 | 880.0 | 2.00× | 401.9 | 2nd harmonic |
| 5 | 865.3 | 1.97× | 399.3 | 2nd harmonic (detuned) |
| 6 | 1298.0 | 2.95× | 250.1 | 3rd harmonic |
| 7 | 1344.0 | 3.05× | 250.1 | 3rd harmonic |
| 8 | 1320.7 | 3.00× | 245.7 | 3rd harmonic |
| 9 | 1730.7 | 3.93× | 186.5 | 4th harmonic |
| 10 | 1792.0 | 4.07× | 186.5 | 4th harmonic |

Key observation: Each harmonic has THREE closely-spaced peaks (triple peak structure) from the ±0.3 semitone detuning of the three VA resonators. This is the signature of the Aura Chime — the "crystalline shimmer" is a chorus effect from the detuned trio.

**Harmonic partial % (fundamental = 100%):** h1 100%, h2 81.6%, h3 49.6%, h4 37.0% — clean harmonic series, gentle rolloff.

**4–8 kHz buzz:** < 1% (no comb-filtering artifacts).

**Motif:** C major arpeggio (C4-E4-G4-C5-G4-E4-C4), 5.55 s, written to `aura_chime_motif.wav`.

**Chord render (C4+E4+G4 simultaneous):** Peak = 1.346 (expected clipping from summing 3 voices), RMS = 0.113.

## Production Defaults

| Parameter | Value | Rationale |
|---|---|---|
| REVERB_TAIL | 2.5 s | Medium hall — shimmer needs space to bloom |
| EQ_BODY | 400 Hz, -2.0 dB | Reduce low-mid mud from noise buildup |
| EQ_PRESENCE | 3500 Hz, +2.5 dB | The crystalline shimmer band |
| EQ_AIR | 8000 Hz, +1.5 dB | Air and sparkle |
| PAN | 0.0 | Mono pad — space comes from reverb |

## Files Created

| File | Path |
|---|---|
| Instrument constants | `Synth/aura_chime/aura_chime.py` |
| Instrument reference | `Synth/aura_chime/instrument.md` |
| This report | `Synth/aura_chime/REPORT.md` |
| Motif WAV | `Synth/aura_chime/aura_chime_motif.wav` |

## Quirks

1. **Pad voice — slow attack:** The noise-excited onset means the attack is inherently slow (the sound emerges from the noise floor). Use ≥ 0.5 s notes; no fast staccato lines.
2. **Presence-band dominance:** Rich in 2–4 kHz. Pair with darker instruments (cello, bassoon, double bass) for contrast, or with glass harmonica for crystalline doubling.
3. **Polyphonic:** Unlike the Aeolian (monophonic line), the Aura Chime can play chords — 2–4 note pads work well. The detuning creates natural chorus on chords.
4. **No SoundFont patch at 103:** This is a synthesis-only instrument. Program 103 is a MIDI stand-in only; the audio MUST come from `NoiseResonatorVoice.render_note()`.