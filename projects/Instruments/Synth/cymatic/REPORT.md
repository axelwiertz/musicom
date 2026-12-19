# Cymatic — Synthesis & Verification Report

**Date**: 2026-12-19
**Agent**: musicom NOVEL-INSTRUMENT synth agent

## Instrument Identity

**Cymatic** — a west-coast wavefolded fluid-resonance pad instrument. Models
the standing-wave patterns formed by vibrations in a fluid surface (cymatic
figures, after Hans Jenny 1967). The wavefolder emulates the nonlinear surface
tension "folding" of the fluid, while the vactrol-style Lowpass Gate shapes the
resonance as the fluid settles.

Physical model: fluid layer on vibrating plate → nonlinear surface waves →
geometric standing patterns (star, spiral, honeycomb).

Electronic model: saw oscillator → Serge-style wavefolder (time-varying fold
depth via LFO) → vactrol Lowpass Gate → stereo spread (5¢ detune).

## Engine

**Primary**: `west_coast` — `WestCoastVoice` (`sound/synthesis/west_coast.py`)
- `Wavefolder` — piecewise folding (Serge-style)
- `LowpassGate` — vactrol-style exponential cutoff decay
- Custom stereo spread with slow LFO on fold amount

## Synthesis Parameters

```python
CYMATIC_DEFAULTS = {
    "wavefolder_amount": 2.5,   # Moderate-heavy folding — complex fluid surface
    "cutoff": 3000.0,           # Bright attack decays to warmth
    "decay": 0.55,              # Moderate LPG decay — fluid settles gradually
    "waveform": "saw",          # Rich harmonics to fold
    "volume": 0.7,              # Output level
    "mod_rate": 0.25,           # LFO rate (Hz) — slow fluid undulation
    "mod_depth": 0.8,           # LFO depth on wavefolder amount
    "spread_cents": 5.0,        # Stereo detune (cents) — geometric spread
    "attack": 0.05,             # Amplitude attack (seconds)
    "release": 0.15,            # Amplitude release (seconds)
}
```

## Range / Role

| Attribute | Value |
|---|---|
| Range | C2 (36) – C7 (96) |
| Sweet spot | C4 (60) – G5 (79) |
| Solo range | G3 (55) – C6 (84) |
| Role | pad, texture, drone, atmosphere, accent |
| Polyphony | Full — works as 2–4 note chord pad |

## Articulations

| Name | fold | cutoff | decay | wave | mod_rate | Character |
|---|---|---|---|---|---|---|
| evolve | 2.5 | 3000 | 0.55 | saw | 0.25 | Default — evolving fluid fold |
| bright | 3.5 | 5000 | 0.40 | saw | 0.30 | Bright, complex folding |
| dark | 1.5 | 1500 | 0.60 | sine | 0.20 | Dark, smooth, minimal fold |
| fold | 4.0 | 3000 | 0.50 | saw | 0.15 | Maximum folding — complex |
| liquid | 2.0 | 2500 | 0.70 | tri | 0.35 | Gentle, liquid, slow gate |
| spike | 3.0 | 4000 | 0.30 | square | 0.20 | Aggressive, spiky fold |
| drone | 1.5 | 1200 | 0.85 | sine | 0.12 | Smooth drone, long decay |

## GM Stand-in Program

Program **102** (FX 2 — "soundtrack") — a free GM FX slot, never used as a
real pitched instrument. The actual audio always comes from the west_coast
engine, never FluidSynth.

## Registration Proof

### Registry table row (auto-generated)

```
| Synth | Cymatic | 102 | 36–96 | pad, texture, drone, atmosphere, accent |
```

### by_name / by_program resolution

```
>>> from instrument_registry import by_name, by_program, CYMATIC
>>> by_name("cymatic")
<Instrument Cymatic (family=Synth, program=102, range=36-96)>
>>> by_program(102)
<Instrument Cymatic (family=Synth, program=102, range=36-96)>
>>> CYMATIC.midi_program
102
```

## Verification Numbers

Test note: C4 (MIDI 60 = 261.63 Hz), duration 1.5 s, mono-summed for analysis.

| Measurement | Value |
|---|---|
| Peak (linear) | 0.816 |
| Peak (dBFS) | **−1.77 dBFS** ✓ (> −30) |
| RMS (linear) | 0.325 |
| RMS (dBFS) | **−9.75 dBFS** |
| DC offset (after removal) | **0.000000** ✓ |
| Spectral centroid | **2078 Hz** |
| FFT peak (after DC removal) | **1308 Hz** (5.00× f0) |
| Fundamental energy | 0.9% of total |
| 4–8 kHz energy | 0.2% (clean, no comb-filtering) |

### Partial analysis (top peaks, DC-removed Hanning window)

| Frequency | Multiple of f0 | % of total | Identity |
|---|---|---|---|
| 1308 Hz | 5.00× | **5.6%** | Dominant fold harmonic (5th) |
| 1570 Hz | 6.00× | 1.9% | 6th harmonic |
| 1047 Hz | 4.00× | 1.7% | 4th harmonic |
| 786 Hz | 3.00× | 1.2% | 3rd harmonic |
| 262 Hz | 1.00× | 0.9% | Fundamental |
| 525 Hz | 2.01× | 0.8% | 2nd harmonic |
| 1832 Hz | 7.00× | 0.6% | 7th harmonic |

**Interpretation**: The 5th harmonic dominates — this is the characteristic
wavefolder signature (Serge-style folding at moderate amount produces a
spectral peak at the 5th partial). The even harmonics (2nd, 4th, 6th) are
also present, giving the cymatic "folded fluid" texture its rich, complex
character. No inharmonic partials or comb-filtering artifacts detected.

### Motif verification

A C-major arpeggio (C4–E4–G4–C5) was rendered as a 3.2 s stereo WAV file at
`cymatic_motif.wav`. All notes produce full, non-silent output with consistent
spectral character across the sweet spot.

## File Structure

```
Synth/cymatic/
├── cymatic.py          # Instrument constants + render_note
├── instrument.md       # Full research reference
├── REPORT.md           # This file
└── cymatic_motif.wav   # Verification motif (C major arpeggio)
```

## Quirks

1. **No FluidSynth patch**: GM102 has no usable FluidSynth preset. Audio must
   come from the west_coast synthesis engine.
2. **Wavefolder character is amount-dependent**: low (< 1.5) ≈ sine; moderate
   (2.0–3.0) = 5th harmonic dominance; high (> 4.0) = dense chaos.
3. **Polyphonic pad voice**: works well with 2–4 note chords.
4. **LPG attack slope**: short notes < 0.15 s may not develop full fold
   character.
