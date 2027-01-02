# Multi-Method Variation Plan — layered + per-section method routing

> **For Hermes:** implement task-by-task; gate each tier on the golden hashes +
> `tests/test_generation_diversity.py` before moving on. Do NOT hand-roll fill
> loops — route through `compose()`/`compose_nightly()`.

**Goal:** End "one method per piece" so a single nightly composition varies its
generative method *across sections* (P0) and *across abstract/concrete layers*
(P1), and widen the actual audible method pool so "random method" stops meaning
"random chord-tone walk" (P2).

**Architecture:** Three tiers. P0 = per-section concrete-method routing (the
machinery already exists — `compose(section_methods=…)` reads section-scoped
method IDs at `musicom_workflow.py:860`; only `compose_nightly` hardcodes a
uniform map at line 1116). P1 = layered routing via `selector.select_chain()`
(abstract method drives harmony, concrete realizes per section, absolute = the
existing `produce()` step). P2 = promote distinct spec-only methods to adapters
so the family pool is wider than "walk vs non-walk".

**Tech Stack:** musicom engine (`workflows/`), `selector.py`, `method_adapters.py`,
`harmony_method.py`. Stdlib `random` only for method picking (deterministic per
seed). Env: `$MUSICOM_PYTHON`, repo `/opt/data/repos/musicom`.

---

## Context — the review that motivates this plan (verified numbers)

- Registry: **11 concrete adapters** (`method_adapters.ADAPTERS`) collapse to
  **~4–5 audible families**. `010` literally aliases `_MarkovMethod` (same
  class as `002`). Six of 11 — `001/002/003/010/023/079` — are near-identical
  chord-tone walks @ 8th grid, vel 74–100.
- `methods_db.md` holds ~100+ prose methods; **~250 are spec-only** (no code,
  `get_generator()` raises). "Random method from db" is filtered by the registry
  to the 11, so it's *not* random over the library.
- The nightly cron (`daily-algorithmic-composition-production`,
  `8f1a31d006c8`) picks "random from `methods_db.md`", ~6/7 nights a *concrete*
  method (the 11) and ~1/7 spec-only. Half those concrete picks land in the walk
  family → the "Markov is used often" observation is structural over-representation,
  not a seed artifact.
- `compose()` **already** supports per-section routing via `section_methods`
  (`SECTION_METHODS["pop"]` exists). `compose_nightly()` ignores it and builds
  `{sname: method for sname}` (uniform). That line is the whole P0 bug.

Related prior art (do not duplicate): `GENERATION_DIVERSITY_PLAN.md` (widen the
*pool* — promote methods), `RHYTHM_VARIATION_PLAN.md` (time-axis intensity/swing).
This plan is the *multi-method-per-piece* complement.

---

## P0 — per-section method routing (diversity WITHIN one piece)

### Task 0.1: family-aware per-section method picker

**Objective:** pure helper that maps N section names to N method IDs, each from
a *different* family than its neighbours, seeded-deterministic.

**Files:**
- Create: `workflows/method_picker.py`
- Test: `tests/test_method_picker.py`

**Step 1 — write failing test**

```python
# tests/test_method_picker.py
from workflows.method_picker import pick_section_methods
from workflows.selector import family_of

SECTION_ARC_HINT = {"Intro": "sparse", "Verse": "walk", "Chorus": "lift",
                    "Bridge": "rhythm", "Outro": "resolve"}

def test_pick_section_methods_distinct_neighbours():
    sm = pick_section_methods(["Intro", "Verse", "Chorus", "Bridge", "Outro"],
                              style="pop", seed=7)
    assert set(sm) == {"Intro", "Verse", "Chorus", "Bridge", "Outro"}
    names = ["Intro", "Verse", "Chorus", "Bridge", "Outro"]
    for a, b in zip(names, names[1:]):
        assert family_of(sm[a]) != family_of(sm[b]), (a, b, sm[a], sm[b])

def test_pick_section_methods_deterministic():
    a = pick_section_methods(["Intro", "Verse", "Chorus"], style="pop", seed=3)
    b = pick_section_methods(["Intro", "Verse", "Chorus"], style="pop", seed=3)
    assert a == b

def test_pick_section_methods_all_registry():
    from workflows.method_contract import registry_method
    sm = pick_section_methods(["Intro", "Verse", "Chorus", "Bridge", "Outro"],
                              style="pop", seed=11)
    for mid in sm.values():
        registry_method(mid)  # must NOT raise KeyError/NotImplementedError
```

