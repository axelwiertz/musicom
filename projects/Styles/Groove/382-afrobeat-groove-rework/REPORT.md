# REPORT — 382-afrobeat-groove-rework

Autonomous nightly **rework agent**, 2027-01-02. Rework of `020-afrobeat-groove`
via the generic engine entry point `compose_nightly()` (no bespoke fill loop).

## 0. Source + audit

- **Chosen source:** `/opt/data/projects/Styles/Groove/020-afrobeat-groove`
  (Afrobeat groove, hand-rolled `music21` 2-bar loop, Cm–F–Bb–Eb vamp, 110 BPM).
- **Audit verdict (current standards):**

| # | standard | result |
|---|---|---|
| 1 | engine-authored (UnitMatrixComposer / compose) | **FAIL** — raw music21 note loop |
| 2 | zero-drift (voice tracks equal length) | **FAIL** — absolute lengths 90720/85680/70560 ticks (TPB 10080) |
| 3 | 480-tick grid | **FAIL** — TPB 10080, not on the 16th grid |
| 4 | ≥ 4 voice tracks | PASS — 5 voices |
| 5 | `<id>.mid` + `<id>-phase1.mid` | **FAIL** — no phase-1 twin |
| 6 | provenance.json + index.html | **FAIL** — provenance.json missing |

- **Decision:** **full redesign + extension** (4 of 6 standards fail → redesign).
  Identity preserved = genre (afrobeat → funk engine flavour), key (C minor),
  tempo (110 BPM). Realization (form/harmony/variation/dual-export/provenance)
  delegated to the engine. See `020-afrobeat-groove/Analysis/rework_audit.json`.

## 1. Extension design

| Axis | 020 (source) | 382 (this) |
|---|---|---|
| Form | 1 × 2-bar loop | **4 sections** (intro–break–drop–outro) = **24 bars** |
| Method | none (hand roll) | **002 Markov** (concrete adapter; density follows intensity arc) |
| Harmony | 4 hardcoded triads | **engine** `functional` seeded walk → per-bar plan (C minor) |
| Voices | drums/bass/piano/horn/guitar | **5** funk palette (Clavi/Rhodes/Slap-Bass/Guitar/Drums) |
| Pitch discipline | none | chord-tone (strong) / scale (weak) snap → **0/0/0** |
| Render | single `.mid` | **dual** `-perfect` + `-humanized` + `-phase1` |
| Master | raw FluidSynth | `master()` → **−13 LUFS**, −1 dBTP ceiling |

## 2. Method + harmoniser

- **Method `002` Markov** (concrete `_MarkovMethod`); `registry_method("002")`
  resolved, no `raw_fn` needed. Melody/harmony/bass/arp walk pitch_index
  attracted to per-bar chord tones, emission probability following the
  bar-scoped **intensity arc** (`intensity="form"`).
- **Harmoniser `functional`** — `select_harmonizer("002", rng(382))` returned
  `functional` (seeded tonal-gravity walk, mode-resolved to C natural minor).
  No `PROGRESSIONS` flavour for afrobeat → deterministic-per-seed walk.
- **Swing** `form` (no-op for non-swing funk); **variation** `style-per-bar`.

## 3. Voices (funk palette, `afrobeat` → `funk` alias)

| Voice | Instrument | GM | Ch | Role |
|---|---|---|---|---|
| Lead | Clavi (Clavinet) | 7 | 0 | Markov melody (chord-tone snap) |
| Pad | Rhodes | 4 | 1 | `voice_harmonizer` functional pad |
| Bass | Slap Bass | 36 | 2 | Markov bass (chord-tone snap) |
| Arp | Clean Electric Guitar | 27 | 3 | Markov counterline |
| Drums | Drum Kit | — | 9 | funk groove (16th hats, snare 2&4, kick 1&3-and) |

## 4. Verification (REAL numbers — `Analysis/audit.json` + `render_stats.json`)

| Gate | phase1 | perfect | humanized |
|---|---|---|---|
| zero-drift (voice tracks equal len) | 1 track | 5 tracks = 46080 | 5 tracks = 46080 |
| off-grid 16ths (pitched, ch9 excl.) | 0 | **0** | **190** (jitter ran) |
| pitched onsets | 54 | 209 | 209 |
| tiered untagged out-of-scale | — | **0** | **0** |
| tiered tagged non-resolving | — | **0** | **0** |
| tiered strong violations | — | **0** | **0** |

**Intensity arc** (section-avg onsets/bar, perfect): Intro **26.8** →
Break **30.6** (peak) → Drop **28.9** → Outro **26.5** — rises into the middle,
releases in the outro.

### Audio (FluidR3_GM via `discover_soundfont()`, `master()` → −13.0)

| File | Duration | Silence | LUFS | True peak |
|---|---|---|---|---|
| `-phase1.wav` | 54.37 s | 26.1% (sparse raw draft, comparison-only) | −13.59 | −1.00 dBTP |
| `-perfect.wav` | 54.94 s | 4.6% | **−13.93** | −1.00 dBTP |
| `-humanized.wav` | 54.94 s | 4.5% | **−14.01** | −1.00 dBTP |

- No silent-render trap (full mix silence ≪ 30%); no noise (tonal structure
  guaranteed by chord/scale snap).
- LUFS lands ~1 dB under the −13.0 target because the **true-peak ceiling is
  binding** for this transient funk material (peak sits exactly at −1.00 dBTP)
  — documented `master()` behaviour, not a bug.

## 5. Artifacts

```
MIDI/afrobeat-002-phase1.mid      (raw Markov draft) + provenance
MIDI/afrobeat-002-perfect.mid     (grid-locked)      + provenance
MIDI/afrobeat-002-humanized.mid   (funk humanize)    + provenance
Audio/afrobeat-002-*.wav / .ogg   (mastered −13 LUFS)
Analysis/summary.json  audit.json  grid_visualization.txt  render_stats.json
README.md  REPORT.md  index.html (VoltAgent bg#050507 accent#00d992)
```

## 6. Notes

1. **`afrobeat` resolves through the `funk` alias** in instrumentation, rhythm,
   humanize, and (via explicit `target_for_style("funk")`) the −13 LUFS flavour;
   `target_for_style("afrobeat")` itself falls back to −14 (no literal key), so
   the funk target was passed explicitly to honour the afrobeat→funk identity.
2. **Method `012` (Euclidean) was tried first** (thematic afrobeat clave fit) but
   its adapter does not honour `_density_at`, so the `intensity="form"` arc had
   no effect on onset density (flat ramp). Switched to **`002` Markov**, whose
   adapter does follow the arc → a real rise/release shape (§4).
3. **`compose_nightly` output naming** is `<style>-<method>[-perfect/-humanized/-phase1].mid`
   (`afrobeat-002-*.mid`), consistent with the engine contract; the 3-digit
   project ID is carried by the folder `382-afrobeat-groove-rework`.

## 7. Delivery

Two listening artifacts (A/B the humanization): `-perfect.ogg` + `-humanized.ogg`
(both mastered). Editable MIDI for all three phases. Dashboard `index.html`.
