# REPORT — 350-tango-isorhythmic

- **Project:** 350-tango-isorhythmic (350)
- **Style:** tango
- **Method:** 032 — Isorhythmic Talea-Color Mapping (Layer: **concrete**, Paradigm: Rules-Based)
- **Generative signature:** Talea (5-onset rhythm cycle) x Color (7-height pitch cycle), gcd=1 -> 35-event shifting-dot montage @ 16th; D-minor realization
- **Form:** aba — 3 x 8 bars = 24 bars
- **Harmoniser:** `functional`, compose_order=harmony-first (source: template — close-triad pad)
- **Key:** D natural minor ([2, 4, 5, 7, 9, 10, 0]) | **BPM:** 105
- **Seed:** 2026121723 | **Hz seed:** 2026121723

## Why this piece differs from last night
- 349 was an ABSTRACT contour rework (095) with `chordarp` harmony;
  tonight is a fresh CONCRETE method (032 Isorhythmic) with `functional`
  close-triad harmony — different method paradigm AND different harmony texture.

## Method 032 — Isorhythmic Talea-Color Mapping
- **Talea** (rhythm cycle): [0, 3, 6, 10, 13] onsets (16th) — a 3-3-2 syncopated tango cell.
- **Color** (pitch cycle): [0.22, 0.44, 0.66, 0.88, 0.66, 0.44, 0.3] — an arched 7-height contour.
- **gcd(5,7)=1** -> the montage fully permutes (35 events) before realigning:
  each talea onset walks a fresh color height, so no bar repeats its
  onset-vs-pitch pairing — the medieval isorhythmic 'shifting dot'.

## Voices (instrument registry)
- **Lead** — Tango Accordion (program 23)
- **Counter** — Violin (program 40)
- **Pad** — Acoustic Grand Piano (program 1)
- **Bass** — Double Bass (program 43)
- **Drums** — Drum Kit (program 0) [ch 9 drums]

## Chord progression (functional harmoniser) — per-bar pitch classes
- bar  0: [2, 5, 9]  (tones [50, 53, 57])
- bar  1: [0, 4, 9]  (tones [57, 60, 64])
- bar  2: [2, 5, 9]  (tones [50, 53, 57])
- bar  3: [2, 5, 10]  (tones [58, 62, 65])
- bar  4: [2, 7, 10]  (tones [55, 58, 62])
- bar  5: [2, 5, 9]  (tones [50, 53, 57])
- bar  6: [2, 5, 10]  (tones [58, 62, 65])
- bar  7: [2, 7, 10]  (tones [55, 58, 62])
- bar  8: [0, 4, 9]  (tones [57, 60, 64])
- bar  9: [2, 5, 10]  (tones [58, 62, 65])
- bar 10: [0, 4, 9]  (tones [57, 60, 64])
- bar 11: [2, 5, 9]  (tones [50, 53, 57])
- bar 12: [2, 7, 10]  (tones [55, 58, 62])
- bar 13: [0, 4, 9]  (tones [57, 60, 64])
- bar 14: [2, 5, 10]  (tones [58, 62, 65])
- bar 15: [2, 7, 10]  (tones [55, 58, 62])
- bar 16: [0, 4, 9]  (tones [57, 60, 64])
- bar 17: [0, 5, 9]  (tones [53, 57, 60])
- bar 18: [2, 5, 9]  (tones [50, 53, 57])
- bar 19: [2, 5, 10]  (tones [58, 62, 65])
- bar 20: [2, 7, 10]  (tones [55, 58, 62])
- bar 21: [2, 5, 9]  (tones [50, 53, 57])
- bar 22: [2, 7, 10]  (tones [55, 58, 62])
- bar 23: [2, 5, 9]  (tones [50, 53, 57])

## Verification
- **Grid (perfect):** off-16th = 0/764 (must be 0)
- **Grid (humanized):** off-16th = 643/764 (must be > 0)
- **Zero-drift:** distinct track lengths = 1 (must be 1)
- **Harmony audit (perfect):**
  - Lead [in-scale-only]: PASS untagged=0 nonres=0 strong=0
  - Counter [in-scale-only]: PASS untagged=0 nonres=0 strong=0
  - Pad [in-chord]: PASS untagged=0 nonres=0 strong=0
  - Bass [in-chord]: PASS untagged=0 nonres=0 strong=0
- **Humanization:**
  - seed=2026121723

## Renders (mastered)
- 350-tango-isorhythmic-phase1: LUFS=-14.07 dBTP=-1.00 silence=37.6% dur=57.1s (target -14.0 LUFS)
- 350-tango-isorhythmic-perfect: LUFS=-14.08 dBTP=-1.00 silence=6.1% dur=57.7s (target -14.0 LUFS)
- 350-tango-isorhythmic-humanized: LUFS=-14.09 dBTP=-1.00 silence=6.1% dur=57.7s (target -14.0 LUFS)

## Files
- MIDI/: `-phase1.mid`, `-perfect.mid`, `-humanized.mid` (+ provenance)
- Audio/: `-phase1.ogg`, `-perfect.ogg`, `-humanized.ogg` (+ WAV)
- Analysis/: `summary.json`, `grid_visualization.txt`
- `README.md`, `params.json`, `REPORT.md`
