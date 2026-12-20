# Registration Report — 2026-12-20

Weekly prose→code promotion (method-registration cron). Closes the prose→code gap
(LAYER_ARCHITECTURE.md) by promoting newly researched methods from
`methods_db.md` / `human_methods_db.md` into the machine-readable CODE truth
(`workflows/paths.py` METHOD_LEVELS + `generators/generator_registry.py`
GENERATOR_REGISTRY).

> Covers numeric 164–170 and HC-115..121.

## Registered (14)

### Numeric algorithmic (7) — concrete (6) + abstract (1)

| ID | Layer | Level | Module | Status |
|---|---|---|---|---|
| 164 | concrete | L4 | — (spec-only) | MCC — Maximum Caliber Composition. needs implementation (`generators/maximum_caliber.py` TBD) |
| 165 | concrete | L4 | — (spec-only) | RZFC — Riemann Zeta Zero Composition. needs implementation (`generators/riemann_zeta_zeros.py` TBD) |
| 166 | concrete | L1 | — (spec-only) | FWSC — Frieze-Wallpaper Symmetry Composition. needs implementation (`generators/frieze_wallpaper_symmetry.py` TBD) |
| 167 | concrete | L4 | — (spec-only) | RSCC — Reed-Solomon Code Composition. needs implementation (`generators/reed_solomon_code.py` TBD) |
| ABS-168 | abstract | L4 | `rules.subset_network` (impl=True) | MTC — Morse Theory Composition. abstract-layer, routed like ABS-001..005/095/099/104/113/127/131/133/134/139/143/145/146/151 |
| 169 | concrete | L1 | — (spec-only) | MDGC — Musical Dice Game / Combinatorial Table Composition. needs implementation (`generators/combinatorial_dice.py` TBD) |
| 170 | concrete | L4 | — (spec-only) | LZC — Lempel-Ziv Composition. needs implementation (`generators/lempel_ziv.py` TBD) |

Level mapping from DB Memory Depth (contract: Macro→L4, Meso→L3, Voice→L2, Local→L1):
- 164 "Macro / Path Ensemble" → L4
- 165 "Macro / Zero-Index Horizon" → L4
- 166 "Local / Motif Duration" → L1
- 167 "Macro / Code Block" → L4
- 168 "Macro / Morse Complex" → L4 (abstract → ABS-168)
- 169 "None / Local (each cell independent)" → L1
- 170 "Macro / LZ Tree" → L4

168 (MTC) is the only abstract-layer method this week. All six concrete numeric
methods report candidate `generators/*.py` modules, none present in the repo →
registered spec-only in SCALE (`(level, False)`), not in GENERATOR_REGISTRY
(matching the numeric spec-only convention).

### Human craft (7) — concrete (target), spec-only (SCALE + GENERATOR_REGISTRY)

| ID | Layer | Level | Status |
|---|---|---|---|
| HC-115 | concrete (target) | L4 | New Orleans Brass Band / Second Line Parade Composition |
| HC-116 | concrete (target) | L3 | Samba Batucada Composition & Bateria Arrangement |
| HC-117 | concrete (target) | L3 | Maracatu Nação (Baque Virado) Composition |
| HC-118 | concrete (target) | L4 | Harmolodics — Ornette Coleman Collective Composition |
| HC-119 | concrete (target) | L3 | Cajun / Zydeco Composition & Arrangement Craft |
| HC-120 | concrete (target) | L4 | Samul Nori (Korean Percussion Quartet) Composition |
| HC-121 | concrete (target) | L3 | Punjabi Bhangra Composition & Folk Dance Arrangement |

