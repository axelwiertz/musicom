# REPORT -- 378-ambient-043-nature

- **Project:** 378-ambient-043-nature (378)
- **Style:** ambient (Ambient)
- **Method:** 043 -- StrangeAttractorMethod (Layer: **concrete**, Paradigm: nature)
- **Generative signature:** strange-attractor (Lorenz) orbit @ 16th -- nature-led ambient method-043: StrangeAttractorMethod raw draft -> realize spine snap + chordarp harmoniser.
- **Form:** through-composed -> [('S1', 4), ('S2', 4), ('S3', 4), ('S4', 4), ('S5', 4), ('S6', 4)], 24 bars
- **Harmoniser:** `chordarp`, compose_order=harmony-first (source: template)
- **Key:** F# (major, pcs [1, 3, 5, 6, 8, 10, 11]) | **Meter:** 4/4 | **BPM:** 80
- **Seed:** 36122419 | **Hz seed:** 80714254

## Why this differs from last night
- New method 043 (StrangeAttractorMethod, nature), style ambient, form through-composed, harmoniser chordarp.

## Method 043 -- StrangeAttractorMethod
- Concrete adapter (`workflows.method_adapters.ADAPTERS[043]`), raw phase-1 draft routed through `realize` spine (scale+chord snap, 16th grid lock) + `voice_harmonizer` harmoniser pad.

## Voices (instrument registry)
- **Lead** -- Flute (program 73, ch 0)
- **Pad** -- Pad 2 (warm) (program 89, ch 1)
- **Bass** -- Fretless Bass (program 35, ch 2)
- **Arp** -- Celesta (program 8, ch 3)
- **Drums** -- Drum Kit (program 0, ch 9)

## Chord progression (F#) -- per-bar
- bar  0: root= 54 qual=  maj [1, 6, 10] (tones [54, 58, 61])
- bar  1: root= 59 qual=  maj [3, 6, 11] (tones [59, 63, 66])
- bar  2: root= 63 qual=  min [3, 6, 10] (tones [63, 66, 70])
- bar  3: root= 61 qual=  maj [1, 5, 8] (tones [61, 65, 68])
- bar  4: root= 54 qual=  maj [1, 6, 10] (tones [54, 58, 61])
- bar  5: root= 59 qual=  maj [3, 6, 11] (tones [59, 63, 66])
- bar  6: root= 63 qual=  min [3, 6, 10] (tones [63, 66, 70])
- bar  7: root= 61 qual=  maj [1, 5, 8] (tones [61, 65, 68])
- bar  8: root= 54 qual=  maj [1, 6, 10] (tones [54, 58, 61])
- bar  9: root= 59 qual=  maj [3, 6, 11] (tones [59, 63, 66])
- bar 10: root= 63 qual=  min [3, 6, 10] (tones [63, 66, 70])
- bar 11: root= 61 qual=  maj [1, 5, 8] (tones [61, 65, 68])
- bar 12: root= 54 qual=  maj [1, 6, 10] (tones [54, 58, 61])
- bar 13: root= 59 qual=  maj [3, 6, 11] (tones [59, 63, 66])
- bar 14: root= 63 qual=  min [3, 6, 10] (tones [63, 66, 70])
- bar 15: root= 61 qual=  maj [1, 5, 8] (tones [61, 65, 68])
- bar 16: root= 54 qual=  maj [1, 6, 10] (tones [54, 58, 61])
- bar 17: root= 59 qual=  maj [3, 6, 11] (tones [59, 63, 66])
- bar 18: root= 63 qual=  min [3, 6, 10] (tones [63, 66, 70])
- bar 19: root= 61 qual=  maj [1, 5, 8] (tones [61, 65, 68])
- bar 20: root= 54 qual=  maj [1, 6, 10] (tones [54, 58, 61])
- bar 21: root= 59 qual=  maj [3, 6, 11] (tones [59, 63, 66])
- bar 22: root= 63 qual=  min [3, 6, 10] (tones [63, 66, 70])
- bar 23: root= 61 qual=  maj [1, 5, 8] (tones [61, 65, 68])

## Verification
- **Grid (perfect):** off-16th = 0/1502 (must be 0)
- **Grid (humanized):** off-16th = 1271/1502 (must be > 0)
- **Zero-drift:** distinct track lengths = 1 (must be 1)
- **Harmony audit (perfect):**
  - Lead [in-scale-only]: PASS untagged=0 nonres=0 strong=0
  - Pad [in-chord]: PASS untagged=0 nonres=0 strong=0
  - Bass [in-chord]: PASS untagged=0 nonres=0 strong=0
  - Arp [in-chord]: PASS untagged=0 nonres=0 strong=0
  - Drums [drums]: PASS untagged=- nonres=- strong=-
- **Humanization:**
  - seed=80714254
    - Lead: 6.0ms / 7.0 / layback 0.0ms -- mean 3.109 max 8 ticks, vel-delta 5.8
    - Pad: 6.0ms / 4.0 / layback 0.0ms -- mean 3.171 max 12 ticks, vel-delta 3.143
    - Bass: 5.0ms / 4.0 / layback 8.0ms -- mean 6.562 max 14 ticks, vel-delta 3.375
    - Arp: 6.0ms / 5.0 / layback 0.0ms -- mean 2.188 max 9 ticks, vel-delta 3.847
    - Drums: 2.0ms / 4.0 / layback 0.0ms -- mean 0.84 max 4 ticks, vel-delta 3.278

## Renders (mastered)
- 378-ambient-043-nature-phase1: LUFS=-18.04 dBTP=-7.57 silence=23.2% dur=74.3s (target -18.0 LUFS)
- 378-ambient-043-nature-perfect: LUFS=-18.00 dBTP=-3.83 silence=4.9% dur=75.5s (target -18.0 LUFS)
- 378-ambient-043-nature-humanized: LUFS=-18.00 dBTP=-3.11 silence=4.9% dur=75.6s (target -18.0 LUFS)

## Files
- MIDI/: `-phase1.mid`, `-perfect.mid`, `-humanized.mid` (+ provenance)
- Audio/: `-phase1.ogg`, `-perfect.ogg`, `-humanized.ogg` (+ WAV)
- Analysis/: `summary.json`, `grid_visualization.txt`
- `README.md`, `provenance.json`, `REPORT.md`
