# REPORT — 346-ragtime-sawc

- **Project:** 346-ragtime-sawc (346)
- **Style:** ragtime
- **Method:** 160 — Self-Avoiding Walk Composition (SAWC) (Layer: **concrete**, Paradigm: Stochastic)
- **Generative signature:** self-avoiding lattice walk @ 8th/16th (syncopated, non-retracing pitch contour, pivot-on-trap)
- **Form:** strophic — 4 x 8 bars = 32 bars
- **Harmoniser:** `abstract` (source: template / 12TET subset walk), compose_order=harmony-first
- **Key:** C major | **BPM:** 120
- **Seed:** 2026121523 | **Hz seed:** 2026121523

## Selection
- Method 160 (SAWC) is a *concrete, stochastic* method: a self-avoiding
  walk on a pitch-lattice whose contour never retraces, pivoting to a
  fresh site when trapped. Not used in the last 7 days.
- Form `strophic` (folk/chanson ragtime hint) — 4 verses, NOT verse-chorus.
- Harmoniser `abstract` (12TET subset walk under a tension curve) — the
  four harmonisers produce four textures; abstract = register-spread
  subset block, distinct from last night's functional close-triad pad.

## Voices (instrument registry)
- **Lead** — Honky-tonk Piano (program 3)
- **Counter** — Clarinet (program 71)
- **Pad** — Acoustic Grand Piano (program 1)
- **Bass** — Acoustic Bass (program 32)
- **Arp** — Banjo (program 105)
- **Drums** — Drum Kit (program 0) [ch 9 drums]

## Chord progression (per-bar pitch-class sets)
- bar  0: [0, 4, 7]  (tones [48, 52, 55])
- bar  1: [0, 4, 9]  (tones [48, 52, 57])
- bar  2: [0, 5, 9]  (tones [48, 53, 57])
- bar  3: [2, 5, 9]  (tones [50, 53, 57])
- bar  4: [0, 4, 9]  (tones [48, 52, 57])
- bar  5: [0, 4, 7]  (tones [48, 52, 55])
- bar  6: [0, 4, 9]  (tones [48, 52, 57])
- bar  7: [0, 4, 7]  (tones [48, 52, 55])
- bar  8: [0, 4, 9]  (tones [48, 52, 57])
- bar  9: [0, 4, 7]  (tones [48, 52, 55])
- bar 10: [0, 5, 9]  (tones [48, 53, 57])
- bar 11: [0, 4, 9]  (tones [48, 52, 57])
- bar 12: [0, 4, 7]  (tones [48, 52, 55])
- bar 13: [0, 4, 9]  (tones [48, 52, 57])
- bar 14: [0, 4, 7]  (tones [48, 52, 55])
- bar 15: [0, 4, 9]  (tones [48, 52, 57])
- bar 16: [0, 5, 9]  (tones [48, 53, 57])
- bar 17: [0, 4, 9]  (tones [48, 52, 57])
- bar 18: [0, 4, 7]  (tones [48, 52, 55])
- bar 19: [0, 4, 9]  (tones [48, 52, 57])
- bar 20: [0, 5, 9]  (tones [48, 53, 57])
- bar 21: [0, 4, 7]  (tones [48, 52, 55])
- bar 22: [2, 5, 9]  (tones [50, 53, 57])
- bar 23: [0, 4, 7]  (tones [48, 52, 55])
- bar 24: [2, 5, 9]  (tones [50, 53, 57])
- bar 25: [0, 4, 9]  (tones [48, 52, 57])
- bar 26: [2, 5, 9]  (tones [50, 53, 57])
- bar 27: [0, 5, 9]  (tones [48, 53, 57])
- bar 28: [0, 4, 9]  (tones [48, 52, 57])
- bar 29: [2, 5, 9]  (tones [50, 53, 57])
- bar 30: [0, 4, 7]  (tones [48, 52, 55])
- bar 31: [0, 5, 9]  (tones [48, 53, 57])

## Verification
- **Grid (perfect):** off-16th = 0/771
- **Grid (humanized):** off-16th = 667/771 (must be > 0)
- **Zero-drift:** distinct track lengths = 1 (must be 1)
- **Harmony audit (perfect):**
  - track1 [in-scale-only]: PASS untagged=0 nonres=0 strong=0
  - track2 [in-scale-only]: PASS untagged=0 nonres=0 strong=0
  - track3 [in-chord]: PASS untagged=0 nonres=0 strong=0
  - track4 [in-chord]: PASS untagged=0 nonres=0 strong=0
  - track5 [in-chord]: PASS untagged=0 nonres=0 strong=0
