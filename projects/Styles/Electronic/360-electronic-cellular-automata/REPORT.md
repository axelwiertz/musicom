# REPORT -- 360-electronic-cellular-automata

- **Project:** 360-electronic-cellular-automata (360)
- **Style:** electronic (electronic / generative synth)
- **Method:** 021 -- Cellular Automata Grid Evolution (Layer: **concrete**, Paradigm: Rules-Based)
- **Generative signature:** Cellular Automata Grid Evolution: a 1-D elementary CA (Rule 90 XOR Sierpinski self-similarity, Rule 30 chaos at the peak) evolves an 8-lane pitch row; each generation = one 8th-note slot, every live cell emits a note whose lane sets its pitch height and whose live-cell count sets its velocity -- density AND register both evolve from the CA state. A-natural-minor square-wave lead @ 16th with warm-pad harmony, synth bass, music-box accents and a four-on-floor kit.
- **Form:** through-composed -- 6 sections = 24 bars (S1:4, S2:4, S3:4, S4:4, S5:4, S6:4)
- **Harmoniser:** `chordarp`, compose_order=harmony-first (source: template)
- **Key:** A natural minor ([9, 11, 0, 2, 4, 5, 7]) | **BPM:** 124
- **Seed:** 20261223 | **Hz seed:** 20261223

## Method 021 -- Cellular Automata Grid Evolution
- A 1-D elementary cellular automaton (8 pitch lanes) evolves one row per 8th-note slot: Rule 90 (left XOR right) gives the Sierpinski self-similar lattice, Rule 30 (left XOR (center OR right)) gives chaos for the climactic section. Every live cell emits a note whose LANE sets pitch height and whose live-cell COUNT sets velocity -- so density and register both evolve FROM the CA state, not from an external envelope.
- Section rules ['rule90', 'rule90', 'rule90', 'rule30', 'rule90', 'rule90'], rotation [0, 1, 2, 3, 4, 5], density arc [0.45, 0.65, 0.85, 0.85, 0.65, 0.45].
- Off-grid + aperiodic in phase 1 (jittered onsets); snapped to A natural minor + the 16th grid + strength-tiered chord tones by the realize spine in phase 2.

## Voices (instrument registry)
- **Lead** -- Lead 1 (square) (program 80)
- **Pad** -- Pad 2 (warm) (program 89)
- **Bass** -- Synth Bass 1 (program 38)
- **ArpGlock** -- Music Box (program 10)
- **Drums** -- Drum Kit (channel 9, GM percussion)

## Chord progression (`chordarp` harmoniser) -- per-bar
- bar  0:    i root= 57 [0, 4, 9]  (tones [57, 60, 64])
- bar  1:   iv root= 62 [2, 5, 9]  (tones [62, 65, 69])
- bar  2:    v root= 64 [4, 7, 11]  (tones [64, 67, 71])
- bar  3:    i root= 57 [0, 4, 9]  (tones [57, 60, 64])
- bar  4:   iv root= 62 [2, 5, 9]  (tones [62, 65, 69])
- bar  5:    v root= 64 [4, 7, 11]  (tones [64, 67, 71])
- bar  6:    i root= 57 [0, 4, 9]  (tones [57, 60, 64])
- bar  7:  III root= 60 [0, 4, 7]  (tones [60, 64, 67])
- bar  8:   iv root= 62 [2, 5, 9]  (tones [62, 65, 69])
- bar  9:    v root= 64 [4, 7, 11]  (tones [64, 67, 71])
- bar 10:   VI root= 65 [0, 5, 9]  (tones [65, 69, 72])
- bar 11:   iv root= 62 [2, 5, 9]  (tones [62, 65, 69])
- bar 12:    i root= 57 [0, 4, 9]  (tones [57, 60, 64])
- bar 13:   VI root= 65 [0, 5, 9]  (tones [65, 69, 72])
- bar 14:   iv root= 62 [2, 5, 9]  (tones [62, 65, 69])
- bar 15:    v root= 64 [4, 7, 11]  (tones [64, 67, 71])
- bar 16:  III root= 60 [0, 4, 7]  (tones [60, 64, 67])
- bar 17:    i root= 57 [0, 4, 9]  (tones [57, 60, 64])
- bar 18:   VI root= 65 [0, 5, 9]  (tones [65, 69, 72])
- bar 19:    v root= 64 [4, 7, 11]  (tones [64, 67, 71])
- bar 20:    i root= 57 [0, 4, 9]  (tones [57, 60, 64])
- bar 21:    v root= 64 [4, 7, 11]  (tones [64, 67, 71])
- bar 22:   iv root= 62 [2, 5, 9]  (tones [62, 65, 69])
- bar 23:    i root= 57 [0, 4, 9]  (tones [57, 60, 64])

## Verification
- **Grid (perfect):** off-16th = 0/1222 (must be 0)
- **Grid (humanized):** off-16th = 1096/1222 (must be > 0)
- **Zero-drift:** distinct track lengths = 1 (must be 1)
- **Harmony audit (perfect):**
  - Lead [in-scale-only]: PASS untagged=0 nonres=0 strong=0
  - Pad [in-chord]: PASS untagged=0 nonres=0 strong=0
  - Bass [in-chord]: PASS untagged=0 nonres=0 strong=0
  - ArpGlock [in-chord]: PASS untagged=0 nonres=0 strong=0
- **Humanization:**
  - seed=20261223
  - per-voice (timing_ms / vel / layback_ms, mean/max shift ticks):
    - Lead: 7.0ms / 4.0 / layback 1.0ms -- mean 6.797 max 28 ticks, vel-delta 2.758
    - Pad: 7.0ms / 4.0 / layback 1.0ms -- mean 5.2 max 17 ticks, vel-delta 3.187
    - Bass: 5.0ms / 4.0 / layback 8.0ms -- mean 8.208 max 14 ticks, vel-delta 3.146
    - ArpGlock: 7.0ms / 5.0 / layback 1.0ms -- mean 4.396 max 18 ticks, vel-delta 3.646
    - Drums: 2.0ms / 4.0 / layback 0.0ms -- mean 1.415 max 6 ticks, vel-delta 3.373

## Renders (mastered)
- 360-electronic-cellular-automata-phase1: LUFS=-14.35 dBTP=-1.00 silence=78.3% dur=48.5s (target -14.0 LUFS)
- 360-electronic-cellular-automata-perfect: LUFS=-14.40 dBTP=-1.00 silence=9.8% dur=51.1s (target -14.0 LUFS)
- 360-electronic-cellular-automata-humanized: LUFS=-14.40 dBTP=-1.00 silence=9.8% dur=51.1s (target -14.0 LUFS)

## Files
- MIDI/: `-phase1.mid`, `-perfect.mid`, `-humanized.mid` (+ provenance)
- Audio/: `-phase1.ogg`, `-perfect.ogg`, `-humanized.ogg` (+ WAV)
- Analysis/: `summary.json`, `grid_visualization.txt`
- `README.md`, `params.json`, `provenance.json`, `REPORT.md`, `index.html`
