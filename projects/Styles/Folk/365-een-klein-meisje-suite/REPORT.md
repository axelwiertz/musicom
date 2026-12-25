# REPORT -- 365-een-klein-meisje-suite

- **Project:** 365-een-klein-meisje-suite (365)
- **Style:** folk (Dutch Folk / Child Folk nursery)
- **Method:** 002 -- Markov degree walk (Layer: **concrete**, Paradigm: Stochastic)
- **Generative signature:** Markov degree walk @ 8th over the G-major scale degree transition table of the nursery melody 'Een Klein Meisje'. Each 8th slot advances one Markov step on the {1->3->5->3->1, 2->3} transition table estimated from the source tune; degree chooses pitch in a rising register arc, and the realize spine snaps to G major + strength-tiered chord tones per section harmonic region. Choir-aahs lead over a steel-acoustic strum, violin chord-tone counterline (densifying through the second half), acoustic-bass root/fifth, and a gentle 2+4 backbeat.
- **Source:** extension of 239-een-klein-meisje-rework (compliant, no redesign)
- **Harmoniser:** `functional`, compose_order=harmony-first (source: template)
- **Key:** G Major ([7, 9, 11, 0, 2, 4, 6]) | **BPM:** 105
- **Seed:** 20261225 | **Hz seed:** 20261225

## Form -- longer + more varied (32 bars, 8 sections)

- **Intro** (4b) -- density 0.45, start_deg 1, counterline sparse
- **A** (4b) -- density 0.65, start_deg 1, counterline sparse
- **B** (4b) -- density 0.8, start_deg 3, counterline sparse
- **A2** (4b) -- density 0.8, start_deg 1, counterline sparse
- **Bridge** (4b) -- density 0.6, start_deg 5, counterline dense
- **B2** (4b) -- density 0.85, start_deg 3, counterline dense
- **Coda** (4b) -- density 0.7, start_deg 1, counterline dense
- **Outro** (4b) -- density 0.4, start_deg 1, counterline dense

## Voices (instrument registry)
- **Lead** -- Choir Aahs (program 52, ch 0)
- **Harmony** -- Acoustic Guitar (steel) (program 25, ch 1)
- **Counter** -- Violin (program 40, ch 2)
- **Bass** -- Acoustic Bass (program 32, ch 3)
- **Drums** -- Drum Kit (program 0, ch 9)

## Chord progression (`functional` harmoniser) -- per-bar
- bar  0:    G root= 55 [2, 7, 11]  (tones [55, 59, 62])
- bar  1:    D root= 62 [2, 6, 9]  (tones [62, 66, 69])
- bar  2:   Em root= 64 [4, 7, 11]  (tones [64, 67, 71])
- bar  3:    C root= 60 [0, 4, 7]  (tones [60, 64, 67])
- bar  4:    G root= 55 [2, 7, 11]  (tones [55, 59, 62])
- bar  5:    D root= 62 [2, 6, 9]  (tones [62, 66, 69])
- bar  6:   Em root= 64 [4, 7, 11]  (tones [64, 67, 71])
- bar  7:    C root= 60 [0, 4, 7]  (tones [60, 64, 67])
- bar  8:    G root= 55 [2, 7, 11]  (tones [55, 59, 62])
- bar  9:    D root= 62 [2, 6, 9]  (tones [62, 66, 69])
- bar 10:   Em root= 64 [4, 7, 11]  (tones [64, 67, 71])
- bar 11:    C root= 60 [0, 4, 7]  (tones [60, 64, 67])
- bar 12:    G root= 55 [2, 7, 11]  (tones [55, 59, 62])
- bar 13:    D root= 62 [2, 6, 9]  (tones [62, 66, 69])
- bar 14:   Em root= 64 [4, 7, 11]  (tones [64, 67, 71])
- bar 15:    C root= 60 [0, 4, 7]  (tones [60, 64, 67])
- bar 16:    G root= 55 [2, 7, 11]  (tones [55, 59, 62])
- bar 17:    D root= 62 [2, 6, 9]  (tones [62, 66, 69])
- bar 18:   Em root= 64 [4, 7, 11]  (tones [64, 67, 71])
- bar 19:    C root= 60 [0, 4, 7]  (tones [60, 64, 67])
- bar 20:    G root= 55 [2, 7, 11]  (tones [55, 59, 62])
- bar 21:    D root= 62 [2, 6, 9]  (tones [62, 66, 69])
- bar 22:   Em root= 64 [4, 7, 11]  (tones [64, 67, 71])
- bar 23:    C root= 60 [0, 4, 7]  (tones [60, 64, 67])
- bar 24:    G root= 55 [2, 7, 11]  (tones [55, 59, 62])
- bar 25:    D root= 62 [2, 6, 9]  (tones [62, 66, 69])
- bar 26:   Em root= 64 [4, 7, 11]  (tones [64, 67, 71])
- bar 27:    C root= 60 [0, 4, 7]  (tones [60, 64, 67])
- bar 28:    G root= 55 [2, 7, 11]  (tones [55, 59, 62])
- bar 29:    D root= 62 [2, 6, 9]  (tones [62, 66, 69])
- bar 30:   Em root= 64 [4, 7, 11]  (tones [64, 67, 71])
- bar 31:    C root= 60 [0, 4, 7]  (tones [60, 64, 67])

## Verification
- **Grid (perfect):** off-16th = 0/868 (must be 0)
- **Grid (humanized):** off-16th = 691/868 (must be > 0)
- **Zero-drift:** distinct track lengths = 1 (must be 1)
- **Harmony audit (perfect):**
  - Lead [in-scale-only]: PASS untagged=0 nonres=0 strong=0
  - Harmony [in-chord]: PASS untagged=0 nonres=0 strong=0
  - Counter [in-chord]: PASS untagged=0 nonres=0 strong=0
  - Bass [in-chord]: PASS untagged=0 nonres=0 strong=0
- **Humanization:**
  - seed=20261225
  - per-voice (timing_ms / vel / layback_ms, mean/max shift ticks):
    - Lead: 9.0ms / 8.0 / layback 1.0ms -- mean 4.662 max 15 ticks, vel-delta 5.831
    - Harmony: 9.0ms / 6.0 / layback 1.0ms -- mean 4.552 max 18 ticks, vel-delta 4.875
    - Counter: 9.0ms / 6.0 / layback 1.0ms -- mean 4.858 max 17 ticks, vel-delta 4.92
    - Bass: 5.0ms / 4.0 / layback 8.0ms -- mean 6.641 max 14 ticks, vel-delta 3.125

## Renders (mastered)
- 365-een-klein-meisje-suite-phase1: LUFS=-16.18 dBTP=-1.00 silence=25.5% dur=75.8s (target -16.0 LUFS)
- 365-een-klein-meisje-suite-perfect: LUFS=-16.00 dBTP=-1.00 silence=6.7% dur=77.7s (target -16.0 LUFS)
- 365-een-klein-meisje-suite-humanized: LUFS=-16.00 dBTP=-1.05 silence=8.1% dur=78.8s (target -16.0 LUFS)

## Files
- MIDI/: `-phase1.mid`, `-perfect.mid`, `-humanized.mid` (+ provenance)
- Audio/: `-phase1.ogg`, `-perfect.ogg`, `-humanized.ogg` (+ WAV)
- Analysis/: `summary.json`, `grid_visualization.txt`
- `README.md`, `params.json`, `provenance.json`, `REPORT.md`, `index.html`
