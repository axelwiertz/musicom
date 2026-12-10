# 336-cinematic-perlin-noise

Cinematic soundscape composed via **Perlin Noise Composition** (method 040,
Nature-Led, concrete layer) with the musicom two-phase architecture.

- **Style**: Cinematic (organic flowing contour, swells, spacious register)
- **Method**: 040 — Perlin Noise Composition (1D gradient noise + fBm)
- **Form**: cinematic-build — Intro(4) · Build(8) · Rise(8) · Peak(8) · Resolve(4) = 32 bars
- **Harmoniser**: functional (I–V–vi–IV) · compose_order = harmony-first
- **Key / tempo**: A major (ionian) · 80 BPM · 4/4 · 480 TPB

## Voices (instrument registry)

| Voice | Instrument | Program | Role |
|---|---|---|---|
| Lead | Flute | 74 | fBm pitch contour -> chord-tone snap |
| Shimmer | Celesta | 8 | 8th arpeggio gated by Perlin density |
| Harmony | String Ensemble | 49 | functional pad (harmoniser `voice()`) |
| Bass | Double Bass | 32 | slow root/fifth/octave, Perlin choice |

## Six Perlin fields

pitch · onset (phase-1 jitter) · velocity (dynamics) · density (rest gating) ·
bass (root/5th/octave) · shimmer (arp velocity) — each an independent seeded
gradient-noise fBm field.

## Artifacts

- `MIDI/336-cinematic-perlin-noise-phase1.mid` (raw float contour)
- `MIDI/336-cinematic-perlin-noise-perfect.mid` (grid-locked)
- `MIDI/336-cinematic-perlin-noise-humanized.mid` (humanized)
- `Audio/*.ogg` (mastered Opus) — phase1 / perfect / humanized
- `REPORT.md` — full record

See `REPORT.md` for the complete audit, harmony, humanization, and loudness numbers.