Run: `$MUSICOM_PYTHON -m pytest tests/test_method_picker.py -q` → FAIL (no module).

**Step 2 — implement** `workflows/method_picker.py`:

```python
"""Family-diverse per-section method assignment (deterministic per seed).

Concretely picks, for each section name, a concrete (registry-adapter) method
whose `selector.family_of` differs from the adjacent section's, preferring a
paradigm hinted by the section archetype. Pure stdlib; no engine import cycle
(import selector lazily / at top level — selector is dependency-light).
"""
from __future__ import annotations
import random
from typing import Dict, List, Optional

from workflows.selector import family_of, select_for_cron

# section archetype -> preferred paradigm hint (family names from selector.METHOD_FAMILY)
ARCHETYPE_HINT = {
    "intro": "corridor",    # sparse tendency / nature
    "verse": "walk",        # chord-tone walk (Markov/Perlin)
    "chorus": "smooth",     # lift: Perlin / arp
    "bridge": "rhythm",     # rhythm-deterministic (Schillinger/Euclidean)
    "outro": "walk",        # resolve back
    "head": "walk",
    "solo": "smooth",
    "loop": "walk",
}

_CONCRETE_METHODS = ["001", "002", "003", "010", "012", "018",
                     "023", "037", "040", "043", "079"]

def pick_section_methods(section_names: List[str], style: str = "pop",
                         seed: int = 0,
                         methods: Optional[List[str]] = None) -> Dict[str, str]:
    rng = random.Random(seed * 1009 + len(section_names))
    pool = methods or _CONCRETE_METHODS
    # group pool by family, drop the walk-cluster dominance by capping family size
    by_family: Dict[str, List[str]] = {}
    for mid in pool:
        by_family.setdefault(family_of(mid), []).append(mid)
    # families sorted stably so seed is the only nondeterminism
    fams = sorted(by_family)

    out: Dict[str, str] = {}
    for i, sname in enumerate(section_names):
        hint = ARCHETYPE_HINT.get(sname.lower(), "walk")
        # choose from a family that (a) matches the hint if any exists, (b)
        # differs from the previous section's family when possible.
        prev_fam = family_of(out[section_names[i - 1]]) if i else None
        candidates = [m for m in pool
                      if family_of(m) != prev_fam]
        if not candidates:
            candidates = list(pool)
        # hint preference: stable order, seeded tie-break
        hinted = [m for m in candidates
                  if family_of(m).lower().startswith(hint[:3])] or candidates
        out[sname] = rng.choice(hinted)
    return out
```

> **Note for implementer:** confirm the actual `ARCHETYPE_HINT` family tokens
> against `selector.METHOD_FAMILY` values (`/opt/data/repos/musicom/workflows/
> selector.py:245`) — the tokens above are placeholders; use the real family
> strings so `family_of(m).startswith(...)` matches. If families are by-method-ID
> not by-name, derive the hint mapping from `METHOD_SIGNATURE` instead. Do NOT
> invent tokens that don't match; a no-match falls back to `candidates`, which is
> still family-distinct (the actual invariant under test).

**Step 3 — run tests** → PASS.

**Step 4 — commit:** `git add workflows/method_picker.py tests/test_method_picker.py && git commit -m "feat(picker): family-diverse per-section method assignment"`

### Task 0.2: wire picker into `compose_nightly`

**Objective:** when the caller passes `method=None` (or a *spec-only* method),
`compose_nightly` assigns a diverse per-section map; passing a single concrete
`method` keeps the uniform map (byte-neutral / backward-compat).

