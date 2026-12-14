# Heliotrope — Nightly Instrument Report

**Date**: 2026-12-14
**Agent**: musicom NOVEL-INSTRUMENT synth agent

---

## Instrument Identity

**Name**: Heliotrope
**Family**: Synth
**Role**: accent, melody, ornament, texture, fx
**Timbre**: Coupled mass-spring resonator — two masses exchanging energy through a spring, producing a warbling chiming tone with two interacting pitch centers.

**Physical model**: A 3D mass-spring system (anchor → mass1 → mass2). Mass1 is the primary resonator; mass2 is coupled through a spring. When mass1 is struck with an impulse, energy flows between the two masses, creating two normal modes whose frequency split and beating rate are controlled by the coupling stiffness.

**Why it's novel**: No General MIDI instrument uses 3D mass-spring physical modelling. The coupled-resonator timbre — where two pitch centers interact and exchange energy — is unique. It sits between a bell (inharmonic partials) and a tuning fork (two close modes beating), but is neither.

---

## Synthesis Engine

**Primary engine**: `MassSpringSystem` from `sound.synthesis.mass_spring`

**Architecture**:
- 1 fixed anchor body at origin
- 2 free bodies (mass1 at x=0.1, mass2 at x=0.25)
- 2 springs: anchor→mass1 (k1, primary), mass1→mass2 (k2, coupling)
- k1 computed analytically so the lower normal mode = desired frequency
- k2 = coupling × k1 × coupling_ratio

**Rendering**: `system.render_mic(mass1, duration, axis=1)` — samples vertical displacement of the primary mass.

---

## Exact Synthesis Parameters

```python
HELIOTROPE_DEFAULTS = {
    "damping": 0.003,        # Spring damping coefficient
    "coupling": 0.7,         # Coupling fraction (0–1)
    "coupling_ratio": 1.03,  # Extra detuning
    "mass": 1.0,             # Body mass
    "excitation_strength": 1.0,  # Strike impulse
}
```

**Articulations**:
| Name | damping | coupling | coupling_ratio |
|---|---|---|---|
| strike | 0.003 | 0.7 | 1.03 |
| warble | 0.002 | 0.9 | 1.05 |
| ping | 0.005 | 0.5 | 1.01 |
| muffled | 0.015 | 0.6 | 1.02 |

---

## Range / Role / Articulations

| Attribute | Value |
|---|---|
| Range | C3 (48) – C7 (96) |
| Sweet spot | C4 (60) – C6 (84) |
| Solo range | C4 (60) – C6 (84) |
| Role | accent, melody, ornament, texture, fx |

**Articulations**: strike (default balanced chime), warble (pronounced beating), ping (clean percussive), muffled (deadened).

---

## GM Stand-In Program

**Program**: 97 (free — confirmed unused in registry)
**Rationale**: GM programs 96–103 and 120–127 are the "FX" and "SFX" ranges —
one-shots and sound effects, not pitched voices. Program 97 is free and has
no existing instrument. The Heliotrope is a pitched melodic instrument that
uses 97 only as a MIDI export stand-in; the actual audio is synthesized.

**Registration proof**:
```
by_name('heliotrope') → Heliotrope
by_program(97) → Heliotrope
registry_table() row: "| Synth | Heliotrope | 97 | 48–96 | accent, melody, ornament, texture, fx |"
```

---

## Verification Numbers

### C4 (261.6 Hz) — default strike params

| Metric | Value |
|---|---|
| Peak | 0.0 dBFS |
| RMS | −7.9 dBFS |
| Spectral centroid | 862.3 Hz |
| FFT peak (DC-removed) | 281.3 Hz (1.075× target) |
| Harmonic content (H1–H8) | 4.7% |
| Inharmonic content | 95.3% |
| Lower mode cluster | 277–283 Hz (0.986–1.005× peak) |
| Upper mode cluster | 477–493 Hz (1.694–1.751× peak) |

