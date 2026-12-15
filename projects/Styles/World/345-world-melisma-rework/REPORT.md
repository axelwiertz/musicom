# REPORT — 345 world melisma rework

## Source
`072-world-melisma` (World / Markov-Harmony M-022). D dorian, 100 BPM, pan-flute
melismatic lead, markov harmony walk over i/ii/III/IV/v.

## Audit result (against current standards)
| Standard | Result |
|---|---|
| engine (UnitMatrixComposer) | pass |
| zero-drift | pass (5 voice tracks @ 38400) |
| rhythm-grid sync | **FAIL — 100 pitched onsets off-grid** (counter +60/+1020, pad +30) |
| track setup ≥ 4 | pass (5 tracks) |
| two-phase artifacts | pass (phase1 + phase2 present) |
| provenance + index.html | **FAIL — index.html missing** |

`redesign_required: true` (grid-sync + index.html).

## Rework
Rebuilt through canonical engine, identity preserved, then EXTENDED:
- **Form**: 5 → 7 sections (20 → 28 bars). `Intro→Verse→Chorus→Bridge→Verse2→Chorus2→Outro`.
- **Voices**: 5 → 6 (added sitar counterline + kalimba arp).
- **Variation**: per-section register/density arc + method/style variation via the
  realization spine (`variation="style"`, method 022 → stochastic paradigm ops).
- **Harmony**: dorian markov walk (seeded 20261215) voiced by `functional` harmonizer,
  sustained-triads; bass root+fifth; kalimba 16th arpeggio; world percussion (no snare).

## Verification (real numbers)
- **tracks**: 6 voice tracks + tempo (7 total), zero-drift distinct lengths = 1
- **off-grid perfect**: `0 / 954` · **off-grid humanized**: `786 / 954` (jitter ran)
- **tiered harmony**: untagged=0 nonres=0 strong=0 — all 5 pitched tracks PASS
  (lead + counter = varied → in-scale-only audit; pad/bass/arp → in-chord)
- **LUFS**: perfect −14.01 dB / humanized −14.01 dB (target −14), true-peak −1.00 dBTP
- **silence**: perfect 7.4% · humanized 7.4% · phase1 55.1% (sparse raw draft, expected)

## Artifacts
- `MIDI/345-world-melisma-rework-phase1.mid` — raw unquantized markov lead
- `MIDI/345-world-melisma-rework-perfect.mid` — grid-locked full texture
- `MIDI/345-world-melisma-rework-humanized.mid` — humanized (dual-version contract)
- `Audio/*.ogg` — mastered Opus for all three (+ WAV intermediates)
- `Analysis/summary.json`, `Analysis/grid_visualization.txt`, `index.html`, `README.md`
