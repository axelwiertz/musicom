# 324-ambient-nst-content-style

Ambient composition via **Method 042 — Neural Style Transfer (NST)**.

Nightly composition job (2026-12-02). Layer: **concrete**.

## Concept

NST separates **content** (a structural melodic skeleton — "what" is played)
from **style** (the ambient texture/timbre — "how" it is dressed). Phase 1
generates the raw content (a smooth degree contour rising through a cinematic
arc), Phase 2 transfers the ambient style onto it (chord-tone snap, slow
onsets, sustained pads, airy timbre).

| | |
|---|---|
| Style | Ambient |
| Method | 042 — Neural Style Transfer (NST), AI-Driven |
| Form | cinematic-build — Intro(4) Build(8) Rise(8) Peak(8) Resolve(4) = 32 bars |
| Key | Ab major (ionian) |
| Tempo | 85 BPM, 4/4, 480 TPB |
| Harmoniser | functional (I–V–vi–IV in Ab: Ab–Eb–Fm–Db) |

## Voices (from instrument registry)

- Lead — Pan Flute (75)
- Pad — String Ensemble (48)
- Arp — Harp (46)
- Bass — Double Bass (43)
- Bell — Vibraphone (11)

## Artifacts

- `MIDI/` — `-phase1.mid` (raw content), `-perfect.mid` (grid-locked),
  `-humanized.mid` (style + per-instrument DNA)
- `Audio/` — mastered OGGs for all three
- `Analysis/` — grid visualization, compose/render/verification reports
- `REPORT.md` — full contract report

See `REPORT.md` for the complete audit.
