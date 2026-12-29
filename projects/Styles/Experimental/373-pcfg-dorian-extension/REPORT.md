# REPORT -- 373-pcfg-dorian-extension

- **Project:** 373-pcfg-dorian-extension (rework of Experimental/050-pcfg-daw-sync)
- **Style:** experimental | **Method:** 034 -- Probabilistic Context-Free Grammar Recursion (PCFG) (Layer **concrete**, Paradigm Rules-Based (stochastic grammar))
- **Generative signature:** PCFG stochastic grammar recursion -> terminal stream of 16th-note steps; each terminal maps to a D-dorian scale degree (pitch_class) with a register-height bias (pitch_index). Phase 2 snaps strong beats to dorian chord tones and weak beats to the dorian scale on a 16th grid. Flute lead over warm pad + acoustic bass + rhodes offbeat stabs + light kit. Section C lead contour retrograde for contrast.
- **Form:** 6 sections = 20 bars (Intro:2, A:4, B:4, A':4, C:4, Outro:2) [source was 8 bars; >2x longer]
- **Harmoniser:** `abstract` (selected via select_harmonizer), compose_order=harmony-first
- **Key:** D Dorian (pcs [0, 2, 4, 5, 7, 9, 11]) | **BPM:** 100 | 4/4
- **Seed:** 20261229 | **Hz seed:** 373

## Audit of source (050-pcfg-daw-sync)
- PASS: engine authorship (UnitMatrixComposer), zero-drift (3 tracks len 15360), grid (0 off-grid), provenance + index.html.
- FAIL: only 3 voice tracks (< 4); no `-phase1.mid` two-phase artifact. => redesign_required.

## Method 034 -- Probabilistic Context-Free Grammar Recursion
- The source's PCFG grammar (Bar -> Phrase x2 -> Motif x2 -> 4 terminals, 16 sixteenths per bar) is preserved as melodic DNA, extended from 8 to 20 bars via a 20-length bar-archetype sequence.
- Terminals map to D-dorian scale degrees (pitch_class) with a register-height bias (pitch_index); rests gate density. Phase 2 snaps strong beats to dorian chord tones and weak beats to the dorian scale on a 16th grid.
- Per-section register arc {'Intro': (62, 76), 'A': (64, 79), 'B': (65, 82), 'Aprime': (64, 79), 'C': (67, 84), 'Outro': (60, 74)} and density gate {'intro': 0.45, 'verse': 0.62, 'contrast': 0.78, 'outro': 0.38} ; section C lead retrograde.

## D Dorian harmony (custom dorian plan; harmoniser voices the pad)
- bar  0:   i min root= 50 tones [50, 53, 57] pcs [2, 5, 9]
- bar  1:   i min root= 50 tones [50, 53, 57] pcs [2, 5, 9]
- bar  2:   i min root= 50 tones [50, 53, 57] pcs [2, 5, 9]
- bar  3:  IV maj root= 55 tones [55, 59, 62] pcs [2, 7, 11]
- bar  4: VII maj root= 60 tones [60, 64, 67] pcs [0, 4, 7]
- bar  5:   v min root= 57 tones [57, 60, 64] pcs [0, 4, 9]
- bar  6:  ii min root= 52 tones [52, 55, 59] pcs [4, 7, 11]
- bar  7: III maj root= 53 tones [53, 57, 60] pcs [0, 5, 9]
- bar  8:  IV maj root= 55 tones [55, 59, 62] pcs [2, 7, 11]
- bar  9:   v min root= 57 tones [57, 60, 64] pcs [0, 4, 9]
- bar 10:   i min root= 50 tones [50, 53, 57] pcs [2, 5, 9]
- bar 11:  IV maj root= 55 tones [55, 59, 62] pcs [2, 7, 11]
- bar 12: VII maj root= 60 tones [60, 64, 67] pcs [0, 4, 7]
- bar 13:   v min root= 57 tones [57, 60, 64] pcs [0, 4, 9]
- bar 14: III maj root= 53 tones [53, 57, 60] pcs [0, 5, 9]
- bar 15: vi0 dim root= 59 tones [59, 62, 65] pcs [2, 5, 11]
- bar 16:  ii min root= 52 tones [52, 55, 59] pcs [4, 7, 11]
- bar 17:   v min root= 57 tones [57, 60, 64] pcs [0, 4, 9]
- bar 18:  IV maj root= 55 tones [55, 59, 62] pcs [2, 7, 11]
- bar 19:   i min root= 50 tones [50, 53, 57] pcs [2, 5, 9]

## Voices (instrument registry)
- **Lead** -- Flute (program 73)
- **Pad** -- Pad 2 (warm) (program 89)
- **Bass** -- Acoustic Bass (program 32)
- **Keys** -- Electric Piano 1 (program 4)
- **Drums** -- Drum Kit (channel 9, GM percussion)

## Verification
- **Grid (perfect):** off-16th = 0/738 (must be 0)
- **Grid (humanized):** off-16th = 632/738 (must be > 0)
- **Zero-drift:** distinct track lengths = 1 (must be 1)
- **Harmony audit (perfect):**
  - Lead [in-scale-only]: PASS untagged=0 nonres=0 strong=0
  - Pad [in-chord]: PASS untagged=0 nonres=0 strong=0
  - Bass [in-chord]: PASS untagged=0 nonres=0 strong=0
  - Keys [in-chord]: PASS untagged=0 nonres=0 strong=0
- **Humanization:**  seed=373

## Renders (mastered)
- 373-pcfg-dorian-extension-phase1: LUFS=-14.00 dBTP=-3.08 silence=17.4% dur=51.2s (target -14.0 LUFS)
- 373-pcfg-dorian-extension-perfect: LUFS=-14.00 dBTP=-1.85 silence=8.4% dur=53.0s (target -14.0 LUFS)
- 373-pcfg-dorian-extension-humanized: LUFS=-14.00 dBTP=-1.56 silence=8.4% dur=53.0s (target -14.0 LUFS)

## Files
- MIDI/: `-phase1.mid`, `-perfect.mid`, `-humanized.mid` (+ provenance)
- Audio/: `-phase1.ogg`, `-perfect.ogg`, `-humanized.ogg` (+ WAV)
- Analysis/: `summary.json`, `grid_visualization.txt`
- `README.md`, `params.json`, `provenance.json`, `REPORT.md`, `index.html`