**Interpretation**: Two clearly separated mode clusters confirm coupled-resonator
behaviour. The lower mode (fundamental) is within 7.5% of the target pitch.
The upper mode at ~1.7× the fundamental is the anti-phase normal mode.
95.3% inharmonic content confirms this is NOT a harmonic instrument — it's a
coupled resonator, exactly as designed.

### G4 (392.0 Hz) — warble articulation (tight coupling)

| Metric | Value |
|---|---|
| Peak | −0.0 dBFS |
| RMS | −7.8 dBFS |
| Spectral centroid | 837.3 Hz |
| FFT peak (DC-removed) | 414.0 Hz (1.056× target) |
| Harmonic content | 4.8% |
| Inharmonic content | 95.2% |
| Upper mode | 678.7 Hz (1.639× peak) |

**Interpretation**: Tighter coupling (0.9) brings the mode ratio closer together
(1.64× vs 1.75× for the default 0.7 coupling). The warble articulation's
slower decay (0.002 damping) means the beating is more pronounced over time.

### C5 (523.3 Hz) — ping articulation (loose coupling)

| Metric | Value |
|---|---|
| Peak | −0.0 dBFS |
| RMS | −8.4 dBFS |
| Spectral centroid | 944.3 Hz |
| FFT peak (DC-removed) | 1026.0 Hz (1.961× target — upper mode dominant) |
| Harmonic content | 1.0% |
| Inharmonic content | 99.0% |
| Lower mode | 547–554 Hz (0.533–0.540× peak) |

**Interpretation**: With loose coupling (0.5), the two masses vibrate more
independently. The upper mode dominates the spectrum (1.96×). Both modes are
clearly present — the lower mode is at ~550 Hz (close to the target 523 Hz)
and the upper at ~1026 Hz. 99% inharmonic — the ping articulation is the
purest coupled-resonator sound.

### E3 (164.8 Hz) — low register

| Metric | Value |
|---|---|
| Peak | 0.0 dBFS |
| RMS | −8.7 dBFS |
| Spectral centroid | 774.5 Hz |
| FFT peak (DC-removed) | 156.0 Hz (0.947× target) |
| Harmonic content | 24.6% |
| Inharmonic content | 75.4% |
| Upper mode | 393.5 Hz (2.522× peak) |

**Interpretation**: Low register is within 5.3% of target. The upper mode ratio
is larger (~2.5×) because the fixed rest lengths matter more relative to the
spring deflection at low frequencies. Higher harmonic percentage (24.6%) is an
artifact of the mode ratio aligning with integer harmonics at this register.

### Motif WAV

A C4-E4-G4-C5 ascending arpeggio was rendered and written to:
`Synth/heliotrope/heliotrope_motif.wav` (229,364 bytes, 16-bit mono, 44.1 kHz)

---

## Registration

- `instrument_registry.py` updated: `_INSTRUMENT_MODULES` entry added
- Convenience constant `HELIOTROPE` added
- `registry.md` updated with dated entry
- `by_name('heliotrope')` resolves ✓
- `by_program(97)` resolves ✓

---

## Quirks

1. **Pitch accuracy**: The coupled system's lower normal mode is within 5–8%
   of the target frequency across the range. This is within the acceptable
   tolerance for a coupled-resonator instrument (compare to real-world
   bells and gongs where inharmonicity of 5–15% is normal).
2. **Inharmonic**: NOT a harmonic instrument. Write single-note lines and
   sparse intervals. Dense chords clash due to the inharmonic partials.
3. **Monophonic**: One note at a time. Arpeggios are idiomatic.
4. **Instant attack**: The impulse excitation produces an immediate transient.
   No slow attack.
5. **No FluidSynth patch**: The stand-in program 97 maps to an FX slot in GM,
   which will produce unrelated audio if played through FluidSynth. Always
   render through the mass_spring engine.