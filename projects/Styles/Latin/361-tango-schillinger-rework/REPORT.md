# REPORT -- 361-tango-schillinger-rework

- **Project:** 361-tango-schillinger-rework (361)
- **Style:** latin (Latin tango -- rework of tango-classic-daily-2026-06-21)
- **Method:** 018 -- Schillinger System (rhythm interference) (Layer: **concrete**, Paradigm: Rules-Based)
- **Generative signature:** Schillinger resultant rhythm + chord-cycle pitch -- tango 3-3-2 lilt realised as a rhythm-interference resultant: a 3-group + 3-group + 2-group partition of the 8-eighth bar (Schillinger interference of 3/pulse vs 2/pulse spans), marcato accent at each group head, per-section regrouping (3+3+2 / 3+2+3 / 4+4) for variation across a 36-bar intro-A-A-B-A form.
- **Form:** intro-a-a-b-a -- 5 sections = 36 bars (Intro:4, A:8, A2:8, B:8, A3:8)
- **Harmoniser:** `chordarp`, compose_order=harmony-first (source: template)
- **Key:** A natural minor (aeolian; source harmonic-minor G# noted as dev.) ([9, 11, 0, 2, 4, 5, 7]) | **BPM:** 128
- **Seed:** 20261223 | **Hz seed:** 20261223

## Rework audit (source failed 4 standards)
- hand-rolled mido (FAIL) -> rebuilt via UnitMatrixComposer + realize spine
- zero-drift 4 distinct track lengths (FAIL) -> validate() gate now 1
- no phase1.mid (FAIL) -> exported
- no provenance.json/index.html (FAIL) -> written

## Method 018 -- Schillinger System (rhythm interference)
- The tango 3-3-2 syncopation is a Schillinger rhythm-interference resultant: an 8-eighth bar partitioned 3+3+2, a marcato accent at every group head. Per-section regrouping varies the lilt across the longer form (see below). Off-grid + aperiodic in phase 1 (jittered onsets); snapped to A natural minor + the 16th grid + strength-tiered chord tones by the realize spine in phase 2.
- Section grouping [[2, 2, 4], [3, 3, 2], [3, 2, 3], [4, 4], [3, 3, 2]], density arc [0.5, 0.72, 0.95, 0.72, 0.5].

## Voices (instrument registry)
- **Bandoneon** -- Tango Accordion (program 23)
- **Violin** -- Violin (program 40)
- **Piano** -- Acoustic Grand Piano (program 1)
- **Bass** -- Double Bass (program 43)
- **Drums** -- Drum Kit (channel 9, tango kit: side-stick marcato + kick + hats)

## Chord progression (`chordarp` harmoniser) -- per-bar
- bar  0:    i root= 57 [0, 4, 9]  (tones [57, 60, 64])
- bar  1:  VII root= 67 [2, 7, 11]  (tones [67, 71, 74])
- bar  2:   VI root= 65 [0, 5, 9]  (tones [65, 69, 72])
- bar  3:    v root= 64 [4, 7, 11]  (tones [64, 67, 71])
- bar  4:    i root= 57 [0, 4, 9]  (tones [57, 60, 64])
- bar  5:  VII root= 67 [2, 7, 11]  (tones [67, 71, 74])
- bar  6:   VI root= 65 [0, 5, 9]  (tones [65, 69, 72])
- bar  7:    v root= 64 [4, 7, 11]  (tones [64, 67, 71])
- bar  8:    i root= 57 [0, 4, 9]  (tones [57, 60, 64])
- bar  9:  VII root= 67 [2, 7, 11]  (tones [67, 71, 74])
- bar 10:   VI root= 65 [0, 5, 9]  (tones [65, 69, 72])
- bar 11:    v root= 64 [4, 7, 11]  (tones [64, 67, 71])
- bar 12:    i root= 57 [0, 4, 9]  (tones [57, 60, 64])
- bar 13:  VII root= 67 [2, 7, 11]  (tones [67, 71, 74])
- bar 14:   VI root= 65 [0, 5, 9]  (tones [65, 69, 72])
- bar 15:    v root= 64 [4, 7, 11]  (tones [64, 67, 71])
- bar 16:    i root= 57 [0, 4, 9]  (tones [57, 60, 64])
- bar 17:  VII root= 67 [2, 7, 11]  (tones [67, 71, 74])
- bar 18:   VI root= 65 [0, 5, 9]  (tones [65, 69, 72])
- bar 19:    v root= 64 [4, 7, 11]  (tones [64, 67, 71])
- bar 20:    i root= 57 [0, 4, 9]  (tones [57, 60, 64])
- bar 21:  VII root= 67 [2, 7, 11]  (tones [67, 71, 74])
- bar 22:   VI root= 65 [0, 5, 9]  (tones [65, 69, 72])
- bar 23:    v root= 64 [4, 7, 11]  (tones [64, 67, 71])
- bar 24:    i root= 57 [0, 4, 9]  (tones [57, 60, 64])
- bar 25:  VII root= 67 [2, 7, 11]  (tones [67, 71, 74])
- bar 26:   VI root= 65 [0, 5, 9]  (tones [65, 69, 72])
- bar 27:    v root= 64 [4, 7, 11]  (tones [64, 67, 71])
- bar 28:    i root= 57 [0, 4, 9]  (tones [57, 60, 64])
- bar 29:  VII root= 67 [2, 7, 11]  (tones [67, 71, 74])
- bar 30:   VI root= 65 [0, 5, 9]  (tones [65, 69, 72])
- bar 31:    v root= 64 [4, 7, 11]  (tones [64, 67, 71])
- bar 32:    i root= 57 [0, 4, 9]  (tones [57, 60, 64])
- bar 33:  VII root= 67 [2, 7, 11]  (tones [67, 71, 74])
- bar 34:   VI root= 65 [0, 5, 9]  (tones [65, 69, 72])
- bar 35:    v root= 64 [4, 7, 11]  (tones [64, 67, 71])

## Verification
- **Grid (perfect):** off-16th = 0/1518 (must be 0)
- **Grid (humanized):** off-16th = 1449/1518 (must be > 0)
- **Zero-drift:** distinct track lengths = 1 (must be 1)
- **Harmony audit (perfect):**
  - Bandoneon [in-scale-only]: PASS untagged=0 nonres=0 strong=0
  - Violin [in-scale-only]: PASS untagged=0 nonres=0 strong=0
  - Piano [in-chord]: PASS untagged=0 nonres=0 strong=0
  - Bass [in-chord]: PASS untagged=0 nonres=0 strong=0
- **Humanization:**
  - seed=20261223
  - per-voice (timing_ms / vel / layback_ms, mean/max shift ticks):
    - Bandoneon: 7.0ms / 5.0 / layback 2.0ms -- mean 5.183 max 29 ticks, vel-delta 3.339
    - Violin: 7.0ms / 6.0 / layback 2.0ms -- mean 4.861 max 17 ticks, vel-delta 4.759
    - Piano: 7.0ms / 5.0 / layback 2.0ms -- mean 7.201 max 20 ticks, vel-delta 4.103
    - Bass: 10.0ms / 6.0 / layback 8.0ms -- mean 10.292 max 27 ticks, vel-delta 4.458
    - Drums: 7.0ms / 6.0 / layback 2.0ms -- mean 5.793 max 22 ticks, vel-delta 5.056

## Renders (mastered)
- 361-tango-schillinger-rework-phase1: LUFS=-13.94 dBTP=-1.00 silence=58.9% dur=69.9s (target -13.0 LUFS)
- 361-tango-schillinger-rework-perfect: LUFS=-13.14 dBTP=-1.00 silence=5.0% dur=70.5s (target -13.0 LUFS)
- 361-tango-schillinger-rework-humanized: LUFS=-13.11 dBTP=-1.00 silence=4.9% dur=70.5s (target -13.0 LUFS)

## Files
- MIDI/: `-phase1.mid`, `-perfect.mid`, `-humanized.mid` (+ provenance)
- Audio/: `-phase1.ogg`, `-perfect.ogg`, `-humanized.ogg` (+ WAV)
- Analysis/: `summary.json`, `grid_visualization.txt`
- `README.md`, `provenance.json`, `REPORT.md`, `index.html`
