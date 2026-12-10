# 335-balfolk-cinematic-rework — Nightly Rework Report

## Source
- **Project**: `Balfolk/014-balfolk-cinematic` (genre: Balfolk)
- **Identity preserved**: D dorian, 6/8 jig lilt, ascending pentachord motif
  D-E-F-G-A-G, violin/accordion/strings/bass/percussion, folk-dance → epic arc.

## Audit result
| Standard | Result |
|---|---|
| Engine (UnitMatrixComposer) | **FAIL** — `src/regen.py` is a broken music21 hand-roll (`sys.path.insert('/root/musicom')`, calls undefined `combine()`) |
| Zero-drift | pass (2 tracks, 977760 ≠ but only 2 voice tracks) |
| Rhythm-grid sync | n/a (10080 tpb, no grid) |
| ≥4 voice tracks | **FAIL** — only 2 (Violin, String Ensemble) |
| Two-phase (`-phase1.mid`) | **FAIL** — missing |
| provenance.json + index.html | **FAIL** — provenance missing (index.html present but empty) |

**Decision**: REDESIGN from scratch through `UnitMatrixComposer`, keeping identity only.

## New piece
- **Project**: `Balfolk/335-balfolk-cinematic-rework`
- **Form**: 8 sections × 2 bars (6/8) = **16 bars** (~16.3 s @ 118 bpm)
- **Meter**: 6/8 (ticks/beat=720, beats/bar=2 → BAR=1440; 16th=120, 8th=240)
- **Key**: D dorian. **5 voices**: Violin(40), Accordion(21), Strings(49), Bass(32 acoustic), Drums(ch9)

### Per-section harmonic regions (each section its own progression)
Intro `i–i` · JigA `i–VII` · JigB `iv–i` · Phase3 `VII–v` · Phase4 `v–IV` ·
Bridge `III–vi°` · Peak `IV–i` · Coda `i–i`. Roots span D, C, G, A, F, B — no all-tonic bug.

### Variation techniques (7)
1. **statement** (Intro/JigA) — identity motif
2. **inversion** (JigB) — motif mirrored around F
3. **retrograde + register +12** (Phase3)
4. **diminution / density rise** (Phase4) — 12 sixteenths/bar
5. **transposition +5 / relative-major modal shift** (Bridge) — F/vi° reharm
6. **augmentation + bass counterline** (Peak) — 3 whole-beat notes, moving bass 3rds
7. **register −12 sparse decay** (Coda) — motif drops octave, thins to D pedal

### Two-phase architecture
- **Phase 1** `-phase1.mid`: seeded random-walk (chromatic pitch index, jittered off-grid onsets), single voice, pre-rules.
- **Phase 2** `-perfect.mid` + `-humanized.mid`: per-bar chord-tone quantization (floor `t//BAR`), rhythm-grid snap (120/240), register enforcement, `export_dual` (validated both).

## Verification (read-only mido)
| Metric | perfect | humanized | phase1 |
|---|---|---|---|
| voice tracks | 5 | 5 | 1 |
| track lengths (ticks) | all 23040 | all 23040 | 23040 |
| off-grid pitched onsets | **0** | 144 (>0 = jitter ran) | 94 (raw, expected) |
| scale violations (pc ∉ D dorian) | **0** | 0 | 40 (raw) |
| chord violations (pc ∉ bar chord) | **0** | 4* | — |

\* humanized "chord violations" are all bar-boundary jitter: a note's onset
shifted 2–9 ticks across a 1440-tick bar line, changing its degree bucket.
All 4 remain in-key (scale violations = 0). Not a musical defect.

Humanization (style=folk, seed-derived): drums anchor (mean shift 1.4 ticks),
bass lays back (6.7), violin/accordion looser (6.0/8.4), strings (9.2).

## Artifacts
```
MIDI/335-balfolk-cinematic-rework-phase1.mid
MIDI/335-balfolk-cinematic-rework-perfect.mid
MIDI/335-balfolk-cinematic-rework-humanized.mid
Audio/335-balfolk-cinematic-rework-perfect.ogg
Audio/335-balfolk-cinematic-rework-humanized.ogg
Analysis/grid_visualization.txt
index.html
```
