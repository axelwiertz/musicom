# REPORT — 324-ambient-nst-content-style

**Nightly composition job (ID 1fc3fd65d359) · 2026-12-02 · Method 042 (concrete layer).**

## 1. Selection (LAYERED METHODOLOGY)

Seeded `2026120223` random selection:

| | |
|---|---|
| Style | **Ambient** (random over genre folders; Axel + Kinderlied + recent Folk/Rock/Balfolk excluded) |
| Method | **042 — Neural Style Transfer for Music (NST)** (AI-Driven) |
| Layer | **concrete** (weekly abstract cadence ~1/7; this draw was concrete) |
| Form | **cinematic-build** → `Intro(4) Build(8) Rise(8) Peak(8) Resolve(4)` = **32 bars** (from `pick_form("ambient")`) |
| Key | **Ab major** (ionian) — warm ambient convention (4 flats) |
| Tempo | **85 BPM**, 4/4, 480 TPB |
| Harmoniser | **functional** (template source) → I–V–vi–IV in Ab (Ab–Eb–Fm–Db) |

Methods excluded (used last ~7 days): 007, 011, 019, 023, 025, 026, 035, 036,
037, 053, 067, 069, 075, 077, 086, 126, 132, 134, 139, 144.

### Why this harmoniser differs from last night

Method 042 (NST) carries **no harmonic phase-1 reading** — unlike 321's HMM-C
(which read harmony from the latent-state emission model). `select_harmonizer("042")`
therefore dropped the method source and drew the **functional** template
harmoniser, yielding the I–V–vi–IV cycle in Ab. Harmony is threaded **per bar**
through `harmonizer_plan(...)` and snapped to each bar's active chord, NOT one
chord per section. Source = **template**.

## 2. Method 042 — Neural Style Transfer (self-contained)

NST separates **content** ("what" is played) from **style** ("how" it is
dressed) and merges them. Self-contained interpretation:

- **Content** = a structural melodic skeleton: a **smooth degree contour** that
  rises through the cinematic arc to the Peak then falls back to the tonic
  (`SEC_ARC = {Intro:1, Build:3, Rise:5, Peak:6, Resolve:1}`). This is the
  "image content" — the melodic line to preserve.
- **Style** = the ambient texture envelope, transferred onto the content:
  - **Density** (onsets/bar): `{Intro:3, Build:4, Rise:4, Peak:5, Resolve:2}`
  - **Register** (+octave in Peak): `{Intro:0, Build:0, Rise:12, Peak:12, Resolve:0}`
  - **Velocity** (soft swelling): `{Intro:44, Build:52, Rise:58, Peak:66, Resolve:46}`
  - **Timbre**: airy Pan Flute + warm String Ensemble + Harp + soft Double Bass + Vibraphone sparkle.

**Phase 1 (raw content)** — single Pan Flute voice: the degree contour with
float (off-grid) onsets + ±1 chromatic micro-jitter, NO harmony, NO ambient
styling. This is the un-transferred content.

**Phase 2 (style transfer)** — the content pitch is snapped to each bar's chord
tone (in-scale AND in-chord), the onsets are snapped to the slow quarter grid,
and the line is re-voiced into the full 5-voice ambient texture. This is the
"content preserved, style applied" result.

## 3. Voices + instruments (from instrument registry)

| Voice | Instrument | Program | Channel | Role |
|---|---|---|---|---|
| Lead | Pan Flute | 75 | 0 | transferred content line |
| Pad | String Ensemble | 48 | 1 | sustained wide triads (whole bar) |
| Arp | Harp | 46 | 2 | sparse rotating arpeggio (3/bar) |
| Bass | Double Bass | 43 | 3 | soft root (beat 1) + fifth (beat 3) |
| Bell | Vibraphone | 11 | 4 | sparse high sparkle (Peak only) |

## 4. Harmony (per-bar functional)

`functional` harmoniser → **I–V–vi–IV**, repeated over 32 bars:

```
Ab  Eb  Fm  Db   (x8)
```

Degree/quality names (from the `HarmonyPlan` chord objects): I(Ab maj),
V(Eb maj), vi(Fm min), IV(Db maj).

