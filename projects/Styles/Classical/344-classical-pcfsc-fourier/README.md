# 344 — Classical Pitch-Class Fourier Spectrum (PCFSC)

Nightly composition · 2026-12-14 · method **113** (abstract layer).

A 24-bar classical piece built through the two-phase architecture, where the
compositional engine is the **discrete Fourier transform over ℤ₁₂** (Amiot 2016).

## The Method (PCFSC — abstract interpretation)

Every chord/scale is a pitch-class set; its Fourier magnitude profile |f_A(k)|
is its "spectral quality", and its phase is its tonic position. A composition
is a *trajectory through Fourier space*:

| Section | Pitch-class pool | Fourier identity |
|---------|------------------|------------------|
| S1 | F aeolian `[0,1,3,5,7,8,10]` | diatonic class — max 5th coeff |
| S2 | F pentatonic minor `[0,3,5,8,10]` | magnitude-twin complement |
| S3 | F dorian `[0,2,3,5,7,8,10]` | raised 6th |
| S4 | F harmonic minor `[0,1,4,5,7,8,10]` | raised 7th (peak tension) |
| S5 | F pentatonic minor | return to twin |
| S6 | F aeolian | recapitulation |

- The diatonic set hits the method's key claim: **|f(5)| = 2+√3 ≈ 3.732**
  (the maximum fifth-coefficient over all 7-note sets).
- Tension = weighted Fourier-space distance to the tonic set: a symmetric arc
  0 → 9.6 → 10.8 → 10.8 → 9.6 → 0.

## Deliverables

- **Phase 1** (`-phase1.mid`): raw unquantized single-voice draft (Fourier
  trajectory, no harmony, fractional pitch/onset).
- **Phase 2** (`-perfect.mid` + `-humanized.mid`): rules post-processed full
  texture (violin lead, string-ensemble harmony, cello bass, harp arp), snapped
  to F natural minor, grid-locked (16th), humanized twin.

## Voices

| Role | Instrument | GM prog |
|------|-----------|---------|
| Lead | Violin | 40 |
| Harmony | String Ensemble | 48 |
| Bass | Cello | 42 |
| Arp | Harp | 46 |
| Drums | Drum Kit (ch 9) | — |

## Details

- **Key**: F natural minor (aeolian) — `[0,1,3,5,7,8,10]`
- **BPM**: 90 · **Form**: through-composed (S1..S6, 4 bars each = 24 bars)
- **Harmonizer**: chordarp (harmony-first) · **Seed**: 1121
- Full technical detail in `REPORT.md`.
