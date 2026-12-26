# REPORT -- 368-blues-reed-solomon

- **Project:** 368-blues-reed-solomon (368)
- **Style:** blues (authentic 12-bar blues)
- **Method:** 167 -- Reed-Solomon Code Composition (RSCC) (Layer: **concrete**, Paradigm: Rules-Based)
- **Generative signature:** Reed-Solomon GF(13) codeword contour: a low-degree message polynomial (constant term = tonic anchor, evolving skeleton coefficients) evaluated at 12 field points per block -> 12 pitch-class residues per codeword; chained blocks + evaluation-point permutation in the final chorus; E-major harmonica lead @ 16th, register-spread comp + walking bass + shuffle backbeat.
- **Form:** blues-12 (3 choruses: Head / Solo / Shout) -- 3 sections = 36 bars (Head:12, Solo:12, Shout:12)
- **Harmoniser:** `abstract`, compose_order=harmony-first (source: template)
- **Key:** E major (pcs [4, 6, 8, 9, 11, 1, 3]) | **BPM:** 108 | 4/4
- **Seed:** 20261227 | **Hz seed:** 20261227

## Method 167 -- Reed-Solomon Code Composition
- A Reed-Solomon RS(n,k) code over GF(13): a message polynomial p(x) (degree < k) with constant term = 0 (tonic anchor) is evaluated at the 12 nonzero field points; each codeword symbol is a pitch-class residue (0..12) mapped onto the harmonica register. Chained 12-symbol blocks with per-block coefficient evolution (`skeleton {'Head': [0, 5, 3], 'Solo': [0, 11, 2, 7, 4, 1, 9], 'Shout': [0, 8, 1, 6]}`), and a permuted evaluation-point set in the Shout chorus ([3, 8, 1, 10, 6, 11, 2, 9, 5, 12, 4, 7]) = voice exchange, so the contour never repeats verbatim.
- RS skeletons per chorus: {'Head': [0, 5, 3], 'Solo': [0, 11, 2, 7, 4, 1, 9], 'Shout': [0, 8, 1, 6]} (deg Head=2, Solo=6, Shout=3).
- Phase 1 = off-grid unquantized codewords; phase 2 snaps to E major + 16th grid + strength-tiered chord tones of the 12-bar blues.

## Why this differs from last night
- Last night (361..367) exercised Levy(053), Perlin(040), Turing(030), Schillinger(018), Isorhythm(032), Cellular-Automata, PFVF(027), SGLM(051) and Markov(002) -- no algebraic-coding method was used. Reed-Solomon is a fresh Rules-Based finite-field contour (polynomial residues over GF(13)), distinct in both paradigm and rhythmic grid.

## Voices (instrument registry)
- **Lead** -- Harmonica (program 22)
- **Comp** -- Electric Guitar (clean) (program 27)
- **Bass** -- Electric Bass (finger) (program 33)
- **Drums** -- Drum Kit (channel 9, GM percussion)

