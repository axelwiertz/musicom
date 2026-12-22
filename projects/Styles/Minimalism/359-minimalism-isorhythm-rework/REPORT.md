# REPORT -- 359-minimalism-isorhythm-rework

- **Project:** 359-minimalism-isorhythm-rework (359) -- rework of 079-minimalism-isorhythm
- **Style:** minimal (Arvo Pärt holy-minimalism)
- **Method:** 032 -- Isorhythmic Talea-Color Mapping (Layer: **concrete**, Paradigm: Rules-Based)
- **Generative signature:** Isorhythmic talea->color mapping: a 12-offset PART color cycle (semitone steps from the tonic) glides against a 7-beat talea duration cycle; coprime lengths (lcm 84) keep pitch and rhythm from ever repeating verbatim, so the melody is an endless non-repetitive tintinnabuli walk. E-natural-minor viola M-voice realized @ 16th with a cello T-voice shadow + violin pad + double-bass drone + glockenspiel bells.
- **Form:** through-composed -- 8 sections = 32 bars (Intro:4, Mvt1:4, Mvt2:4, Mvt3:4, Mvt4:4, Mvt5:4, Mvt6:4, Outro:4)
- **Harmoniser:** `functional`, compose_order=harmony-first (source: template)
- **Key:** E natural minor ([4, 6, 7, 9, 11, 0, 2]) | **BPM:** 92
- **Seed:** 20261222 | **Hz seed:** 20261222

## Rework decision
- Source 079 was engine-compliant (UnitMatrixComposer, zero-drift, grid-locked, two-phase) but FAILED standard 6: no top-level provenance.json, no index.html -- and predated the dual-export (perfect + humanized) standard.  Full rebuild via the canonical spine, preserving only musical identity (Pärt holy-minimalism, E natural minor, 92 BPM, isorhythmic talea-color, tintinnabuli texture).

## Method 032 -- Isorhythmic Talea-Color Mapping
- A 12-offset COLOR pitch cycle glides against a 7-beat TALEA duration cycle; the two lengths are coprime (lcm 84), so pitch and rhythm never lock into a verbatim repeat -- the endless non-repetitive walk is the isorhythmic identity.
- Off-grid + aperiodic in phase 1; snapped to E natural minor + 16th grid + strength-tiered chord tones by the realize spine in phase 2.
- Section COLOR rotation [0, 1, 3, 5, 7, 2, 4, 6] + density arc [0.45, 0.7, 0.9, 1.0, 1.0, 0.85, 0.7, 0.5] give each of the 8 movements a fresh talea/color alignment -- more variation than the source's 6 static movements.

## Voices (instrument registry)
- **Lead** -- Viola (program 41)
- **Tintin** -- Cello (program 42)
- **Pad** -- Violin (program 40)
- **Bass** -- Double Bass (program 43)
- **Bells** -- Glockenspiel (program 9)
- **Drums** -- Drum Kit (channel 9, GM percussion)

