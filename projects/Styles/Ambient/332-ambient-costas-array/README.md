# 332-ambient-costas-array

**Nightly composition · 2026-12-08 · Method 112 (Costas Array Distinct-Displacement, concrete layer)**

A slow, floating ambient piece built from a single Costas array — a 2D
combinatorial object where no two pairs of notes share the same
(lag, interval) displacement, so the melody never repeats an interval at the
same time-separation. Six sections restate the same 12-note DNA as dihedral
morphs: identity → retrograde → inversion → retro-inversion → transpose →
reprise.

## DNA

| Field | Value |
|---|---|
| Style | Ambient |
| Method | 112 — Costas Array Distinct-Displacement Composition (CADDC) |
| Paradigm | Rules-Based (Nature-free combinatorial construction) |
| Layer | concrete |
| Form | through-composed (S1–S6 × 4 bars = 24 bars) |
| Harmoniser | functional (template) · harmony-first |
| Key | F major (ionian), tonic F=5 |
| Tempo | 72 BPM · 4/4 · 480 TPB |
| Costas array | Welch, p=13, g=2, n=12 → y-seq `[0 1 3 7 2 5 11 10 8 4 9 6]` |

## Voices (GM programs from instrument registry)

1. **CostasLead** — Celesta (8) · the Costas contour, chord-snapped
2. **Harmony** — Warm Pad (89) · functional I–V–vi–IV, sustained per bar
3. **Bass** — Synth Bass 1 (38) · root drone + fifth
4. **Shimmer** — Glockenspiel (9) · sparse high chord tones

## Files

- `MIDI/` — `-phase1.mid` (raw), `-perfect.mid` (grid-locked), `-humanized.mid`
- `Audio/` — matching mastered Opus OGGs (target LUFS −18, ambient)
- `Analysis/` — grid visualizations + summary.json
- `REPORT.md` — full contract report

## Method 112 (Costas Array)

A Costas array is an n×n grid with n dots, one per row and column, such that
all n(n−1)/2 displacement vectors (lag, interval) are pairwise distinct. The
Melody here is the array's y-permutation read left-to-right: each pair of notes
has a unique (time-lag, pitch-interval) signature — a built-in guard against
the "same interval at the same delay twice" monotony.
