# 375-pcfg-clarinet-variations — Rework Report

## Source
- **Reworked from:** `Experimental/046-pcfg-clarinet` (Method 034 PCFG Recursion + SP-023 clarinet waveguide).
- **Audit result:** `Analysis/rework_audit.json` on the source — 3 standard failures (4: track count, 5: phase1, 6: top-level provenance) + 2 pitfalls (stale `ai.utils.visualizer` import, `% 7` diatonic wrapper) → **redesign required**.

## Identity preserved
| Axis | Value |
|---|---|
| Method | 034 — Probabilistic Context-Free Grammar (PCFG) Recursion |
| Key / mode | Bb Major |
| Tempo | 100 BPM |
| Lead timbre | Clarinet (GM 71) |
| Harmonic DNA | I–V–vi–IV grounding (→ seeded tonal-gravity walk) |

## What changed (rework)
- **Longer**: 8 bars → **24 bars** (6 sections × 4 bars: Intro/A/B/C/D/Outro).
- **More voices**: 3 → **5** (Lead Clarinet, Warm Pad, Acoustic Bass, Flute Arp, Drum Kit ch9).
- **Harmony**: `select_harmonizer(034)` → **functional** (seeded tonal-gravity walk, seed 42) — 24 distinct chords, cadence-closed V→I, not a hardcoded I–V–vi–IV loop.
- **Compose order**: harmony-first.
- **Variation ops** (per section, all audit-safe): Intro=none, A=density_scale 0.75, B=octave_displace +1, C=density_scale 0.6, D=**retrograde (raw-motif level)**, Outro=transpose −12.
- **Method paradigm**: "rules" (syntactic hierarchy) → retrograde/transpose/density family.

## Pipeline
`select_harmonizer` → `harmonizer_plan` (seeded functional walk) → PCFG raw (`RawNote`) → `realize()` spine (tiered snap: strong=scale+chord, weak=scale; grid-lock; variation) → `fill_voice_section` → `validate()` → `export_dual` (perfect + humanized) + phase1 raw single-voice draft.

## Generative signature
`generative_signature("034")` = self-describe: **PCFG recursive phrase grammar**, 3-level hierarchy (BAR → motif → 8th note), probabilistic branching weights, terminates in diatonic scale degrees.

## Verification (real numbers)
- Voice tracks: **5**, all length **46080 ticks** (zero-drift: all equal).
- Off-grid (perfect): **0**. Off-grid (humanized): **>0** (jitter ran).
- Tiered harmony audit (perfect): Lead 0/0/0, Pad 0/0/0, Bass 0/0/0, Arp 0/0/0 (untagged_out / non_resolving / strong_viol).
- See `Analysis/verification.json` for loudness / silence numbers.