Level rationale (consistent with prior HC promotions): L4 = piece-level formal
architecture / whole-piece arc. L3 = groove / interlock / ensemble craft.
- HC-115 L4: jazz-funeral parade form (Dirge→Street Beat→Head→Solos→Tag) + Big Four street-beat spine.
- HC-118 L4: whole-ensemble collective-architecture method (no-lead mandate, role-switching, free bar structure).
- HC-120 L4: whole-suite changdan sequence with monotonic slow→fast acceleration arc (naego/talgo/maetko/p'ulgo).
- HC-116 L3: surdo-grid/caixa-carpet percussion interlock (consistent with HC-058 samba bateria, L3).
- HC-117 L3: alfaia-triad + viração call-response interlock.
- HC-119 L3: dance-tune groove, strophic form, frottoir/triangle timekeeper.
- HC-121 L3: dhol chaal groove + boliyan call-and-response.

All HC entered in both stores per established convention: SCALE `(level, False)`
+ `GENERATOR_REGISTRY[id] = (None, None, "...")`.

## Not registered — sound production (SP-*; absolute layer, noted only)

Per contract, SP-* are absolute-layer and are NOT force-registered into SCALE.
Recorded for the ledger (all candidate modules absent — genuinely new):

| ID | Method | Layer | Candidate module |
|---|---|---|---|
| SP-163 | Automatic Double Tracking / ADT Vocal Doubler Synthesis (ADT-VDS) | absolute · Post-Processing/DSP | `sound/effects/adt_doubler.py` |
| SP-164 | Handpan Modal Synthesis (HPM) | absolute · Synthesis Engines | `sound/synthesis/handpan_modal.py` |
| SP-165 | Glass Harmonica / Friction-Driven Bowl Physical Modeling (GH-FDB) | absolute · Synthesis Engines | `sound/synthesis/glass_harmonica.py` |
| SP-166 | Optimal Transport Spectral Morphing (OTSM) | absolute · Post-Processing/DSP | `sound/effects/spectral_morph.py` |
| SP-167 | Residual Vector Quantization Neural Audio Codec Synthesis (RVQ-NACS) | absolute · Synthesis Engines | `sound/synthesis/rvq_codec.py` |
| SP-168 | Shepard-Risset Glissando / Endless Tone Synthesis (SRG-ETS) | absolute · Post-Processing/DSP | `sound/effects/shepard_glissando.py` |
| SP-169 | Multiband Frequency-Dependent Stereo Width Processor (MFDSWP) | absolute · Post-Processing/DSP | `sound/effects/stereo_width_processor.py` |

None force-registered into SCALE.

## Skipped (dedup / sanity gate)

None. All 14 code-target candidates (6 numeric concrete + 1 abstract + 7 HC)
passed the gate: standalone method file present + DB summary-table row present.
(HC-116 and HC-117 summary rows use the `||`/`|||` pipe-prefix variants and are
present on their own lines; verified via grep of the summary table region.
SP-163..169 also verified — `sound_method_SP-*` files + summary rows present —
but are noted-only by design.)

Note (transparency, not a gate violation): HC-116 "Samba Batucada" overlaps
thematically with the earlier HC-058 "Samba Batucada Bateria Arrangement".
Both are present as distinct researched entries in `human_methods_db.md`
(HC-116 adds the samba-enredo song-composition phase and is the newer, more
complete write-up), so HC-116 is registered as documented rather than skipped.

## Test result

```
/opt/data/micromamba/envs/musicom/bin/python -m pytest tests/test_selector_step2.py tests/test_paths_step1.py -q
→ 32 passed
```

SCALE-count assertion in `tests/test_paths_step1.py::test_scale_counts_match_plan`
updated:

| Level | before | after | delta |
|---|---|---|---|
| L4 | 104 | 112 | +8 (164/165/167/170 numeric; ABS-168 abstract; HC-115/118/120 human) |
| L3 | 118 | 122 | +4 (HC-116/117/119/121 human) |
| L2 | 22 | 22 | 0 |
| L1 | 19 | 21 | +2 (166/169 numeric) |

## Skill master-map index

Updated `/opt/data/hermes_persistent/skills/musicom-method-master-map/references/methods/index.md`
Master Map list with the 14 new IDs (164, 165, 166, 167, ABS-168, 169, 170,
HC-115..121).

## Commit

- Repo: `/opt/data/repos/musicom`
- Files: `workflows/paths.py`, `generators/generator_registry.py`, `tests/test_paths_step1.py`
- SHA: `6519f393f72b131a318a03f961ec546a740aa3c2`
- Not pushed (daily repo-sync owns pushing).
- No prose files under `projects/` committed (daily sync owns those); only the
  three code files were staged.
