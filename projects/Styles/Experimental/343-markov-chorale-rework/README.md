# 343-markov-chorale-rework

Nightly rework job · 2026-12-14 · source **064-markov-constraint-chorale**.

G aeolian SATB chorale, rebuilt through the canonical `UnitMatrixComposer`
engine. Preserves the source's musical identity (G natural minor / 84 BPM /
SATB texture / Method 022 Markov-Constraint Wavefront Sequencing / i–VII–III–VI
harmonic home) while extending **8 bars → 32 bars** with **8 distinct
variation techniques**.

## Files

```
343-markov-chorale-rework/
├── compose.py   render.py   verify.py
├── README.md   REPORT.md   index.html
├── MIDI/
│   ├── …-phase1.mid / …-perfect.mid / …-humanized.mid   (+ .provenance.json)
├── Audio/
│   ├── …-perfect.wav/.ogg  …-humanized.wav/.ogg
└── Analysis/
    ├── grid_visualization.txt  summary.json  verify.json  render_stats.json
```

## Verification (real numbers)

| Layer | off-grid | scale viol | chord viol | drift |
|---|---|---|---|---|
| phase1 (raw) | 258 | 0 | 141 (raw) | OK |
| perfect | **0** | **0** | **0** | OK |
| humanized | 381 | 0 | 28 (seam) | OK |

See `REPORT.md`.
