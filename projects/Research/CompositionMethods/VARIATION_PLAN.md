# Method/Style-Dependent Variation — Plan + Implementation (2026-12-12)

Status: **BUILT & WIRED** (P0/P1/P2). Cron auto-adopts via the shared realization spine.

## Problem

The workflow already had variation in three forms, but the *transform* layer was
orphaned:

| Layer | State before |
|---|---|
| Design-time axes (11 in `COMPOSITION_DESIGN_SPACE.md`) | partly method/style-aware |
| Runtime transform ops (`workflows/variation.py`: invert/retrograde/transpose/density_scale/displace) | **not method/style-aware, NOT wired** — referenced only by 1 test + 1 bespoke project |
| Counter transform (`harmony_writer._counter_transform`) | hand-rolled contour inversion (duplicate logic) |

`realize_spine.realize()` literally said `vary (no-op here; workflows.variation
plugs in at P2)` — it never got plugged in.

## Design decision

Variation = a **structural/micro transform applied to a cell AFTER
snap→harmonize→grid-lock and BEFORE the zero-drift landmark**, resolved from two
declarative affinity tables (style + method paradigm), deterministic per seed.

**Audit-safety constraint (load-bearing):** the tiered pitch discipline demands
`0 untagged out-of-scale` on every pitched voice. So **auto-resolution uses ONLY
pitch-class-preserving ops** — octave shift (`transpose` +12, `octave_displace`)
and time-only transforms (`displace`/`rotate`/`retrograde`/`permute`/`augment`/
`diminish`/`density_scale`), all of which preserve pitch class. Pitch-class-
*changing* transforms (`invert`, `diatonic_invert`) are **explicit-only**: they
target the counter role (audited in-key, `chord_pcs_by_bar=None`) and chromatic/
atonal contexts, and MUST NOT be auto-applied to in-chord voices.

Because auto-variation preserves pitch class, the **in-scale invariant is
guaranteed post-variation** (verified: 0 untagged across all 14 styles × 6 seeds).
The strong-beat *in-chord* check is a property of the snap stage; time-only
variation re-times notes across beats, so varied voices are audited in-scale-only
(same contract as `counterline`).

## What was built

### P0 — wire ops into the spine, method/style aware
- `workflows/style_variation.py` — the resolver:
  - `VARIATION_BY_STYLE` (14 styles) + `VARIATION_BY_PARADIGM` (stochastic/rules/nature/ai)
  - `PARADIGM_BY_METHOD` (the 9 code-implemented methods)
  - `resolve_variation(style, method_id, seed, n)` → dedup'd `(op, params)` specs
  - `apply_variation(events, spec, ...)` → dispatch (landmark-safe)
- `realize_spine.realize(..., variation=None, method_id=None, variation_seed=None)`
  — the "vary" stage, filled. Default `None` = byte-neutral (golden hashes green).
- `compose(..., variation=...)` threaded through `_fill_method_cell` + `_role_events`;
  per-section seed (`seed * 1009 + section_idx`) so each section varies differently.

### P1 — more ops
- `variation.py` gained: `diatonic_invert`, `augment`, `diminish`, `rotate`,
  `permute`, `octave_displace` (5 → 11 ops). All pure, deterministic,
  landmark-preserving. Fixed a latent `density_scale` division-by-zero on `keep==1`.

### P2 — dedup + cron adoption
- `harmony_writer._counter_transform` now delegates inversion to the shared
  `variation.invert_snap(pitch, axis, scale_pcs, lo, hi)` (single source of truth).
- **Cron auto-adopts**: the composition cron's prompt now routes spec-only method
  realization through `realize_spine.realize(variation="style", method_id=...)`
  instead of hand-rolling snap/vary. Any future engine change to the spine flows
  to the cron automatically — the "cron always follows workflow" invariant.

## Verification

- `tests/test_variation_dependent.py` — 14 tests (new ops, resolver determinism,
  unknown-style fallback, realize wiring, byte-neutrality of `variation=None`).
- Full engine suite: **809 passed, 1 skipped** (pre-existing `pedalboard` collection
  errors in `projects/Styles/Electronic` are unrelated).
- Golden-hash gates stay green: `compose(style="pop", method="ABS-002", seed=7)`
  byte-identical with `variation=None` (default path untouched).
- End-to-end: `compose(variation="style", section_methods=...)` → zero-drift holds
  (all tracks 53760), pitched voices 0 untagged / 0 strong violations.

## How the cron follows the workflow (the invariance)

The cron is agent-driven and writes bespoke `compose.py` each night. Its **raw
generation** stays method-specific (spec-only methods have no registry code), but
its **realization** (snap → harmonize → grid-lock → vary → audit) now routes
through the shared `realize_spine.realize()`. The prompt instructs the agent to
feed raw method output (`RawNote` pitch_index/onset) through `realize(..., variation="style")`
and to audit the varied voices in-scale-only. Because that spine is the single
realization path, the variation layer is adopted by every future cron run with no
per-night re-implementation.
