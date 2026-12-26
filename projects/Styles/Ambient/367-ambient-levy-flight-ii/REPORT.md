# 367 — Ambient Lévy Flight II (extended rework of 299)

## Summary

| Field | Value |
|---|---|
| Project | 367-ambient-levy-flight-ii |
| Rework of | 299-ambient-levy-flight (audit: **ALL pass** → extension mode) |
| Style | Ambient |
| Method | 053 Lévy Flight Composition (LFC) |
| Paradigm | Stochastic |
| Layer | concrete |
| Key | A natural minor `{0,2,4,5,7,9,11}` |
| Tempo | 72 BPM, 4/4 |
| Form | through-composed **S1…S8** (8 × 4 = **32 bars**, ~107 s + tail) |
| Seed | 20261226 · humanize 263394… · variation seed 141838345 |

## What changed vs 299

| Axis | 299 | 367 |
|---|---|---|
| Sections | 6 | **8** |
| Bars | 24 (~80 s) | **32** (~107 s) |
| Lead variation | α-schedule only | **α-schedule × per-section engine variation op** |
| Arp / drum density | 2 levels | **3 levels (sparse / med / dense)** |

## Per-section variation (the "more variation" move)

Each section applies one engine variation op (`workflows.variation`) to the
grid-locked Lévy lead, then re-grid-locks + tiered-snaps — so all 8 sections
read as distinct characters while every voice stays in-key and grid-clean:

| Section | α | Variation op | Character |
|---|---|---|---|
| S1 | 1.3 | base | heavy tail, register-shatter |
| S2 | 1.5 | transpose −12 | sub-octave dream state |
| S3 | 1.8 | retrograde | time mirror |
| S4 | 1.4 | octave_displace | register scatter (climax) |
| S5 | 2.0 | density_scale 0.5 | sparse breath |
| S6 | 1.6 | diatonic_invert | contour flip (key-safe) |
| S7 | 1.9 | displace +⅛ | syncopation pulse |
| S8 | 2.5 | base | settle toward tonic |

## Harmony — identity preserved

`i – VI – III – VII` (Am – F – C – G), the minor-aeolian dark-ambient flavour of
the source. Per-bar roots: Am=A2(45), F=F2(41), C=C2(36), G=G2(43).

**Harmoniser**: `select_harmonizer("053", rng)` drew **`abstract`**
(compose order `harmony-first`, `voice_harmonizer` → `AbstractHarmonizer`). The
harmonic *content* keeps the source's minor-aeolian cycle for identity
continuity rather than re-deriving an abstract plan.

**Generative signature** (self-described; method 053 is spec-only in the
registry): *Pareto heavy-tailed pitch walk — clusters of conjunct steps +
rare register flights; tail index α is the macro-form dial.*

## Voices (instrument registry)

| Voice | Instrument | Program | Ch | Role |
|---|---|---|---|---|
| Lead | Flute | 73 | 0 | Lévy contour (variation + tiered snap) |
| Pad | Warm Pad | 89 | 1 | sustained root-triad |
| Bass | Synth Bass 1 | 38 | 2 | root / fifth |
| Arp | Vibraphone | 11 | 3 | sparse 8th arpeggio (3 density levels) |
| Drums | Drum Kit | — | 9 | soft kick + offbeat tick (3 density levels) |

## Two-phase architecture

- **Phase 1** (`-phase1.mid`): single-voice raw Lévy walk, 256 note-ons,
  **251 off the 16th grid** — deliberately unquantized chromatic contour.
- **Phase 2** (`-perfect.mid` + `-humanized.mid`): grid-lock → per-section
  variation → re-lock → tiered snap (strong→chord tone, weak→A-minor scale
  tone) → texture → zero-drift landmark → `validate()` → `export_dual`.

## Harmony audit (`audit_voice`, tiered)

| Voice | total | strong_ok | weak_in_scale | untagged_out | non_resolving | strong_viol |
|---|---|---|---|---|---|---|
| Lead | 230 | 57 | 173 | 0 | 0 | 0 |
| Pad | 192 | 192 | 0 | 0 | 0 | 0 |
| Bass | 64 | 64 | 0 | 0 | 0 | 0 |
| Arp | 120 | 64 | 56 | 0 | 0 | 0 |

All PASS — **0/0/0** across every voice.

## Grid audit (perfect render)

Every pitched voice: **0 off-grid** on both 16th (120) and 8th (240).

## Readback (mido, read-only)

- zero-drift: 5 voice tracks all **61440 ticks**.
- **perfect = 0 off-grid / 714 note-ons**; **humanized = 583 off-grid** (> 0 →
  humanizer ran).

## Rendering + mastering (all three artifacts)

FluidSynth (FluidR3_GM, `-R no -C no`) → WAV → `master()` → Opus OGG.
Target = `target_for_style("ambient")` = **−18 LUFS**, ceiling −1 dBTP.

| Artifact | LUFS | true peak | silence |
|---|---|---|---|
| perfect | −18.00 | −2.30 dB | 3.82% |
| humanized | −18.00 | −2.57 dB | 3.85% |
| phase1 | −18.02 | −1.00 dB | 7.17% |

## Verification (real numbers)

1. All MIDI/WAV/OGG sizes > 40 B ✓ (e.g. perfect.mid 6150 B, perfect.ogg 785 KB)
2. Zero-drift: 5 voice tracks = 61440 ticks ✓
3. Off-grid: perfect = 0, humanized = 583 (> 0, jitter ran) ✓
4. Tiered harmony: 0/0/0 all voices ✓
5. Silence: 3.8% / 3.8% / 7.2% (all < 30%) ✓
6. LUFS ≈ −18 target, true peak ≤ −1 dBTP ✓