## Chord progression (`abstract` harmoniser, blues 12-bar) -- per-bar
- bar  0:   I root= 64 [4, 8, 11] (tones [64, 68, 71])
- bar  1:   I root= 64 [4, 8, 11] (tones [64, 68, 71])
- bar  2:   I root= 64 [4, 8, 11] (tones [64, 68, 71])
- bar  3:   I root= 64 [4, 8, 11] (tones [64, 68, 71])
- bar  4:  IV root= 69 [1, 4, 9] (tones [69, 73, 76])
- bar  5:  IV root= 69 [1, 4, 9] (tones [69, 73, 76])
- bar  6:   I root= 64 [4, 8, 11] (tones [64, 68, 71])
- bar  7:   I root= 64 [4, 8, 11] (tones [64, 68, 71])
- bar  8:   V root= 71 [3, 6, 11] (tones [71, 75, 78])
- bar  9:  IV root= 69 [1, 4, 9] (tones [69, 73, 76])
- bar 10:   I root= 64 [4, 8, 11] (tones [64, 68, 71])
- bar 11:   V root= 71 [3, 6, 11] (tones [71, 75, 78])
- bar 12:   I root= 64 [4, 8, 11] (tones [64, 68, 71])
- bar 13:   I root= 64 [4, 8, 11] (tones [64, 68, 71])
- bar 14:   I root= 64 [4, 8, 11] (tones [64, 68, 71])
- bar 15:   I root= 64 [4, 8, 11] (tones [64, 68, 71])
- bar 16:  IV root= 69 [1, 4, 9] (tones [69, 73, 76])
- bar 17:  IV root= 69 [1, 4, 9] (tones [69, 73, 76])
- bar 18:   I root= 64 [4, 8, 11] (tones [64, 68, 71])
- bar 19:   I root= 64 [4, 8, 11] (tones [64, 68, 71])
- bar 20:   V root= 71 [3, 6, 11] (tones [71, 75, 78])
- bar 21:  IV root= 69 [1, 4, 9] (tones [69, 73, 76])
- bar 22:   I root= 64 [4, 8, 11] (tones [64, 68, 71])
- bar 23:   V root= 71 [3, 6, 11] (tones [71, 75, 78])
- bar 24:   I root= 64 [4, 8, 11] (tones [64, 68, 71])
- bar 25:   I root= 64 [4, 8, 11] (tones [64, 68, 71])
- bar 26:   I root= 64 [4, 8, 11] (tones [64, 68, 71])
- bar 27:   I root= 64 [4, 8, 11] (tones [64, 68, 71])
- bar 28:  IV root= 69 [1, 4, 9] (tones [69, 73, 76])
- bar 29:  IV root= 69 [1, 4, 9] (tones [69, 73, 76])
- bar 30:   I root= 64 [4, 8, 11] (tones [64, 68, 71])
- bar 31:   I root= 64 [4, 8, 11] (tones [64, 68, 71])
- bar 32:   V root= 71 [3, 6, 11] (tones [71, 75, 78])
- bar 33:  IV root= 69 [1, 4, 9] (tones [69, 73, 76])
- bar 34:   I root= 64 [4, 8, 11] (tones [64, 68, 71])
- bar 35:   V root= 71 [3, 6, 11] (tones [71, 75, 78])

## Verification
- **Grid (perfect):** off-16th = 0/837 (must be 0)
- **Grid (humanized):** off-16th = 711/837 (must be > 0)
- **Zero-drift:** distinct track lengths = 1 (must be 1)
- **Harmony audit (perfect):**
  - Lead [in-scale-only]: PASS untagged=0 nonres=0 strong=0
  - Comp [in-chord]: PASS untagged=0 nonres=0 strong=0
  - Bass [in-chord]: PASS untagged=0 nonres=0 strong=0
- **Humanization:**
  - seed=20261227
  - per-voice (timing_ms / vel / layback_ms, mean/max shift ticks):
    - Lead: 10.0ms / 7.0 / layback 3.0ms -- mean 6.719 max 25 ticks, vel-delta 6.046
    - Comp: 10.0ms / 6.0 / layback 3.0ms -- mean 8.583 max 21 ticks, vel-delta 4.704
    - Bass: 5.0ms / 4.0 / layback 8.0ms -- mean 6.91 max 14 ticks, vel-delta 3.285
    - Drums: 2.0ms / 4.0 / layback 0.0ms -- mean 1.178 max 4 ticks, vel-delta 3.113

## Renders (mastered)
- 368-blues-reed-solomon-phase1: LUFS=-14.03 dBTP=-1.00 silence=48.0% dur=82.0s (target -14.0 LUFS)
- 368-blues-reed-solomon-perfect: LUFS=-14.04 dBTP=-1.00 silence=4.4% dur=82.6s (target -14.0 LUFS)
- 368-blues-reed-solomon-humanized: LUFS=-14.03 dBTP=-1.00 silence=4.2% dur=82.6s (target -14.0 LUFS)

## Files
- MIDI/: `-phase1.mid`, `-perfect.mid`, `-humanized.mid` (+ provenance)
- Audio/: `-phase1.ogg`, `-perfect.ogg`, `-humanized.ogg` (+ WAV)
- Analysis/: `summary.json`, `grid_visualization.txt`
- `README.md`, `params.json`, `provenance.json`, `REPORT.md`, `index.html`
