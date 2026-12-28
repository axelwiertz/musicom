# REPORT -- 371-son-markov-guajira-extension

- **Project:** 371-son-markov-guajira-extension (371)
- **Source:** Cuban/086-son-markov-guajira
- **Decision:** EXTENSION (source passed all 6 technical standards; failed only std6 sidecars -- index.html + provenance.json now emitted)
- **Style:** cuban (Cuban son / guajira montuno) | **Method:** 002 -- Markov Probabilistic Transitions (MARKOV) (Layer: **concrete**, Paradigm: Rules-Based)
- **Generative signature:** Tonic-biased first-order Markov walk over 7 scale degrees @ 8th granularity -> chord-tone/scale snapping on a 16th grid; tres (nylon guitar) lead answered by trumpet, piano montuno harmony block, steel-guitar comp, double-bass tumbao (root-5th-root), 3-2 son clave woodblock + tresillo kick. Per-section register arc + density gate + octave displacement/doubling.
- **Form:** 10 sections = 36 bars (ClaveIntro:2, SonA:4, Montuno:4, SonA':4, Montuno2:4, SonB:4, Descarga:4, SonA'':4, Montuno3:4, Coda:2)
- **Harmoniser:** `satb`, compose_order=lead-first
- **Key:** A minor (aeolian) (pcs [9, 11, 0, 2, 4, 5, 7]) | **BPM:** 104 | 4/4
- **Seed:** 20260904 | **Hz seed:** 371

## Method 002 -- Markov Probabilistic Transitions
- First-order Markov walk over 7 scale-degree states (tonic-biased affinity matrix; v->i strongest). Raw phase-1 = unquantized 8th-grid residues; phase 2 snaps to A minor + 16th grid + chord tones of per-section harmonic regions.
- Per-section register arc {'ClaveIntro': (58, 74), 'SonA': (64, 84), 'Montuno': (65, 86), "SonA'": (64, 84), 'Montuno2': (66, 86), 'SonB': (60, 82), 'Descarga': (67, 90), "SonA''": (66, 86), 'Montuno3': (64, 86), 'Coda': (60, 78)} and density gate {'intro': 0.5, 'verse': 0.62, 'montuno': 0.72, 'descarga': 0.8, 'outro': 0.45}.

## Why this differs from last night
- Source 086 was the ORIGINAL Markov son (6 sections / 24 bars). This EXTENSION grows to 10 sections / 36 bars: two new harmonic regions (SonB iv-VII-v-i, Descarga VI-ii-v-i), octave displacement on Montuno2/SonB/SonA'', octave doubling on SonA'/Descarga, plus register + density arcs. First FULL sidecar set (dual-version + index.html + provenance.json).
- NOTE: source harmonic-minor V7 (E7, G# leading tone) relaxed to pure-aeolian v (Em) so harmony stays fully diatonic (bass/harmony zero-chromatic by tiered-pitch contract).

## Voices (instrument registry)
- **Lead** -- Acoustic Guitar (nylon) (program 24)
- **Montuno** -- Acoustic Grand Piano (program 1)
- **Comp** -- Acoustic Guitar (steel) (program 25)
- **Bass** -- Double Bass (program 43)
- **Trumpet** -- Trumpet (program 56)
- **Drums** -- Drum Kit (channel 9, GM percussion)

## Chord progression (`satb` harmoniser) -- per-bar
- bar  0:   i root= 57 [0, 4, 9] (tones [57, 60, 64])
- bar  1:   i root= 57 [0, 4, 9] (tones [57, 60, 64])
- bar  2:   i root= 57 [0, 4, 9] (tones [57, 60, 64])
- bar  3: VII root= 67 [2, 7, 11] (tones [67, 71, 74])
- bar  4:  VI root= 65 [0, 5, 9] (tones [65, 69, 72])
- bar  5:   i root= 57 [0, 4, 9] (tones [57, 60, 64])
- bar  6: ii° root= 59 [2, 5, 11] (tones [59, 62, 65])
- bar  7:   i root= 57 [0, 4, 9] (tones [57, 60, 64])
- bar  8:   v root= 64 [4, 7, 11] (tones [64, 67, 71])
- bar  9:   i root= 57 [0, 4, 9] (tones [57, 60, 64])
- bar 10:   i root= 57 [0, 4, 9] (tones [57, 60, 64])
- bar 11: VII root= 67 [2, 7, 11] (tones [67, 71, 74])
- bar 12:  VI root= 65 [0, 5, 9] (tones [65, 69, 72])
- bar 13:   i root= 57 [0, 4, 9] (tones [57, 60, 64])
- bar 14:  VI root= 65 [0, 5, 9] (tones [65, 69, 72])
- bar 15:  iv root= 62 [2, 5, 9] (tones [62, 65, 69])
- bar 16: VII root= 67 [2, 7, 11] (tones [67, 71, 74])
- bar 17:   i root= 57 [0, 4, 9] (tones [57, 60, 64])
- bar 18:  iv root= 62 [2, 5, 9] (tones [62, 65, 69])
- bar 19: VII root= 67 [2, 7, 11] (tones [67, 71, 74])
- bar 20:   v root= 64 [4, 7, 11] (tones [64, 67, 71])
- bar 21:   i root= 57 [0, 4, 9] (tones [57, 60, 64])
- bar 22:  VI root= 65 [0, 5, 9] (tones [65, 69, 72])
- bar 23: ii° root= 59 [2, 5, 11] (tones [59, 62, 65])
- bar 24:   v root= 64 [4, 7, 11] (tones [64, 67, 71])
- bar 25:   i root= 57 [0, 4, 9] (tones [57, 60, 64])
- bar 26:   i root= 57 [0, 4, 9] (tones [57, 60, 64])
- bar 27: VII root= 67 [2, 7, 11] (tones [67, 71, 74])
- bar 28:  VI root= 65 [0, 5, 9] (tones [65, 69, 72])
- bar 29:   i root= 57 [0, 4, 9] (tones [57, 60, 64])
- bar 30: ii° root= 59 [2, 5, 11] (tones [59, 62, 65])
- bar 31:   i root= 57 [0, 4, 9] (tones [57, 60, 64])
- bar 32:   v root= 64 [4, 7, 11] (tones [64, 67, 71])
- bar 33:   i root= 57 [0, 4, 9] (tones [57, 60, 64])
- bar 34:   i root= 57 [0, 4, 9] (tones [57, 60, 64])
- bar 35:   v root= 64 [4, 7, 11] (tones [64, 67, 71])

## Verification
- **Grid (perfect):** off-16th = 0/1667 (must be 0)
- **Grid (humanized):** off-16th = 1388/1667 (must be > 0)
- **Zero-drift:** distinct track lengths = 1 (must be 1)
- **Harmony audit (perfect):**
  - Lead [in-scale-only]: PASS untagged=0 nonres=0 strong=0
  - Montuno [in-chord]: PASS untagged=0 nonres=0 strong=0
  - Comp [in-chord]: PASS untagged=0 nonres=0 strong=0
  - Bass [in-chord]: PASS untagged=0 nonres=0 strong=0
  - Trumpet [in-scale-only]: PASS untagged=0 nonres=0 strong=0
- **Humanization:**  seed=371

## Renders (mastered)
- 371-son-markov-guajira-extension-phase1: LUFS=-14.07 dBTP=-2.41 silence=24.8% dur=86.2s (target -14.0 LUFS)
- 371-son-markov-guajira-extension-perfect: LUFS=-14.52 dBTP=-1.00 silence=8.6% dur=88.3s (target -14.0 LUFS)
- 371-son-markov-guajira-extension-humanized: LUFS=-14.52 dBTP=-1.00 silence=10.3% dur=89.9s (target -14.0 LUFS)

## Files
- MIDI/: `-phase1.mid`, `-perfect.mid`, `-humanized.mid` (+ provenance)
- Audio/: `-phase1.ogg`, `-perfect.ogg`, `-humanized.ogg` (+ WAV)
- Analysis/: `summary.json`, `grid_visualization.txt`
- `README.md`, `params.json`, `provenance.json`, `REPORT.md`, `index.html`
