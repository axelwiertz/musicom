# REPORT -- 354-bossanova-hawkes-cascade

- **Project:** 354-bossanova-hawkes-cascade (354)
- **Style:** bossa nova
- **Method:** 045 -- Hawkes Process Self-Exciting Composition (Layer: **concrete**, Paradigm: Stochastic)
- **Generative signature:** self-exciting point process: each onset raises the near-future rate (baseline 0.7/s + aftershock kernel a=1.6, b=4.0), so onsets cluster into cascading 'aftershock' bursts; F-major bossa realization @ 16th with syncopated off-beat accents
- **Form:** intro-a-a-b-a -- 5 x sections = 36 bars (Intro:4, A1:8, A2:8, B:8, A3:8)
- **Harmoniser:** `chordarp`, compose_order=harmony-first (source: template -- chord+arp+bass arranger)
- **Key:** F major ([5, 7, 9, 10, 0, 2, 4]) | **BPM:** 100
- **Seed:** 2026121923 | **Hz seed:** 2026121923

## Why this piece differs from last night
- 352 was a CONCRETE Rhyme-Density method (009) with a `chordarp` classical band; tonight is a fresh CONCRETE method (045 Hawkes self-exciting process) with a bossa-nova band (nylon comp / vibraphone arp / double bass / soft kit) -- a stochastic point-process paradigm with cascading aftershock rhythm, in 4/4 at 100 BPM with a 36-bar intro-A-A-B-A form (vs 352's 24-bar ABA).

## Method 045 -- Hawkes Process Self-Exciting Composition
- **Hawkes process**: intensity l(t) = mu + sum(alpha * exp(-beta (t-ti))) over all prior onsets ti. Each onset RAISES the rate of near-future onsets -> organic afershock clustering and cascading swells.
- **Params**: baseline mu=0.7 events/s, jump alpha=1.6, decay beta=4.0 (1/s). Branching ratio alpha/beta = 0.4 (subcritical: bursts without blowup).
- **Ogata thinning** simulates the process exactly (upper-bound proposal + accept/reject); onsets are fractional in phase 1 (off-grid by construction).
- **Pitch** = bounded random walk (smooth contour); **velocity** = accented on close aftershocks (gap < 0.25 s).

## Voices (instrument registry)
- **Lead** -- Flute (program 73)
- **Comp** -- Acoustic Guitar (nylon) (program 24)
- **Bass** -- Double Bass (program 43)
- **Arp** -- Vibraphone (program 11)
- **Drums** -- Drum Kit (channel 9, GM percussion)

## Chord progression (chordarp harmoniser) -- per-bar pitch classes
- bar  0: [0, 5, 9]  (tones [53, 57, 60])
- bar  1: [2, 5, 9]  (tones [62, 65, 69])
- bar  2: [0, 4, 7]  (tones [60, 64, 67])
- bar  3: [0, 4, 9]  (tones [57, 60, 64])
- bar  4: [2, 7, 10]  (tones [55, 58, 62])
- bar  5: [2, 5, 10]  (tones [58, 62, 65])
- bar  6: [0, 4, 7]  (tones [60, 64, 67])
- bar  7: [0, 4, 9]  (tones [57, 60, 64])
- bar  8: [2, 5, 10]  (tones [58, 62, 65])
- bar  9: [2, 7, 10]  (tones [55, 58, 62])
- bar 10: [0, 4, 7]  (tones [60, 64, 67])
- bar 11: [0, 5, 9]  (tones [53, 57, 60])
- bar 12: [2, 7, 10]  (tones [55, 58, 62])
- bar 13: [0, 5, 9]  (tones [53, 57, 60])
- bar 14: [2, 5, 9]  (tones [62, 65, 69])
- bar 15: [0, 4, 7]  (tones [60, 64, 67])
- bar 16: [0, 5, 9]  (tones [53, 57, 60])
- bar 17: [2, 5, 10]  (tones [58, 62, 65])
- bar 18: [2, 7, 10]  (tones [55, 58, 62])
- bar 19: [0, 4, 7]  (tones [60, 64, 67])
- bar 20: [2, 5, 9]  (tones [62, 65, 69])
- bar 21: [2, 5, 10]  (tones [58, 62, 65])
- bar 22: [2, 7, 10]  (tones [55, 58, 62])
- bar 23: [0, 4, 7]  (tones [60, 64, 67])
- bar 24: [0, 5, 9]  (tones [53, 57, 60])
- bar 25: [2, 5, 10]  (tones [58, 62, 65])
- bar 26: [0, 4, 7]  (tones [60, 64, 67])
- bar 27: [0, 5, 9]  (tones [53, 57, 60])
- bar 28: [0, 4, 7]  (tones [60, 64, 67])
- bar 29: [0, 4, 9]  (tones [57, 60, 64])
- bar 30: [2, 5, 9]  (tones [62, 65, 69])
- bar 31: [2, 5, 10]  (tones [58, 62, 65])
- bar 32: [0, 4, 7]  (tones [60, 64, 67])
- bar 33: [0, 5, 9]  (tones [53, 57, 60])
- bar 34: [0, 4, 7]  (tones [60, 64, 67])
- bar 35: [0, 5, 9]  (tones [53, 57, 60])

## Verification
- **Grid (perfect):** off-16th = 0/1767 (must be 0)
- **Grid (humanized):** off-16th = 1561/1767 (must be > 0)
- **Zero-drift:** distinct track lengths = 1 (must be 1)
- **Harmony audit (perfect):**
  - Lead [in-scale-only]: PASS untagged=0 nonres=0 strong=0
  - Comp [in-chord]: PASS untagged=0 nonres=0 strong=0
  - Bass [in-chord]: PASS untagged=0 nonres=0 strong=0
  - Arp [in-chord]: PASS untagged=0 nonres=0 strong=0
- **Humanization:**
  - seed=2026121923

## Renders (mastered)
- 354-bossanova-hawkes-cascade-phase1: LUFS=-16.22 dBTP=-1.00 silence=53.1% dur=88.9s (target -14.0 LUFS)
- 354-bossanova-hawkes-cascade-perfect: LUFS=-14.30 dBTP=-1.00 silence=4.2% dur=89.3s (target -14.0 LUFS)
- 354-bossanova-hawkes-cascade-humanized: LUFS=-14.32 dBTP=-1.00 silence=4.2% dur=89.3s (target -14.0 LUFS)

## Files
- MIDI/: `-phase1.mid`, `-perfect.mid`, `-humanized.mid` (+ provenance)
- Audio/: `-phase1.ogg`, `-perfect.ogg`, `-humanized.ogg` (+ WAV)
- Analysis/: `summary.json`, `grid_visualization.txt`
- `README.md`, `params.json`, `REPORT.md`
