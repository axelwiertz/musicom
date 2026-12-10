# 336-cinematic-perlin-noise — REPORT

**Nightly composition job (ID 1fc3fd65d359) · 2026-12-10 · Method 040 (concrete layer).**

## 1. Selection (LAYERED METHODOLOGY)

| Field | Value |
|---|---|
| Style | **Cinematic** (from `/opt/data/projects/Styles/Cinematic/`) |
| Method | **040 — Perlin Noise Composition (PNC)** (Nature-Led / gradient-noise fBm fields) |
| Layer | **concrete** (weekly abstract cadence ~1/7; this draw was concrete) |
| Form | **cinematic-build** → Intro(4) · Build(8) · Rise(8) · Peak(8) · Resolve(4) = **32 bars** |
| Harmoniser | **functional** (template source; `select_harmonizer("040", Random(raw_seed))` → "functional") |
| compose order | **harmony-first** (plan established, lead/arp/bass derived on top) |
| Key | **A major** (ionian), pc {1,2,4,6,8,9,11}, tonic A=9 |
| Tempo | **80 BPM**, 4/4, 480 TPB, BAR=1920, quarter=480, 8th=240, 16th=120 |
| Seed | `raw_seed = 2026121023` · `hz_seed = 47150` |

Methods excluded (used last ~7 days): 007, 011, 019, 023, 025, 026, 035, 036,
037, 042, 043, 053, 060, 067, 069, 075, 077, 086, 091, 112, 117, 126, 129,
132, 134, 136, 139, 141, 144. (040 Perlin is not in the window — fresh draw.)

### Why this differs from last night

Last night (334, Rock) exercised **129 Artin Braid Group** — a *discrete*
non-abelian *permutation* geometry (strand swaps = Stimmtausch) over a
verse-chorus rock form, with the **chordarp** harmoniser. Tonight (336,
Cinematic) exercises **040 Perlin Noise** — a *continuous* Nature-Led fBm
*field* (six independent gradient-noise fields drive pitch/onset/velocity/
density/bass/shimmer) over a **cinematic-build** form, with the **functional**
harmoniser. Discrete group theory vs continuous stochastic field; rock
backbeat vs ambient register swells.

## 2. Method — Perlin Noise Composition (040, Nature-Led, concrete)

Classic 1D Perlin gradient noise (permutation table + smoothstep fade) with
fractional Brownian motion (4 octaves, amplitude halving per octave). Six
independently-seeded fields map to musical parameters:

- **pitch**   → lead melodic contour (smooth, correlated, wandering)
- **onset**   → phase-1 micro-jitter (deliberately off-grid in the raw draft)
- **velocity**→ dynamics swell (58..102)
- **density** → rest gating (the line "breathes" between notes)
- **bass**    → root/fifth/octave choice for the low line
- **shimmer** → celesta arpeggio velocity

A per-section density map adds the narrative arc on top of the field: Intro
2 notes/bar, Build 3, Rise 4, Peak 4 (register pushed high), Resolve 2
(fading). Perlin supplies *how* the contour flows; the section map supplies
*where* energy concentrates.

## 3. Two-phase architecture

### Phase 1 (raw) — `336-cinematic-perlin-noise-phase1.mid`
Single flute voice. Unquantized float Perlin contour (71/106 off-8th), off-grid
onsets. No harmony, no chord snap — the raw fBm character.

### Phase 2 (rules) — `-perfect.mid` + `-humanized.mid`
4-voice Cinematic texture. Lead/shimmer/bass snap to chord tones (per-bar),
8th-grid snap. Harmony voice = the **functional harmoniser's `voice()`**
(sustained close-triad pad block per bar), then snapped to register + chord
tones. Bass/shimmer/harmony carry zero chromatic.

## 4. Harmonic plan (functional I–V–vi–IV, cadence closure)

```
I  V  vi IV  | I  V  vi IV | ...  tiled over 32 bars ...
A  E  F#m D    A  E  F#m D
```
Final two bars forced to **V → I** (E → A) for cadence closure.

Chord tones (root_midi): I=A(57) → (57,61,64), V=E(64) → (64,68,71),
vi=F#m(66) → (66,69,73), IV=D(62) → (62,66,69). All diatonic to A major.

## 5. Voices + instruments (registry)

| Voice | Instrument | Program | Channel | Role |
|---|---|---|---|---|
| Lead | Flute | 74 | 0 | fBm pitch contour → chord-tone snap |
| Shimmer | Celesta | 8 | 1 | 8th arpeggio gated by Perlin density |
| Harmony | String Ensemble | 49 | 2 | functional pad (harmoniser `voice()`) |
| Bass | Double Bass | 32 | 3 | slow root/fifth/octave, Perlin choice |

No channel-9 drum kit — a cinematic register-swell texture (all four voices
pitched, all audited).

## 6. Verification (real numbers)