## 5. Grid audit (pre-humanization)

| Voice | off-8th | off-16th | total |
|---|---|---|---|
| All pitched (perfect) | **0** | **0** | 398 |

Perfect layer is grid-locked: **0 off-8th, 0 off-16th**.

Humanized (expected >0 — proves the humanizer ran): **351 / 398 off-grid**.
Phase-1 raw (off-grid by construction): **124 / 128**.

## 6. Harmony audit (tiered — `workflows.pitch_audit.audit_voice`)

Every pitched note must be in-scale AND in-chord, or a tagged resolving
ornament. `untagged_out_of_scale` / `tagged_non_resolving` / `strong_violations`
MUST all be 0.

| Voice | audible | strong_ok | weak_in_scale | untagged_out | non_resolving | strong_viol | passes |
|---|---|---|---|---|---|---|---|
| Lead | 94 | 4 | 90 | **0** | **0** | **0** | ✅ |
| Pad | 128 | 128 | 0 | **0** | **0** | **0** | ✅ |
| Arp | 96 | 32 | 64 | **0** | **0** | **0** | ✅ |
| Bass | 64 | 32 | 32 | **0** | **0** | **0** | ✅ |
| Bell | 16 | 0 | 16 | **0** | **0** | **0** | ✅ |

Flat audit also clean: **0 scale violations, 0 chord violations** across all
398 pitched notes.

## 7. Humanization (dual-version contract)

`export_dual` — seed **40612**, style ambient + per-instrument DNA.

| Voice | mean shift (ticks) | max shift | vel delta | timing σ (ticks) |
|---|---|---|---|---|
| Lead | 3.04 | 10 | 5.13 | 4.08 |
| Pad | 3.27 | 9 | 4.95 | 4.08 |
| Arp | 3.28 | 10 | 4.95 | 4.08 |
| Bass | **5.50** | 16 | 4.89 | **6.80** |
| Bell | 2.19 | 6 | 3.13 | 4.08 |

Bass lays back (mean 5.5 vs lead 3.0, σ 6.8 vs 4.1) — the rhythm-section anchor
role, correct per instrument DNA. Timing σ ≈ 4.08 ticks ≈ 6 ms at 85 BPM
(ambient = loose/breathing, per `STYLE_HUMANIZE`).

## 8. Zero-drift status

All note tracks equal length **61440 ticks** (32 bars × 1920) — readback
confirmed via mido on perfect AND humanized (5 note tracks each = 61440; track
0 is the meta/tempo track). Engine `validate()` gated both phases.

## 9. Render + master (all three MIDIs → OGG)

Soundfont `FluidR3_GM.sf2` (discover_soundfont). Target `target_for_style("ambient")`
= **−18 LUFS**, ceiling −1 dBTP.

| version | LUFS | dBTP | silence | WAV | OGG |
|---|---|---|---|---|---|
| phase1 (raw) | −18.03 | −6.76 | 48.6% | 16.3 MB | 564 KB |
| perfect | −18.00 | −5.75 | 10.6% | 17.8 MB | 675 KB |
| humanized | −18.00 | −4.90 | 10.7% | 17.8 MB | 683 KB |

True peak sits below −1 dBTP (correct: ambient is quiet; the limiter is a
ceiling, not a target). Silence 48.6% in phase1 is the sparse single-voice raw
content; 10.6% in the full texture is tail padding + the sparse Peak-section gaps.

## 10. Fixes applied

None required — first pass passed every gate (0 off-grid, 0 out-of-key,
0 non-resolving, zero-drift, LUFS on target).

## 11. File paths

```
/opt/data/projects/Styles/Ambient/324-ambient-nst-content-style/
├── compose.py, render.py, verify.py
├── README.md, REPORT.md, provenance.json
├── MIDI/  -phase1.mid, -perfect.mid, -humanized.mid  (+ provenance sidecars)
├── Audio/ -phase1.ogg, -perfect.ogg, -humanized.ogg  (+ .wav masters)
└── Analysis/ grid_visualization.txt, grid_visualization_phase1.txt,
              compose_summary.json, render_report.json, verification.json
```
