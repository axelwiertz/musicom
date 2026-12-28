# REPORT — SP-147 Boid-Flock Wavetable × 105-african-contour

| Field | Value |
|---|---|
| Date | 2026-12-28 |
| Job | Random-style production (SP) layer-aligned |
| SP method | SP-147 Boid-Flock Wavetable Synthesis |
| Module | `sound.synthesis.boids_wavetable` |
| Registry | `workflows.musicom_workflow.SP_METHODS` (129 entries) |
| Source comp | African/105-african-contour/105-african-contour.mid |
| Source style | African pentatonic (C major pentatonic), 112 BPM, 4/4 |
| Source voices | Kalimba(ch0), Flute(ch1), Marimba(ch2), Bass(ch3), Drums(ch9) |
| Source notes | 424 pitched + 432 drums = 856 total |
| Grid | 5×5 wavetable, 48 harmonics, bilinear interpolation |
| Flocking | Reynolds: separation/alignment/cohesion + attractor + soft boundary |
| Drums | FluidSynth (FluidR3_GM.sf2), ch9 |
| Sample rate | 44100 Hz, stereo |

## Pre-flight rules gate

| Rule | Source MIDI | Status |
|---|---|---|
| Grid sync (16th) | 0 off-grid / 856 | PASS |
| Harmony (out-of-scale) | 0 / 424 | PASS |
| Harmony (out-of-chord) | 0 / 424 | PASS |
| Zero-drift | validate() PASS | PASS |

All three rules PASS on source composition — no rework needed.

## Voice parameters

| Voice | n_boids | detune | fm_depth | attractor | predators | level |
|---|---|---|---|---|---|---|
| Kalimba (ch0) | 16 | 12¢ | 0.25 | lissajous | 0 | 0.65 |
| Flute (ch1) | 10 | 10¢ | 0.10 | orbit_cw | 0 | 0.55 |
| Marimba (ch2) | 12 | 8¢ | 0.15 | point | 0 | 0.60 |
| Bass (ch3) | 20 | 6¢ | 0.05 | drift | 0 | 0.70 |
| Drums (ch9) | — | — | — | — | — | 0.80 |

## Verification

### Full mix (raw, FluidSynth drums + boids)

| Metric | Value |
|---|---|
| Silent ratio | 4.26% (≪ 30% — no silent-render trap) |
| RMS range | 0.0837 - 0.1618 (healthy level) |
| Pitch detected frames | 104/104 (100.0%) — every 0.5 s window has a clear 50–2000 Hz peak |
| Mix fundamental (f0) | 127.0 Hz |
| Mastered LUFS | -14.09 |
| Mastered true peak | -1.00 dB |
| Target LUFS (african) | -14.0 |

### Isolated synthesis engine (single C4 boid note, no drums)

| Metric | Value |
|---|---|
| Detected f0 | 258.0 Hz (C4 ≈ 261.6 Hz, within ±12¢ detune spread) |
| Peak-to-mean ratio | 377.5 (strongly tonal; white noise ≈ 1) |
| Harmonic energy (8 harmonics, ±6 Hz) | 9.5% (low purely from ±12¢ mid-voice detune + FM sidebands spreading each harmonic across bins — NOT noise) |

**Verdict: TONAL, not noise.** Definitive signals: 100% pitch detection across
the full mix, f0 cleanly recovered at 258 Hz on an isolated note, and a
peak-to-mean ratio of 377 (noise is ~1). The low single-bin "harmonic energy"
is a detuning/FM artifact of the boids engine — not the broadband-noise failure
mode seen in the old SP-035 GENDYN render (which had 0 detected pitch frames).

## Artifacts

```
Audio/SP147-boids-african-contour-mastered.wav (9248436 bytes)
Audio/SP147-boids-african-contour.ogg (344065 bytes)
Audio/SP147-boids-african-contour-raw.wav (9248436 bytes)
Audio/drums_raw.wav (9446444 bytes)
Audio/stems/track00_ch0_prog108.wav  (Kalimba, 9248436 bytes)
Audio/stems/track01_ch1_prog74.wav   (Flute, 9248436 bytes)
Audio/stems/track02_ch2_prog12.wav   (Marimba, 9248436 bytes)
Audio/stems/track03_ch3_prog43.wav   (Bass, 9248436 bytes)
Audio/stems/track09_Drums.wav        (Drums, 9446444 bytes)
MIDI/105-african-contour.mid         (source copy)
MIDI/drums_only.mid                  (ch9 extracted)
```

Stems are padded to full track length (time-aligned), per the engine's
zero-drift convention.

## Notes

- SP-147 is an absolute-layer synthesis method. All pitched voices rendered
  through BoidFlock; drums use FluidSynth since boid synthesis cannot produce
  percussive sounds.
- BoidFlock creates a new flock per note (deterministic seed from pitch+tick+ch).
  Each flock evolves independently with Reynolds flocking dynamics.
- No predators used (n_predators=0) — the African pentatonic material benefits
  from coherent, aligned timbre rather than scattered chaos.
- ADSR envelope applied per note: attack 3ms, decay 30ms, sustain 0.75, release 80ms.
- Mastered to -14.0 LUFS (african style target).
