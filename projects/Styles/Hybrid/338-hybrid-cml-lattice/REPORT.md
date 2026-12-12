# 338-hybrid-cml-lattice — REPORT

**Nightly composition job (ID 1fc3fd65d359) · 2026-12-11 · Method 070 (concrete layer).**

## 1. Selection (LAYERED METHODOLOGY)

| Field | Value |
|---|---|
| Style | **Hybrid** (from `/opt/data/projects/Styles/Hybrid/`) |
| Method | **070 — Coupled Map Lattice Composition (CML-C)** (Nature-Led / spatiotemporal chaos) |
| Layer | **concrete** (weekly abstract cadence ~1/7; this draw was concrete) |
| Form | **intro-verse-chorus-bridge-outro** → Intro(4) · Verse(8) · Chorus(8) · Bridge(4) · Outro(4) = **28 bars** |
| Harmoniser | **satb** (`select_harmonizer("070", Random(raw_seed))` → "satb") |
| compose order | **lead-first** (compose the lead, then harmonise under it) |
| Key | **F major** (ionian), pc {0,2,4,5,7,9,10}, tonic F=5 |
| Tempo | **92 BPM**, 4/4, 480 TPB, BAR=1920, quarter=480, 8th=240, 16th=120 |
| Seed | `raw_seed = 2026121123` · `hz_seed = 88851` |

Methods excluded (used last ~7 days): 007, 011, 019, 023, 025, 026, 035, 036,
037, 040, 042, 043, 053, 060, 067, 069, 075, 077, 086, 091, 112, 117, 126,
129, 132, 134, 136, 139, 141, 144. (070 CML-C is not in the window — fresh draw.)

### Why this differs from last night

Last night (336, Cinematic) exercised **040 Perlin Noise** — a *continuous
gradient-noise fBm field* over a cinematic-build form, with the **functional**
harmoniser (harmony-first). Tonight (338, Hybrid) exercises **070 Coupled Map
Lattice** — a *spatially-extended dynamical system* (a ring of diffusively
coupled logistic maps) whose *cluster synchronisation and spatiotemporal
fluctuation* drive pitch/velocity/rhythm, over a verse-chorus form, with the
**satb** harmoniser (lead-first). Single-field noise vs many-body coupled chaos;
pad-driven harmony vs melody-derived four-part voice-leading.

## 2. Method — Coupled Map Lattice Composition (070, Nature-Led, concrete)

A ring of L=8 sites, each a logistic map `f(x)=r·x·(1-x)` (r=3.8), diffusively
coupled:

```
x_i(t+1) = (1-eps)·f(x_i(t)) + (eps/2)·( f(x_{i-1}(t)) + f(x_{i+1}(t)) ),  eps=0.3
```

One integration step per 8th note (224 steps over 28 bars). CML→music mapping
(faithful to the method spec):

- **site state (argmax)** → lead melodic contour (register-folded to the
  8-scale-degree F-major pitch ring F4…F5);
- **state magnitude** → velocity (dynamics swell 52…102);
- **spatiotemporal std (fluctuation)** → texture/arp gating (kalimba density);
- **cluster synchronisation** (connected groups of sites > thr) → per-bar
  voicing richness;
- **Kaneko regime** (frozen/pattern/turbulent) → macro-form energy (sparse
  intro/outro → turbulent chorus/bridge).

## 3. Two-phase architecture

### Phase 1 (raw) — `338-hybrid-cml-lattice-phase1.mid`
Single flute voice. Unquantized CML argmax contour: chromatic detune (±1
semitone → off-scale leak), off-grid jittered onsets (±30 ticks), no harmony,
no chord snap. The raw spatiotemporal character (**222/224 off-grid**,
**68/224 off-scale** — see §6.1), the non-diatonic leak that phase 2 removes.

### Phase 2 (rules) — `-perfect.mid` + `-humanized.mid`
4-voice Hybrid texture. Lead/texture/bass snap to the functional plan's chord
tones per bar on the 8th grid. Harmony voice = the **SATB harmoniser's
`voice()`** (melody-derived four-part block under the lead: alto+tenor+bass;
soprano doubles the lead and is dropped). Bass/texture/harmony carry zero
chromatic.

## 4. Harmonic plan (sATB.plan → seeded functional tonal-gravity walk)

Style "hybrid" has no `PROGRESSIONS` flavor, so the SATB `plan()` (delegating
to the functional template with `seed != 0`) emits a seeded tonal-gravity
degree walk over 28 bars, cadence-closed **V → I** (bar 27 C → bar 28 F):

```
I V I vi IV V I IV ii I vi V vi V iii IV ii IV ii V I ii V I IV ii V I
F C F Dm Bb C F Bb Gm F Dm C Dm C Am Bb Gm Bb Gm C F Gm C F Bb Gm C F
```

All diatonic to F major; roots: F(53) C(60) D(62) Bb(58) G(55) A(57) Gm/Am minor.

## 5. Voices + instruments (registry)

