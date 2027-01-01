# Rhythm Variation — Plan (2026-12-31)

Status: **P0 + P1 + P2 BUILT** (2027-01-01). Cron adoption = the open tail.

Built artifacts (P0+P1+P2):
- `workflows/rhythm_curve.py` — `bar_intensity` / `curve_for_section` /
  `subdivisions_per_bar` / `fill_pattern` / `subdivision_ladder` (P1, pure) +
  `swing_offbeat` / `swing_curve` / `polyrhythm_crossfade` (P2, pure).
- `CellContext.intensity` + `CellContext.swing` — opt-in `Callable[[int], float]`
  fields (None = flat legacy fill, byte-neutral).
- `cell_engine` lead/arp/rhythm fillers intensity-aware (P1: subdivision ramp +
  phrase-boundary snare fill + hat drop); `style_rhythm` swing fillers
  swing-curve-aware (P2: per-bar off-beat drift, byte-identical when unset).
- `workflows.variation` — `displace_accents` (P2 anticipation) + `drop_beat`
  (P2 silence-as-structure), both pitch-class-preserving + landmark-safe.
- `workflows.style_variation` — the two new ops registered (idiomatic:
  displace_accents→funk/groove, drop_beat→minimal/ambient) + `apply_variation_per_bar`
  (P2 per-BAR variation, seed `seed*1009+bar`).
- `realize_spine.realize(variation="*-per-bar")` — bar-scoped variation entry.
- `compose(..., intensity=None|"form"|call, swing=None|"form"|call)` — threads
  both arcs into the fill spine. Default None unchanged.

Verified (real numbers): flat lead = static 2-on/bar loop; `intensity="form"`
lead ramps 2→4→8→16 within sections, section-average onset density Intro 2.69 →
Verse 5.84 → Chorus 7.72 → Bridge 6.31 → Outro 2.69. 873 engine tests green,
both golden gates green.

## Problem

Rhythm is the one layer that does NOT vary through time. Pitch/harmony have a
full variation spine (harmonizer selection, per-section method routing, 11
transform ops). Rhythm is a **static loop per style**: `style_rhythm.py` fills
the same bar pattern every bar of every section. The result is audible
monotony — the groove never breathes.

## Current inventory (what already ships — do not re-build)

| Piece | What it does | Rhythm-relevant |
|---|---|---|
| `workflows/style_rhythm.py` | 14 style groove recipes (`RHYTHM_BY_STYLE`) | static per-style loop, NO time evolution |
| `workflows/variation.py` | 11 structural transforms | `displace`/`rotate`/`augment`/`diminish`/`density_scale`/`permute` touch time, but post-hoc over a WHOLE cell |
| `workflows/style_variation.py` | resolver: style+method affinity → 1 op/section | picks ONE op per section, no intensity arc |
| `workflows/form_controller.py` | `FormPlanController`: tension → `density_rate`/`pitch_dispersion`/`humanization_drift` | **ORPHANED** — referenced only by `examples/` + one bespoke pop project; NOT wired into `cell_engine`/`realize_spine`/`compose()` |
| `transformers/humanize.py` | timing/velocity micro-jitter | micro only, not rhythmic STRUCTURE |

`CellContext` already carries `density: float` + `density_budget: float`
(`cell_engine.py:64,74`) but the fillers read `ctx.density` only as a static
note-probability gate, never as a time-varying curve.

## The three gaps

1. **Static loop** — same groove every bar. No fill, no drop, no build.
2. **Post-hoc** — variation ops re-arrange already-realized events; they cannot
   ADD material (fills, ghost notes, subdivision change). Thinning ≠ evolving.
3. **No intensity arc** — `form_controller` already computes a tension→density
   curve, but nothing consumes it in the production path.

## Design principle

Rhythm variation must live at the **generation layer, driven by a per-bar
intensity value**, not as a post-hoc event transform. One scalar `intensity ∈
[0,1]` per bar (from a per-section tension curve) should drive:
subdivision depth, accent density, fill/drop decisions, and velocity envelope.
The existing transforms (`displace`/`rotate`/`diminish`) stay for
phrase-structure variation, but they are NOT the primary rhythm-evolution
mechanism.

Load-bearing constraint (unchanged): zero-drift terminal landmark + zero
untagged out-of-scale + drums beat-aligned (`EuclideanCore` downbeat pitfall).

## Tiers

### P0 — Wire intensity→rhythm-density into the fill spine

**Smallest blast radius, biggest audible win.** Reuse `form_controller`'s math,
don't orphan it.

- Give `CellContext` a per-bar intensity: derive from a `HarmonyPlan`-adjacent
  per-section tension curve (`get_tension_for_bar(section, bar)` already
  exists). Intro sparse → Verse 8th → Chorus 16th → Outro dropout.
- Fillers accept `intensity` and scale subdivision: `intensity` 0→half/quarter,
  0.5→8th, 1.0→16th, plus accent-count ramp.
- `realize_spine.realize` / `cell_engine.fill_cell` thread the bar value.
- Byte-neutral default: `compose()` without an explicit form/intensity plan
  keeps `density` flat → golden hashes green.
- Verify: onset-density-per-bar histogram shows a ramp (not a flat line);
  per-bar 16th count rises monotonic Intro→Chorus.

### P1 — Bar-level evolution: fills, drops, subdivision ladder

Rhythm must *change shape* within a section, not just density-scaled.

- **Subdivision ladder**: a voice walks half→quarter→8th→16th across a phrase
  (build), then drops back (release) — the "breathe" the user wants.
- **Fill on phrase boundary**: last bar of a 4/8-bar phrase gets a seeded fill
  (snare roll / tom via a small fill vocabulary), NOT a density-scale of the
  same loop.
- **Drop**: bar 1 of a section can be drums+bass only (textural contrast).
- New module `workflows/rhythm_curve.py` (pure, stdlib): `bar_intensity(form,
  section, bar)` + `fill_pattern(seed, intensity)` + `subdivision_ladder()`.
- Fills are ADDED material → they need their own grid-aligned, zero-drift-safe
  generator (reuse `_unit_from_events`).

### P2 — Rhythm-native transform ops + phrase-structure variation

- **Swing-amount curve**: swing fraction drifts (straight → swung → straight), a
  per-bar curve not a fixed `SWING` constant (currently hardcoded 320).
- **Polyrhythm cross-fade**: cross-fade between two Euclidean subdivisions (e.g.
  3-against-4) across a section — the "hybridize chaotic/physical systems" the
  user likes.
- **Accent displacement/drop**: displace a voice's accent grid by one slot for a
  bar (anticipation), or drop a beat (silence as structure).
- Per-BAR transform application (today `style_variation` picks ONE op per
  SECTION). Allow a bar-scoped variation spec so different bars of the same
  section vary differently.

## Verification (all tiers)

1. Per-bar onset-density histogram → ramp/curve visible, not flat.
2. Zero-drift holds (`validate()` True, all tracks equal length).
3. Pitched voices 0 untagged out-of-scale (drums beat-aligned, `onset % grid == 0`).
4. Golden-hash gates green on the flat-density default path.
5. Dual-version render (`-perfect` / `-humanized`) so the evolution is audible,
   not just asserted by file size.

## Out of scope (already handled elsewhere)

- Rhythm METHOD diversity (Euclidean/Schillinger/isorhythm) — covered by
  `GENERATION_DIVERSITY_PLAN.md` + `PARADIGM_BY_METHOD`.
- Micro humanization — covered by `transformers/humanize.py`.