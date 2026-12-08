# 332-ambient-costas-array — REPORT

**Nightly composition job (ID 1fc3fd65d359) · 2026-12-08 · Method 112 (concrete layer).**

## 1. Selection (LAYERED METHODOLOGY)

| Field | Value |
|---|---|
| Style | **Ambient** (from `/opt/data/projects/Styles/Ambient/`) |
| Method | **112 — Costas Array Distinct-Displacement Composition (CADDC)** (Rules-Based / combinatorial construction) |
| Layer | **concrete** (weekly abstract cadence ~1/7; this draw was concrete, draw ≈ 0.999) |
| Form | **through-composed** → `form_to_sections` → 6 sections S1–S6 × 4 bars = **24 bars** (via `pick_form("ambient")`) |
| Harmoniser | **functional** (template source; `select_harmonizer("112", Random(raw_seed))` → "functional" — 112 has no harmonic phase-1 reading, so the method-source option is dropped) |
| compose order | **harmony-first** (Functional establishes the I–V–vi–IV plan first, lead snaps onto it) |
| Key | **F major** (ionian), pc {0,2,4,5,7,9,10}, tonic F=5 |
| Tempo | **72 BPM**, 4/4, 480 TPB, BAR=1920, quarter=480, 8th=240, 16th=120 |
| Seed | `raw_seed = 2026120823` |

Methods excluded (used last ~7 days): 007, 011, 019, 023, 025, 026, 035, 036,
037, 042, 043, 053, 060, 067, 069, 075, 077, 086, 117, 126, 132, 134, 136,
139, 141, 144.

### Why this differs from last night

Last night (330, Blues) used method 043 (Lorenz chaotic attractor, Nature-Led)
with the **satb** harmoniser in **lead-first** order — a melody-derived,
four-part voice-led texture over a deterministic chaotic contour. Tonight
(332, Ambient) uses method 112 (Costas array, Rules-Based combinatorial) with
the **functional** harmoniser in **harmony-first** order — an established
I–V–vi–IV pad bed under a distinct-displacement melody whose six sections are
dihedral morphs of a single 12-note array. Chaos (043) → combinatorics (112);
SATB texture → functional pad.

## 2. Method — Costas Array Distinct-Displacement Composition (112, Rules-Based, concrete)

A **Costas array** is an n×n grid with n dots, exactly one per row and one per
column, such that all n(n−1)/2 displacement vectors (lag, interval) between
pairs of dots are pairwise distinct. Used here: the **Welch construction**
(prime p=13, primitive root g=2), order n=12:

```text
dots = (i, g^i mod 13) for i = 0..11
y-sequence (sorted by time x) = [0, 1, 3, 7, 2, 5, 11, 10, 8, 4, 9, 6]
```

Every pair of notes therefore has a unique (time-lag, pitch-interval)
signature — **no interval repeats at any fixed lag**. This is the melodic DNA.
Per the method's "dihedral/time-reversal/pitch-inversion morphs = sections", the
6 sections restate the array as morphs:

| Section | Morph | y-sequence |
|---|---|---|
| S1 | identity | 0 1 3 7 2 5 11 10 8 4 9 6 |
| S2 | retrograde | 6 9 4 8 10 11 5 2 7 3 1 0 |
| S3 | inversion | 11 10 8 4 9 6 0 1 3 7 2 5 |
| S4 | retro-inversion | 5 2 7 3 1 0 6 9 4 8 10 11 |
| S5 | transpose (+3) | 3 4 6 10 5 8 2 1 11 7 0 9 |
| S6 | reprise | 0 1 3 7 2 5 11 10 8 4 9 6 |

## 3. Two-phase architecture

### Phase 1 (raw) — `332-ambient-costas-array-phase1.mid`
Single celesta voice, 72 events (12/section × 6). Chromatic float pitch
`pitch = 72 + y` (72–83), off-grid onset jitter (±30 ticks), velocity wobble.
Own zero-drift gate → validates, exports. **70/72 onsets off-8th** (raw, by
construction — the point of phase 1).

### Phase 2 (rules) — `-perfect.mid` + `-humanized.mid`
Four-voice ambient texture, every pitched onset snapped to the 8th grid,
all notes snapped to chord tones (in-scale AND in-chord):

1. **CostasLead** — Celesta (8). Costas contour → nearest chord tone in
   register, 8th-grid. 72 notes.
2. **Harmony** — Warm Pad (89). Voiced by the **Functional harmoniser**
   (`HVOICE.voice(_full_plan, key="F", seed=…)`), one sustained triad per bar,
   snapped to register + chord tones. 72 notes.
3. **Bass** — Synth Bass 1 (38). Root sustained per bar + fifth at beat 2.5
   (via `chord_tones`, never literal +7). 48 notes.
4. **Shimmer** — Glockenspiel (9). Sparse high chord tones (3rd+5th up an
   octave) on weak beats. 48 notes.

No drums (ambient = unpitched kit omitted by design).

## 4. Grid audit (pre-humanization)

