# REPORT -- 363-balkan-spectral-rework

- **Project:** 363-balkan-spectral-rework (363)
- **Style:** balkan (Balkan G Dorian -- rework of 228-balkan-spectral)
- **Method:** 051 -- Spectral Graph Laplacian Mapping (SGLM) (Layer: **concrete**, Paradigm: Rules-Based)
- **Generative signature:** 051 -- G-Dorian spectral-order walk: Fiedler vector (v1) sorts the 7 degrees of a circle-of-fifths affinity graph into a 'spectral scale' -> clarinet lead contour; 2nd eigenvector (v2) is the counter-axis -> violin counterline; algebraic connectivity lambda_1 is the harmonic-tension scalar (HOME high / TENSE low) -> section function + density. 8 sections trip through two spectral connectivity regimes (cycle-degenerate tonic-boost graph morph) on the 7/8 dajcovo (2+2+3) pulse.
- **Form:** 8 sections x 4 bars = 32 bars (Intro:4, VerseA:4, LiftA:4, VerseB:4, Dance:4, Dance2:4, Bridge:4, Coda:4)
- **Harmoniser:** `abstract`, compose_order=harmony-first (source: template)
- **Key:** G Dorian (G A Bb C D E F) -- raised 6th = bright major IV | **Meter:** 7/8 (dajcovo 2+2+3) | **BPM:** 132
- **Seed:** 20261224 | **Hz seed:** 20261224

## Rework audit (source 228 passed 5 of 6 standards)
- engine (UnitMatrixComposer) PASS, zero-drift PASS, grid PASS, 4-voice PASS, two-phase PASS
- only FAIL: missing root provenance.json + index.html -> now written
- mode: EXTENSION (composition already canonical; identity preserved + lengthened 24 -> 32 bars)

## Method 051 -- Spectral Graph Laplacian Mapping (SGLM)
- G-Dorian spectral-order walk: the Fiedler vector of a circle-of-fifths affinity graph sorts the 7 degrees into a spectral scale -> clarinet lead; the 2nd eigenvector is the counter-axis -> violin counterline; algebraic connectivity lambda_1 is the tension scalar -> section function + density.
- Section functions ['HOME', 'HOME', 'TURN', 'TENSE', 'TURN', 'TURN', 'TENSE', 'HOME'], density arc [7, 7, 6, 5, 6, 6, 5, 7].
- Two new sections (Dance2 retrograde grouping + Bridge with vi° dim colour) extend the form and vary the i-VII-IV turnaround.

## Voices (instrument registry)
- **Clarinet** -- Clarinet (program 71)
- **Violin** -- Violin (program 40)
- **Accordion** -- Accordion (program 21)
- **Bass** -- Double Bass (program 43)

