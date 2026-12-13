# Registration Report — 2026-12-13

Weekly prose→code promotion (method-registration cron). Closes the prose→code gap
(LAYER_ARCHITECTURE.md) by promoting newly researched methods from
`methods_db.md` / `human_methods_db.md` into the machine-readable CODE truth
(`workflows/paths.py` METHOD_LEVELS + `generators/generator_registry.py`
GENERATOR_REGISTRY).

> Covers numeric 157–163 and HC-108..114.

## Registered (14)

### Numeric algorithmic (7) — concrete, all spec-only

| ID | Layer | Level | Module | Status |
|---|---|---|---|---|
| 157 | concrete | L1 | — (spec-only) | SRC — Stochastic Resonance Composition. needs implementation (`generators/stochastic_resonance.py` TBD) |
| 158 | concrete | L3 | — (spec-only) | LVPPC — Lotka-Volterra Predator-Prey Composition. needs implementation (`generators/lotka_volterra.py` TBD) |
| 159 | concrete | L3 | — (spec-only) | BCTC — Bézier Curve Trajectory Composition. needs implementation (`generators/bezier_trajectory.py` TBD) |
| 160 | concrete | L1 | — (spec-only) | SAWC — Self-Avoiding Walk Composition. needs implementation (`generators/self_avoiding_walk.py` TBD) |
| 161 | concrete | L3 | — (spec-only) | CPC — Cox Process Composition. needs implementation (`generators/cox_process.py` TBD) |
| 162 | concrete | L1 | — (spec-only) | MLFRC — Mittag-Leffler Fractional Renewal Composition. needs implementation (`generators/fractional_renewal.py` TBD) |
| 163 | concrete | L4 | — (spec-only) | DMDC — Dynamic Mode Decomposition Composition. needs implementation (`generators/dynamic_mode_decomposition.py` TBD) |

Level mapping from DB Memory Depth (contract: Macro→L4, Meso→L3, Voice→L2, Local→L1):
- 157 "Local / Kramers Rate" → L1
- 158 "Meso / Cycle Period" → L3
- 159 "Meso / Curve Segment" → L3
- 160 "Local / Walk Length" → L1
- 161 "Meso / Stochastic Intensity Horizon" → L3
- 162 "None / Infinite (power-law tail)" → L1
- 163 "Macro / Snapshot Horizon" → L4

None are abstract-layer this week (no ABS-*). All seven report candidate
`generators/*.py` modules, none present in the repo → registered spec-only in
SCALE (`(level, False)`), not in GENERATOR_REGISTRY (matching the numeric
spec-only convention).

### Human craft (7) — concrete (target), spec-only (SCALE + GENERATOR_REGISTRY)

| ID | Layer | Level | Status |
|---|---|---|---|
| HC-108 | concrete (target) | L3 | Dominican Merengue Típico (Cibaeño) Composition |
| HC-109 | concrete (target) | L3 | Congolese Rumba / Soukous Composition |
| HC-110 | concrete (target) | L3 | Salsa Dura Arranging |
| HC-111 | concrete (target) | L4 | African-American Gospel Choir Arranging |
| HC-112 | concrete (target) | L3 | Ewe (Ghana) Drum Ensemble Composition |
| HC-113 | concrete (target) | L3 | Hip-Hop Sample-Based Beat Composition |
| HC-114 | concrete (target) | L3 | Electric Guitar Riff Composition |

Level rationale (consistent with prior HC promotions): L4 = piece-level
arrangement/modulation architecture (HC-111 gospel climax modulation stack,
whole-song crescendo arc). L3 = groove/interlock/ensemble craft (HC-108
merengue güira-spine trio, HC-109 sebene guitar interlock, HC-110 clave-governed
layering, HC-112 gankogui timeline, HC-113 boom-bap/MPC craft, HC-114 riff
rhythm-cell + power-chord grid).

All HC entered in both stores per established convention: SCALE `(level, False)`
+ `GENERATOR_REGISTRY[id] = (None, None, "...")`.

## Not registered — sound production (SP-*; absolute layer, noted only)

Per contract, SP-* are absolute-layer and are NOT force-registered into SCALE.
Recorded for the ledger (all candidate modules absent — genuinely new):

| ID | Method | Layer | Candidate module |
|---|---|---|---|
| SP-156 | Shimmer / Pitch-Shifted Feedback Reverb (SHRV) | absolute · Post-Processing/DSP | `sound/effects/shimmer_reverb.py` |
| SP-157 | Through-Zero / Barberpole Flanging (TZFL) | absolute · Post-Processing/DSP | `sound/effects/through_zero_flanger.py` |
| SP-158 | Multiband Crossover Dynamics Processor (MBCD) | absolute · Post-Processing/DSP | `sound/effects/multiband_dynamics.py` |
| SP-159 | Automatic Pitch Correction Synthesis (APCS) | absolute · Post-Processing/DSP | `sound/effects/pitch_correction.py` |
| SP-160 | LPC Residual-Excited Cross-Synthesis (LPC-RX) | absolute · Post-Processing/DSP | `sound/effects/lpc_cross_synthesis.py` |
| SP-161 | Vector Synthesis (VS) | absolute · Synthesis Engines | `sound/synthesis/vector_synthesis.py` |
| SP-162 | Haas / Precedence Effect Panning (HEPP) | absolute · Post-Processing/DSP | `sound/effects/haas_effect.py` |

None force-registered into SCALE.

## Skipped (dedup / sanity gate)

None. All 14 code-target candidates (7 numeric + 7 HC) passed the gate:
standalone method file present + DB summary-table row present. (HC-109 and
HC-111 summary rows are embedded mid-line in `human_methods_db.md` rather than
on their own lines — present, not missing.) SP-156..162 also verified
(sound_method files + `methods_db.md` rows) but are noted-only by design.

## Test result

```
/opt/data/micromamba/envs/musicom/bin/python -m pytest tests/test_selector_step2.py tests/test_paths_step1.py -q
→ 32 passed
```

SCALE-count assertion in `tests/test_paths_step1.py::test_scale_counts_match_plan`
updated:

| Level | before | after | delta |
|---|---|---|---|
| L4 | 102 | 104 | +2 (163 numeric; HC-111 human) |
| L3 | 109 | 118 | +9 (158/159/161 numeric; HC-108/109/110/112/113/114 human) |
| L2 | 22 | 22 | 0 |
| L1 | 16 | 19 | +3 (157/160/162 numeric) |

## Skill master-map index

Updated `/opt/data/hermes_persistent/skills/musicom-method-master-map/references/methods/index.md`
Master Map list with the 14 new IDs.

## Commit

- Repo: `/opt/data/repos/musicom`
- Files: `workflows/paths.py`, `generators/generator_registry.py`, `tests/test_paths_step1.py`
- Not pushed (daily repo-sync owns pushing).
- No prose files under `projects/` committed (daily sync owns those).