## Chord progression (`functional` harmoniser) -- per-bar
- bar  0:    i root= 52 [4, 7, 11]  (tones [52, 55, 59])
- bar  1:   VI root= 60 [0, 4, 7]  (tones [60, 64, 67])
- bar  2:   iv root= 57 [0, 4, 9]  (tones [57, 60, 64])
- bar  3:    v root= 59 [2, 6, 11]  (tones [59, 62, 66])
- bar  4:    i root= 52 [4, 7, 11]  (tones [52, 55, 59])
- bar  5:   VI root= 60 [0, 4, 7]  (tones [60, 64, 67])
- bar  6:    v root= 59 [2, 6, 11]  (tones [59, 62, 66])
- bar  7:    i root= 52 [4, 7, 11]  (tones [52, 55, 59])
- bar  8:   iv root= 57 [0, 4, 9]  (tones [57, 60, 64])
- bar  9:    v root= 59 [2, 6, 11]  (tones [59, 62, 66])
- bar 10:  III root= 55 [2, 7, 11]  (tones [55, 59, 62])
- bar 11:   iv root= 57 [0, 4, 9]  (tones [57, 60, 64])
- bar 12:    i root= 52 [4, 7, 11]  (tones [52, 55, 59])
- bar 13:    v root= 59 [2, 6, 11]  (tones [59, 62, 66])
- bar 14:    i root= 52 [4, 7, 11]  (tones [52, 55, 59])
- bar 15:    v root= 59 [2, 6, 11]  (tones [59, 62, 66])
- bar 16:   VI root= 60 [0, 4, 7]  (tones [60, 64, 67])
- bar 17:   iv root= 57 [0, 4, 9]  (tones [57, 60, 64])
- bar 18:    v root= 59 [2, 6, 11]  (tones [59, 62, 66])
- bar 19:    i root= 52 [4, 7, 11]  (tones [52, 55, 59])
- bar 20:  III root= 55 [2, 7, 11]  (tones [55, 59, 62])
- bar 21:   VI root= 60 [0, 4, 7]  (tones [60, 64, 67])
- bar 22:    v root= 59 [2, 6, 11]  (tones [59, 62, 66])
- bar 23:  III root= 55 [2, 7, 11]  (tones [55, 59, 62])
- bar 24:   iv root= 57 [0, 4, 9]  (tones [57, 60, 64])
- bar 25:    i root= 52 [4, 7, 11]  (tones [52, 55, 59])
- bar 26:    v root= 59 [2, 6, 11]  (tones [59, 62, 66])
- bar 27:  III root= 55 [2, 7, 11]  (tones [55, 59, 62])
- bar 28:   iv root= 57 [0, 4, 9]  (tones [57, 60, 64])
- bar 29:    i root= 52 [4, 7, 11]  (tones [52, 55, 59])
- bar 30:   iv root= 57 [0, 4, 9]  (tones [57, 60, 64])
- bar 31:    i root= 52 [4, 7, 11]  (tones [52, 55, 59])

## Verification
- **Grid (perfect):** off-16th = 0/758 (must be 0)
- **Grid (humanized):** off-16th = 593/758 (must be > 0)
- **Zero-drift:** distinct track lengths = 1 (must be 1)
- **Harmony audit (perfect):**
  - Lead [in-scale-only]: PASS untagged=0 nonres=0 strong=0
  - Tintin [in-chord]: PASS untagged=0 nonres=0 strong=0
  - Pad [in-chord]: PASS untagged=0 nonres=0 strong=0
  - Bass [in-chord]: PASS untagged=0 nonres=0 strong=0
  - Bells [in-chord]: PASS untagged=0 nonres=0 strong=0
- **Humanization:**
  - seed=20261222
  - per-voice (timing_ms / vel / layback_ms, mean/max shift ticks):
    - Lead: 5.0ms / 6.0 / layback 0.0ms -- mean 2.301 max 8 ticks, vel-delta 5.301
    - Tintin: 5.0ms / 6.0 / layback 0.0ms -- mean 1.673 max 7 ticks, vel-delta 4.911
    - Pad: 5.0ms / 6.0 / layback 0.0ms -- mean 2.219 max 8 ticks, vel-delta 4.531
    - Bass: 10.0ms / 6.0 / layback 8.0ms -- mean 9.203 max 22 ticks, vel-delta 4.375
    - Bells: 5.0ms / 5.0 / layback 0.0ms -- mean 2.68 max 7 ticks, vel-delta 3.75
    - Drums: 2.0ms / 4.0 / layback 0.0ms -- mean 0.91 max 4 ticks, vel-delta 3.16

## Renders (mastered)
- 359-minimalism-isorhythm-rework-phase1: LUFS=-18.15 dBTP=-1.00 silence=53.0% dur=85.8s (target -18.0 LUFS)
- 359-minimalism-isorhythm-rework-perfect: LUFS=-18.00 dBTP=-4.10 silence=6.6% dur=88.8s (target -18.0 LUFS)
- 359-minimalism-isorhythm-rework-humanized: LUFS=-18.00 dBTP=-4.46 silence=6.6% dur=88.8s (target -18.0 LUFS)

## Files
- MIDI/: `-phase1.mid`, `-perfect.mid`, `-humanized.mid` (+ provenance)
- Audio/: `-phase1.ogg`, `-perfect.ogg`, `-humanized.ogg` (+ WAV)
- Analysis/: `summary.json`, `grid_visualization.txt`
- `README.md`, `params.json`, `provenance.json`, `REPORT.md`, `index.html`
