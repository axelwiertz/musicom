# 331-marilou-vacation-rework — REPORT

## Source
`/opt/data/projects/Styles/Country/039-marilou-vacation` (country-pop, G major, 96 BPM).

## Audit result — REDESIGN REQUIRED
3 of 6 standards failed:
- FAIL standard 1 (engine): hand-rolled `mido.MidiTrack`/`note_on`/`.save()`, `sys.path.insert('/usr/lib/python3/dist-packages')`.
- FAIL standard 5 (two-phase): no `-phase1.mid`.
- FAIL standard 6: no `provenance.json`, no `index.html`.
Passed: zero-drift (6 tracks = 7680), grid sync (0 off-grid), track count (6 >= 4).

Decision: **redesign from scratch** through `UnitMatrixComposer`, preserving identity (genre/key/tempo/motif/instrumentation), discarding non-compliant code.

## What changed
- 8 bars -> **24 bars** (7 sections: Intro 2, VerseA 4, VerseB 4, Chorus 4, Bridge 4, Chorus2 4, Outro 2).
- Hand-rolled mido -> canonical `UnitMatrixComposer` + `export_dual` (zero-drift-gated, dual-version).
- Added two-phase pipeline (raw phase-1 draft -> rules post-process).

## Variation techniques (6)
1. **Register shift / transposition** — VerseB lead +1 octave (octave 4 -> 5).
2. **Augmentation** — Chorus/Chorus2 lead hook note-values doubled (half notes vs eighth arch).
3. **Contour inversion** — Bridge lead arches flipped (down-up vs up-down).
4. **Retrograde** — Outro replays the verse motif reversed, resolving V -> I.
5. **Added counterline** — Fiddle answers on beats 3-4 in Chorus/Bridge/Chorus2 only.
6. **Density rise** — Guitar switches quarter block-chords -> 8th broken strum, drums add crash + pickup kick in Chorus/Bridge/Chorus2.

## Per-section harmonic regions
| Section | Bars | Degrees |
|---|---|---|
| Intro | 2 | I - IV |
| VerseA | 4 | I - V - vi - IV |
| VerseB | 4 | I - V - vi - IV (register shifted) |
| Chorus | 4 | I - vi - IV - V |
| Bridge | 4 | vi - IV - ii - V (starts on vi, not I) |
| Chorus2 | 4 | I - vi - IV - V |
| Outro | 2 | V - I |

Each section owns a distinct progression; no all-tonic collapse. Chord quality + root derived from the degree table (G/Am/C/D/Em triads in G major).

## Two-phase
- **Phase 1** (`-phase1.mid`): single-voice raw generative draft, 186 notes, off-grid onsets (184/186 off-grid), scale-only pitches (no chord snap), 95 chord violations (expected pre-rules).
- **Phase 2**: full 6-voice arrangement, per-bar chord-tone quantization, 120-tick grid snap -> **perfect** layer.

## Dual-version
- `-perfect.mid`: grid-locked compositional truth (off-grid onset count == 0).
- `-humanized.mid`: style profile (country 9 ms timing sigma / 6.5 vel sigma / 2 ms layback) + instrument DNA (drums anchor 2 ms, bass layback 8 ms), seed `3632813549`. 471/512 pitched onsets off-grid (proves jitter ran).

## Verification (read-only mido)
- perfect: 6 tracks, zero-drift (all 46080), off-grid 0, scale violations 0, chord violations 0.
- humanized: 6 tracks, zero-drift, off-grid 471 (>0), scale violations 0 (chord-attribution 25 = seam jitter crossing bar boundary; pitches still in-key).
- phase1: 1 track, zero-drift, off-grid 184 (raw), scale violations 0.

## Artifacts
- MIDI/331-marilou-vacation-rework-perfect.mid
- MIDI/331-marilou-vacation-rework-humanized.mid
- MIDI/331-marilou-vacation-rework-phase1.mid
- Audio/331-marilou-vacation-rework-perfect.ogg (mastered -14 LUFS)
- Audio/331-marilou-vacation-rework-humanized.ogg (mastered -14 LUFS)