- **Humanization:** seed=2026121523, profiles={'Lead': {'seed': 204638273823, 'profile': {'timing_sigma_ms': 7.0, 'velocity_sigma': 5.0, 'duration_scale': 1.0, 'duration_sigma': 0.015, 'layback_ms': 1.0, 'phrase_corr': 0.4, 'velocity_min': 20, 'velocity_max': 127, 'couple_thresh': 15.0}, 'n_notes': 146, 'mean_abs_shift_ticks': 4.329, 'max_abs_shift_ticks': 20, 'mean_abs_vel_delta': 4.164, 'timing_sigma_ticks': 6.72}, 'Counter': {'seed': 204638273824, 'profile': {'timing_sigma_ms': 7.0, 'velocity_sigma': 7.0, 'duration_scale': 1.0, 'duration_sigma': 0.02, 'layback_ms': 1.0, 'phrase_corr': 0.4, 'velocity_min': 20, 'velocity_max': 127, 'couple_thresh': 15.0}, 'n_notes': 73, 'mean_abs_shift_ticks': 4.52, 'max_abs_shift_ticks': 12, 'mean_abs_vel_delta': 5.411, 'timing_sigma_ticks': 6.72}, 'Pad': {'seed': 204638273825, 'profile': {'timing_sigma_ms': 7.0, 'velocity_sigma': 5.0, 'duration_scale': 1.0, 'duration_sigma': 0.015, 'layback_ms': 1.0, 'phrase_corr': 0.4, 'velocity_min': 20, 'velocity_max': 127, 'couple_thresh': 15.0}, 'n_notes': 96, 'mean_abs_shift_ticks': 4.479, 'max_abs_shift_ticks': 17, 'mean_abs_vel_delta': 4.396, 'timing_sigma_ticks': 6.72}, 'Bass': {'seed': 204638273826, 'profile': {'timing_sigma_ms': 5.0, 'velocity_sigma': 4.0, 'duration_scale': 1.0, 'duration_sigma': 0.01, 'layback_ms': 8.0, 'phrase_corr': 0.4, 'velocity_min': 20, 'velocity_max': 127, 'couple_thresh': 15.0}, 'n_notes': 128, 'mean_abs_shift_ticks': 7.711, 'max_abs_shift_ticks': 19, 'mean_abs_vel_delta': 3.0, 'timing_sigma_ticks': 4.8}, 'Arp': {'seed': 204638273827, 'profile': {'timing_sigma_ms': 7.0, 'velocity_sigma': 6.0, 'duration_scale': 1.0, 'duration_sigma': 0.02, 'layback_ms': 1.0, 'phrase_corr': 0.4, 'velocity_min': 20, 'velocity_max': 127, 'couple_thresh': 15.0}, 'n_notes': 64, 'mean_abs_shift_ticks': 5.297, 'max_abs_shift_ticks': 15, 'mean_abs_vel_delta': 4.734, 'timing_sigma_ticks': 6.72}, 'Drums': {'seed': 204638273828, 'profile': {'timing_sigma_ms': 2.0, 'velocity_sigma': 4.0, 'duration_scale': 1.0, 'duration_sigma': 0.008, 'layback_ms': 0.0, 'phrase_corr': 0.4, 'velocity_min': 20, 'velocity_max': 127, 'couple_thresh': 15.0}, 'n_notes': 264, 'mean_abs_shift_ticks': 1.205, 'max_abs_shift_ticks': 5, 'mean_abs_vel_delta': 3.087, 'timing_sigma_ticks': 1.92}}

## Renders (mastered)
- 346-ragtime-sawc-phase1: LUFS=-15.08 dBTP=-1.00 silence=38.9% dur=66.1s
- 346-ragtime-sawc-perfect: LUFS=-14.00 dBTP=-1.00 silence=15.7% dur=75.5s
- 346-ragtime-sawc-humanized: LUFS=-14.02 dBTP=-1.00 silence=15.6% dur=75.5s

## Variation
- Lead + counter routed through the realization spine with
  `variation="style"` (ragtime + method 160 -> pc-preserving
  transpose/octave_displace, stochastic paradigm). Pitch-changing
  transforms are explicit-only and were NOT auto-applied.

## Files
- MIDI/: `-phase1.mid`, `-perfect.mid`, `-humanized.mid` (+ provenance)
- Audio/: `-phase1.ogg`, `-perfect.ogg`, `-humanized.ogg` (+ WAV)
- Analysis/: `summary.json`, `grid_visualization.txt`
