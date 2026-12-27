# Registration Report — 2026-12-27

Weekly prose→code promotion (method-registration cron). Closes the prose→code gap
(LAYER_ARCHITECTURE.md) by promoting newly researched methods from
`methods_db.md` / `human_methods_db.md` into the machine-readable CODE truth
(`workflows/paths.py` METHOD_LEVELS + `generators/generator_registry.py`
GENERATOR_REGISTRY).

> Covers numeric 171–177 and HC-122..128.

## Registered (14)

### Numeric algorithmic (7) — concrete, all spec-only

| ID | Layer | Level | Module | Status |
|---|---|---|---|---|
| 171 | concrete | L4 | — (spec-only) | DPC — Differential Privacy Composition. needs implementation (`generators/dprivacy_composition.py` TBD) |
| 172 | concrete | L1 | — (spec-only) | GCBHC — Gray Code Binary Hypercube Composition. needs implementation (`generators/gray_code_hypercube.py` TBD) |
| 173 | concrete | L4 | — (spec-only) | DEBMC — Deep Energy-Based Model Composition. needs implementation (`generators/energy_based_model.py` TBD) |
| 174 | concrete | L4 | — (spec-only) | IBC — Information Bottleneck Composition. needs implementation (`generators/information_bottleneck.py` TBD) |
| 175 | concrete | L1 | — (spec-only) | QTC — Queueing Theory Composition. needs implementation (`generators/queueing_composition.py` TBD) |
| 176 | concrete | L4 | — (spec-only) | CTBAC — Catastrophe Theory / Bifurcation Analysis Composition. needs implementation (`generators/catastrophe_bifurcation.py` TBD) |
| 177 | concrete | L4 | — (spec-only) | BAPAC — Barabási-Albert Preferential Attachment Composition. needs implementation (`generators/barabasi_preferential.py` TBD) |

Level mapping from DB Memory Depth (contract: Macro→L4, Meso→L3, Voice/Local→L2/L1):
- 171 "Macro / ε-Budget Schedule" → L4
- 172 "Local / Step (one hypercube step)" → L1
- 173 "Macro / Boltzmann-Gibbs" → L4
- 174 "Macro / IB Curve" → L4
- 175 "Local / Queue State (memoryless)" → L1
- 176 "Macro / Form (control-parameter path)" → L4
- 177 "Macro / Growth Horizon" → L4

No abstract-layer numeric method this week (all seven report `Layer: concrete`).
All seven candidate `generators/*.py` modules are absent from the repo →
registered spec-only in SCALE (`(level, False)`), not in GENERATOR_REGISTRY
(matching the numeric spec-only convention).

### Human craft (7) — concrete (target), spec-only (SCALE + GENERATOR_REGISTRY)

| ID | Layer | Level | Status |
|---|---|---|---|
| HC-122 | concrete (target) | L4 | Opera Buffa Ensemble Finale (Rossini Crescendo Technique) |
| HC-123 | concrete (target) | L3 | Tintinnabuli (Arvo Pärt M/Voice-T/Voice Counterpoint) |
| HC-124 | concrete (target) | L4 | Kumi-Daiko (Japanese Ensemble Taiko) Composition |
| HC-125 | concrete (target) | L3 | Flamenco Cante y Toque (Singer-Guitar Compás) Composition |
| HC-126 | concrete (target) | L3 | Himene Tarava — Polynesian Choral Stratification Composition |
| HC-127 | concrete (target) | L4 | Conduction / Comprovisation (Butch Morris Conducted Improvisation) |
| HC-128 | concrete (target) | L3 | Alpine Naturjodel (Natural Yodel) Composition |