**Files:**
- Modify: `workflows/musicom_workflow.py` (`compose_nightly`, lines 1061–1124)
- Test: `tests/test_compose_nightly_sections.py`

**Step 1 — failing test**

```python
# tests/test_compose_nightly_sections.py
from workflows.musicom_workflow import compose_nightly
from workflows.selector import family_of
import mido  # READING ONLY (analysis)

def test_compose_nightly_sections_use_distinct_methods(tmp_path):
    r = compose_nightly(style="pop", form="intro-verse-chorus-bridge-outro",
                        sections=["Intro", "Verse", "Chorus", "Bridge", "Outro"],
                        seed=5, out_dir=tmp_path, humanize=False)
    # provenance must record a per-section map with >1 distinct method
    prov = tmp_path / "provenance.json"
    import json
    data = json.loads(prov.read_text())
    ids = set(data.get("section_methods", {}).values())
    assert len(ids) >= 2, ids

def test_compose_nightly_single_method_uniform(tmp_path):
    # concrete method -> uniform map stays (backward-compat)
    from workflows.musicom_workflow import compose_nightly
    r = compose_nightly(style="pop", method="002", form="intro-verse-chorus-bridge-outro",
                        sections=["Intro", "Verse", "Chorus", "Bridge", "Outro"],
                        seed=5, out_dir=tmp_path, humanize=False)
    import json
    data = json.loads((tmp_path / "provenance.json").read_text())
    assert set(data.get("section_methods", {}).values()) == {"002"}
```

