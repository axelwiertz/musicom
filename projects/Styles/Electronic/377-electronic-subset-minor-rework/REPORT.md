# REPORT -- 377-electronic-subset-minor-rework

- **Project:** 377-electronic-subset-minor-rework (377)
- **Style:** electronic (A natural minor -- rework of 089-electronic-subset-minor)
- **Method:** ABS-002 -- Subset Walker (abstract layer) (Layer: **abstract**, Paradigm: Rules-Based)
- **Generative signature:** ABS-002 -- A-natural-minor subset walk: each onset draws a pitch class from the ACTIVE chord's pc field (the subset-network walk is directly audible in the marimba lead); a drifting register-height (pitch_index) + off-grid onset jitter carry the walk's contour character. 8 sections trip a seeded functional A-minor progression (i-iv-i-VI-VII circle) with a tension curve then a rules-layer cadence close.
- **Form:** 8 sections x 4 bars = 32 bars (Intro:4, VerseA:4, Lift:4, VerseB:4, Dance:4, Dance2:4, Bridge:4, Coda:4)
- **Harmoniser:** `functional`, compose_order=harmony-first (source: template)
- **Key:** A natural minor (A B C D E F G) | **Meter:** 4/4 | **BPM:** 112
- **Seed:** 20261231 | **Hz seed:** 20261231

## Rework audit (source 089 passed 5 of 6 standards)
- engine (UnitMatrixComposer) PASS, zero-drift PASS, grid PASS, 6-voice PASS, two-phase PASS
- only FAIL: missing root provenance.json + index.html -> now written
- mode: EXTENSION (composition already canonical; identity preserved + lengthened 24 -> 32 bars)

## Method ABS-002 -- Subset Walker (abstract layer)
- A-natural-minor subset walk: each onset draws its pitch class from the ACTIVE chord's pc field (subset-network walk directly audible in the marimba lead); a drifting register-height + off-grid onset jitter carry the contour. Phase 2 snaps via the shared realize spine.
- Section function ['HOME', 'HOME', 'TURN', 'TENSE', 'TURN', 'TURN', 'TENSE', 'HOME'], density arc [4, 5, 6, 7, 7, 6, 5, 6].
- Two new sections (Dance2 retrograde subset + Bridge with the VII-G-major colour) extend the form and vary the i-iv-VI-VII turnaround.

## Voices (instrument registry)
- **Marimba** -- Marimba (program 12)
- **Clarinet** -- Clarinet (program 71)
- **Cello** -- Cello (program 42)
- **Dulcimer** -- Dulcimer (program 15)
- **Bass** -- Double Bass (program 43)
- **Drums** -- Drum Kit (program 0)

