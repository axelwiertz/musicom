# SP-114 Generic Modulation Matrix — 061-attractor-chorale

## Method
- **SP-114**: Generic Modulation Matrix (16 slots × 20 sources × 56 destinations,
  per-slot amount/enable, uni/bipolar-aware summing, seeded S&H/noise, A/B snapshot
  morph slider — Sequential Take 5 editor-style).
- **Module**: `sound.modular.mod_matrix` (`ModMatrix` + `MOD_SOURCES` + `MOD_DESTINATIONS`).
- **Approach**: SP-114 is a *control-layer* method — it emits float modulation
  streams (source → destination routing), not audio. As an **absolute production
  layer** it drives a real time-varying DSP chain over the whole mix:
  1. FluidSynth dry render (SP-001 carrier) of the source MIDI.
  2. A 16-slot `ModMatrix` with two A/B snapshots, the morph slider swept
     linearly 0→1 over the full piece.
  3. The matrix's `evaluate()` streams mapped to a block-wise (1024-sample)
     time-varying chain: SVF lowpass **cutoff** + **resonance** (filter_cutoff /
     filter_res), **amplitude** VCA (amp_level), and constant-power stereo
     **pan** (pan).
  4. `master()` to the piece's genre LUFS target, −1 dBTP ceiling.

  No source notes were changed — the source MIDI is copied verbatim.

## Source Composition
- **Project**: 061-attractor-chorale · **Style**: experimental (E dorian chorale)
- **Key**: E dorian (`{4,6,7,9,11,1,2}`) · **Tempo**: 92 BPM · **Meter**: 4/4
- **Length**: 8 bars (15360 ticks, 480 TPB) = 20.87 s nominal
- **Composition Method**: 043 Strange Attractor Trajectory Mapping (Lorenz, RK4)
- **Voices** (4 pitched, no drums):
  - Soprano — Recorder (prog 74, ch9…ch0)
  - Alto — Recorder (prog 74, ch1)
  - Tenor — Recorder (prog 74, ch2)
  - Bass — Electric Bass finger (prog 33, ch3)
