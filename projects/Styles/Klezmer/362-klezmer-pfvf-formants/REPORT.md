# REPORT — 362-klezmer-pfvf-formants

Nightly autonomous composition · 2026-12-23

## Selection

| Field | Value |
|-------|-------|
| Project | 362 |
| Style | Klezmer |
| Method | 027 — Parallel Filterbank Vowel Formations (PFVF) |
| Layer | concrete |
| Paradigm | Rules-Based |
| Key | Em (E Phrygian dominant / Ahava Rabboh) |
| BPM | 121 |
| Form | loop4 |
| Bars | 4 |

## Generative Signature

> PFVF: 4 vowel formants (a/e/i/o) × 4-bar loop; filter-sweep melody (clarinet walks
> formant-degree clusters); "resonance" maps to note density + velocity; formant
> frequency regions map to pitch clusters anchored on the Ahava Rabboh scale.

**Interpretation of Method 027 (abstract → concrete):** the method's "parallel resonant
filter banks with offset cutoffs and high resonance mimicking vocal formants" is realised
as four vowel states, each a pitch-cluster region (degree set) with a register and a
resonance coefficient. The "filter sweep" between vowels becomes the lead contour; the
"high-resonance" vowels (i, a) get denser/louder textures, low-resonance (o) sparser.
Formant bands → multi-band pitch regions across register (a/o low-mid, e/i mid-high).

## Harmoniser

- **Name:** method-embedded (formant-region chord regions)
- **Source:** method (PFVF formant degree clusters), NOT the fixed I–V–vi–IV template
- **Compose order:** harmony-first (chord regions fixed per bar, then lead sweep + texture)
- **Progression:** `i — ♭VI — ♭VII — i` = `Em — C — D — Em` (one chord per bar)

**Why this differs from last night:** last night was Schillinger rhythm interference
(018), a rhythm-only Rules-Based method over a tango rework. Tonight pivots to a
harmony-and-texture method (027) over Klezmer, using formant regions as the harmonic
identity rather than an external chord template — the "filterbank" is itself the
progression.

## Voices / Instruments (instrument registry — full KB, not 10-entry enum)

| Voice | Instrument | GM Program | Channel |
|-------|-----------|-----------|---------|
| lead | Clarinet | 71 | 0 |
| harmony | Accordion | 21 | 1 |
| bass | Acoustic Bass | 32 | 2 |
| rhythm | Violin | 40 | 3 |

## Two-Phase Architecture

- **Phase 1 (raw):** 90 raw events from PFVF vowel-formant mapping, float pitches with
  jitter, rhythm voice unquantized (off-grid by construction). Exported
  `-phase1.mid`, validated (zero-drift gate True).
- **Phase 2 (rules):** strong-beat (beats 1/3) snaps to chord tones; weak snaps to scale;
  all onsets quantized to 16th grid (120 ticks). Exported dual: `-perfect.mid` +
  `-humanized.mid`.

## Grid Audit (per voice, pre-humanization)

| Voice | perfect off-16th | humanized off-16th | phase1 off-16th |
|-------|-----------------|--------------------|------------------|
| lead | 0/34 | 34/34 | 0/34 |
| harmony | 0/18 | 17/18 | 0/18 |
| bass | 0/16 | 16/16 | 0/16 |
| rhythm | 0/22 | 21/22 | 22/22 |

- **perfect = 0 off-grid** (contract satisfied).
- **humanized > 0 off-grid** (humanizer demonstrably ran).
- phase1 rhythm is raw/unquantized by design.

## Harmony Audit (tiered)

- perfect: **0 / 90 out-of-scale**
- humanized: **0 / 90 out-of-scale**

All pitched notes are in-scale (E Phrygian dominant). No chromatic ornaments were
authored this pass (strong = chord-tone, weak = scale), so tagged/non-resolving/
strong-violation counts are trivially 0.

## Humanization

- Seed: `3620271` (base `SEED+1`), per-voice `seed*101+row`
- Style profile: Klezmer (organic-loose family)

| Voice | timing σ (ms) | vel σ | layback (ms) | mean |Δshift| (ticks) | max |Δshift| (ticks) | mean |Δvel| |
|-------|-------------|-------|-------------|------------|-------------|----------|
| lead | 6.0 | 8.0 | 4.0 | 4.74 | 15 | 6.21 |
| harmony | 4.0 | 6.0 | 2.0 | 3.28 | 10 | 4.28 |
| bass | 3.0 | 5.0 | 8.0 | 8.25 | 13 | 2.94 |
| rhythm | 5.0 | 7.0 | 2.0 | 3.14 | 7 | 5.27 |

Bass lays back most (mean shift 8.25 ticks, layback 8 ms) — idiomatic southern
accompaniment. Drums absent (no percussion voice this pass); lead is loosest in timing σ.

## Zero-Drift

Engine `validate()` passed on **all three** exports (phase1, perfect, humanized).
Note-track end audit: every pitched track terminates at 7680 ticks (the tempo track
legitimately ends at 0 — excluded). No drift.

## Render / Master

- SoundFont: FluidR3_GM.sf2 (via `discover_soundfont()`)
- Target: **−14.0 LUFS** (Klezmer → unknown-style fallback −14)

| Version | Integrated LUFS | True Peak (dBTP) | Silence ratio | RMS |
|---------|----------------|------------------|---------------|-----|
| phase1 | −14.0 | −2.9 | 0.215 | 0.133 |
| perfect | −14.0 | −3.57 | 0.215 | 0.132 |
| humanized | −14.0 | −3.1 | 0.215 | 0.134 |

Silence ≈ 21.5% is the ~2.2 s render tail after the 7.9 s musical content (no mid-track
gaps; per-bar note activity is full). True peaks all ≤ −1 dBTP (ceiling respected; the
quiet true peaks are correct — they sit below the ceiling and `true_peak_limit` only
pulls peaks down, never pushes quiet material up).

## Files

| Artifact | Path | Size |
|----------|------|------|
| phase1 MIDI | `MIDI/362-...-phase1.mid` | — |
| perfect MIDI | `MIDI/362-...-perfect.mid` | — |
| humanized MIDI | `MIDI/362-...-humanized.mid` | — |
| phase1 OGG | `Audio/362-...-phase1.ogg` | 79683 B |
| perfect OGG | `Audio/362-...-perfect.ogg` | 80825 B |
| humanized OGG | `Audio/362-...-humanized.ogg` | 81634 B |
| WAV × 3 | `Audio/*.wav` | 1781548 B each |

Plus `provenance.json` (root), per-artifact `.mid.provenance.json` sidecars,
`Analysis/grid_visualization.txt`, `Analysis/summary.json`, `Analysis/render_stats.json`.

## Fixes Applied This Run

- Rewrote pitch mapping to clean scale-degree → MIDI (fixed formant-PC vs
  scale-degree conflation in first draft).
- Corrected humanization to use `export_dual` (earlier draft treated
  `humanize_composer`'s dict return as a composer).
- Excluded tempo track (ends at 0) from zero-drift readback noise.

## Verdict

All contracts pass: two-phase export, perfect 0 off-grid, humanized >0 off-grid,
0 out-of-scale, engine zero-drift gate True, mastered to −14 LUFS. Method diversity
satisfied (027 vs 018 last night); harmony sourced from the method, not the template.