### 6.1 Grid audit (off-8th / off-16th, pitched voices)
- **phase1**: 71/106 off-8th (raw — correct)
- **perfect**: **0/448** off-8th, **0/448** off-16th ✓ (grid-locked)
- **humanized**: **406/448** off-8th (>0 — proves the humanizer ran) ✓

### 6.2 Harmony audit (`audit_voice`, tiered pitch discipline)
| Voice | audible | strong_ok | weak_in_scale | untagged_out | non_resolving | strong_viol | VERDICT |
|---|---|---|---|---|---|---|---|
| Lead | 104 | 56 | 48 | 0 | 0 | 0 | PASS |
| Shimmer | 184 | 46 | 138 | 0 | 0 | 0 | PASS |
| Harmony | 96 | 96 | 0 | 0 | 0 | 0 | PASS |
| Bass | 64 | 64 | 0 | 0 | 0 | 0 | PASS |

0 untagged out-of-scale, 0 non-resolving ornaments, 0 strong violations across
all pitched voices. bass/pad/harmony carry zero chromatic (all chord-tone).

### 6.3 Humanization (seed 47150, per-voice `seed*101+row`)
| Voice | seed | n | mean abs shift (ticks) | max shift | vel delta | sigma (ticks) |
|---|---|---|---|---|---|---|
| Lead | 4762150 | 104 | 3.37 | 13 | 5.40 | 4.48 |
| Shimmer | 4762151 | 184 | 3.14 | 11 | 3.80 | 4.48 |
| Harmony | 4762152 | 96 | 3.07 | 10 | 4.15 | 4.48 |
| Bass | 4762153 | 64 | **6.81** | 22 | 4.81 | **6.40** |

Bass lays back most (largest mean shift + sigma — `DOUBLE_BASS` layback DNA);
melodic voices share the style-derived profile (sigma 4.48 ticks). No drum
anchor voice (drum-free cinematic), so no 2 ms/0-layback tightest voice.

### 6.4 Zero-drift
All three MIDIs: `unique_track_lengths == 1` (every note track equal padded
length). Terminal landmark `MusicEvent(0,0,section_len-1,section_len)` intact.
`validate()` returned True for both phase 1 and phase 2.

### 6.5 Loudness (post-master, target = `target_for_style("cinematic")` = **-14 LUFS**)
| Artifact | integrated LUFS | true peak | duration | silence | ogg bytes |
|---|---|---|---|---|---|
| phase1 | -14.01 | -1.00 dBTP | 98.00 s | 18.4% | 888 103 |
| perfect | -14.00 | -2.38 dBTP | 100.33 s | 4.7% | 695 258 |
| humanized | -14.01 | -2.03 dBTP | 100.33 s | 4.8% | 698 134 |

`cinematic` has no dedicated entry in the genre LUFS map, so it resolves to the
unknown/default target **-14 LUFS** (not the -18 of the ambient/classical
bucket). perfect/humanized hit -14.00 LUFS; true peaks sit *below* the -1 dBTP
ceiling (-2.38 / -2.03) — correct behaviour for a dynamic pad/arpeggio texture
(the limiter is a ceiling, not a target). phase1 (sparse solo flute) also
normalized to -14.

## 7. Files

| Path | Size |
|---|---|
| `MIDI/336-cinematic-perlin-noise-phase1.mid` | 1 112 B |
| `MIDI/336-cinematic-perlin-noise-perfect.mid` | 3 879 B |
| `MIDI/336-cinematic-perlin-noise-humanized.mid` | 3 883 B |
| `Audio/336-cinematic-perlin-noise-phase1.ogg` | 888 103 B |
| `Audio/336-cinematic-perlin-noise-perfect.ogg` | 695 258 B |
| `Audio/336-cinematic-perlin-noise-humanized.ogg` | 698 134 B |
| `Analysis/grid_visualization.txt`, `grid_visualization_phase1.txt` | — |
| `Analysis/summary.json` | — |
| `README.md`, `index.html` (VoltAgent dashboard) | — |

Each MIDI has a `provenance.json` sidecar (phase=1 raw / phase=2 perfect /
phase=2 humanized, method 040 Perlin, humanize seed recorded).

## 8. Fixes applied during composition

1. **Shimmer 16th-grid break (off-8th bug).** The first draft arpeggiated the
   celesta on 16th-note slots (120 ticks), which are off the 8th grid (odd
   16ths → 180/625 off-8th). Fixed: arpeggiate on the **8th grid** (240 ticks,
   8 slots/bar). Result: 0 off-8th and 0 off-16th across the perfect layer.
2. **Cadence closure.** Forced the last two bars to V → I (E → A) so the
   tiled I–V–vi–IV plan resolves instead of ending on IV.

## 9. Safe / status

Composed, validated (zero-drift + grid + tiered harmony), dual-version
exported, rendered (FluidR3_GM), mastered to -14 LUFS, OGG encoded, verified.
All engine paths used (`UnitMatrixComposer`, `export_dual`, `audit_voice`,
`harmonizer_plan`, `FunctionalHarmonizer.voice`). No raw MIDI authoring
(mido used for reading/verification only).
