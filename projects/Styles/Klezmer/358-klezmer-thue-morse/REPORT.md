# REPORT -- 358-klezmer-thue-morse

- **Project:** 358-klezmer-thue-morse (358)
- **Style:** klezmer
- **Method:** 076 -- Prouhet-Thue-Morse Automatic Sequence (Layer: **concrete**, Paradigm: Rules-Based)
- **Generative signature:** Thue-Morse parity-of-popcount pitch walk: t(n)=popcount(n) mod 2 drives a self-similar rise/fall contour (0=statement up, 1=complement down); overlap-free & aperiodic (no XXX cube), so the melody is recursively nested with zero verbatim repeats. Golden-ratio aperiodic onset gaps echo the sequence's aperiodicity. D-natural-minor clarinet realization @ 16th with a klezmer band.
- **Form:** intro-falseta-letra-falseta-cierre -- 5 x sections = 32 bars (Intro:4, Falseta1:8, Letra:8, Falseta2:8, Cierre:4)
- **Harmoniser:** `functional`, compose_order=harmony-first (source: template)
- **Key:** D natural minor ([2, 4, 5, 7, 9, 10, 0]) | **BPM:** 138
- **Seed:** 20261221 | **Hz seed:** 20261221

## Why this piece differs from last night
- Last night (357) was a Japanese Christoffel-word rework (method 069) at 88 BPM in E major.  Tonight is a fresh CONCRETE Klezmer method (076 Prouhet-Thue-Morse) at 138 BPM in D natural minor -- a popcount-parity self-similar pitch walk (0=statement up, 1=complement down) with a clarinet/accordion/fiddle/bass freylekh band, vs last night's koto/shakuhachi/shamisen/taiko ensemble.

