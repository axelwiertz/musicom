# GENERATION_DIVERSITY_PLAN — Fixing the creativity bottleneck in the composition workflow

Status: DONE — P0 (2026-12-15, commit `52ab3ed`), P1 (commit `b00960b`),
P2 (commit `99fd265`). Written 2026-12-15.
Scope: the generation half of the two-phase architecture (raw method → `RawNote`)
was a 3-field funnel that erased method identity. Realization half is already rich;
this plan widened the *generation* contract and promoted true generative methods.

Related docs (do not re-derive): `METHOD_CONTRACT_PLAN.md` (P0 shipped — the
current `RawNote`/`CellMethod` contract), `VOICE_ROLE_WORKFLOW_PLAN.md`,
`VARIATION_PLAN.md`, `HARMONIZATION_METHOD_PLAN.md`, `COMPOSITION_DESIGN_SPACE.md`,
`LAYER_ARCHITECTURE.md`.

---

## 1. Evidence (verified against source, 2026-12-15)

### 1a. What the workflow actually facilitates

| Layer | Registered | Real code | Notes |
|---|---|---|---|
| Concrete (CellMethod adapters) | 10 | **9** | 001·002·003·010·012·018·023·040·079 (`workflows/method_adapters.py`) |
| Abstract (ABS-*) | 18 | **1 module** | every ABS-* resolves to `(rules.subset_network, None, …)` → `PatternNetwork.walk` |
| Spec-only | ~250 | **0** | prose only in `methods_db.md` / `human_methods_db.md` |

- `010` Hierarchical Diffusion is *aliased* to `_MarkovMethod` (same class, no
  distinct logic). So 9 registered adapters = 8 distinct classes.
- `method_adapters.ADAPTERS` has 9 entries; `generator_registry` marks every
  ABS-* `class_name=None` (module resolves whole, no per-method callable).

### 1b. Adapter convergence (method identity erased)

Five of nine adapters emit an indistinguishable shape — `pitch_index ∈ [0,1]`,
onset on the 8th grid, `velocity ∈ [74,100]`, all "walk toward chord-tone index":

| Method | Its actual `generate()` |
|---|---|
| 002 Markov | `cur = cur + 0.55*(target-cur) + noise` |
| 023 Tendency | walk `cur` inside a moving corridor |
| 079 Tintinnabuli | step `cur` toward nearest chord idx |
| 001 Skeleton | chord tone strong beat, `rng.choice` weak |
| 003 Genetic | pick closest-to-chord of 5 randoms |

After `realize_spine.realize` snaps `pitch_index → register` (scale+chord) and
grid-locks, all five become **chord-tone walks at 8th grid**. Only 012
(Euclidean), 018 (Schillinger), 040 (Perlin) produce audibly distinct material.
"Random method each night" ≈ **4 audible families**, not 9.

### 1c. Everything sonically interesting is spec-only

Flocking (031), strange attractors (043), reaction-diffusion (030), Kuramoto
(038), sandpile (036), IFS fractal (049), spectral morphology (039), quantum
walk (052), Lévy flight (053), Hawkes (045), Xenakis sieve (025), twelve-tone
serial (065) — all `impl=False` / `mod_path=None`. These are the *generative*
(structure-producing) methods; what ships is a chord-tone walk + formal
transforms.

### 1d. Variation is formal, not generative

`workflows/variation.py` + `resolve_variation` (11 ops: invert, retrograde,
rotate, permute, transpose, density_scale, displace, diatonic_invert, augment,
diminish, octave_displace) re-arrange the SAME pitch material. A piece built
entirely from invert+retrograde+rotate of 8 notes is still 8 notes. Variation
cannot substitute for a generative source.

### 1e. Root cause