## Chord progression (G Dorian) -- per-bar
- bar  0:    i root= 67 [2, 7, 10]  (tones [67, 70, 74])
- bar  1:    i root= 67 [2, 7, 10]  (tones [67, 70, 74])
- bar  2:    i root= 67 [2, 7, 10]  (tones [67, 70, 74])
- bar  3:    i root= 67 [2, 7, 10]  (tones [67, 70, 74])
- bar  4:    i root= 67 [2, 7, 10]  (tones [67, 70, 74])
- bar  5:  VII root= 77 [0, 5, 9]  (tones [77, 81, 84])
- bar  6:   IV root= 72 [0, 4, 7]  (tones [72, 76, 79])
- bar  7:    i root= 67 [2, 7, 10]  (tones [67, 70, 74])
- bar  8:   IV root= 72 [0, 4, 7]  (tones [72, 76, 79])
- bar  9:    v root= 74 [2, 5, 9]  (tones [74, 77, 81])
- bar 10:  VII root= 77 [0, 5, 9]  (tones [77, 81, 84])
- bar 11:    v root= 74 [2, 5, 9]  (tones [74, 77, 81])
- bar 12:    i root= 67 [2, 7, 10]  (tones [67, 70, 74])
- bar 13:  III root= 70 [2, 5, 10]  (tones [70, 74, 77])
- bar 14:  VII root= 77 [0, 5, 9]  (tones [77, 81, 84])
- bar 15:   IV root= 72 [0, 4, 7]  (tones [72, 76, 79])
- bar 16:   IV root= 72 [0, 4, 7]  (tones [72, 76, 79])
- bar 17:  VII root= 77 [0, 5, 9]  (tones [77, 81, 84])
- bar 18:    i root= 67 [2, 7, 10]  (tones [67, 70, 74])
- bar 19:    v root= 74 [2, 5, 9]  (tones [74, 77, 81])
- bar 20:    v root= 74 [2, 5, 9]  (tones [74, 77, 81])
- bar 21:   IV root= 72 [0, 4, 7]  (tones [72, 76, 79])
- bar 22:  VII root= 77 [0, 5, 9]  (tones [77, 81, 84])
- bar 23:    i root= 67 [2, 7, 10]  (tones [67, 70, 74])
- bar 24:    i root= 67 [2, 7, 10]  (tones [67, 70, 74])
- bar 25:  vi° root= 76 [4, 7, 10]  (tones [76, 79, 82])
- bar 26:  VII root= 77 [0, 5, 9]  (tones [77, 81, 84])
- bar 27:    v root= 74 [2, 5, 9]  (tones [74, 77, 81])
- bar 28:    i root= 67 [2, 7, 10]  (tones [67, 70, 74])
- bar 29:  VII root= 77 [0, 5, 9]  (tones [77, 81, 84])
- bar 30:   IV root= 72 [0, 4, 7]  (tones [72, 76, 79])
- bar 31:    i root= 67 [2, 7, 10]  (tones [67, 70, 74])

## Verification
- **Grid (perfect):** off-8th = 0/507 (must be 0)
- **Grid (humanized):** off-8th = 470/507 (must be > 0)
- **Zero-drift:** distinct track lengths = 1 (must be 1)
- **Harmony audit (perfect):**
  - Clarinet [in-scale-only]: PASS untagged=0 nonres=0 strong=0
  - Violin [in-scale-only]: PASS untagged=0 nonres=0 strong=0
  - Accordion [in-chord]: PASS untagged=0 nonres=0 strong=0
  - Bass [in-chord]: PASS untagged=0 nonres=0 strong=0
- **Humanization:**
  - seed=20261224
  - per-voice (timing_ms / vel / layback_ms, mean/max shift ticks):
    - Clarinet: 7.0ms / 7.0 / layback 1.0ms -- mean 5.058 max 23 ticks, vel-delta 5.304
    - Violin: 7.0ms / 6.0 / layback 1.0ms -- mean 4.391 max 15 ticks, vel-delta 4.543
    - Accordion: 7.0ms / 5.0 / layback 1.0ms -- mean 5.177 max 13 ticks, vel-delta 3.594
    - Bass: 10.0ms / 6.0 / layback 8.0ms -- mean 8.93 max 26 ticks, vel-delta 4.656

## Renders (mastered)
- 363-balkan-spectral-rework-phase1: LUFS=-14.00 dBTP=-1.90 silence=39.5% dur=52.9s (target -14.0 LUFS)
- 363-balkan-spectral-rework-perfect: LUFS=-14.01 dBTP=-1.00 silence=5.8% dur=53.5s (target -14.0 LUFS)
- 363-balkan-spectral-rework-humanized: LUFS=-14.04 dBTP=-1.00 silence=5.9% dur=53.5s (target -14.0 LUFS)

## Files
- MIDI/: `-phase1.mid`, `-perfect.mid`, `-humanized.mid` (+ provenance)
- Audio/: `-phase1.ogg`, `-perfect.ogg`, `-humanized.ogg` (+ WAV)
- Analysis/: `summary.json`, `grid_visualization.txt`
- `README.md`, `provenance.json`, `REPORT.md`, `index.html`
