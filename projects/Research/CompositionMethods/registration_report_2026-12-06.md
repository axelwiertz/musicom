# Registration Report — 2026-12-06

Weekly prose→code promotion (method-registration cron). Closes the prose→code gap
(LAYER_ARCHITECTURE.md) by promoting newly researched methods from
`methods_db.md` / `human_methods_db.md` into the machine-readable CODE truth
(`workflows/paths.py` METHOD_LEVELS + `generators/generator_registry.py`
GENERATOR_REGISTRY).

> Covers numeric 143–156 and HC-093..107.

## Registered (29)

### Numeric algorithmic (14) — 4 abstract + 10 concrete spec-only

| ID | Layer | Level | Module | Status |
|---|---|---|---|---|
| ABS-143 | abstract | L3 | `rules.subset_network` | FPBC — Fokker Periodicity Block Composition (first temperament/lattice method) |
| ABS-145 | abstract | L4 | `rules.subset_network` | DPBC — Dyck Path Ballot Composition (Catalan-family tension curve) |
| ABS-146 | abstract | L3 | `rules.subset_network` | HHFC — Hindemith Harmonic Fluctuation Composition |
| ABS-151 | abstract | L3 | `rules.subset_network` | MBEC — Matroid Basis-Exchange Composition |
| 144 | concrete | L1 | — (spec-only) | LSPC — Langford–Skolem Distance-Pairing Composition. needs implementation (`generators/langford_pairing.py` TBD) |
| 147 | concrete | L4 | — (spec-only) | MMTC — Metric Modulation Tempo-Network Composition. needs implementation (`generators/metric_modulation.py` TBD) |
| 148 | concrete | L3 | — (spec-only) | JCOC — Josephus Counting-Out Composition. needs implementation (`generators/josephus_permutation.py` TBD) |
| 149 | concrete | L1 | — (spec-only) | LATC — Langton's Ant/Turmite Trajectory Composition. needs implementation (`generators/langton_ant.py` TBD) |
| 150 | concrete | L3 | — (spec-only) | MJETC — Mandelbrot–Julia Escape-Time Composition. needs implementation (`generators/mandelbrot_escape.py` TBD) |
| 152 | concrete | L4 | — (spec-only) | WNBSC — Wythoff Nim Beatty Sequence Composition. needs implementation (`generators/beatty_sequence.py` TBD) |
| 153 | concrete | L4 | — (spec-only) | FGSC — Fibonacci-Golden Section Composition. needs implementation (`generators/fibonacci_golden.py` TBD) |
| 154 | concrete | L4 | — (spec-only) | SEWC — Schrödinger Equation Wavefunction Composition. needs implementation (`generators/schrodinger_wavefunction.py` TBD) |
| 155 | concrete | L3 | — (spec-only) | MABC — Multi-Armed Bandit Composition. needs implementation (`generators/multi_armed_bandit.py` TBD) |
| 156 | concrete | L3 | — (spec-only) | EVTC — Extreme Value Theory Composition. needs implementation (`generators/extreme_value_theory.py` TBD) |

Level mapping from DB Memory Depth (contract: Macro→L4, Meso→L3, Voice→L2, Local→L1):
- 143 "Meso / Block Trajectory" → L3 (abstract → ABS-143)
- 145 "Macro / Path" → L4 (abstract → ABS-145)
- 146 "Meso / Phrase" → L3 (abstract → ABS-146)
- 151 "Meso / Phrase" → L3 (abstract → ABS-151)
- 144 "Local" → L1
- 147 "Macro / Form" → L4
- 148 "Meso / Counting State" → L3
- 149 "Local (Cell/Agent State)" → L1
- 150 "Meso / Orbit" → L3
- 152 "Macro / Beatty Pair" → L4
- 153 "Macro / Form" → L4
- 154 "Macro / Quantum Schedule" → L4
- 155 "Meso / Full-History Posterior" → L3
- 156 "Meso / Block-Maxima Window" → L3

143/145/146/151 are the 11th–14th abstract-layer methods (after ABS-095/099/104/
113/127 and ABS-131/133/134/139), all routed to `rules.subset_network` →
`impl=True` in both stores. The ten concrete numerics have no shared generator
module yet (reports name `generators/*.py` candidates, none present) → registered
spec-only in SCALE (`(level, False)`), not in GENERATOR_REGISTRY (matching the
numeric spec-only convention).

### Human craft (15) — concrete (target), spec-only (SCALE + GENERATOR_REGISTRY)

| ID | Layer | Level | Status |
|---|---|---|---|
| HC-093 | concrete (target) | L3 | Gregorian Plainchant Composition — Psalmody & Centonization |
| HC-094 | concrete (target) | L3 | Plains Powwow Songcraft — Push-Up Form & Seconding |
| HC-095 | concrete (target) | L3 | Sámi Joik (Luohti) — Motif-as-Identity Craft |
| HC-096 | concrete (target) | L4 | Noh Theatre Composition (Yōkyoku) — Shōdan Modular Craft |
| HC-097 | concrete (target) | L4 | Nashville Number System (NNS) Charting & Arrangement Craft |
| HC-098 | concrete (target) | L3 | Renaissance Imitative Motet — Point-of-Imitation Craft |
| HC-099 | concrete (target) | L3 | Cumbia (Colombian) Composition & Arrangement Craft |
| HC-100 | concrete (target) | L3 | Transcription-Based Learning (Aural Transcription Pedagogy) |
| HC-101 | concrete (target) | L4 | Kazakh Dombra Küy Composition — Narrative Instrumental Craft |
| HC-102 | concrete (target) | L4 | Vietnamese Nhã nhạc Court Music Composition |
| HC-103 | concrete (target) | L3 | Cuban Son Composition & Montuno Craft |
| HC-104 | concrete (target) | L3 | Puerto Rican Bomba Composition & Arrangement Craft |
| HC-105 | concrete (target) | L4 | Baroque Dance Suite Composition |
| HC-106 | concrete (target) | L4 | Ottoman/Turkish Makam Composition — Fasıl Suite Form |
| HC-107 | concrete (target) | L3 | Sardinian Cantu a Tenore — Overtone Polyphonic Pastoral Song |

