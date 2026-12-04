# Composition Sequence & Harmonization-Voicing Plan — method-driven element order

Design reference. Non-executive until approved. **P0 + P1 BUILT 2026-12-04.**

## Status

- **P0 BUILT.** `voice()` is wired live: `compose(harmonizer=…)` fills the
  harmony/pad voice from the harmoniser's `voice()` (not the static `_fill_pad`).
  `AbstractHarmonizer.voice()` is now a register-spread subset block (was a
  delegate to the functional pad). Four harmonisers → four distinct textures
  (verified: functional 84 pad notes close-triadic, abstract 84 register-spread,
  satb 168 four-part, chordarp 1414 chord+arp). Default path byte-neutral
  (golden hashes unchanged; suite 801 passed, 1 skipped).
- **P1 BUILT.** `compose_order` (harmony-first / lead-first) on the harmoniser;
  `compose_order_for()` / `voice_harmonizer()` in `workflows/harmony_method.py`;
  `compose()` generates elements in the declared order and threads the lead to
  SATB's `voice(lead=…)`. SATB = lead-first, the rest = harmony-first.
- **Refinement vs plan §2:** `plan()` delegation was NOT removed — SATB/ChordArp
  still fall back to the functional template *plan*. That is fine: their
  differentiation now lives in `voice()` (the texture), and SATB's real harmony
  is melody-derived (`HarmonyWriter.choose_chords`), so an independent `plan()`
  would be redundant. The "one standard pattern" was a *voicing* collapse, not a
  *plan* collapse.
- **P2 (cron adoption) NOT built** — deferred.

---

## Root question

Two symptoms, one underlying gap:

1. **"Harmonization always falls back to one standard pattern."** The 2026-11-23
   harmonization change (P0/P1/P2) was supposed to make harmony variable the way
   lead voices already are. It did not. Selecting a different harmoniser changes
   the *chord progression* (and even then, often trivially), but the **harmony
   texture is always the same sustained pad**.
2. **"The method should determine the sequence of composition of lead,
   harmonization and other elements."** Today element order is hard-wired to
   matrix voice position (0=lead, 1=harmony/pad, 2=bass, 3=arp, 4=rhythm), not a
   property of the method. A melody-derived harmoniser (SATB) nominally needs the
   lead *first*; a progression-derived one (functional/abstract/chord-arp) needs
   the harmony *first* — but nothing encodes or honours that ordering.

---

## 0. Diagnosis (evidence, not assertion)

### 0.1 `HarmonizationMethod.voice()` is dead code — the core bug

The concrete voicing methods (`FunctionalHarmonizer.voice`,
`SATBHarmonizer.voice`, `ChordArpHarmonizer.voice`, `AbstractHarmonizer.voice`,
in `workflows/harmony_method.py`) are **never called by any composition path**.

`grep -rn '\.voice(' --include='*.py'` across the repo returns only:
- `AbstractHarmonizer.voice()` → `FunctionalHarmonizer().voice()` (internal
  delegation that *itself* produces the plain pad),
- three asserts in `tests/test_harmony_method.py`,
- the design doc.

`compose()` (`workflows/musicom_workflow.py:556`) calls `harmonizer_plan(...)`
(→ `plan()`) to get a per-bar `HarmonyPlan`, then fills the harmony/pad voice via
`cell.fill_cell()` → `style_fillers()` → `_fill_pad` (sustained 3-tone block,
`cell_engine.py:139`). Bespoke cron scripts (322/323/324/325) do the same:
`select_harmonizer()` + `harmonizer_plan()` → hand-rolled `chord_tones(bar)` pad.

**Consequence:** the harmoniser's `voice()` — the entire point of having SATB
vs chord-arp vs abstract as *different* textures — never runs. Harmony is always
a static pad. That is "one standard pattern."

### 0.2 Three of four `plan()` methods collapse to `FunctionalHarmonizer.plan`

- `SATBHarmonizer.plan()` → `return FunctionalHarmonizer().plan(...)` (I–V–vi–IV)
- `ChordArpHarmonizer.plan()` → `return FunctionalHarmonizer().plan(...)` (I–V–vi–IV)
- `AbstractHarmonizer.plan()` → the only one with its own logic (ABS-002 subset walk)
- `AbstractHarmonizer.voice()` → `return FunctionalHarmonizer().voice(...)` (same pad)

So selecting `"satb"` or `"chordarp"` yields **byte-identical progression to
`"functional"`**, and `"abstract"` yields a different progression but the *same*
pad voicing. Of four harmonisers, only two understandably different outputs
emerge, and their difference is progression-only, not texture.

### 0.3 Element sequence is position-hard-coded, not method-driven

`compose()` iterates `for vi, (vname, inst_name) in enumerate(voices)` and
`default_resolve_role(vi, ...)` returns a role **by matrix index**
(`ROLE_BY_POSITION = ("lead","pad","bass","arp","rhythm")`,
`cell_engine.py:89`), then fills each cell immediately. There is no dependency or
ordering model. The §2 "phase_semantics" table in HARMONIZATION_METHOD_PLAN.md
describes *where the harmony plan comes from* (the `source` flag) but says
nothing about *what is composed first*. `source="method"|"template"` is a
harmony-plan origin decision; it is not an element-ordering decision.

---

## 1. Two-part design

### Part A — make harmonization actually variable (finish the 11-23 change)

The fix is to *run* the harmoniser's `voice()` in the spine, and remove the
plan-collapse so each harmoniser differs in both progression and texture.