Run: → FAIL (provenance has no `section_methods`, or it's uniform).

**Step 2 — implement**: in `compose_nightly`, replace line 1116:

```python
    # OLD: section_methods = {sname: method for sname in section_names}
    if method is None:
        from workflows.method_picker import pick_section_methods
        section_methods = pick_section_methods(section_names, style=style, seed=seed)
    else:
        section_methods = {sname: method for sname in section_names}
```

and thread `section_methods` into `compose()` (already passed) AND into the
provenance write (add a `section_methods` field to the provenance dict written
by `compose_nightly`; if `write_provenance` lacks this key, extend it or attach
via `extra=...` if supported — verify the actual `write_provenance` signature
before editing).

**Step 3 — run** both tests → PASS.

**Step 4 — golden gates** (mandatory, no silent rewire):
`$MUSICOM_PYTHON -m pytest tests/test_harness_golden.py tests/test_realize_bridge.py tests/test_generation_diversity.py -q`
Expected: all green — the `method=None` change must NOT move `ABS_GOLDEN_SHA256`
(the ABS path is only hit when `method` starts with `ABS-`; `method=None` now
defaults to per-section concrete which is a NEW path, so confirm the golden test
still pins only its own explicit `method=` call, not a bare default).

**Step 5 — commit** with message `feat(compose_nightly): family-diverse per-section method routing (P0)`.

### Task 0.3: point the cron selection at the picker (kill raw-DB random)

**Objective:** the nightly cron stops "random from methods_db.md" (prose, ~250
spec-only) and instead asks the engine for a real per-section set.

**Files:**
- Modify: `/opt/data/cron/jobs.json` (`daily-algorithmic-composition-production` prompt)
- Modify (same): `nightly-composition-rework-extension` prompt

**Step 1 — edit the prompt** (back up first: `cp jobs.json jobs.json.bak-multimethod`).
Replace the "Method" selection bullet with:

```
2. **Methods (per-section)**: pass `method=None` to `compose_nightly` and let the
   engine pick a family-diverse per-section set (P0). ~1 night of 7, hand-pick a
   spec-only `method` + `raw_fn` as today (preserve the prose→code realization path).
```

Use the in-place `jobs.json` edit recipe from `musicom-composition-workflow` →
"Editing a cron job's prompt in place" (`count(old)==1` assertion, re-`json.load`,
confirm old text gone). Match entries by `name`, not `id`.

**Step 2 — verify**: `cronjob list` still shows both jobs scheduled; repo diff
clean except the prompt edit.

**Step 3 — commit** the jobs.json change (or note it lives outside the repo —
confirm which; `/opt/data/cron/jobs.json` is NOT under the musicom repo, so
record it in the delivery summary instead of a repo commit).

**P0 acceptance:** one nightly run produces 5 sections with ≥3 distinct method
families, provenance lists the per-section map, zero-drift + harmony audits pass,
golden hashes green. *Verify by running `compose_nightly` once interactively with
real numbers (provenance `section_methods` lengths + `family_of` per section),
not by reading the diff.*

---

## P1 — layered routing (abstract → concrete → absolute)

### Task 1.1: `select_chain` as the nightly harmony driver

**Objective:** the *abstract* layer (ABS-* and the harmonizer) chooses the
progression through `select_chain`, decoupled from the concrete per-section
method, instead of `compose()` guessing `ABS-*` from a single `method` string.

**Files:**
- Modify: `workflows/musicom_workflow.py` (the ABS branch around line 745)
- Reference: `selector.select_chain(profile, per_layer=2)` (returns
  `{"abstract": [Selection...], "concrete": [...], "absolute": [...]}`)

**Step 1 — design check (no code):** confirm `select_chain` resolves the abstract
layer to `ABS-002` (subset walk) and that `compose()`'s `_is_abs` branch can be
driven off the *layered* result rather than the single `method` arg. The concrete
per-section map (P0) must stay the realization source; the abstract method only
supplies `harmony_plan`/`chord_tones_by_section`.

**Step 2 — implement**: add `compose_nightly(layers=None)` where
`layers=None` (default) keeps current behaviour; `layers=("abstract","concrete")`
pulls the abstract method via `select_chain` and threads its progression into
`harmonizer=plan_from_method(abstract_id, ...)`.

**Step 3 — tests**: assert that with `layers=("abstract","concrete")`, the
provenance records both an `abstract_method` and distinct concrete `section_methods`,
and ABS-00x never collides with the concrete family of a section.

**Step 4 — golden gates** green (default `layers=None` byte-neutral).

### Task 1.2: absolute layer = the existing `produce()` (no new work, just document)

The SP-* step is already a separate method chain (`produce(midi, method="SP-…")`).
Record in AGENTS/provenance that the nightly rework job must also *vary SP method*
across nights (it already can via `produce`); no code change — this closes the
"layered" loop by making sound production an explicitly varied third layer.

**Commit:** docs-only when done with P1.

---

## P2 — widen the audible family pool (root cause of "Markov-heavy")

### Task 2.1: de-alias `010`

`010 Hierarchical Diffusion` currently maps to `_MarkovMethod` (same class as
`002`), so the schema reports 11 adapters but ~10 distinct classes and 6 walk rows.

**Options (pick one, plan-first with Axel):**
- (a) give `010` a real diffusion-flavoured generation head in `method_adapters.py`
  (repeated refinement/annealing of a pitch walk), distinct from the 8th-grid walk; or
- (b) declare `010` a documented alias and stop counting it as a separate method in
  any diversity metric (`generative_signature`/`selector` family), so "11 methods"
  becomes honest "10 classes / ~5 families".

**Files:** `workflows/method_adapters.py` (and `selector.py::METHOD_SIGNATURE`).

**Step 1 — decision**, then implement the chosen branch. Test: `family_of("010")`
differs from `family_of("002")` under (a); or `generative_signature("010")` no
longer implies a distinct family under (b).

### Task 2.2: promote N distinct nature-led / spectral methods

**Objective:** end "family pool = walks + 2 rhythm + Perlin + 2 nature". Promote
spec-only methods whose output shape is *genuinely* not a chord-tone walk — prefer
`PolyMethod`/`generate_poly` (correlated multi-voice, field/interval carriers) so
they don't funnel into the 3-field `RawNote` walk.

Candidate shortlist (from `musicom-method-master-map`): `031` flocking, `030`
reaction-diffusion, `038` Kuramoto sync, `049` IFS, `053` Lévy flight, `025`
Xenakis sieve, `044` persistent homology.

**Files:** `generators/<new_module>.py`, `workflows/method_adapters.py`
(`ADAPTERS` + trait store), `workflows/paths.py` (`register_method`), skill index.

**Procedure:** follow `references/promote-spec-method.md` (5 steps: write generator
→ adapter implementing `PolyMethod` → register in all three stores → trait test →
golden gate). Reuse `generators/nature_sim.py` patterns (stdlib Lorenz/Rössler/FHN).
Rank-normalize skewed distributions; sample ACROSS trajectories (stride), not first-N.

**Step-by-step** (repeat per method, TDD each):
1. Failing test asserting `registry_method(id)` resolves + `generate_poly` emits a
   shape distinct from the walk family (unique pitch-class interval histogram).
2. Implement generator + adapter.
3. Register (SCALE + GENERATOR_REGISTRY + TRAITS + ADAPTERS) via `register_method`.
4. `tests/test_generation_diversity.py` green; full suite (`~840 tests`) green.
5. Commit per method.

**P2 acceptance:** `generative_signature` across the concrete registry now shows
≥7 distinct families; a fresh `select_for_cron(limit=5)` returns 5 methods from 5
*different* families; nightly pieces stop collapsing to walk-vs-nonwalk.

---

## Tests / validation (gate every tier here)

1. **Golden hashes** (byte-neutrality, never skip):
   `$MUSICOM_PYTHON -m pytest tests/test_harness_golden.py tests/test_realize_bridge.py -q`
2. **Diversity gates:** `tests/test_generation_diversity.py` (6 gates).
3. **Full suite:** `$MUSICOM_PYTHON -m pytest -q` (~840 tests as of 2027-01-01).
4. **Real-number probe** (not a diff read): run `compose_nightly(style=..., sections=..., seed=...)`
   interactively once per tier and print provenance `section_methods` + `family_of`
   per section, plus the zero-drift + `pitch_audit.audit_voice` results. Numbers in
   the delivery summary, never "should be fine".

## Risks / open questions

- **Provenance `write_provenance` may not accept an extra `section_methods` key** —
  verify its signature before Task 0.2's Step 2. If it rejects extras, extend it
  (small, backward-compatible) or record the map in REPORT.md only.
- **`ARCHETYPE_HINT` family tokens** are placeholders until checked against the real
  `METHOD_FAMILY` / `METHOD_SIGNATURE` values — a mismatched hint falls back to
  family-distinct (still correct invariant), but the *intersection* of hint+family
  must be enabled to get the intended section character.
- **Per-section method ≠ per-section `harmony_plan`.** P0 only varies the *generation*
  method per section, not the chord progression (still one `HarmonyPlan`/cycle).
  Varying harmony per section is P1's `select_chain`/harmonizer work. State this
  boundary in REPORT.md so "multi-method" isn't read as "multi-progression".
- **Spec-only path preservation:** the ~1/7 spec-only night (`raw_fn`) must keep
  working for `method=None` → the P0 picker only fires for *concrete* resolvable
  methods; a spec-only `method` still routes the `raw_fn`. Don't let the picker eat it.

## Files touched (summary)

- New: `workflows/method_picker.py`, `tests/test_method_picker.py`,
  `tests/test_compose_nightly_sections.py`
- Modify: `workflows/musicom_workflow.py`, `workflows/method_adapters.py`,
  `workflows/selector.py`, `generators/*` (P2), `/opt/data/cron/jobs.json` (both
  composition jobs), `musicom-method-master-map` skill index (P2 registration).
- Docs: `REPORT.md` per night; this plan + provenance extras.

## Git / remote ops

Plan is plan-only (no build yet). On approval + any tier build:
- `git pull --rebase` then `git push` BEFORE starting (per Axel's pre+post push rule),
  rebuild, `git add <tier files>`, commit per task, `git push` AFTER.
- jobs.json edits recorded in the delivery summary (the cron file lives outside the repo).
