# REPORT — 351-trap-schillinger-rework

- **Project:** 351-trap-schillinger-rework (351)
- **Source:** 242-trap-phase (Trap / Method 026 Deconstructive Phase-Shift Minimalism)
- **Style:** trap
- **Method:** 018 — Schillinger Resultants (Layer: **concrete**, Paradigm: Rules-Based)
- **Generative signature:** Schillinger resultant of interference: union of two periodic onset streams (periods a x b) per bar -> syncopated 16th grid; chord-cycle pitch (cyclic arpeggio contour) snapped to D-minor 7th chords
- **Form:** cinematic-build-extended — 7 sections = 40 bars (source: 5 sections = 32 bars)
- **Harmoniser:** `functional`, compose_order=harmony-first
- **Key:** D natural minor ([2, 4, 5, 7, 9, 10, 0]) | **BPM:** 140
- **Seed:** 2026121841 | **Hz seed:** 2026121841

## Why this piece differs from last night
- 350 was Tango (032 Isorhythmic Talea-Color, functional close-triad);
  tonight is Trap (018 Schillinger Resultants) — a rhythm-interference
  method (union of two period streams) with chord-cycle pitch.

## Method 018 — Schillinger Resultants
- **Resultant r(a,b):** sorted union of two periodic onset streams of
  periods a and b (16th units) within one bar. For coprime a,b the union
  holds a+b-1 attacks — the 'resultant' interference grid.
- **Per-section generators:** Intro:r(4,4), Build:r(4,3), Rise:r(3,5), Peak:r(2,5), Breakdown:r(4,3), Rebuild:r(2,3), Resolve:r(4,4)
- **Chord-cycle pitch:** id + cyclic arpeggio contour [0.0, 0.3, 0.55, 0.85, 0.7, 0.4, 0.22, 0.08] mapped to the bar's 7th chord then snapped to scale.

## Voices (instrument registry)
- **Lead** — Electric Piano 1 (program 4)
- **Counter** — Tinkle Bell (program 112)
- **Pad** — Pad 1 (new age) (program 88)
- **Bass** — Electric Bass (finger) (program 33)
- **Drums** — Drum Kit (program 0) [ch 9 drums]

## Chord progression (per-bar pitch classes)
- bar  0: [2, 5, 9]  (tones [50, 53, 57])
- bar  1: [2, 5, 10]  (tones [58, 62, 65])
- bar  2: [0, 5, 9]  (tones [53, 57, 60])
- bar  3: [0, 4, 7]  (tones [60, 64, 67])
- bar  4: [2, 5, 9]  (tones [50, 53, 57])
- bar  5: [2, 5, 10]  (tones [58, 62, 65])
- bar  6: [0, 5, 9]  (tones [53, 57, 60])
- bar  7: [0, 4, 7]  (tones [60, 64, 67])
- bar  8: [2, 5, 9]  (tones [50, 53, 57])
- bar  9: [2, 5, 10]  (tones [58, 62, 65])
- bar 10: [0, 5, 9]  (tones [53, 57, 60])
- bar 11: [0, 4, 7]  (tones [60, 64, 67])
- bar 12: [2, 5, 9]  (tones [50, 53, 57])
- bar 13: [2, 5, 10]  (tones [58, 62, 65])
- bar 14: [0, 5, 9]  (tones [53, 57, 60])
- bar 15: [0, 4, 7]  (tones [60, 64, 67])
- bar 16: [2, 5, 9]  (tones [50, 53, 57])
- bar 17: [2, 5, 10]  (tones [58, 62, 65])
- bar 18: [0, 5, 9]  (tones [53, 57, 60])
- bar 19: [0, 4, 7]  (tones [60, 64, 67])
- bar 20: [2, 5, 9]  (tones [50, 53, 57])
- bar 21: [2, 5, 10]  (tones [58, 62, 65])
- bar 22: [0, 5, 9]  (tones [53, 57, 60])
- bar 23: [0, 4, 7]  (tones [60, 64, 67])
- bar 24: [2, 5, 9]  (tones [50, 53, 57])
- bar 25: [2, 5, 10]  (tones [58, 62, 65])
- bar 26: [0, 5, 9]  (tones [53, 57, 60])
- bar 27: [0, 4, 7]  (tones [60, 64, 67])
- bar 28: [2, 5, 9]  (tones [50, 53, 57])
- bar 29: [2, 5, 10]  (tones [58, 62, 65])
- bar 30: [0, 5, 9]  (tones [53, 57, 60])
- bar 31: [0, 4, 7]  (tones [60, 64, 67])
- bar 32: [2, 5, 9]  (tones [50, 53, 57])
- bar 33: [2, 5, 10]  (tones [58, 62, 65])
- bar 34: [0, 5, 9]  (tones [53, 57, 60])
- bar 35: [0, 4, 7]  (tones [60, 64, 67])
- bar 36: [2, 5, 9]  (tones [50, 53, 57])
- bar 37: [2, 5, 10]  (tones [58, 62, 65])
- bar 38: [0, 5, 9]  (tones [53, 57, 60])
- bar 39: [0, 4, 7]  (tones [60, 64, 67])

## Verification
- **Grid (perfect):** off-16th = 0/823 (must be 0)
- **Grid (humanized):** off-16th = 808/823 (must be > 0)
- **Zero-drift:** distinct track lengths = 1 (must be 1)
- **Harmony audit (perfect):**
  - Lead [in-scale-only]: PASS untagged=0 nonres=0 strong=0
  - Counter [in-scale-only]: PASS untagged=0 nonres=0 strong=0
  - Pad [in-chord]: PASS untagged=0 nonres=0 strong=0
  - Bass [in-chord]: PASS untagged=0 nonres=0 strong=0
- **Humanization:**

## Renders (mastered)
- 351-trap-schillinger-rework-phase1: LUFS=-8.48 dBTP=-1.00 silence=7.1% dur=70.6s (target -8.0 LUFS)
- 351-trap-schillinger-rework-perfect: LUFS=-9.62 dBTP=-1.00 silence=9.0% dur=75.9s (target -8.0 LUFS)
- 351-trap-schillinger-rework-humanized: LUFS=-9.63 dBTP=-1.00 silence=9.0% dur=75.9s (target -8.0 LUFS)

## Files
- MIDI/: `-phase1.mid`, `-perfect.mid`, `-humanized.mid` (+ provenance)
- Audio/: `-phase1.ogg`, `-perfect.ogg`, `-humanized.ogg` (+ WAV)
- Analysis/: `summary.json`, `grid_visualization.txt`
- `README.md`, `params.json`, `REPORT.md`, `index.html`
