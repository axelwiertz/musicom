# REPORT — 348-blues-euclidean-groove

- **Project:** 348-blues-euclidean-groove (348)
- **Style:** blues
- **Method:** 012 — Euclidean Groove Locking (Layer: **concrete**, Paradigm: Rules-Based)
- **Generative signature:** Euclidean (Bjorklund) onset grid + chord-cycle pitch (shuffle/backbeat groove)
- **Form:** blues-12 — 3 x 12 bars = 36 bars
- **Harmoniser:** `chordarp` (source: template / chord+arpeggio), compose_order=harmony-first
- **Key:** A major | **BPM:** 120
- **Seed:** 2026121623 | **Hz seed:** 2026121623

## Selection
- Method 012 (Euclidean Groove Locking) is a *concrete, rules-based*
  method: Bjorklund even-spread onset grids drive a chord-cycle pitch
  counter. Rhythm-only tonal gravity — the groove IS the identity.
  Not used in the last 7 days.
- Form `blues-12` (the canonical 12-bar I-IV-V) — 3 choruses (head /
  lift / peak), NOT verse-chorus.
- Harmoniser `chordarp` (chord + arpeggio texture) — distinct from
  recent nights' functional/abstract pads.

## Voices (instrument registry)
- **Lead** — Harmonica (program 22)
- **Pad** — Acoustic Grand Piano (program 1)
- **Bass** — Double Bass (program 43)
- **Arp** — Electric Guitar (clean) (program 27)
- **Drums** — Drum Kit (program 0) [ch 9 drums]

## Chord progression (per-bar pitch-class sets)
- bar  0: [1, 4, 9]  (tones [57, 61, 64])
- bar  1: [2, 6, 9]  (tones [62, 66, 69])
- bar  2: [1, 4, 9]  (tones [57, 61, 64])
- bar  3: [4, 8, 11]  (tones [64, 68, 71])
- bar  4: [1, 4, 9]  (tones [57, 61, 64])
- bar  5: [2, 6, 9]  (tones [62, 66, 69])
- bar  6: [1, 4, 9]  (tones [57, 61, 64])
- bar  7: [4, 8, 11]  (tones [64, 68, 71])
- bar  8: [1, 4, 9]  (tones [57, 61, 64])
- bar  9: [2, 6, 9]  (tones [62, 66, 69])
- bar 10: [1, 4, 9]  (tones [57, 61, 64])
- bar 11: [4, 8, 11]  (tones [64, 68, 71])
- bar 12: [1, 4, 9]  (tones [57, 61, 64])
- bar 13: [2, 6, 9]  (tones [62, 66, 69])
- bar 14: [1, 4, 9]  (tones [57, 61, 64])
- bar 15: [4, 8, 11]  (tones [64, 68, 71])
- bar 16: [1, 4, 9]  (tones [57, 61, 64])
- bar 17: [2, 6, 9]  (tones [62, 66, 69])
- bar 18: [1, 4, 9]  (tones [57, 61, 64])
- bar 19: [4, 8, 11]  (tones [64, 68, 71])
- bar 20: [1, 4, 9]  (tones [57, 61, 64])
- bar 21: [2, 6, 9]  (tones [62, 66, 69])
- bar 22: [1, 4, 9]  (tones [57, 61, 64])
- bar 23: [4, 8, 11]  (tones [64, 68, 71])
- bar 24: [1, 4, 9]  (tones [57, 61, 64])
- bar 25: [2, 6, 9]  (tones [62, 66, 69])
- bar 26: [1, 4, 9]  (tones [57, 61, 64])
- bar 27: [4, 8, 11]  (tones [64, 68, 71])
- bar 28: [1, 4, 9]  (tones [57, 61, 64])
- bar 29: [2, 6, 9]  (tones [62, 66, 69])
- bar 30: [1, 4, 9]  (tones [57, 61, 64])
- bar 31: [4, 8, 11]  (tones [64, 68, 71])
- bar 32: [1, 4, 9]  (tones [57, 61, 64])
- bar 33: [2, 6, 9]  (tones [62, 66, 69])
- bar 34: [1, 4, 9]  (tones [57, 61, 64])
- bar 35: [4, 8, 11]  (tones [64, 68, 71])

## Verification
- **Grid (perfect):** off-16th = 0/2733
- **Grid (humanized):** off-16th = 2574/2733 (must be > 0)
- **Zero-drift:** distinct track lengths = 1 (must be 1)
- **Harmony audit (perfect):**
  - track1 [in-scale-only]: PASS untagged=0 nonres=0 strong=0
  - track2 [in-scale-only]: PASS untagged=0 nonres=0 strong=0
  - track3 [in-chord]: PASS untagged=0 nonres=0 strong=0
  - track4 [in-chord]: PASS untagged=0 nonres=0 strong=0
- **Humanization:** seed=2026121623 (blues profile: timing 10 ms, vel 7, layback 3 ms, phrase_corr 0.55)
- Per-voice DNA (timing/velocity/layback in profile; mean/max abs shift in ticks):
  - **Lead** (harmonica, 245 notes): timing 10 ms / vel 7 / layback 3 ms → mean 6.43, max 31
  - **Pad** (piano, 1614 notes): timing 10 ms / vel 5 → mean 10.31, max 30
  - **Bass** (double bass, 144 notes): **layback 8 ms** (lays back) → mean 8.86, max 26
  - **Arp** (clean guitar, 286 notes): timing 10 ms / vel 6 → mean 7.00, max 27
  - **Drums** (444 notes): **timing 2 ms / layback 0** (anchor) → mean 1.31, max 5
- Drums tightest (1.31), bass lays back (8 ms) — role DNA held; all within profile bounds.

## Renders (mastered)
- 348-blues-euclidean-groove-phase1: LUFS=-14.00 dBTP=-1.75 silence=9.3% dur=74.0s
- 348-blues-euclidean-groove-perfect: LUFS=-14.01 dBTP=-1.00 silence=3.6% dur=74.6s
- 348-blues-euclidean-groove-humanized: LUFS=-14.02 dBTP=-1.00 silence=3.6% dur=74.6s

## Variation
- Lead + arp routed through the realization spine with
  `variation="style"` (blues + method 012 -> pc-preserving
  octave_displace/transpose, rules-based paradigm). Pitch-changing
  transforms are explicit-only and were NOT auto-applied.

## Files
- MIDI/: `-phase1.mid`, `-perfect.mid`, `-humanized.mid` (+ provenance)
- Audio/: `-phase1.ogg`, `-perfect.ogg`, `-humanized.ogg` (+ WAV)
- Analysis/: `summary.json`, `grid_visualization.txt`