Level rationale (consistent with prior HC promotions): L4 = piece-level formal
architecture / whole-piece arc. L3 = groove / interlock / ensemble craft.
- HC-122 L4: multi-sectional chain form + whole-piece key-area arch (parallel to HC-078 AABA form, HC-055 Fugue).
- HC-124 L4: whole-suite sectional tempo arc with monotonic slow→fast acceleration (direct parallel to HC-120 Samul Nori, L4).
- HC-127 L4: whole-piece real-time form sculpting — the gesture stream IS the structure spine.
- HC-123 L3: two-voice counterpoint craft (consistent with numeric 079 Tintinnabuli at L3).
- HC-125 L3: palo/compás groove craft (consistent with HC-012 Flamenco Compas, L3).
- HC-126 L3: choral stratification / ensemble texture craft (consistent with HC-043/044 choral methods, L3).
- HC-128 L3: multi-voice vocal layering craft (consistent with HC-033 katajjaq, HC-061 paghjella, L3).

All HC entered in both stores per established convention: SCALE `(level, False)`
+ `GENERATOR_REGISTRY[id] = (None, None, "...")`. None has a shared
implementation module (HC-012 remains the only implemented HC).

## Not registered — sound production (SP-*; absolute layer, noted only)

Per contract, SP-* are absolute-layer and are NOT force-registered into SCALE.
Recorded for the ledger (all candidate modules absent — genuinely new):

| ID | Method | Layer | Candidate module |
|---|---|---|---|
| SP-170 | Wave Terrain Synthesis (WTS) | absolute · Synthesis Engines | `sound/synthesis/wave_terrain.py` |
| SP-171 | Pulse Width Modulation Synthesis (PWM) | absolute · Synthesis Engines | `sound/synthesis/pwm_synthesis.py` |
| SP-172 | Wave Digital Filter (WDF) Physical Modeling | absolute · Synthesis Engines / DSP | `sound/effects/wdf_physical_modeling.py` |
| SP-173 | Commuted Piano Synthesis (CPS) | absolute · Synthesis Engines / Physical Modeling | `sound/synthesis/commuted_piano.py` |
| SP-174 | Parametric Equalization (PEQ) | absolute · Post-Processing / DSP | `sound/effects/parametric_eq.py` |
| SP-175 | Warped Spectral Processing (WSP) | absolute · Post-Processing / DSP | `sound/effects/warped_spectral.py` |
| SP-176 | Constant-Q Non-Stationary Gabor Transform (CQ-NSGT) | absolute · Spectral Analysis / Resynthesis | `sound/synthesis/cqt_nsgt_synthesis.py` |

None force-registered into SCALE.

## Skipped (dedup / sanity gate)

None. All 14 code-target candidates (7 numeric concrete + 7 HC) passed the gate:
standalone method file present + DB summary-table row present.

Transparency note (not a gate violation): HC-127 and HC-128 summary rows in
`human_methods_db.md` were written by the daily research cron with a missing
leading newline, so HC-127 is line-merged onto the HC-126 row and HC-128 onto
the HC-127 row (verified: the full HC-127/128 row content is present on the
same physical line). Rows are present and complete; the formatting artifact is
owned by the daily sync and left untouched (prose files are not committed by
this agent).

## Test result

```
/opt/data/micromamba/envs/musicom/bin/python -m pytest tests/test_selector_step2.py tests/test_paths_step1.py -q
→ 32 passed
```

SCALE-count assertion in `tests/test_paths_step1.py::test_scale_counts_match_plan`
updated:

| Level | before | after | delta |
|---|---|---|---|
| L4 | 112 | 120 | +8 (171/173/174/176/177 numeric; HC-122/124/127 human) |
| L3 | 122 | 126 | +4 (HC-123/125/126/128 human) |
| L2 | 22 | 22 | 0 |
| L1 | 21 | 23 | +2 (172/175 numeric) |

## Skill master-map index

Updated `/opt/data/hermes_persistent/skills/musicom-method-master-map/references/methods/index.md`
Master Map list with the 14 new IDs (171..177, HC-122..128).

## Commit

- Repo: `/opt/data/repos/musicom`
- Files: `workflows/paths.py`, `generators/generator_registry.py`, `tests/test_paths_step1.py`
- SHA: `41ccabb77c5b48653c03dad192990be62688934c`
- Not pushed (daily repo-sync owns pushing).
- No prose files under `projects/` committed (daily sync owns those); only the
  three code files were staged.
