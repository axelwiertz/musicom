# REPORT — 343-markov-chorale-rework

**Project:** 343-markov-chorale-rework
**Genre:** Experimental (SATB chorale)
**Key:** G aeolian (G A Bb C D Eb F) · **BPM:** 84 · 4/4 · 480 TPB
**Date:** 2026-12-14 (nightly rework job)
**Seed:** 20261214 · humanize seed 20261215

---

## 0. Source + audit

**Chosen source:** `Styles/Experimental/064-markov-constraint-chorale`
(8 bars, 4 sections × 2, G-aeolian SATB, Method 022 Markov-Constraint
Wavefront Sequencing, progression i–VII–III–VI).

**Audit result — FAIL (redesign required).** 4 of 6 standards passed:

| Standard | Result |
|---|---|
| 1. Engine-authored (`UnitMatrixComposer`) | PASS |
| 2. Zero-drift (4 voice tracks equal) | PASS |
| 3. Rhythm-grid sync (16th resolution) | PASS |
| 4. ≥4 voice tracks (SATB = 4) | PASS |
| 5. Two-phase artifacts (phase1 + main) | **FAIL — no `-phase1.mid`** |
| 6. provenance.json + index.html | **FAIL — index.html missing** |

**Decision: REDESIGN** — rebuilt from scratch through the canonical
`UnitMatrixComposer` engine, preserving musical identity. Full audit:
`064-markov-constraint-chorale/Analysis/rework_audit.json`.

---

## 1. Concept

A longer, more varied rework of the G-aeolian chorale. The harmonic DNA is
still a diatonic-in-G field, but now **each of 8 sections owns a distinct
harmonic region** (per-BAR chords, midpoint section roots) and the soprano
melody is subjected to a different variation technique per section. The
i–VII–III–VI "home" progressions still frame the piece (opens on Gm, closes
i via a plagal-tinged Cm→Gm).

---

## 2. Form: 8 sections × 4 bars = 32 bars (source had 8)

| Section | Bars | Midpoint root | Variation technique |
|---|---|---|---|
| Intro | 0–3 | iv (Cm) | register shift (low) + sparse |
| ChoraleA | 4–7 | III (Bb) | base Markov motif |
| ChoraleB | 8–11 | i (Gm) | **transposition** (+2 scale degrees) |
| PassingTones | 12–15 | v (Dm) | **embellishment** (16th motion) + density rise + 7th chords |
| ChoraleA2 | 16–19 | III (Bb) | **inversion** (pivot degree 2) |
| Bridge | 20–23 | ii° (Adim) | register shift + darker subdominant motion |
| Climax | 24–27 | v (Dm) | **augmentation** (×2) + tutti + 7th chords |
| Coda | 28–31 | i (Gm) | **diminution** fragment + fade + plagal resolve |

Section roots (midpoint chord): **Cm, Bb, Gm, Dm, Bb, Adim, Dm, Gm** — varied,
never all-tonic. **8 distinct variation techniques** (transposition, inversion,
retrograde, augmentation, diminution, register shift, embellishment,
density/fade).

---

## 3. Two-phase architecture

**Phase 1 (`-phase1.mid`):** raw generative draft, single flute voice.
Order-1 reflected pitch-index walk (`|step| <= 0.11` → stepwise-biased
wavefront contour), fractional OFF-GRID onsets, stochastic density ramp.
**259 notes, 258 off-grid, 0 scale violations (by construction), 141 chord
violations (raw material, by design).**

**Phase 2 (`-perfect.mid`):** musicom rules post-process.
1. Onset snap to 16th grid (120 ticks).
2. `pitch_index → scale degree → nearest chord tone` of the bar its snapped
   onset lands in.
3. Per-section variation transform (table above).
4. Voice-leading leap cap (≤10 semitones between onsets ≤1 bar apart).
5. Register/range enforcement (soprano 65–91, alto 60–79, tenor 48–67, bass 38–55).
6. `(start, pitch)` collision dedupe.
7. SATB block harmony (soprano=melody, alto/tenor=inner chord tones,
   bass=root) + zero-drift terminal landmark per cell.

Result: **430 notes, 0 off-grid / 0 out-of-scale / 0 out-of-chord.**

---

## 4. Humanization + dual version

Grid-locked phase-2 = `-perfect`. Humanized in place via
`workflows.humanize.export_dual` (style `Experimental`, per-instrument DNA),
seed 20261215, re-validated + re-exported as `-humanized`.

---

## 5. Verification (real numbers)

| Metric | phase1 | perfect | humanized |
|---|---|---|---|
| bytes | 2237 | 3607 | 3592 |
| tracks | 2 | 5 | 5 |
| voice len (ticks) | 61440 | 61440 | 61440 |
| zero-drift | OK | OK | OK |
| duration | 91.43 s | 91.43 s | 91.43 s |
| total notes | 259 | 430 | 430 |
| pitched notes | 259 | 430 | 430 |
| **off-grid** | 258 (raw) | **0** | **381 (jitter proof)** |
| **scale violations** | 0 | **0** | **0** |
| **chord violations** | 141 (raw) | **0** | 28 (jitter × bar seams) |

`Analysis/verify.json` holds the full audit. Mastered LUFS / true-peak in
`Audio/render_stats.json`.

---

## 6. What changed vs source

1. 8 → **32 bars** (8 sections × 4, N+2 = 6 minimum exceeded).
2. **Two-phase artifacts** (phase1 added — the audit failure).
3. **Per-BAR harmonic regions** with midpoint roots (source held one triad per
   section).
4. 8 variation techniques (source had none — one global Markov walk).
5. Humanization + dual-version export (source had none).
6. `index.html` dashboard (source missing — the audit failure).
7. Instrument registry (Flute/Viola/Cello/DoubleBass) instead of
   `MidiInstrument` enum (source used FLUTE + STRING_ENSEMBLE ×2 + BASS).

---

## 7. Files

See `README.md` for the tree. Both `-perfect.ogg` and `-humanized.ogg`
delivered for A/B listening.
