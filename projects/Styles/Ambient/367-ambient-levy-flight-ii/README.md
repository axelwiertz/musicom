# 367 — Ambient Lévy Flight II (extended rework of 299)

Extension rework of **299-ambient-levy-flight**. Same musical DNA — A natural
minor, 72 BPM, Pareto heavy-tailed Lévy pitch walk, flute + warm pad + synth
bass + vibraphone + soft drums, the dark `i–VI–III–VII` (Am–F–C–G) progression —
recomposed **longer** (6 → 8 sections, 24 → 32 bars) and **more varied** (a
distinct engine variation op per section).

## Files

```
367-ambient-levy-flight-ii/
├── compose.py       # engine-only two-phase generator (+ per-section variation)
├── render_audio.py  # FluidSynth → master (-18 LUFS) → Opus OGG
├── verify.py        # mido read-only zero-drift / grid audit
├── README.md / REPORT.md / index.html
├── MIDI/   367-…-phase1.mid / -perfect.mid / -humanized.mid (+ provenance)
├── Audio/  367-…-perfect.ogg / -humanized.ogg / -phase1.ogg (+ .wav, stats)
└── Analysis/ grid_visualization.txt / manifest.json / readback.json
```

## Quick listen order

1. `-perfect.ogg` — grid-locked truth (0 off-grid).
2. `-humanized.ogg` — seeded style humanization A/B.
3. `-phase1.ogg` — the raw single-voice Lévy walk before any rules.