## Method 076 -- Prouhet-Thue-Morse Automatic Sequence
- Thue-Morse t(n)=popcount(n) mod 2: bit 0 = step up (statement), bit 1 = step down (complement); the reflection-bounded walk yields a self-similar, overlap-free contour (no XXX cube) with zero verbatim repeats.
- Velocity accents the complement (bit 1) -- the Prouhet equal-power partition (statement vs answer halves).
- Onset gaps are golden-ratio aperiodic (echoing the sequence's aperiodicity); fractional/off-grid in phase 1, snapped to D natural minor + 16th grid via the realize spine in phase 2.

## Voices (instrument registry)
- **Lead** -- Clarinet (program 71)
- **Harm** -- Accordion (program 21)
- **Counter** -- Fiddle (program 110)
- **Bass** -- Acoustic Bass (program 32)
- **Drums** -- Drum Kit (channel 9, GM percussion)

## Chord progression (`functional` harmoniser) -- per-bar
- bar  0:    i root= 50 [2, 5, 9]  (tones [50, 53, 57])
- bar  1:    v root= 57 [0, 4, 9]  (tones [57, 60, 64])
- bar  2:    i root= 50 [2, 5, 9]  (tones [50, 53, 57])
- bar  3:   VI root= 58 [2, 5, 10]  (tones [58, 62, 65])
- bar  4:   iv root= 55 [2, 7, 10]  (tones [55, 58, 62])
- bar  5:    i root= 50 [2, 5, 9]  (tones [50, 53, 57])
- bar  6:    v root= 57 [0, 4, 9]  (tones [57, 60, 64])
- bar  7:    i root= 50 [2, 5, 9]  (tones [50, 53, 57])
- bar  8:    v root= 57 [0, 4, 9]  (tones [57, 60, 64])
- bar  9:   VI root= 58 [2, 5, 10]  (tones [58, 62, 65])
- bar 10:    v root= 57 [0, 4, 9]  (tones [57, 60, 64])
- bar 11:   VI root= 58 [2, 5, 10]  (tones [58, 62, 65])
- bar 12:    v root= 57 [0, 4, 9]  (tones [57, 60, 64])
- bar 13:    i root= 50 [2, 5, 9]  (tones [50, 53, 57])
- bar 14:   VI root= 58 [2, 5, 10]  (tones [58, 62, 65])
- bar 15:   iv root= 55 [2, 7, 10]  (tones [55, 58, 62])
- bar 16:    i root= 50 [2, 5, 9]  (tones [50, 53, 57])
- bar 17:   VI root= 58 [2, 5, 10]  (tones [58, 62, 65])
- bar 18:   iv root= 55 [2, 7, 10]  (tones [55, 58, 62])
- bar 19:    i root= 50 [2, 5, 9]  (tones [50, 53, 57])
- bar 20:    v root= 57 [0, 4, 9]  (tones [57, 60, 64])
- bar 21:    i root= 50 [2, 5, 9]  (tones [50, 53, 57])
- bar 22:   iv root= 55 [2, 7, 10]  (tones [55, 58, 62])
- bar 23:    v root= 57 [0, 4, 9]  (tones [57, 60, 64])
- bar 24:    i root= 50 [2, 5, 9]  (tones [50, 53, 57])
- bar 25:    v root= 57 [0, 4, 9]  (tones [57, 60, 64])
- bar 26:   VI root= 58 [2, 5, 10]  (tones [58, 62, 65])
- bar 27:    v root= 57 [0, 4, 9]  (tones [57, 60, 64])
- bar 28:   VI root= 58 [2, 5, 10]  (tones [58, 62, 65])
- bar 29:   iv root= 55 [2, 7, 10]  (tones [55, 58, 62])
- bar 30:   iv root= 55 [2, 7, 10]  (tones [55, 58, 62])
- bar 31:    i root= 50 [2, 5, 9]  (tones [50, 53, 57])

## Verification
- **Grid (perfect):** off-16th = 0/1038 (must be 0)
- **Grid (humanized):** off-16th = 931/1038 (must be > 0)
- **Zero-drift:** distinct track lengths = 1 (must be 1)
- **Harmony audit (perfect):**
  - Lead [in-scale-only]: PASS untagged=0 nonres=0 strong=0
  - Harm [in-chord]: PASS untagged=0 nonres=0 strong=0
  - Counter [in-scale-only]: PASS untagged=0 nonres=0 strong=0
  - Bass [in-chord]: PASS untagged=0 nonres=0 strong=0
- **Humanization:**
  - seed=20261221
  - per-voice (timing_ms / vel / layback_ms, mean/max shift ticks):
    - Lead: 7.0ms / 7.0 / layback 1.0ms -- mean 5.055 max 18 ticks, vel-delta 5.809
    - Harm: 7.0ms / 5.0 / layback 1.0ms -- mean 4.677 max 14 ticks, vel-delta 4.073
    - Counter: 7.0ms / 6.0 / layback 1.0ms -- mean 4.891 max 20 ticks, vel-delta 4.953
    - Bass: 5.0ms / 4.0 / layback 8.0ms -- mean 9.562 max 21 ticks, vel-delta 3.146
    - Drums: 2.0ms / 4.0 / layback 0.0ms -- mean 1.491 max 5 ticks, vel-delta 2.987

## Renders (mastered)
- 358-klezmer-thue-morse-phase1: LUFS=-14.00 dBTP=-3.21 silence=9.8% dur=57.7s (target -14.0 LUFS)
- 358-klezmer-thue-morse-perfect: LUFS=-14.00 dBTP=-1.56 silence=14.5% dur=66.0s (target -14.0 LUFS)
- 358-klezmer-thue-morse-humanized: LUFS=-14.00 dBTP=-1.41 silence=14.4% dur=66.0s (target -14.0 LUFS)

## Files
- MIDI/: `-phase1.mid`, `-perfect.mid`, `-humanized.mid` (+ provenance)
- Audio/: `-phase1.ogg`, `-perfect.ogg`, `-humanized.ogg` (+ WAV)
- Analysis/: `summary.json`, `grid_visualization.txt`
- `README.md`, `params.json`, `REPORT.md`