`RawNote(pitch_index: float ∈ [0,1], onset: float, velocity: int)` — 3 fields.
The contract ("method independence") is structurally too low-dimensional to
carry method DNA. Any method whose signal is *not* a 1-D height walk (pitch-class
sets, intervals, polyphonic layers, correlated multi-voice fields, spectral
features) collapses or stays prose. The funnel is the bottleneck, not the methods.

---

## 2. P0 — widen the generation contract (blocker)

Without this, P1 is pointless: a promoted nature-led method would still funnel
through a scalar height and snap to a chord walk.

### 2a. Add a structured/parametric output channel to `RawNote`

Keep `RawNote` (backward-compatible) but add an optional `meta` channel so a
method can attach structured material for the realization spine to interpret:

```python
# workflows/method_contract.py
@dataclass
class RawNote:
    pitch_index: float           # [0,1] — monotonic height (unchanged)
    onset: float                 # fractional ticks (unchanged)
    velocity: int
    # NEW — method-specific structured payload, spineless by default (None):
    pitch_class: int | None = None        # 0..11 explicit pc (serial/sieve/spectral)
    interval: int | None = None           # semitone interval to prior note (contour methods)
    layer: int = 0                        # polyphonic sub-voice index (RD/flocking/IFS)
    field: tuple[float, ...] | None = None  # dense per-voice scalar (attractor axis, energy)
```

