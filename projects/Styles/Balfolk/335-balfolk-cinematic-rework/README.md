# 335-balfolk-cinematic-rework

Nightly-rework engine rewrite of `014-balfolk-cinematic` (Balfolk 6/8 jig →
cinematic epic, **D dorian**, 118 bpm).

- **Form**: 8 sections × 2 bars (6/8) = 16 bars
- **Voices**: Violin, Accordion, Strings (pad), Acoustic Bass, Drums (ch9)
- **Pipeline**: UnitMatrixComposer → two-phase (raw `-phase1` → rules `-perfect`/`-humanized` via `export_dual`)
- **Variation**: inversion, retrograde+register, diminution, modal-shift, augmentation, register-down decay

## Listen
- [perfect.ogg](Audio/335-balfolk-cinematic-rework-perfect.ogg) — grid-locked truth
- [humanized.ogg](Audio/335-balfolk-cinematic-rework-humanized.ogg) — folk-profile humanization

## Files
- `MIDI/` — phase1 / perfect / humanized MIDI
- `Audio/` — mastered WAV + Opus OGG
- `Analysis/grid_visualization.txt` — voice × time grid
- `REPORT.md` — audit + verification numbers
- `compose.py`, `render.py` — generators
