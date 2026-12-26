# REPORT -- 366-country-perlin-ballad

- **Project:** 366-country-perlin-ballad (366)
- **Style:** country (laid-back country ballad / fiddle tune)
- **Method:** 040 -- Perlin Noise Composition (Layer: **concrete**, Paradigm: Nature-Led)
- **Generative signature:** Perlin smoothed contour @ 16th
- **Signature detail:** Perlin smoothed contour @ 16th: multi-octave fBm gradient noise sampled one 16th slot at a time produces a continuous, organic pitch_index in [0,1]; the realize spine snaps the contour to D major + strength-tiered chord tones, yielding a legato 'lonesome fiddle' line that slides through the changes rather than leaping. Violin leads over a steel-acoustic strum, piano chord-tone counterline (densifying in the B strains), acoustic-bass root/fifth, and a gentle 2+4 backbeat.
- **Source:** fresh standalone (method 040 Perlin Noise Composition)
- **Harmoniser:** `chordarp`, compose_order=harmony-first (source: template)
- **Key:** D Major ([2, 4, 6, 7, 9, 11, 1]) | **BPM:** 96
- **Seed:** 20261226 | **Hz seed:** 20261226
- **Form:** aabb (aabb fiddle-tune, 8-bar strains)

## Form -- 32 bars, 4 sections (aabb)

- **A** (8b) -- density 0.48, register (64, 84), counterline sparse
- **A'** (8b) -- density 0.75, register (65, 85), counterline sparse
- **B** (8b) -- density 0.75, register (65, 85), counterline dense
- **B'** (8b) -- density 0.48, register (64, 84), counterline dense

## Voices (instrument registry)
- **Lead** -- Violin (program 40, ch 0)
- **Harmony** -- Acoustic Guitar (steel) (program 25, ch 1)
- **Counter** -- Acoustic Grand Piano (program 1, ch 2)
- **Bass** -- Acoustic Bass (program 32, ch 3)
- **Drums** -- Drum Kit (program 0, ch 9)

## Chord progression (`chordarp` harmoniser) -- per-bar
- bar  0:    D root= 50 [2, 6, 9]  (tones [50, 54, 57])
- bar  1:    G root= 55 [2, 7, 11]  (tones [55, 59, 62])
- bar  2:    A root= 57 [1, 4, 9]  (tones [57, 61, 64])
- bar  3:    D root= 50 [2, 6, 9]  (tones [50, 54, 57])
- bar  4:    D root= 50 [2, 6, 9]  (tones [50, 54, 57])
- bar  5:    G root= 55 [2, 7, 11]  (tones [55, 59, 62])
- bar  6:    A root= 57 [1, 4, 9]  (tones [57, 61, 64])
- bar  7:    D root= 50 [2, 6, 9]  (tones [50, 54, 57])
- bar  8:    D root= 50 [2, 6, 9]  (tones [50, 54, 57])
- bar  9:    G root= 55 [2, 7, 11]  (tones [55, 59, 62])
- bar 10:    A root= 57 [1, 4, 9]  (tones [57, 61, 64])
- bar 11:    D root= 50 [2, 6, 9]  (tones [50, 54, 57])
- bar 12:    D root= 50 [2, 6, 9]  (tones [50, 54, 57])
- bar 13:    G root= 55 [2, 7, 11]  (tones [55, 59, 62])
- bar 14:    A root= 57 [1, 4, 9]  (tones [57, 61, 64])
- bar 15:    D root= 50 [2, 6, 9]  (tones [50, 54, 57])
- bar 16:    D root= 50 [2, 6, 9]  (tones [50, 54, 57])
- bar 17:    G root= 55 [2, 7, 11]  (tones [55, 59, 62])
- bar 18:    A root= 57 [1, 4, 9]  (tones [57, 61, 64])
- bar 19:    D root= 50 [2, 6, 9]  (tones [50, 54, 57])
- bar 20:    D root= 50 [2, 6, 9]  (tones [50, 54, 57])
- bar 21:    G root= 55 [2, 7, 11]  (tones [55, 59, 62])
- bar 22:    A root= 57 [1, 4, 9]  (tones [57, 61, 64])
- bar 23:    D root= 50 [2, 6, 9]  (tones [50, 54, 57])
- bar 24:    D root= 50 [2, 6, 9]  (tones [50, 54, 57])
- bar 25:    G root= 55 [2, 7, 11]  (tones [55, 59, 62])
- bar 26:    A root= 57 [1, 4, 9]  (tones [57, 61, 64])
- bar 27:    D root= 50 [2, 6, 9]  (tones [50, 54, 57])
- bar 28:    D root= 50 [2, 6, 9]  (tones [50, 54, 57])
- bar 29:    G root= 55 [2, 7, 11]  (tones [55, 59, 62])
- bar 30:    A root= 57 [1, 4, 9]  (tones [57, 61, 64])
- bar 31:    D root= 50 [2, 6, 9]  (tones [50, 54, 57])

## Verification
- **Grid (perfect):** off-16th = 0/1429 (must be 0)
- **Grid (humanized):** off-16th = 1303/1429 (must be > 0)
- **Zero-drift:** distinct track lengths = 1 (must be 1)
- **Harmony audit (perfect):**
  - Lead [in-scale-only]: PASS untagged=0 nonres=0 strong=0
  - Harmony [in-chord]: PASS untagged=0 nonres=0 strong=0
  - Counter [in-chord]: PASS untagged=0 nonres=0 strong=0
  - Bass [in-chord]: PASS untagged=0 nonres=0 strong=0
- **Humanization:**
  - seed=20261226
  - per-voice (timing_ms / vel / layback_ms, mean/max shift ticks):
    - Lead: 9.0ms / 6.0 / layback 2.0ms -- mean 4.649 max 18 ticks, vel-delta 4.769
    - Harmony: 9.0ms / 6.0 / layback 2.0ms -- mean 5.792 max 21 ticks, vel-delta 4.901
    - Counter: 9.0ms / 5.0 / layback 2.0ms -- mean 4.831 max 16 ticks, vel-delta 4.219
    - Bass: 5.0ms / 4.0 / layback 8.0ms -- mean 6.328 max 11 ticks, vel-delta 3.484

## Renders (mastered)
- 366-country-perlin-ballad-phase1: LUFS=-14.05 dBTP=-1.00 silence=16.7% dur=82.6s (target -14.0 LUFS)
- 366-country-perlin-ballad-perfect: LUFS=-14.31 dBTP=-1.00 silence=8.9% dur=87.0s (target -14.0 LUFS)
- 366-country-perlin-ballad-humanized: LUFS=-14.24 dBTP=-1.00 silence=10.8% dur=88.9s (target -14.0 LUFS)

## Files
- MIDI/: `-phase1.mid`, `-perfect.mid`, `-humanized.mid` (+ provenance)
- Audio/: `-phase1.ogg`, `-perfect.ogg`, `-humanized.ogg` (+ WAV)
- Analysis/: `summary.json`, `grid_visualization.txt`
- `README.md`, `params.json`, `provenance.json`, `REPORT.md`, `index.html`
