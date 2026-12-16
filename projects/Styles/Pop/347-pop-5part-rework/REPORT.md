# REPORT — 347-pop-5part-rework

## Source
`pop-5part-methods` (Pop / per-section method variation, I-V-vi-IV family).
C major, 120 BPM, 5 voices (Melody/Pad/Bass/Arp/Drums), markov melody.

## Audit result (against current standards)
| Standard | Result |
|---|---|
| engine (UnitMatrixComposer) | pass |
| zero-drift | pass (5 voice tracks @ 53760) |
| rhythm-grid sync | pass (0 off-grid) |
| track setup >= 4 | pass (5 tracks) |
| two-phase artifacts | **FAIL — phase1 missing** |
| provenance + index.html | **FAIL — index.html missing** |

`redesign_required: true` (two-phase + index.html).

## Rework
Rebuilt through canonical engine, identity preserved, then EXTENDED:
- **Form**: 5 -> 7 sections (28 -> 32 bars). Intro-Verse-Chorus-Bridge-Verse2-Chorus2-Outro.
- **Voices**: 5 -> 6 (added electric-piano counterline).
- **Variation**: per-section register/density arc + method/style variation via the realization spine (method 002 -> stochastic paradigm ops).
- **Harmony**: functional I-V-vi-IV plan (seeded 20261216) voiced by `functional` harmonizer; bass root+fifth; synth 16th arpeggio; pop backbeat.

## Verification (real numbers)
- **tracks**: 6 voice tracks + tempo (7 total), zero-drift distinct lengths = 1
- **off-grid perfect**: `0 / 779` · **off-grid humanized**: `699 / 779` (jitter ran)
- **tiered harmony**: all pitched voices PASS, untagged=0 nonres=0 strong=0 (lead/counter varied -> in-scale-only)
- **LUFS**: perfect -9.73 dB / humanized -9.71 dB (target -9), true-peak perfect -1.00 dBTP
- **silence**: perfect 9.2% · humanized 9.0% · phase1 62.1%

## Artifacts
- `MIDI/347-pop-5part-rework-phase1.mid` — raw unquantized markov lead
- `MIDI/347-pop-5part-rework-perfect.mid` — grid-locked full texture
- `MIDI/347-pop-5part-rework-humanized.mid` — humanized (dual-version contract)
- `Audio/*.ogg` — mastered Opus for all three (+ WAV intermediates)
- `Analysis/summary.json`, `Analysis/grid_visualization.txt`, `index.html`
