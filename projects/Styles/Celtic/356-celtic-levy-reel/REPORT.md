# REPORT -- 356-celtic-levy-reel

- **Project:** 356-celtic-levy-reel (356)
- **Style:** celtic
- **Method:** 053 -- Levy Flight Composition (Layer: **concrete**, Paradigm: Stochastic)
- **Generative signature:** heavy-tailed (alpha-stable) random walk in pitch space: clusters of short steps = stepwise reel motifs, rare long jumps = dramatic melodic leaps; long jumps also open a longer gap (a musical breath). D-major fiddle realization @ 16th with a celtic band
- **Form:** aabb -- 4 x sections = 32 bars (A1:8, A2:8, B1:8, B2:8)
- **Harmoniser:** `functional`, compose_order=harmony-first (source: template)
- **Key:** D major ([2, 4, 6, 7, 9, 11, 1]) | **BPM:** 118
- **Seed:** 2026122023 | **Hz seed:** 2026122023

## Why this piece differs from last night
- Last night (354) was a bossa-nova Hawkes point-process (method 045) at 100 BPM in F major.  Tonight is a fresh CONCRETE Celtic method (053 Levy Flight) at 118 BPM in D major -- an alpha-stable heavy-tailed pitch walk (clusters = stepwise reel motifs, rare jumps = leaps) with a fiddle/harp/whistle/double-bass band, vs last night's nylon/vibraphone/surdo bossa kit.

## Method 053 -- Levy Flight Composition
- Levy flight: step lengths are alpha-stable heavy-tailed (alpha=1.5); clusters of short steps = stepwise motif runs, rare large steps = dramatic melodic leaps (each long jump also opens a longer gap = a musical breath).
- Pitch = the walk position mapped into the fiddle register; velocity accents short-step runs and leap landings.
- Continuous-time fractional onsets in phase 1 (off-grid by construction); phase 2 snaps to D major + 16th grid via the realize spine.

## Voices (instrument registry)
- **Lead** -- Fiddle (program 110)
- **Harm** -- Orchestral Harp (program 46)
- **Counter** -- Whistle (program 78)
- **Bass** -- Double Bass (program 43)
- **Drums** -- Drum Kit (channel 9, GM percussion -- bodhran-ish)

## Chord progression (`functional` harmoniser) -- per-bar
- bar  0:    I root= 50 [2, 6, 9]  (tones [50, 54, 57])
- bar  1:    V root= 57 [1, 4, 9]  (tones [57, 61, 64])
- bar  2:    I root= 50 [2, 6, 9]  (tones [50, 54, 57])
- bar  3:   vi root= 59 [2, 6, 11]  (tones [59, 62, 66])
- bar  4:    V root= 57 [1, 4, 9]  (tones [57, 61, 64])
- bar  5:  iii root= 54 [1, 6, 9]  (tones [54, 57, 61])
- bar  6:   ii root= 52 [4, 7, 11]  (tones [52, 55, 59])
- bar  7:    V root= 57 [1, 4, 9]  (tones [57, 61, 64])
- bar  8:   vi root= 59 [2, 6, 11]  (tones [59, 62, 66])
- bar  9:   ii root= 52 [4, 7, 11]  (tones [52, 55, 59])
- bar 10:    V root= 57 [1, 4, 9]  (tones [57, 61, 64])
- bar 11:    I root= 50 [2, 6, 9]  (tones [50, 54, 57])
- bar 12:   IV root= 55 [2, 7, 11]  (tones [55, 59, 62])
- bar 13:    V root= 57 [1, 4, 9]  (tones [57, 61, 64])
- bar 14:   vi root= 59 [2, 6, 11]  (tones [59, 62, 66])
- bar 15:   ii root= 52 [4, 7, 11]  (tones [52, 55, 59])
- bar 16:    V root= 57 [1, 4, 9]  (tones [57, 61, 64])
- bar 17:   vi root= 59 [2, 6, 11]  (tones [59, 62, 66])
- bar 18:    V root= 57 [1, 4, 9]  (tones [57, 61, 64])
- bar 19:  iii root= 54 [1, 6, 9]  (tones [54, 57, 61])
- bar 20:   IV root= 55 [2, 7, 11]  (tones [55, 59, 62])
- bar 21:   ii root= 52 [4, 7, 11]  (tones [52, 55, 59])
- bar 22:    V root= 57 [1, 4, 9]  (tones [57, 61, 64])
- bar 23:   vi root= 59 [2, 6, 11]  (tones [59, 62, 66])
- bar 24:    V root= 57 [1, 4, 9]  (tones [57, 61, 64])
- bar 25:   vi root= 59 [2, 6, 11]  (tones [59, 62, 66])
- bar 26:   IV root= 55 [2, 7, 11]  (tones [55, 59, 62])
- bar 27:    V root= 57 [1, 4, 9]  (tones [57, 61, 64])
- bar 28:   vi root= 59 [2, 6, 11]  (tones [59, 62, 66])
- bar 29:    V root= 57 [1, 4, 9]  (tones [57, 61, 64])
- bar 30:    V root= 57 [1, 4, 9]  (tones [57, 61, 64])
- bar 31:    I root= 50 [2, 6, 9]  (tones [50, 54, 57])

## Verification
- **Grid (perfect):** off-16th = 0/897 (must be 0)
- **Grid (humanized):** off-16th = 776/897 (must be > 0)
- **Zero-drift:** distinct track lengths = 1 (must be 1)
- **Harmony audit (perfect):**
  - Lead [in-scale-only]: PASS untagged=0 nonres=0 strong=0
  - Harm [in-chord]: PASS untagged=0 nonres=0 strong=0
  - Counter [in-scale-only]: PASS untagged=0 nonres=0 strong=0
  - Bass [in-chord]: PASS untagged=0 nonres=0 strong=0
- **Humanization:** (seed 2026122023; per-voice instrument DNA applied)

| Voice | timing(ms) | vel(σ) | layback(ms) | n_notes | mean shift (ticks) | max shift |
|---|---|---|---|---|---|---|
| Lead (fiddle) | 7.0 | 6.0 | 1.0 | 257 | 4.78 | 17 |
| Harm (harp) | 7.0 | 6.0 | 1.0 | 96 | 4.39 | 14 |
| Counter (whistle) | 7.0 | 7.0 | 1.0 | 128 | 4.26 | 13 |
| Bass (double bass) | 10.0 | 6.0 | 8.0 | 96 | 8.58 | 20 |
| Drums (kit) | 2.0 | 4.0 | 0.0 | 320 | 1.23 | 5 |

Profile is style-consistent: drums anchor (2 ms, mean 1.2 ticks), bass lays back
(8 ms, mean 8.6 ticks), melodic voices breathe (7-10 ms).

## Renders (mastered)
- 356-celtic-levy-reel-phase1: LUFS=-14.02 dBTP=-1.00 silence=21.8% dur=67.5s (target -14.0 LUFS)
- 356-celtic-levy-reel-perfect: LUFS=-14.00 dBTP=-1.00 silence=13.7% dur=74.9s (target -14.0 LUFS)
- 356-celtic-levy-reel-humanized: LUFS=-14.00 dBTP=-1.00 silence=13.5% dur=74.9s (target -14.0 LUFS)

## Files
- MIDI/: `-phase1.mid`, `-perfect.mid`, `-humanized.mid` (+ provenance)
- Audio/: `-phase1.ogg`, `-perfect.ogg`, `-humanized.ogg` (+ WAV)
- Analysis/: `summary.json`, `grid_visualization.txt`
- `README.md`, `params.json`, `REPORT.md`