- **Harmony**: E dorian diatonic triads, 1 chord/bar: i–ii–IV–VI–i–ii–IV–i
  (VI = C♯–E–G diminished, dorian's raised 6th).
- **Texture**: pointillistic — all 156 notes are fixed 217-tick (293 ms)
  staccato eighths (inter-onset gaps up to 1200 ticks), hence the sparse
  silence profile (see below).

## Pre-Flight Audit (three rules)
| Rule | Result | Detail |
|------|--------|--------|
| Grid Sync | **PASS** | 156 pitched onsets, 0 off-grid (16th = 120-tick grid) |
| Harmony — Out of Scale | **PASS** | 0 of 156 notes outside E dorian `{4,6,7,9,11,1,2}` |
| Harmony — Out of Chord | **PASS** | 0 of 156 notes outside the bar's diatonic triad |
| Zero-Drift | **PASS** | all 4 note tracks end at 15360 ticks |

**Verdict: PASS** — no rework needed, proceed with SP-114.

## Production Parameters
- **Dry render**: FluidSynth CLI `-ni -g 1.2 -R 0 -C 0`, FluidR3_GM.sf2 (141 MB).
- **ModMatrix snapshot A "breathe"** (seed 20261231):
  - lfo1 → filter_cutoff × 0.30 · lfo2 → pan × 0.45
  - noise → filter_res × 0.15 · gate → amp_level × 0.20
- **ModMatrix snapshot B "swell"** (seed 20261232):
  - lfo1 → filter_cutoff × 0.70 · lfo2 → pan × 0.85
  - env1 → filter_res × 0.35 · gate → amp_level × 0.35 · macro1 → amp_level × 0.30
  (routing change on filter_res: noise→env1, plus an added macro1→amp routing)
- **Morph**: linear A→B over the full 23.08 s render (the A/B morph slider swept
  in time — demonstrates the Take 5 morph feature as an automated arc).
- **Applied modulation ranges** (block control values):
  - filter cutoff: 0.00–0.69 → `800 · 2^fc` Hz = **800–1290 Hz** SVF lowpass
  - resonance: 0.00–0.30 → 0.12–0.27
  - amplitude: 0.00–0.35 → gain 0.72–0.91
  - pan: −0.80–+0.80 → constant-power balance
- **Mastering**: `master(target_lufs=-14.0, ceiling_db=-1.0)` → high-pass 30 Hz →
  glue → mono-safe stereo → LUFS normalize → true-peak limit −1 dBTP.

## Output Files
| File | Size | Description |
|------|------|-------------|
| `Audio/061-attractor-chorale-SP114-master.wav` | 4.07 MB | modulated + mastered, −14 LUFS / −1 dBTP |
| `Audio/061-attractor-chorale-SP114.ogg` | 123 KB | Opus 48 kbps voip (playback) |
| `Audio/dry_sp001_reference.wav` | 4.07 MB | FluidSynth dry reference |
| `Audio/mod_matrix_raw.wav` | 4.07 MB | post-modulation, pre-master |
| `MIDI/061-attractor-chorale.mid` | 1.5 KB | source MIDI (verbatim copy) |
| `Audio/stems/` | 4 WAVs | per-voice stems (track00/01/02_Recorder, track03_Electric_Bass_finger) |
| `provenance.json` | — | full params + steps + analysis |
| `Scripts/produce_sp114_cron.py` | — | this producer (self-archived) |

## Audio Analysis (mastered)
- **Duration**: 23.08 s (20.87 s music + FluidSynth release tail)
- **LUFS**: −14.03 · **True Peak**: −1.00 dB
- **Silence ratio**: 41.90% — **inherent to the source** (see below), NOT
  introduced by SP-114.
- **RMS**: 0.1351 (dry 0.1695; the SVF lowpass + softer pan reduces RMS slightly)
- **Stereo width ratio**: 0.155 (source is near-mono homophonic chorale; pan
  modulation adds mild movement)

### Silence profile (honest)
The 41.9% silence is a property of the *composition*, not the production:
- Every one of the 156 notes is a fixed **293 ms staccato eighth** (217 ticks),
  so the chorale is pointillistic — four voices of short plucks with real rests.
- The dry FluidSynth reference renders **41.53%** silence — the SP-114 pass
  changes it by only +0.37% (lowpass slightly trims decay tails).
- Per-second RMS map shows the sparse bars (density rises only in bars 7–8, the
  attractor "butterfly wing" climax) plus a legitimate 3 s release tail after
  the final note. No pathological mid-track dropout beyond the source's
  authored rests.

## Verification
- **Zero-drift**: source — all 4 note tracks = 15360 ticks (PASS)
- **Grid sync**: 0 off-grid pitched onsets (PASS)
- **Out-of-scale / out-of-chord**: 0 / 0 (PASS)
- **Pitch content**: FFT dominant-peak pitch-class hit rate **1.000** across all
  valid windows; mean harmonic energy (8 harmonics) **0.4124** vs dry **0.3966**
  — HE retention **1.04** (the lowpass slightly *concentrates* harmonic energy,
  ruling out noise). **Verdict: PASS**.
- **Modulation fingerprint**: per-second spectral centroid spread 698 Hz (the
  moving lowpass visibly sweeps brightness over time, deepening as A→B morph
  progresses). The width-spread metric is discarded — it divides side/(mid+ε)
  and blows up in the silent decay tail (near-zero mid, non-zero side); that is
  a fingerprint artifact, not an audio defect.
- Render is deterministic (seeded matrix RNG), pure-numpy/Engine DSP, no eval.

## Notes
- SP-114 has no audio `.process()` — it is control-only. The production layer
  was realised by consuming `ModMatrix.evaluate()` output and driving the
  `StateVariableFilter` + VCA + pan chain block-wise, which is the intended
  separation (routing logic vs. audio backend).
- Slowest stages: block-wise SVF (~1.8 M sample iterations) + `master()`'s LUFS
  metering — ran in the background, ~3 min wall total.
- Source already passed its own build audit; no composition rework required.