| Voice | off-8th | off-16th |
|---|---|---|
| Perfect layer (all pitched, 240 notes) | **0 / 240** | **0 / 240** |

Grid sync is exact — the 024 off-8th bug class (unquantized slot division)
does not recur; every pitch onset is a multiple of 240 (and 120).

## 5. Harmony audit (tiered, `workflows.pitch_audit.audit_voice`)

| Voice | audible | strong_ok | weak_in_scale | untagged_out | tagged_non_resolving | strong_viol | collisions | PASS |
|---|---|---|---|---|---|---|---|---|
| CostasLead | 72 | 24 | 48 | 0 | 0 | 0 | 0 | ✅ |
| Harmony | 72 | 72 | 0 | 0 | 0 | 0 | 0 | ✅ |
| Bass | 48 | 24 | 24 | 0 | 0 | 0 | 0 | ✅ |
| Shimmer | 48 | 0 | 48 | 0 | 0 | 0 | 0 | ✅ |

All voices: **0 untagged out-of-scale, 0 non-resolving, 0 strong violations.
No chromatic ornaments needed** — bass/pad/shimmer stay chromatic-free, and
the lead snaps fully to chord tones (all F-major diatonic, so in-scale ∧
in-chord simultaneously).

## 6. Humanization + dual-version (export_dual)

`hz_seed = 55433` (md5 of style+key+bpm+bars+project). Per-voice child seeds
`seed*101+row`. Style profile `profile_for_style("ambient")` + per-instrument
`humanize_dna`.

| Voice | seed | n | mean_abs_shift (ticks) | max_abs_shift | mean_vel_delta | timing_σ (ticks) |
|---|---|---|---|---|---|---|
| CostasLead | 5598733 | 72 | 1.97 | 7 | 4.29 | 3.46 |
| Harmony | 5598734 | 72 | 2.26 | 5 | 3.07 | 3.46 |
| Bass | 5598735 | 48 | 5.35 | 11 | 3.06 | 2.88 |
| Shimmer | 5598736 | 48 | 3.02 | 11 | 3.98 | 3.46 |

Bass lays back hardest (mean 5.35, max 11 — its 8 ms layback), melodic voices
stay tight. **Perfect = 0 off-8th / humanized = 205/240 off-8th** — the
humanizer demonstrably ran, without breaking the zero-drift gate.

## 7. Zero-drift + file verification

| Artifact | MIDI bytes | unique track lengths | off-8th | OGG bytes |
|---|---|---|---|---|
| phase1 | 773 | 1 | 70/72 | 762,547 |
| perfect | 2133 | 1 | 0/240 | 636,679 |
| humanized | 2149 | 1 | 205/240 | 639,904 |

All three: `unique_track_lengths == 1` (zero drift), all > 40 bytes.

## 8. Render + master (FluidSynth → master → Opus OGG)

Soundfont `FluidR3_GM.sf2` (via `discover_soundfont()`), dry (`-R no -C no`).
Mastered to `target_for_style("ambient") = −18 LUFS`, −1 dBTP ceiling.

| Artifact | target LUFS | integrated LUFS | true peak dBTP | duration | silence |
|---|---|---|---|---|---|
| phase1 | −18 | −18.24 | −1.27 | 82.83 s | 38.8% |
| perfect | −18 | −18.00 | −3.72 | 85.00 s | 5.6% |
| humanized | −18 | −18.00 | −3.12 | 85.00 s | 5.8% |

True peak sits below the −1 ceiling (−3.72/−3.12 dBTP) — correct for a dynamic
ambient texture mastered to −18 LUFS (the ceiling is a limit, not a target).
Phase-1 silence (38.8%) is the raw single-voice draft, expected; the full
texture lands at 5.6% (no mid-track gaps → per-second RMS is music, not
digital silence).

## 9. Files

| Path | Size |
|---|---|
| `MIDI/332-ambient-costas-array-phase1.mid` (+ .provenance.json) | 773 B |
| `MIDI/332-ambient-costas-array-perfect.mid` (+ .provenance.json) | 2133 B |
| `MIDI/332-ambient-costas-array-humanized.mid` (+ .provenance.json) | 2149 B |
| `Audio/…-phase1.ogg` | 762,547 B |
| `Audio/…-perfect.ogg` | 636,679 B |
| `Audio/…-humanized.ogg` | 639,904 B |
| `Analysis/grid_visualization.txt`, `grid_visualization_phase1.txt`, `summary.json` | — |
| `REPORT.md`, `README.md`, `index.html` | — |

## 10. Fixes applied during the run

1. **Shimmer off-8th onset (24/240 flagged)** — initial shimmer second note used
   onset `3*QUARTER + EIGHTH//2` (1560 = off-8th). Corrected to
   `3*QUARTER + EIGHTH` (1680, 8th-aligned) → perfect layer returned to
   **0 off-8th / 0 off-16th**.

No harmonic or drift violations arose; the bass fifth is resolved via
`chord_tones` (not literal `root+7`), so the dim-degree pitfall is structurally
impossible here (F-major I–V–vi–IV has no dim chord, but the safe path is
taken regardless).
