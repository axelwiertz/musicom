# REPORT — 352-classical-rhyme-density

- **Project:** 352-classical-rhyme-density (352)
- **Style:** classical
- **Method:** 009 — Rhyme Density Control (Layer: **concrete**, Paradigm: Rules-Based)
- **Generative signature:** Fixed 4-note 'rhyme' contour recurs at controlled density (A=0.80 / B=0.35 / A=0.75) interleaved with a developmental random walk; G-major classical realization @ 16th
- **Form:** aba — 3 x 8 bars = 24 bars
- **Harmoniser:** `chordarp`, compose_order=harmony-first (source: template — chord+arp+bass arranger)
- **Key:** G major ([7, 9, 11, 0, 2, 4, 6]) | **BPM:** 120
- **Seed:** 2026121823 | **Hz seed:** 2026121823

## Why this piece differs from last night
- 350 was a CONCRETE isorhythmic method (032 talea x color) with `functional` close-triad pad; tonight is a fresh CONCRETE method (009 Rhyme Density Control) with `chordarp` chord+arp+bass texture — a different method paradigm AND a richer, spread harmony texture.

## Method 009 — Rhyme Density Control
- **Rhyme** (motto): [0.3, 0.55, 0.42, 0.28] — a fixed 4-note arch contour at 16th positions [0, 3, 6, 9].
- **Density** (the control knob): [0.8, 0.35, 0.75] per section — the rhyme recurs densely in A (0.80/0.75) and thins to near free-verse in B (0.35).
- Each bar is a **rhyme bar** (motto recurs, perfect or slant/transposed) or a **free bar** (developmental random walk).
- Poetic analogy: AABB-couplet steadiness in A vs free verse in B.

## Voices (instrument registry)
- **Lead** — Violin (program 40)
- **Pad** — String Ensemble 1 (program 48)
- **Bass** — Cello (program 42)
- **Arp** — Orchestral Harp (program 46)
- **Timpani** — Timpani (program 47)

## Chord progression (chordarp harmoniser) — per-bar pitch classes
- bar  0: [2, 7, 11]  (tones [55, 59, 62])
- bar  1: [0, 4, 7]  (tones [60, 64, 67])
- bar  2: [2, 6, 9]  (tones [62, 66, 69])
- bar  3: [4, 7, 11]  (tones [64, 67, 71])
- bar  4: [0, 4, 7]  (tones [60, 64, 67])
- bar  5: [2, 6, 9]  (tones [62, 66, 69])
- bar  6: [2, 7, 11]  (tones [55, 59, 62])
- bar  7: [2, 6, 11]  (tones [59, 62, 66])
- bar  8: [4, 7, 11]  (tones [64, 67, 71])
- bar  9: [0, 4, 7]  (tones [60, 64, 67])
- bar 10: [2, 6, 9]  (tones [62, 66, 69])
- bar 11: [2, 7, 11]  (tones [55, 59, 62])
- bar 12: [0, 4, 7]  (tones [60, 64, 67])
- bar 13: [2, 6, 9]  (tones [62, 66, 69])
- bar 14: [2, 7, 11]  (tones [55, 59, 62])
- bar 15: [2, 6, 9]  (tones [62, 66, 69])
- bar 16: [2, 7, 11]  (tones [55, 59, 62])
- bar 17: [0, 4, 7]  (tones [60, 64, 67])
- bar 18: [2, 6, 9]  (tones [62, 66, 69])
- bar 19: [2, 6, 11]  (tones [59, 62, 66])
- bar 20: [4, 7, 11]  (tones [64, 67, 71])
- bar 21: [2, 6, 9]  (tones [62, 66, 69])
- bar 22: [2, 6, 9]  (tones [62, 66, 69])
- bar 23: [2, 7, 11]  (tones [55, 59, 62])

## Verification
- **Grid (perfect):** off-16th = 0/1123 (must be 0)
- **Grid (humanized):** off-16th = 1049/1123 (must be > 0)
- **Zero-drift:** distinct track lengths = 1 (must be 1)
- **Harmony audit (perfect):**
  - Lead [in-scale-only]: PASS untagged=0 nonres=0 strong=0
  - Pad [in-chord]: PASS untagged=0 nonres=0 strong=0
  - Bass [in-chord]: PASS untagged=0 nonres=0 strong=0
  - Arp [in-chord]: PASS untagged=0 nonres=0 strong=0
  - Timpani [in-chord]: PASS untagged=0 nonres=0 strong=0
- **Humanization:**
  - seed=2026121823

## Renders (mastered)
- 352-classical-rhyme-density-phase1: LUFS=-18.00 dBTP=-1.40 silence=17.1% dur=50.5s (target -18.0 LUFS)
- 352-classical-rhyme-density-perfect: LUFS=-18.00 dBTP=-3.85 silence=16.3% dur=58.8s (target -18.0 LUFS)
- 352-classical-rhyme-density-humanized: LUFS=-18.00 dBTP=-3.62 silence=16.5% dur=58.8s (target -18.0 LUFS)

## Files
- MIDI/: `-phase1.mid`, `-perfect.mid`, `-humanized.mid` (+ provenance)
- Audio/: `-phase1.ogg`, `-perfect.ogg`, `-humanized.ogg` (+ WAV)
- Analysis/: `summary.json`, `grid_visualization.txt`
- `README.md`, `params.json`, `REPORT.md`
