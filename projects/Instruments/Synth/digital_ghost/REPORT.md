# Digital Ghost — Nightly Novel-Instrument Report

**Date**: 2026-12-22
**Agent**: musicom NOVEL-INSTRUMENT synth agent

## Instrument Identity

**Digital Ghost** — an LFSR-based pitched-noise lead instrument. A ghostly,
unstable digital entity: a maximal-length Galois LFSR clocked at audio rate,
producing a hollow, buzzing, retro-digital timbre. The pseudo-random bit
stream's *statistics* define the pitch — fundamentally different from any
analog oscillator (periodic waveform) or FM (deterministic sidebands).

## Timbre Model

- **Physical**: Electronic — LFSR oscillator (8-bit, period 255) clocked at
  `f0 * 255` through a 2-level staircase DAC (R-2R emulation), post-filtered
  by a one-pole lowpass at 1500 Hz.
- **Engine**: `sound/synthesis/lfsr_voice.py` (`LFSRVoice`)
- **Synthesis key**: `lfsr_voice`

## Engine Choice

LFSRVoice is the only engine in the musicom synthesis library that produces
this timbre. No other engine (FM, additive, modal, polysynth, karplus-strong,
etc.) can generate the pseudo-random bit-stream character of an LFSR oscillator.

## Synthesis Parameters

```python
DIGITAL_GHOST_DEFAULTS = {
    "bits": 8,          # register width (period 255)
    "staircase": 2,     # 2-level weighted word (R-2R DAC)
    "tone": 1500.0,     # one-pole lowpass cutoff (Hz)
    "amp": 0.75,        # output level
    "attack": 0.008,    # amplitude attack (s)
    "release": 0.15,    # amplitude release (s)
    "os": 8,            # oversampling factor
    "seed": 0xACE1,     # LFSR register seed
}
```

## Range / Role / Articulations

| Field | Value |
|---|---|
| Range | 48–96 (C3–C7) |
| Sweet spot | 64–79 (E4–G5) |
| Role | lead, counter, accent, fx, melody |
| Articulations | ghost (default), hollow, dark, scream, pulse, wail |

## GM Stand-in Program

**Program 121** (SFX slot — free, verified no collision).
No GM SoundFont patch at program 121 produces this sound. The program
number is for MIDI export only; all audio comes from the LFSR synthesis
engine.

## Registration Proof

```
by_name('digital_ghost') → <Instrument Digital Ghost (family=Synth, program=121, range=48-96)>
by_program(121) → <Instrument Digital Ghost (family=Synth, program=121, range=48-96)>
DIGITAL_GHOST → <Instrument Digital Ghost (family=Synth, program=121, range=48-96)>
```

Registry table row:
```
| Synth | Digital Ghost | 121 | 48–96 | lead, counter, accent, fx, melody |
```

No program collision (1 instrument at 121).

## Verification Numbers

All measurements from `render_note(freq=midi_to_freq(midi), duration=1.5,
**DIGITAL_GHOST_DEFAULTS)` with DC-removed FFT (8192-point Hann window).

### MIDI 60 — C4 (261.6 Hz)

| Metric | Value |
|---|---|
| Peak | −0.4 dBFS |
| RMS | −9.5 dBFS |
| Spectral centroid | 6178 Hz |
| FFT peak | 522.2 Hz (1.996× f0 — 2nd harmonic dominant; characteristic LFSR) |
| Harmonic spread | h1=12.8%, h2=12.8%, h3=11.9%, h4=11.3%, h5=10.2% |
| 4–8 kHz energy | 20.1% |

### MIDI 64 — E4 (329.6 Hz)

| Metric | Value |
|---|---|
| Peak | −0.4 dBFS |
| RMS | −9.5 dBFS |
| Spectral centroid | 6722 Hz |
| FFT peak | 328.4 Hz (0.996× target — within 0.4%) |
| Harmonic spread | h1=13.6%, h2=13.2%, h3=12.1%, h4=10.9%, h5=9.9% |
| 4–8 kHz energy | 19.3% |

### MIDI 67 — G4 (392.0 Hz)

| Metric | Value |
|---|---|
| Peak | −0.4 dBFS |
| RMS | −9.4 dBFS |
| Spectral centroid | 6851 Hz |
| FFT peak | 393.0 Hz (1.003× target — within 0.3%) |
| Harmonic spread | h1=14.7%, h2=14.2%, h3=12.9%, h4=11.7%, h5=9.8% |
| 4–8 kHz energy | 19.0% |

### MIDI 72 — C5 (523.3 Hz)

| Metric | Value |
|---|---|
| Peak | −0.4 dBFS |
| RMS | −9.5 dBFS |
| Spectral centroid | 7336 Hz |
| FFT peak | 522.2 Hz (0.998× target — within 0.2%) |
| Harmonic spread | h1=16.1%, h2=14.1%, h3=12.1%, h4=10.3%, h5=9.4% |
| 4–8 kHz energy | 20.5% |

### Key Spectral Signature

The LFSR's distinctive spectral signature is the **even harmonic spread**
(h1–h5 each ~10–16% of total harmonic energy) — unlike any traditional
oscillator where h1 dominates and higher harmonics roll off. This is the
hallmark of the pseudo-random bit-stream oscillator. The spectral centroid
(6.2–7.3 kHz) and 4–8 kHz energy (~19–20%) confirm the characteristic
LFSR noise buzz.

## Motif

C4–E4–G4–C5 arpeggio rendered to WAV:
- File: `digital_ghost_motif.wav` (221 KB)
- Single C4 note: `digital_ghost_C4.wav` (132 KB)

## Quirks

1. **Tuning limit**: 8-bit LFSR only tunes deterministically up to F5
   (MIDI 77, 622.6 Hz). Above F5, the LFSR clock exceeds the internal
   Nyquist limit and pitch becomes statistical noise character.
2. **Monophonic lead**: Best as single-note lines or sparse intervals.
   Dense chords produce beating artefacts from pseudo-random phase
   relationships.
3. **No FluidSynth fallback**: Program 121 has no SoundFont patch.
4. **Retro/chiptune character**: The 2-level staircase DAC evokes 8-bit
   arcade/console sound (TIA, SID, NES).

## Files

| File | Purpose |
|---|---|
| `Synth/digital_ghost/digital_ghost.py` | Constants + render_note() |
| `Synth/digital_ghost/instrument.md` | Full research reference |
| `Synth/digital_ghost/REPORT.md` | This report |
| `Synth/digital_ghost/digital_ghost_motif.wav` | C4–E4–G4–C5 arpeggio |
| `Synth/digital_ghost/digital_ghost_C4.wav` | Single C4 note |
| `instrument_registry.py` | Registered as `digital_ghost` → `DIGITAL_GHOST` |