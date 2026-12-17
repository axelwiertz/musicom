# REPORT — 349-funk-contour-rework

- **Project:** 349-funk-contour-rework (349)
- **Source:** 220-funk-contour-groove (Funk / method 095) — extension
- **Style:** funk
- **Method:** 095 — Contour Theory Composition (CTC) (Layer: **abstract**, Paradigm: Contour/Shape-based)
- **Generative signature:** Contour Segments (CSeg rank series) + Contour Adjacency Series (+/-/0 direction string), transformed under the dihedral group {I,R,RI}; E-minor-pentatonic realization
- **Form:** contour-8 — 8 x 4 bars = 32 bars
- **Harmoniser:** `chordarp`, compose_order=harmony-first
- **Key:** Em (E-minor-pentatonic melodic DNA [4, 7, 9, 11, 2]) | **BPM:** 100
- **Seed:** 2026121743 | **Hz seed:** 2026121743

## Rework decision
- Audit of 220: standards 1-5 pass (engine/zero-drift/grid/5-voice/
  two-phase). Only standard 6 (index.html) missing -> docs-only gap.
  Extension chosen (not redesign): preserve identity, lengthen + vary.

## What changed vs source
- 6 -> 8 contour-band sections (32 bars; +2 templates wave/archvalley).
- Harmony now harmoniser-voiced (`chordarp`) instead of hand-rolled
  palettes; lead/counter snap through the realization spine.
- Layer split: pentatonic melody (Lead/Counter) over aeolian harmony
  (Pad/Bass) — both E-minor, audited separately.
- Dual-version export (perfect + humanized) + per-artifact provenance
  + index.html dashboard (all missing in the source).

## Contour templates
- Intro        oscillate    CSeg=[0, 3, 1, 2]  CAS=+-+
- Theme        arch         CSeg=[0, 2, 3, 1]  CAS=++-
- Variation    valley       CSeg=[2, 1, 0, 3]  CAS=--+
- Development  chaos        CSeg=[1, 3, 0, 2]  CAS=+-+
- Bridge       wave         CSeg=[0, 3, 2, 1]  CAS=+--
- Climax       rising       CSeg=[0, 1, 2, 3]  CAS=+++
- Coda         falling      CSeg=[3, 2, 1, 0]  CAS=---
- Outro        archvalley   CSeg=[0, 2, 1, 3]  CAS=+-+

## Voices (instrument registry)
- **Lead** — Trumpet (program 56)
- **Counter** — Tenor Saxophone (program 66)
- **Pad** — Clavi (program 7)
- **Bass** — Double Bass (program 43)
- **Drums** — Drum Kit (program 0) [ch 9 drums]

## Chord progression (harmoniser) — per-bar pitch classes
- bar  0: [4, 7, 11]  (tones [52, 55, 59])
- bar  1: [2, 6, 11]  (tones [59, 62, 66])
- bar  2: [2, 7, 11]  (tones [55, 59, 62])
- bar  3: [0, 4, 9]  (tones [57, 60, 64])
- bar  4: [2, 6, 11]  (tones [59, 62, 66])
- bar  5: [4, 7, 11]  (tones [52, 55, 59])
- bar  6: [2, 6, 11]  (tones [59, 62, 66])
- bar  7: [0, 4, 7]  (tones [60, 64, 67])
- bar  8: [4, 7, 11]  (tones [52, 55, 59])
- bar  9: [2, 6, 11]  (tones [59, 62, 66])
- bar 10: [0, 4, 7]  (tones [60, 64, 67])
- bar 11: [0, 4, 9]  (tones [57, 60, 64])
- bar 12: [2, 6, 11]  (tones [59, 62, 66])
- bar 13: [0, 4, 7]  (tones [60, 64, 67])
- bar 14: [0, 4, 9]  (tones [57, 60, 64])
- bar 15: [4, 7, 11]  (tones [52, 55, 59])
- bar 16: [0, 4, 7]  (tones [60, 64, 67])
- bar 17: [4, 7, 11]  (tones [52, 55, 59])
- bar 18: [0, 4, 9]  (tones [57, 60, 64])
- bar 19: [4, 7, 11]  (tones [52, 55, 59])
- bar 20: [2, 6, 11]  (tones [59, 62, 66])
- bar 21: [0, 4, 7]  (tones [60, 64, 67])
- bar 22: [2, 6, 11]  (tones [59, 62, 66])
- bar 23: [2, 7, 11]  (tones [55, 59, 62])
- bar 24: [0, 4, 9]  (tones [57, 60, 64])
- bar 25: [2, 6, 11]  (tones [59, 62, 66])
- bar 26: [0, 4, 7]  (tones [60, 64, 67])
- bar 27: [0, 4, 9]  (tones [57, 60, 64])
- bar 28: [4, 7, 11]  (tones [52, 55, 59])
- bar 29: [2, 6, 11]  (tones [59, 62, 66])
- bar 30: [0, 4, 9]  (tones [57, 60, 64])
- bar 31: [4, 7, 11]  (tones [52, 55, 59])

## Verification
- **Grid (perfect):** off-16th = 0/2518
- **Grid (humanized):** off-16th = 2205/2518 (must be > 0)
- **Zero-drift:** distinct track lengths = 1 (must be 1)
- **Harmony audit (perfect):**
  - Lead [in-scale-only]: PASS untagged=0 nonres=0 strong=0
  - Counter [in-scale-only]: PASS untagged=0 nonres=0 strong=0
  - Pad [in-chord]: PASS untagged=0 nonres=0 strong=0
  - Bass [in-chord]: PASS untagged=0 nonres=0 strong=0
- **Humanization:** seed=2026121743

## Renders (mastered)
- 349-funk-contour-rework-phase1: LUFS=-14.03 dBTP=-1.00 silence=14.6% dur=79.0s
- 349-funk-contour-rework-perfect: LUFS=-13.63 dBTP=-1.00 silence=3.8% dur=79.4s
- 349-funk-contour-rework-humanized: LUFS=-14.09 dBTP=-1.00 silence=4.4% dur=79.4s

## Files
- MIDI/: `-phase1.mid`, `-perfect.mid`, `-humanized.mid` (+ provenance)
- Audio/: `-phase1.ogg`, `-perfect.ogg`, `-humanized.ogg` (+ WAV)
- Analysis/: `summary.json`, `grid_visualization.txt`
- `index.html` dashboard, `README.md`, `params.json`
