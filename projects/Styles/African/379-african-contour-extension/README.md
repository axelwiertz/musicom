# 379-african-contour-extension

Rework + **longer, more varied extension** of `105-african-contour` (Method 095
Contour Theory Composition — abstract layer).

## Identity (preserved from 105)

- **Style:** African — kalimba lead + flute call/response + marimba 3-3-2 bell
  interlock + double-bass + djembe kit
- **Method:** 095 Contour Theory Composition (CTC). Abstract contour prototypes
  (CSeg rank sequences) transformed under the dihedral group {I, R, RI},
  realized onto the **C major pentatonic** {0,2,4,7,9}.
- **Key:** C major pentatonic · **BPM:** 112 · 4/4 · 480 TPB (bar = 1920)

## Extension deltas vs 105

| Axis | 105 (source) | 379 (this) |
|---|---|---|
| Form | 6 sections × 4 = **24 bars** | 8 sections × 4 = **32 bars** |
| Contour vocab | 6 (oscillate/arch/valley/chaos/rising/falling) | **8** (+ `slide` `+--`, + `zag` `-+-`) |
| Sections | … | + `Interlude` (slide), `Cascade` (zag) |
| Register arc | C4→C4→C4→C5→C5→C3 | C4→C4→C4→C5→C5→**C6**→C5→C3 (wider, higher climax) |
| Density arc | 1…2 (max 2) | 1…**3** motifs/bar (Climax = 3) |
| Harmony | hand-authored 4 palettes | **engine**: `select_harmonizer` → `harmonizer_plan` (functional, seeded tonal-gravity walk) → per-bar pentatonic palette |
| Voices | 5 | **6** (+ `Pad` voiced from `voice_harmonizer`) |
| Pitch discipline | uniform chord snap | **two-tier**: strong→scale+chord, weak→scale (`ScaleQuantizer.tiered_quantize`) |
| Render | single `.mid` | **dual** `-perfect.mid` + `-humanized.mid` (`export_dual`) |
| Master | raw FluidSynth | `master()` → −14 LUFS (African falls back to −14) |

## Two-phase architecture

1. **Phase 1** (`-phase1.mid`) — raw abstract draft: single Kalimba voice,
   whole-tone realization (`rank → base + 2·rank`), off-grid ±30 tick jitter.
2. **Phase 2** (`-perfect.mid` / `-humanized.mid`) — rules post-process:
   16th-grid lock → pentatonic + per-bar palette (two-tier) → 6-voice African
   texture → dual perfect/humanized export.

## Files

- `MIDI/` — phase1 + perfect + humanized (each + provenance sidecar)
- `Audio/` — FluidSynth WAV + mastered Opus OGG (×3)
- `Analysis/` — `audit.json` (zero-drift / grid / tiered harmony), `render_stats.json`
- `compose.py` · `render_audio.py` · `verify.py`

## Verification (see `Analysis/audit.json`)

- Zero-drift: all voice tracks equal length (61440 ticks) — PASS (all 3 phases)
- Off-grid (perfect): **0** · Off-grid (humanized): **634** (proves jitter ran)
- Tiered harmony (perfect & humanized): 0 untagged out-of-scale / 0 non-resolving / 0 strong violations