| harmoniser | plan (abstract) must be | voice (concrete) must be |
|---|---|---|
| `functional` | style progression (I–V–vi–IV default) | stately sustained pad (baseline, re-encoded) |
| `abstract` | ABS-002 subset walk under tension curve | **not** the functional pad — voice the walked subsets as a *voiced* block (register-spread, not 3×root-stack) |
| `satb` | melody-derived `choose_chords` (needs lead) | `HarmonyWriter` four-part voice-led SATB (already implemented, unused) |
| `chordarp` | its own macro progression (from `ChordDrivenArranger`'s macro set), not functional's | `ChordDrivenArranger` chord+arp track texture (already implemented, unused) |

Gate: default path (`compose()` with no `harmonizer` arg) stays byte-neutral,
pinned by `GOLDEN_SHA256` / `ABS_GOLDEN_SHA256`. The `voice()` wiring only
activates on the opt-in `harmonizer=` path.

### Part B — method-driven composition sequence (the new requirement)

Extend the method descriptor with an **element order** the engine honours. The
method declares *which element-family is established first*, and earlier output
feeds later elements as context (mirroring how `ctx.other_roles` already carries
sibling-role state).

Proposed `compose_order` values (new field, small enum):

- `"harmony-first"` — establish the `HarmonyPlan` (abstract) first, then derive
  lead/arp/bass on top of it. Natural for `functional`, `abstract`, `chordarp`,
  and all `source="template"` progression methods.
- `"lead-first"` — compose the lead line first, then harmonise *under* it.
  Natural for `satb` (melody-derived `choose_chords`) and `contour`-semantics
  methods (040/079/003).
- `"rhythm-first"` — establish the groove grid first, then pitch against it.
  Natural for `rhythm`-semantics methods (011/012/018).
- `"parallel"` / no-dependency — ambient/drone/texture methods; elements
  generated independently.

The engine (`compose()` and the cron scaffold) reads `compose_order` and:
1. generates elements in the declared order,
2. threads prior output as context (`lead` → SATB `voice(..., lead=...)`;
   `HarmonyPlan` → lead/bass/arp `ctx.harmony_plan`),
3. only the terminal realize/validate/humanize/export stays a single shared
   spine (unchanged).

This is **not** "more phases" — it is a per-method decision about *generation
order + dependency*, routed through the existing `CellContext` state. It
generalises the `source` flag from "where harmony's plan comes from" to "what is
composed first, and what each later element reads from earlier elements."

---

## 2. Priority tiers

### P0 — wire `voice()` live (fix the "one pattern" collapse)

1. In `compose()`, when `harmonizer` is set, fill the harmony role from
   `HARMONIZERS[harmonizer]().voice(full_plan, key, seed, lead=<lead events>)`
   instead of `_fill_pad`. Route through `realize_spine.realize()` /
   `CellComposer` so zero-drift + grid-lock + dedup still hold.
2. De-duplicate `plan()`: give `satb` and `chordarp` their own plan origin
   (SATB = derive from lead / `choose_chords`; chordarp = `ChordDrivenArranger`
   macro walk). Stop the three-way delegation to `FunctionalHarmonizer.plan`.
3. Give `abstract` a distinct `voice()` (register-spread subset block), not the
   functional pad.
4. **Gate (hard):** byte-neutrality — `compose()` without `harmonizer` unchanged
   (golden hashes). New `test_harmony_method.py` end-to-end: assert the four
   `harmonizer=` outputs differ in *both* chord roots AND note-onset/velocity
   texture (mido read-only diff), and all still validate zero-drift.

### P1 — method-driven `compose_order` (the sequence model)

5. Add `compose_order` to the method descriptor (`HARMONY_PROFILES` or the
   method contract) with the four values. Populate from the existing
   `phase_semantics`: progression/band → `harmony-first`; contour → `lead-first`;
   rhythm → `rhythm-first`; none → `parallel`.
6. Refactor the element loop in `compose()` to honour `compose_order`:
   shared `CellContext` carries cross-element state (`lead` events, `HarmonyPlan`,
   groove grid); each value threads the right prior output.
7. Unit-probe: `harmony-first` produces a valid plan before any lead event is
   generated; `lead-first` produces lead events before harmony; assert the
   produced artifacts satisfy the existing zero-drift + audit invariants.

### P2 — cron adoption + drift guard

8. Roll into the nightly composition cron incrementally (Axel's preference:
   minimal blast radius first — adopt P0 `voice()` wiring before P1 ordering).
   Keep the `select_harmonizer()` random draw.
9. `REPORT.md` records chosen harmoniser + `compose_order` + a one-line
   "why different from last night", so variability is auditable, not silent.

### Explicitly out of scope

- Absolute-layer sound production (SP-*) — unchanged.
- Changing the melodic method contract — additive.

---

## 3. File map

- `workflows/harmony_method.py` — de-duplicate `plan()`; wire `voice()` callers.
- `workflows/musicom_workflow.py` — `compose()`: harmony-role filled from
  harmoniser `voice()`; element loop honours `compose_order`.
- `workflows/cell_engine.py` — `CellContext` carries cross-element state
  (`lead_events`, `groove_grid`); sequence-aware fill.
- `tests/test_harmony_method.py` — end-to-end texture-diff + zero-drift gates.
- `projects/Research/CompositionMethods/HARMONIZATION_METHOD_PLAN.md` — update
  §2 to add `compose_order` as the generalisation of `source`.