Level rationale (consistent with prior HC promotions): L4 = piece-level
suite/form/modular architecture (HC-096 noh shōdan sequence + jo-ha-kyū; HC-097
NNS road-map form operators; HC-101 küy sağa-stream climax architecture; HC-102
nhã nhạc ritual suite + liên hoàn linkage; HC-105 dance-suite standard order;
HC-106 fasıl multi-movement suite). L3 = groove/interlock/modal-formula/vocal
texture craft (HC-093 modal formula-bank centonization; HC-094 push-up song
form; HC-095 cyclic motif; HC-098 point-of-imitation counterpoint; HC-099/103/104
clave/groove interlock; HC-100 pedagogy workflow; HC-107 four-voice overtone drone).

All HC entered in both stores per established convention: SCALE `(level, False)`
+ `GENERATOR_REGISTRY[id] = (None, None, "...")`.

## Not registered — sound production (SP-*; absolute layer, noted only)

Per contract, SP-* are absolute-layer and are NOT force-registered into SCALE.
Recorded for the ledger (all candidate modules absent — genuinely new):

| ID | Method | Layer | Candidate module |
|---|---|---|---|
| SP-142 | WSOLA Time-Stretch Synthesis | absolute · Post-Processing/DSP | `sound/effects/wsola.py` |
| SP-143 | Neural GAN Vocoder Synthesis (GANV) | absolute · Synthesis Engines | `sound/synthesis/gan_vocoder.py` |
| SP-144 | PadSynth Wavetable Synthesis (PADS) | absolute · Synthesis Engines | `sound/synthesis/padsynth.py` |
| SP-145 | Church Bell Physical Synthesis (CBPS) | absolute · Synthesis Engines | `sound/synthesis/church_bell.py` |
| SP-146 | Sound Texture Synthesis via Filter Statistics (STS) | absolute · Synthesis Engines | `sound/synthesis/texture_statistics.py` |
| SP-147 | Handpan/Steelpan Spherical-Shell Modal Synthesis | absolute · Synthesis Engines | `sound/synthesis/handpan_shell.py` |
| SP-148 | Velvet Noise Reverb (FVNR) | absolute · Post-Processing/DSP | `sound/effects/velvet_reverb.py` |
| SP-149 | Micro-Bubble Resonance Synthesis (MBRS) | absolute · Synthesis Engines | `sound/synthesis/bubble_resonance.py` |
| SP-150 | Helmholtz Cavity Resonance Synthesis (HCRS) | absolute · Synthesis Engines | `sound/synthesis/helmholtz_cavity.py` |
| SP-151 | SVD Subspace Processing | absolute · Post-Processing/DSP | `sound/effects/svd_subspace.py` |
| SP-152 | Tube Preamp Emulation | absolute · Post-Processing/DSP | `sound/effects/tube_preamp.py` |
| SP-153 | Sidechain Compressor | absolute · Post-Processing/DSP | `sound/effects/sidechain_compressor.py` |
| SP-154 | Multi-Tap Cross-Feedback Delay | absolute · Post-Processing/DSP | `sound/effects/multitap_delay.py` |
| SP-155 | De-Esser / Sibilance Suppression (DEES) | absolute · Post-Processing/DSP | `sound/effects/deesser.py` |

None force-registered into SCALE. None of the candidate modules present yet.

## Skipped (dedup / sanity gate)

None. All 29 code-target candidates (14 numeric + 15 HC) passed the gate:
standalone method file present + DB summary-table row present. SP-142..155 also
verified (sound_method files + `methods_db.md` rows) but are noted-only by design.

## Test result

```
/opt/data/micromamba/envs/musicom/bin/python -m pytest tests/test_selector_step2.py tests/test_paths_step1.py -q
→ 32 passed
```

SCALE-count assertion in `tests/test_paths_step1.py::test_scale_counts_match_plan`
updated:

| Level | before | after | delta |
|---|---|---|---|
| L4 | 91 | 102 | +11 (147/152/153/154 numeric; ABS-145 abstract; HC-096/097/101/102/105/106 human) |
| L3 | 93 | 109 | +16 (148/150/155/156 numeric; ABS-143/146/151 abstract; HC-093/094/095/098/099/100/103/104/107 human) |
| L2 | 22 | 22 | 0 |
| L1 | 14 | 16 | +2 (144/149 numeric) |

## Skill master-map index

Updated `/opt/data/hermes_persistent/skills/musicom-method-master-map/references/methods/index.md`
Master Map list with the 29 new IDs.

## Commit

- Repo: `/opt/data/repos/musicom`
- Files: `workflows/paths.py`, `generators/generator_registry.py`, `tests/test_paths_step1.py`
- Not pushed (daily repo-sync owns pushing).
- No prose files under `projects/` committed (daily sync owns those).