## Chord progression (A natural minor) -- per-bar
- bar  0: root= 57 qual=  min [0, 4, 9]  (tones [57, 60, 64])
- bar  1: root= 62 qual=  min [2, 5, 9]  (tones [62, 65, 69])
- bar  2: root= 64 qual=  min [4, 7, 11]  (tones [64, 67, 71])
- bar  3: root= 60 qual=  maj [0, 4, 7]  (tones [60, 64, 67])
- bar  4: root= 57 qual=  min [0, 4, 9]  (tones [57, 60, 64])
- bar  5: root= 64 qual=  min [4, 7, 11]  (tones [64, 67, 71])
- bar  6: root= 60 qual=  maj [0, 4, 7]  (tones [60, 64, 67])
- bar  7: root= 62 qual=  min [2, 5, 9]  (tones [62, 65, 69])
- bar  8: root= 64 qual=  min [4, 7, 11]  (tones [64, 67, 71])
- bar  9: root= 57 qual=  min [0, 4, 9]  (tones [57, 60, 64])
- bar 10: root= 62 qual=  min [2, 5, 9]  (tones [62, 65, 69])
- bar 11: root= 64 qual=  min [4, 7, 11]  (tones [64, 67, 71])
- bar 12: root= 57 qual=  min [0, 4, 9]  (tones [57, 60, 64])
- bar 13: root= 64 qual=  min [4, 7, 11]  (tones [64, 67, 71])
- bar 14: root= 60 qual=  maj [0, 4, 7]  (tones [60, 64, 67])
- bar 15: root= 62 qual=  min [2, 5, 9]  (tones [62, 65, 69])
- bar 16: root= 57 qual=  min [0, 4, 9]  (tones [57, 60, 64])
- bar 17: root= 64 qual=  min [4, 7, 11]  (tones [64, 67, 71])
- bar 18: root= 57 qual=  min [0, 4, 9]  (tones [57, 60, 64])
- bar 19: root= 64 qual=  min [4, 7, 11]  (tones [64, 67, 71])
- bar 20: root= 65 qual=  maj [0, 5, 9]  (tones [65, 69, 72])
- bar 21: root= 64 qual=  min [4, 7, 11]  (tones [64, 67, 71])
- bar 22: root= 60 qual=  maj [0, 4, 7]  (tones [60, 64, 67])
- bar 23: root= 65 qual=  maj [0, 5, 9]  (tones [65, 69, 72])
- bar 24: root= 64 qual=  min [4, 7, 11]  (tones [64, 67, 71])
- bar 25: root= 57 qual=  min [0, 4, 9]  (tones [57, 60, 64])
- bar 26: root= 64 qual=  min [4, 7, 11]  (tones [64, 67, 71])
- bar 27: root= 57 qual=  min [0, 4, 9]  (tones [57, 60, 64])
- bar 28: root= 64 qual=  min [4, 7, 11]  (tones [64, 67, 71])
- bar 29: root= 60 qual=  maj [0, 4, 7]  (tones [60, 64, 67])
- bar 30: root= 62 qual=  min [2, 5, 9]  (tones [62, 65, 69])
- bar 31: root= 57 qual=  min [0, 4, 9]  (tones [57, 60, 64])

## Verification
- **Grid (perfect):** off-16th = 0/1093 (must be 0)
- **Grid (humanized):** off-16th = 926/1093 (must be > 0)
- **Zero-drift:** distinct track lengths = 1 (must be 1)
- **Harmony audit (perfect):**
  - Marimba [in-scale-only]: PASS untagged=0 nonres=0 strong=0
  - Clarinet [in-scale-only]: PASS untagged=0 nonres=0 strong=0
  - Cello [in-chord]: PASS untagged=0 nonres=0 strong=0
  - Dulcimer [in-chord]: PASS untagged=0 nonres=0 strong=0
  - Bass [in-chord]: PASS untagged=0 nonres=0 strong=0
- **Humanization:**
  - seed=20261231
  - per-voice (timing_ms / vel / layback_ms, mean/max shift ticks):
    - Marimba: 7.0ms / 5.0 / layback 1.0ms -- mean 4.35 max 14 ticks, vel-delta 3.661
    - Clarinet: 7.0ms / 7.0 / layback 1.0ms -- mean 3.878 max 16 ticks, vel-delta 5.144
    - Cello: 7.0ms / 6.0 / layback 1.0ms -- mean 4.365 max 12 ticks, vel-delta 4.604
    - Dulcimer: 7.0ms / 5.0 / layback 1.0ms -- mean 4.49 max 14 ticks, vel-delta 4.427
    - Bass: 10.0ms / 6.0 / layback 8.0ms -- mean 7.156 max 20 ticks, vel-delta 4.344
    - Drums: 2.0ms / 4.0 / layback 0.0ms -- mean 1.269 max 5 ticks, vel-delta 2.985

## Renders (mastered)
- 377-electronic-subset-minor-rework-phase1: LUFS=-14.00 dBTP=-1.66 silence=11.2% dur=71.7s (target -14.0 LUFS)
- 377-electronic-subset-minor-rework-perfect: LUFS=-14.13 dBTP=-1.00 silence=6.9% dur=73.5s (target -14.0 LUFS)
- 377-electronic-subset-minor-rework-humanized: LUFS=-14.15 dBTP=-1.00 silence=7.0% dur=73.5s (target -14.0 LUFS)

## Files
- MIDI/: `-phase1.mid`, `-perfect.mid`, `-humanized.mid` (+ provenance)
- Audio/: `-phase1.ogg`, `-perfect.ogg`, `-humanized.ogg` (+ WAV)
- Analysis/: `summary.json`, `grid_visualization.txt`
- `README.md`, `provenance.json`, `REPORT.md`, `index.html`
