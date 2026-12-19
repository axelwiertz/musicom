# REPORT — 353 HipHop Ostinato Rework

**Rework job (senior rework agent) · 2026-12-19 · Source: 291-hiphop-ostinato-loop**

## 1. Selection + audit

Random selection landed on **291-hiphop-ostinato-loop** (HipHop, Method 015
Ostinato Constraint Writing, A natural minor, 92 BPM, aabb 16 bars).

| Standard | Result |
|---|---|
| 1. Engine (UnitMatrixComposer) | **PASS** |
| 2. Zero-drift (voice tracks equal len) | **PASS** (all 4 @ 30720 ticks) |
| 3. Rhythm-grid sync (16th) | **PASS** (perfect: 0 off-grid) |
| 4. ≥4 voice tracks | **PASS** (4 voices) |
| 5. Two-phase artifacts | **PASS** (phase1 + perfect + humanized) |
| 6. provenance.json + index.html | **FAIL** — `index.html` missing (README also missing) |

**Redesign required: NO.** Musical content is fully engine-compliant; the only
gap is a documentation sidecar. Extension selected — identity preserved as DNA
seed, new version adds length + variation.

## 2. What changed (extension)

| Axis | 291 (source) | 353 (rework) |
|---|---|---|
| Form | aabb — **16 bars** | aabbcc — **24 bars** |
| Lead variation passes | 4 | **6** (+ inversion, + augmentation) |
| Voices | 4 | **5** (+ trumpet counterline) |
| Harmony voicing | hand-rolled DEGREES pad | **engine harmoniser (chordarp)** |
| Doc sidecar | missing index.html | index.html + README + audit.json |

## 3. Concept

- **Key**: A natural minor (A B C D E F G, PCs {0,2,4,5,7,9,11})
- **Tempo**: 92 BPM · 4/4 · 480 TPB (bar 1920, 8th 240, 16th 120)
- **Method**: 015 Ostinato Constraint Writing — static lower-voice ostinato,
  variations on top.
- **Harmoniser**: `chordarp` (ChordDrivenArranger), selected via
  `select_harmonizer("015", rng)` with seed 20261219; `compose_order_for` →
  **harmony-first**.
- **Generative signature** (self-described — method 015 is spec-only, not in
  `METHOD_SIGNATURE`): *static 8th-note bass ostinato cell (root/fifth/octave)
  + six lead variation passes (theme / diminution / register-shift /
  retrograde / inversion / augmentation).*

## 4. Voices

| Voice | Instrument | Prog | Ch | Role |
|---|---|---|---|---|
| Lead | Flute | 73 | 0 | six variation passes |
| Counter | Trumpet | 56 | 1 | diatonic call-response (scale-only) |
| Bass | Synth Bass 1 | 38 | 2 | static ostinato |
| Pad | Rhodes | 4 | 3 | harmoniser-voiced arpeggiated harmony |
| Drums | Drum Kit | — | 9 | boom-bap |

## 5. Six lead variation passes (the "more variation")

| Section | Op | Onsets | Register |
|---|---|---|---|
| A (0-3) | theme | 8 | +0 |
| A (4-7) | diminution (2×) | 16 | +0 |
| B (8-11) | register-shift + new contour | 16 | +12 |
| B (12-15) | retrograde (sparse) | 8 | +0 |
| C (16-19) | **inversion** (new) | 16 | +0 |
| C (20-23) | **augmentation** (new, whole-note) | 4 | +12 |

The counterline (trumpet) enters B and C sections as a diatonic call-response,
audited **in-scale only** per the counterline contract (`chord_pcs_by_bar=None`).

## 6. Harmony (per-section harmoniser regions)

Seeded functional walk in A natural minor (cadence-closed). Per-bar degrees:

```
A (0-3):   i  VI i  iv
A (4-7):   v  i  iv i
B (8-11):  v  i  VI v
B (12-15): VI iv i  v
C (16-19): VI iv v  VI
C (20-23): i  v  iv i
```

All chords are A-natural-minor diatonic triads (i=Am, VI=F, iii=C, iv=Dm, v=Em,
VII=G) — zero chromatic anywhere, so the tiered audit is airtight.

## 7. Tiered pitch discipline (Phase 3)

`ScaleQuantizer(root=57, scale="minor")` + `classify_weight`,
`strong_grid=(0,960)`, per-bar chord context from the harmoniser plan.

| Voice | audible | strong_ok | weak_in_scale | untagged_out | non_resolving | strong_viol |
|---|---|---|---|---|---|---|
| Lead | 68 | 44 | 24 | 0 | 0 | 0 |
| Counter | 32 | 0 | 32 | 0 | 0 | 0 |
| Bass | 210 | 48 | 162 | 0 | 0 | 0 |
| Pad | 747 | 126 | 621 | 0 | 0 | 0 |

**0 untagged-out-of-scale / 0 non-resolving / 0 strong violations** across all
four pitched voices.

## 8. Grid audit (perfect pre-humanize)

| Voice | 16th grid (120) | 8th grid (240) |
|---|---|---|
| Lead | 0/68 | 0/68 |
| Counter | 0/32 | 0/32 |
| Bass | 0/210 | 18/210 (16th pickups) |
| Pad | 0/747 | 357/747 (16th arpeggio) |

All voices **0 off-16th-grid** (the finest required grid).

## 9. Humanization (always-on, style-derived, seeded)

`HZ_SEED = 141828534` (= 20261219 × 7 + 1). Per-voice child seed = `HZ_SEED×101+row`.

| Voice | timing ms | vel σ | layback ms | mean shift (ticks) | max shift | vel delta |
|---|---|---|---|---|---|---|
| Lead | 4.0 | 7.0 | 6.0 | 3.96 | 10 | 6.28 |
| Counter | 4.0 | 8.0 | 6.0 | 4.06 | 9 | 7.03 |
| Bass | 5.0 | 4.0 | 8.0 | 6.30 | 16 | 3.08 |
| Pad | 4.0 | 5.0 | 6.0 | 5.88 | 11 | 3.87 |
| Drums | 2.0 | 4.0 | 0.0 | **0.93** | 4 | 3.04 |

Drums anchor tightest; bass lays back (+8 ms) — instrument-role DNA contract holds.

## 10. Render + master

SoundFont FluidR3_GM.sf2. Target `target_for_style("hiphop")` = −9.0 LUFS, −1 dBTP.

| Version | LUFS | dBTP | silence | OGG | WAV |
|---|---|---|---|---|---|
| perfect | −9.57 | −1.0 | 3.67 % | 496,193 B | 11,489,324 B |
| humanized | −9.65 | −1.0 | 3.71 % | 501,823 B | 11,489,836 B |
| phase1 | −9.29 | −1.0 | 4.40 % | 620,872 B | 11,483,692 B |

Silence ratio is the ~2 s reverb tail after the last note (no mid-track gaps).
Peak sits at the −1 dBTP ceiling (hiphop = dynamic/percussive style).

## 11. Verification summary

- **5 voice tracks** (+ tempo) → MIDI has 6 tracks
- **zero-drift**: all voice tracks full padded length = 46080 ticks (perfect & humanized)
- **off-grid**: perfect == 0, humanized == 1287 (>0, proves jitter ran)
- **tiered harmony 0/0/0** across Lead/Counter/Bass/Pad
- **silence ratio** 3.67 / 3.71 / 4.40 % (reverb tail only, < 30%)
- **post-master LUFS** −9.57 / −9.65 / −9.29 (≈ −9 target), true peak −1.0 dBTP