| Voice | Instrument | Program | Channel | Role |
|---|---|---|---|---|
| Lead | Flute | 73 | 0 | CML argmax contour → chord-tone snap |
| Harmony | String Ensemble 2 | 49 | 1 | SATB `voice()` (alto+tenor+bass) |
| Bass | Double Bass | 43 | 2 | functional root, root+octave, sustained |
| Texture | Kalimba | 108 | 3 | 8th arpeggio gated by CML fluctuation |

No channel-9 drum kit — all four voices pitched and audited.

## 6. Verification (real numbers)

### 6.1 Grid audit (off-8th / off-16th, pitched voices — readback via mido)
- **phase1**: 222/224 off-8th, 68/224 off-scale (raw — correct)
- **perfect**: **0/810** off-8th, **0/810** off-16th ✓ (grid-locked)
- **humanized**: **734/810** off-8th (>0 — proves the humanizer ran) ✓

### 6.2 Harmony audit (`audit_voice`, tiered pitch discipline)
| Voice | audible | strong_ok | weak_in_scale | untagged_out | non_resolving | strong_viol | VERDICT |
|---|---|---|---|---|---|---|---|
| Lead | 224 | 56 | 168 | 0 | 0 | 0 | PASS |
| Harmony | 440 | 111 | 329 | 0 | 0 | 0 | PASS |
| Bass | 56 | 56 | 0 | 0 | 0 | 0 | PASS |
| Texture | 90 | 23 | 67 | 0 | 0 | 0 | PASS |

0 untagged out-of-scale, 0 non-resolving, 0 strong violations. Lead/texture/bass
audited against the functional plan's per-bar chord (in-scale AND in-chord);
Harmony is melody-derived (SATB), audited for diatonic in-scale purity.

### 6.3 Humanization (seed 88851, per-voice `seed*101+row`)
| Voice | seed | n | mean abs shift (ticks) | max shift | vel delta | sigma (ticks) |
|---|---|---|---|---|---|---|
| Lead | 8973951 | 224 | 3.21 | 10 | 5.79 | 5.15 |
| Harmony | 8973952 | 440 | 3.83 | 12 | 4.66 | 5.15 |
| Bass | 8973953 | 56 | **7.55** | 19 | 5.68 | **7.36** |
| Texture | 8973954 | 90 | 3.41 | 11 | 4.72 | 5.15 |

Bass lays back most (largest mean shift + sigma — `DOUBLE_BASS` layback DNA of
10 ms/8 ms); the three melodic/plucked voices share the style-derived profile
(sigma 5.15 ticks).

### 6.4 Zero-drift
All three MIDIs: note tracks equal padded length **53760 ticks** (28 bars ×
1920). Terminal landmark `MusicEvent(0,0,section_len-1,section_len)` intact.
`validate()` returned True for both phases.

### 6.5 Loudness (post-master, `target_for_style("hybrid")` → default **-14 LUFS**)
| Artifact | integrated LUFS | true peak | duration | silence | ogg bytes |
|---|---|---|---|---|---|
| phase1 | -14.00 | -3.39 dBTP | 75.45 s | 4.2% | 681 417 |
| perfect | -14.00 | -3.58 dBTP | 80.65 s | 7.9% | 561 005 |
| humanized | -14.00 | -2.77 dBTP | 80.65 s | 8.2% | 560 068 |

"hybrid" has no entry in the genre LUFS map → unknown/default target **-14 LUFS**.
All three hit -14.00 LUFS; true peaks sit below the -1 dBTP ceiling (correct
for a dynamic flute/strings/kalimba texture — the limiter is a ceiling, not a
target). Silence all < 30% (no mid-track gaps).

## 7. Files

| Path | Size |
|---|---|
| `MIDI/338-hybrid-cml-lattice-phase1.mid` | 1 948 B |
| `MIDI/338-hybrid-cml-lattice-perfect.mid` | 6 626 B |
| `MIDI/338-hybrid-cml-lattice-humanized.mid` | 6 604 B |
| `Audio/338-hybrid-cml-lattice-phase1.ogg` | 681 417 B |
| `Audio/338-hybrid-cml-lattice-perfect.ogg` | 561 005 B |
| `Audio/338-hybrid-cml-lattice-humanized.ogg` | 560 068 B |
| `Analysis/grid_visualization.txt`, `grid_visualization_phase1.txt` | — |
| `Analysis/summary.json`, `Audio/render_report.json` | — |
| `README.md`, `index.html` (VoltAgent dashboard) | — |

Each MIDI has a `provenance.json` sidecar (phase=1 raw / phase=2 perfect /
phase=2 humanized, method 070 CML-C, humanize seed + per-voice profiles).
Raw WAVs removed post-master (gitignored); compressed OGG + MIDI retained.

## 8. Safe / status

Composed, validated (zero-drift + grid + tiered harmony), dual-version
exported, rendered (FluidR3_GM, dry `-R no -C no`), mastered to -14 LUFS,
OGG encoded, verified. All engine paths used (`UnitMatrixComposer`,
`export_dual`, `audit_voice`, `harmonizer_plan`, `SATBHarmonizer.voice`).
No raw MIDI authoring (mido used for reading/verification only).
