# Fulgur Vox — Nightly Instrument Report

**Date:** 2026-12-25
**Agent:** musicom NOVEL-INSTRUMENT synth agent
**Family:** Synth
**Name:** Fulgur Vox (Latin: "Lightning Voice")

## Timbre Identity

A plasma-arc aeolian voice — an electronic instrument where a high-voltage
Tesla-coil discharge (the "frying" noise source) excites two resonant structures:

1. A **harmonic partial stack** (Resonator mode="harmonic", param=0.35) — ~8
   partials with gentle rolloff.  This is the "singing body": the resonant
   cavity rings at the note's fundamental and its harmonics.

2. A **VA saw oscillator** (Resonator mode="va", param=0.50) — the "electrical
   buzz" character: the saw's rich harmonics add the sizzle and edge of a raw
   electrical discharge.

A bandpass filter (3500 Hz, Q=1.5) focuses the energy into the vocal-like
midrange, and soft clipping (drive=0.45) adds the saturation of an overdriven
plasma arc.

**No GM equivalent exists.**  Program 124 is a stand-in for MIDI export only.

## Engine

`NoiseResonatorVoice` from `sound/synthesis/noise_resonator.py`

- Noise source: `"frying"` (AM-burst noise at ~220 Hz — chaotic arc discharge)
- 2 resonators: harmonic (8 partials, rolloff ~1/n^0.7) + VA (saw)
- Filter: bandpass, 3500 Hz, Q=1.5, 12 dB/oct
- Drive: 0.45 (soft clipper)

## Synthesis Parameters

```python
SYNTHESIS_DEFAULTS = {
    "instrument": "fulgur_vox",
    "noise_kind": "frying",
    "n_resonators": 2,
    "filter_mode": "bp",
    "filter_slope": 12,
    "cutoff": 3500.0,
    "q": 1.5,
    "drive": 0.45,
    "seed": 0xFA57,
    "sample_rate": 44100,
}
```

## Range / Role

| Attribute | Value |
|---|---|
| Range | 48–96 (C3–C7) |
| Sweet spot | 64–79 (E4–G5) |
| Solo range | 60–84 (C4–C6) |
| Role | lead, accent, texture, drone, countermelody |
| Articulations | sing, crackle, dark, hollow, breathy, shriek, pulse |

## GM Stand-in Program

Program **124** — a free GM2 SFX slot (120–127 range).  Not used by any real
GM instrument.  `by_program(124)` resolves uniquely to Fulgur Vox after
registration.

## Registration Proof

```
by_name('fulgur_vox')      → <Instrument Fulgur Vox (family=Synth, program=124, range=48-96)>
by_program(124)             → <Instrument Fulgur Vox (family=Synth, program=124, range=48-96)>
FULGUR_VOX                  → <Instrument Fulgur Vox (family=Synth, program=124, range=48-96)>
FULGUR_VOX.gm_name          → 'Fulgur Vox'
FULGUR_VOX.synthesis        → 'noise_resonator'
FULGUR_VOX.synthesis_defaults → {'instrument': 'fulgur_vox', 'noise_kind': 'frying', ...}
registry_table() row:
| Synth | Fulgur Vox | 124 | 48–96 | lead, accent, texture, drone |
```

No program collision (1 instrument at 124).

## Verification Numbers

Rendered via `render_note(freq=523.25, duration=1.5, **SYNTHESIS_DEFAULTS)` at
44100 Hz sample rate.

| Metric | Value | Threshold | Status |
|---|---|---|---|
| Peak amplitude | 0.950 (normalized) | — | — |
| **Peak dBFS** | **−0.45 dB** | > −30 dB | ✓ PASS |
| **RMS amplitude** | 0.149 | — | — |
| **RMS dBFS** | **−16.53 dB** | — | — |
| DC offset (post-removal) | −1.48e-6 | < 1e-4 | ✓ PASS |
| **FFT peak (DC-removed)** | **522.7 Hz** | expect 523.25 Hz | ✓ PASS (< 0.2% error) |
| **Spectral centroid** | **5778 Hz** | — | — |
| Non-silent | True | must be True | ✓ PASS |

### Harmonic Structure

| Harmonic | Frequency | Magnitude | Ratio to f0 |
|---|---|---|---|
| h1 (fundamental) | 522.7 Hz | 541.5 | 1.000 |
| h2 | 1046.7 Hz | 183.5 | 0.339 |
| h3 | 1571.3 Hz | 677.6 | 1.251 |
| h4 | 2092.7 Hz | 216.6 | 0.400 |
| **h5** | **2618.7 Hz** | **913.0** | **1.686** (strongest) |
| h6 | 3139.3 Hz | 415.6 | 0.768 |
| h7 | 3659.3 Hz | 750.3 | 1.386 |
| h8 | 4198.0 Hz | 59.8 | 0.111 |

**Plasma-arc signature:** Odd harmonics (h3, h5, h7) are stronger than the
fundamental due to the bandpass filter's midrange focus at 3500 Hz.  The 5th
harmonic at 2618 Hz is the strongest partial (1.69× f0) — this is the
characteristic "singing" quality of the plasma arc.

### Noise Character

- **Noise floor > 8 kHz:** 3.7% of total energy — clean upper range, the frying
  noise is concentrated in the 0–5 kHz band.
- **220 Hz AM modulation:** The frying noise source chops at ~220 Hz, producing
  a subtle amplitude tremolo.  This is intentional (the arc flickers).

### Audio Files

| File | Content | Size |
|---|---|---|
| `fulgur_vox_C5.wav` | Single C5 (523.25 Hz), 1.5 s | ~265 KB |
| `fulgur_vox_motif.wav` | C4–E4–G4–C5 arpeggio, ~4.5 s | ~780 KB |

## Production Defaults

| Parameter | Value |
|---|---|
| REVERB_TAIL | 2.0 s |
| EQ_BODY | 350 Hz, −3.0 dB |
| EQ_PRESENCE | 3200 Hz, +3.0 dB |
| EQ_AIR | 7500 Hz, +1.5 dB |
| PAN | 0.0 |

## Quirks

1. **Noise is inherent** — the frying noise crackle/sizzle is the identity.
2. **Monophonic** — best for single-note lines or sparse intervals.
3. **220 Hz AM tremolo** — from the frying noise source's chop rate.
4. **Stand-in program** — GM124 produces silence in FluidSynth; audio always
   comes from the NoiseResonatorVoice engine.

## Registration Record

```
_INSTRUMENT_MODULES["Synth.fulgur_vox.fulgur_vox"] = "fulgur_vox"
FULGUR_VOX = ALL_INSTRUMENTS["fulgur_vox"]
```

registry.md updated with dated entry (2026-12-25, ninth novel invention).
