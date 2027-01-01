# REPORT — 379-african-contour-extension

Rework + **longer, more varied extension** of `105-african-contour` (Method 095
Contour Theory Composition, abstract layer). Autonomous nightly rework agent,
2027-01-01.

## 0. Source + audit

- **Chosen source:** `/opt/data/projects/Styles/African/105-african-contour`
  (Method 095 CTC, C major pentatonic, 112 BPM, 6×4=24 bars, 5 voices).
- **Audit verdict:** all 6 current standards **PASS** (engine-authored, zero-drift,
  grid-synced, ≥4 tracks, two-phase artifacts, provenance+index). See
  `105-african-contour/Analysis/rework_audit.json`.
- **Decision:** **extension** (no redesign) — preserve identity, grow form + vary.

## 1. Extension design

| Axis | 105 (source) | 379 (this) |
|---|---|---|
| Form | 6 × 4 = 24 bars | **8 × 4 = 32 bars** (adds `Interlude`, `Cascade`) |
| Contour vocab | 6 templates | **8** (+ `slide` `+--`, + `zag` `-+-`) |
| Register arc | C4→…→C5→C3 | C4→…→**C6**→C5→C3 (higher climax) |
| Density arc | max 2 motifs/bar | max **3** motifs/bar (Climax) |
| Harmony | hand-authored 4 palettes | **engine**: `select_harmonizer` → `harmonizer_plan` → per-bar pentatonic palette |
| Voices | 5 | **6** (+ `Pad` voiced from `voice_harmonizer`) |
| Pitch discipline | uniform chord snap | **two-tier** strong→scale+chord / weak→scale |
| Render | single `.mid` | **dual** `-perfect.mid` + `-humanized.mid` |
| Master | raw FluidSynth | `master()` → −14 LUFS |

## 2. Method + harmonizer

- **Method 095 CTC** (abstract layer). Generative signature: `generative_signature("095")`
  → `"095"` (spec-only, not in `METHOD_SIGNATURE` table → **self-described**):
  *contour prototypes (CSeg rank permutations) transformed under the dihedral
  group {id, I, R, RI}, realized onto C major pentatonic; macro-form carried by
  contour tension + register + density arcs.*
- **Harmonizer:** `functional` (selected by `select_harmonizer("095", rng)` with
  seed 379). Compose order: **harmony-first** (`compose_order_for`).
- **Harmony plan:** `harmonizer_plan("functional", key="C", style="african",
  seed=379)` → 32-bar seeded tonal-gravity walk (no `PROGRESSIONS` flavor for
  African → seeded functional walk), degree sequence begins `I V I IV I ii I
  IV ii I IV I ii I V I V I iii IV V vi V vi ii I vi I V I V I`. Each major-key
  root is mapped to the nearest C-pentatonic palette (`C/D/Am/G`), preserving
  pentatonic identity (no F/B introduced).

## 3. Voices / instruments (registry)

| Voice | Instrument | GM | Ch | Role |
|---|---|---|---|---|
| Kalimba | KALIMBA | 108 | 0 | lead contour (two-tier snap) |
| Flute | FLUTE | 73 | 1 | call/response (I contour, upper reg) |
| Marimba | MARIMBA | 12 | 2 | 3-3-2 bell, chord tones |
| Pad | Pad 2 (warm) | 90 | 3 | `voice_harmonizer().voice()` → pent snap |
| Bass | DOUBLE_BASS | 43 | 4 | root+fifth, chord-tone snapped |
| Drums | DRUM_KIT | — | 9 | djembe kick/slap/cowbell/shaker |

## 4. Verification (REAL numbers — `Analysis/audit.json` + `render_stats.json`)

| Gate | phase1 | perfect | humanized |
|---|---|---|---|
| `validate()` | PASS | PASS (×2) | PASS |
| Zero-drift | 1 track = 61440 | 6 tracks = 61440 | 6 tracks = 61440 |
| Off-grid (pitched, ch9 excl.) | 234 (raw) | **0** | **634** (jitter ran) |
| Tiered: untagged out-of-scale | — | **0** | **0** |
| Tiered: tagged non-resolving | — | **0** | **0** |
| Tiered: strong violations | — | **0** | **0** |

### Audio (FluidR3_GM via `discover_soundfont()`, mastering `master()` → −14.0)

| File | Duration | Silence | LUFS | True peak |
|---|---|---|---|---|
| `-phase1.wav` | 74.28 s | 8.50% | −15.02 | −1.00 dBTP |
| `-perfect.wav` | 74.33 s | 7.25% | **−14.00** | −1.00 dBTP |
| `-humanized.wav` | 74.34 s | 7.33% | **−14.00** | −1.41 dBTP |

- No silent-render trap (silence ≪ 30%), no noise renders (tonal structure
  guaranteed by pentatonic snap + chord-tone discipline).
- Humanize statistics (`mean_abs_shift_ticks`): Bass 8.48, Pad 4.21, Flute 4.20,
  Marimba 4.15, Kalimba 4.13, Drums 1.22 — drums tightest, bass loosest (layback),
  matching per-role DNA.

## 5. Artifacts

```
MIDI/379-african-contour-extension-phase1.mid      (2089 B) + provenance
MIDI/379-african-contour-extension-perfect.mid     (10327 B) + provenance
MIDI/379-african-contour-extension-humanized.mid   (10292 B) + provenance
Audio/…-phase1.wav / .ogg    (13.1 MB / 1.05 MB) + provenance
Audio/…-perfect.wav / .ogg   (13.1 MB / 1.16 MB) + provenance
Audio/…-humanized.wav / .ogg (13.1 MB / 1.17 MB) + provenance
Analysis/grid_visualization.txt
Analysis/summary.json   (harmonizer + plan roots + sections)
Analysis/audit.json     (zero-drift / grid / tiered harmony)
Analysis/render_stats.json
compose.py  render_audio.py  verify.py
README.md  REPORT.md  index.html (VoltAgent)
```

## 6. Notes / fixes applied

1. **Bass fifth → chord-tone snap (fix).** First build snapped bass root/fifth to
   the pentatonic *scale* only; the seeded walk's `IV` (F) and `iii` (E) roots
   collapsed to non-palette tones (E ∉ `G`-palette) → 5 strong violations in the
   perfect render. Fixed by snapping bass root/fifth to the per-bar *chord-tone*
   palette (nearest low-register palette tone) — perfect now 0/0/0.
2. **`humanize` flips strong→weak on jittered onsets** (expected): perfect shows
   5→0 strong violations only because humanize jitters strong-beat onsets off
   the (0,960) grid, reclassifying them weak. Humanized tiered audit stays 0/0/0.
3. **Contour CSeg must be a rank permutation** — the planned `plateau [0,2,3,3]`
   (a "same" adjacency) is invalid for normalized rank sequences; replaced with
   `slide [0,3,2,1]` (`+--`, a distinct CAS from the 105 vocab) to add contour
   variety without breaking the CSeg invariant.

## 7. Delivery

Two listening artifacts (A/B the humanization): `-perfect.ogg` and
`-humanized.ogg` (both −14 LUFS). Editable MIDI for all three phases. Dashboard:
`index.html`.