Contract choice: method MAY emit richer notes; realize spine MUST degrade
gracefully when a field is `None` (today's path). Backward-compat via defaults.

### 2b. Add a polyphonic / multi-voice realize entry

Nature-led and spectral methods produce *correlated voices* (a flock, an
attractor's 3 axes, RD's 2D concentration field), not one voice. Add:

```python
# workflows/realize_spine.py
def realize_poly(voices: list[list[RawNote]], ctx, roles, grid, variation=None, method_id=None) -> list[MusicUnit]:
    """Realize N correlated RawNote streams into N role-aligned MusicUnits."""
```

For single-voice methods (`voices` list of length 1) it delegates to today's
`realize`. This is the minimal extension that lets 031/043/037/030/038 actually
emit *their* structure instead of being downmixed to one melody.

### 2c. Files touched (P0)

- `workflows/method_contract.py` — extend `RawNote`; add `PolyMethod` protocol
  (`generate_poly(ctx, role) -> list[list[RawNote]]`) next to `CellMethod`.
- `workflows/realize_spine.py` — `realize_poly`; `realize` reused.
- `workflows/pitch_audit.py` — no change (audits realized MusicUnits, not RawNotes).
- `tests/test_realize_bridge.py` — pin golden hash unchanged for the default
  single-voice path (byte-neutrality gate).

### 2d. Byte-neutrality / gates (P0)

- Default `compose()` path unchanged; `ABS_GOLDEN_SHA256` + `GOLDEN_SHA256` stay green.
- New test: a method emitting `pitch_class` is snapped by pc, not by height.
- New test: `Realize_poly` on 2-voice input returns 2 zero-drift units.

---

## 3. P1 — promote true generators (real diversity)

Promote 4–5 spec-only nature-led methods to pipeline adapters. Textbook
algorithms, orthogonal to the chord-walk cluster. Each is a *generative source*,
not a transform.

| ID | Method | Output shape (uses P0) | Effort |
|---|---|---|---|
| 031 | Boids flocking | `field` per agent + `layer` | med |
| 043 | Strange attractor (Lorenz/Rössler) | 3 axes → `field`/3 `layer`s | low |
| 037 | FitzHugh-Nagumo | ISI→pitch (`pitch_class`), spike→onset | low (pitfall already in `musicom-method-master-map`) |
| 030 | Reaction-Diffusion (Gray-Scott) | 2D field → `layer` texture | high |
| 038 | Kuramoto oscillators | phase → onset, coherence→velocity | med |

Promotion procedure (exists, scattered — consolidate into a skill in P2):

1. `register_method(id, level, registry_mod_path, desc)` in `workflows/paths.py`
   (updates SCALE + `GENERATOR_REGISTRY` in one call).
2. Implement generator in `generators/` (emit `RawNote`, ideally `*_poly`).
3. Add `ADAPTERS[id]` in `workflows/method_adapters.py`.
4. Test: method selectable under empty profile (`selector.py` union rule).
5. Cron adopts it through the shared spine (incremental — audit/gate first).

**Order note**: promote the LOW-effort, high-distinctness methods first
(043 attractor, 037 FHN) to prove the P0 contract in the wild before investing
in RD (030).

---

## 4. P2 — collapse fake diversity + tooling

### 4a. Collapse the walk-cluster (or mark it one family)

- Option A (preferred): tag the 5 pitch-walk adapters as one **"tonal-walk
  family"** in `style_variation.PARADIGM_BY_METHOD` so the selector never picks
  two walk methods in the same run (fake variety).
- Option B: differentiate them for real (e.g. Tendency = expanding band, Markov
  = degree transition matrix, Tintinnabuli = strict M/T counterpoint) — more
  work, higher payoff. Recommend A now, B as follow-up.

### 4b. Two new skills

1. **`promote-spec-method`** — the register→generator→adapter→test→cron-adopt
   procedure in one skill (currently scattered across `musicom-method-master-map`,
   `generator_registry` docstring, `paths.register_method`).
2. **`paradigm-implementation-cookbook`** — maps each paradigm
   (nature-led / stochastic / rules / abstract) to its *actual in-engine code
   recipe*: what the method emits (`RawNote` single vs `generate_poly`), which
   P0 field it uses, common realization pitfalls. Complements (does not replace)
   `musicom-method-master-map`, which documents theory.

---

## 5. Risks / pitfalls

- **Byte-neutrality**: extending `RawNote`/`realize` MUST NOT alter the default
  path. Golden hashes are the gate; do not hand-wave "should be identical".
- **Realization still snaps hard**: a promoted method's raw structure still
  passes through tiered snap + grid-lock. That is *correct* (in-key, in-chord is
  the quality bar) — but a method that NEEDS atonality (serial 065, sieve 025)
  fights the snap. Keep those in the explicit-interactive tier, not cron.
- **Polyphonic realize + audit**: `realize_poly` output must hit the same
  zero-drift + tiered-pitch audit per voice or it regresses quality.
- **Cron cost**: nature-led methods (RD 030, flocking) are heavier than a walk.
  Keep the AI-heavy headless guard; time-box RD.

## 6. Verification (definition of done)

- [x] P0: `RawNote` + `realize_poly` land; golden hashes green; new unit tests pass.
- [x] P1: 2 promoted methods (043, 037) produce MIDI with **distinct onset +
      pitch material** vs the walk cluster (proven by pitch-class histogram +
      register span ≥ 12, not by ear).
- [x] P2: family guard (`METHOD_FAMILY` + `select(dedupe_families=...)`) prevents
      two walk-methods in one run; both skills written (`promote-spec-method`,
      `paradigm-implementation-cookbook`).
- [ ] Nightly cron: report the chosen method's *real* generative signature
      (not "method 023" but "corridor walk @ 8th"), so diversity is auditable.

## 7. What actually shipped (implementation notes)

- §4a implemented as `METHOD_FAMILY` in `selector.py`, NOT `PARADIGM_BY_METHOD`
  (the plan's literal wording) — family is the *audible output* axis, paradigm is
  the *generative process* axis; collapsing walks under paradigm would have been
  wrong. `PARADIGM_BY_METHOD` only gained the 037/043→"nature" fix.
- `dedupe_families` is opt-in (default `False`, byte-neutral). The nightly cron
  still picks ONE method/night (no "two-walk" risk there); family-dedupe matters
  for `select_chain` / multi-method paths, which adopt it explicitly.
- Two build-time fixes (documented in `promote-spec-method` pitfalls): sample
  ACROSS trajectories (not first N), and rank-normalize skewed distributions.
