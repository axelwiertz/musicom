# REPORT — 323-folk-fhn-neural-spiking

**Nightly composition job (ID 1fc3fd65d359) · 2026-12-01 · Method 037 (concrete layer).**

## 1. Selection (LAYERED METHODOLOGY)

Seeded `2026120123` random selection:

| | |
|---|---|
| Style | **Folk** (random over 49 genre folders; Axel + Kinderlied excluded) |
| Method | **037 — FitzHugh-Nagumo Neural Spiking (FHNS)** (Nature-Led) |
| Layer | **concrete** (weekly abstract cadence ~1/7; this draw was concrete) |
| Form | **strophic** → `Verse × 4`, bars `[8,8,8,8]` = **32 bars** (from `pick_form("folk")`) |
| Key | **D major** (ionian) — folk convention |
| Tempo | **108 BPM**, 4/4, 480 TPB |

Methods excluded (used last ~7 days): 007, 011, 019, 023, 025, 026, 035, 036,
053, 067, 069, 075, 077, 086, 126, 132, 134, 139, 144.

## 2. Method 037 — FitzHugh-Nagumo Neural Spiking (self-contained)

The piece is driven by a **FitzHugh-Nagumo neuron** — two coupled ODEs for the
membrane potential `v` and the refractory recovery `w`:

```
dv/dt = v - v^3/3 - w + I
dw/dt = eps * (v + a - b*w)         a=0.7, b=0.8, I=0.7
```

Every **upward crossing of v=0 = one spike = one note onset**. The recovery
coupling `eps` sets the firing rate (ISI ≈ 53 tu at eps=0.05 → 25 tu at
eps=0.13), so we sweep it across the verses:

```
Verse1 (bars  0- 7): eps = 0.05  -> sparse (~3-4 spikes/bar, ISI ~53)
Verse2 (bars  8-15): eps = 0.08  -> medium (~5 spikes/bar, ISI ~37)
Verse3 (bars 16-23): eps = 0.13  -> dense burst (~7 spikes/bar, ISI ~25)  [peak]
Verse4 (bars 24-31): eps = 0.08  -> medium (resolve)
```

- **Firing rate → rhythmic density** (sparse verse 1 → dense verse 3), the
  neural analogue of the narrative-arc register rise (method 007 soft-coupling).
- **Spike reset voltage `v_min`** (membrane-potential minimum during refractory
  recovery, ~ -1.7..-1.3) drives a ±1 **chromatic jitter** in phase 1 — removed
  by phase-2 chord snap.
- **Spike phase → onset tick** (float, off-grid in phase 1) → snapped to the
  8th grid in phase 2.

Phase-1 raw draft keeps its unquantized character; phase 2 snaps onsets to the
8th grid and pitches to each bar's chord tone (in-scale AND in-chord).

## 3. Harmoniser (2026-11-23 contract)

- **Chosen**: `chordarp` (template source). `select_harmonizer("037")` drew
  from the four templates — 037 has no `HARMONY_PROFILES` entry, so the
  method-source option was correctly dropped.
- **Progression**: `I–V–vi–IV` (D–A–Bm–G) tiled per bar. `chordarp.plan →
  FunctionalHarmonizer` — "folk" substring-matches no `PROGRESSIONS` flavor,
  so it falls back to the pop template.
- **Why it differs from last night**: last piece (322, Langford-Skolem) put its
  identity in a *complete lag spectrum* over an I–V–vi–IV rock template. This
  one puts identity in the *neural firing-rate arc* (sparse→dense→resolve) over
  the same tonic template, with the harmoniser contributing only the chord
  grid — the melody's rhythmic *density* (not the pairing) carries the contrast.

## 4. Voices + instruments (registry)

| Voice | Instrument | Program | Channel | Register |
|---|---|---|---|---|
| Lead | Violin | 40 | 0 | 55–91 (D4, +octave verse 3) |
| Rhythm | Acoustic Guitar | 24 | 1 | 40–72 (strummed triads) |
| Bass | Double Bass | 43 | 2 | 28–55 |
| Pad | Accordion | 21 | 3 | 48–76 |
| Drums | Drum Kit | 0 | 9 | — (kick, side-stick, hats) |

## 5. Full progression (per-bar, 32 bars)

```
Dmaj7 A7 Bm7 Gmaj7   (Verse1) ×2
Dmaj7 A7 Bm7 Gmaj7   (Verse2) ×2
Dmaj7 A7 Bm7 Gmaj7   (Verse3) ×2
Dmaj7 A7 Bm7 Gmaj7   (Verse4) ×2
```

(I–V–vi–IV cycled over all 32 bars. The FHN firing-rate arc + register rise
supply the section contrast, not the chord plan.)

## 6. Grid audit (perfect == 0 off-grid)

| Voice | perfect off-16th | perfect off-8th | humanized off-16th |
|---|---|---|---|
| Lead (violin) | 0/152 | 0/152 | 152 |
| Rhythm (guitar) | 0/768 | 0/768 | 768 |
| Bass | 0/160 | 0/160 | 160 |
| Pad (accordion) | 0/96 | 0/96 | 96 |
| Drums | 0/384 | 0/384 | 384 |

`verify.py` readback: perfect `off120 = 0 / 1176 pitched`, humanized
`off120 = 1303` (jitter ran; > 0 proves the humanizer executed).

## 7. Harmony audit (tiered `audit_voice`, per pitched voice)

| Voice | audible | untagged_out_of_scale | tagged_non_resolving | strong_violations |
|---|---|---|---|---|
| Lead | 152 | 0 | 0 | 0 |
| Rhythm | 768 | 0 | 0 | 0 |
| Bass | 160 | 0 | 0 | 0 |
| Pad | 96 | 0 | 0 | 0 |

STRICT chord discipline — every note snaps to its own bar's chord tone. Phase-1
raw draft is intentionally imperfect (120 untagged out-of-scale + 2 strong
violations — the reset-voltage chromatic jitter Phase 2 removes).

## 8. Humanization (dual-version, style-derived, seeded)

`hz_seed = 46264` (md5 of style+key+bpm+bars+project). Style `folk` profile
(timing σ 9.0 ms, velocity σ 6.5, phrase_corr 0.50, layback 1 ms) +
per-instrument `humanize_dna`:

| Voice | seed | notes | mean abs shift (ticks) | max shift | mean vel Δ | timing σ (ticks) |
|---|---|---|---|---|---|---|
| Lead (violin) | 4672664 | 152 | 4.63 | 15 | 5.21 | 7.78 |
| Rhythm (guitar) | 4672665 | 768 | 5.13 | 20 | 4.90 | 7.78 |
| Bass | 4672666 | 160 | **8.70** | 24 | 5.43 | **8.64** (lays back) |
| Pad (accordion) | 4672667 | 96 | 3.14 | 15 | 4.10 | 7.78 |
| Drums | 4672668 | 384 | **1.07** | 5 | 3.20 | **1.73** (anchors) |

Drums tightest (1.07 ticks), bass lays back (8.70 ticks) — the expected role
profile. Zero-drift intact on both exports (all tracks 61440 ticks).

## 9. Zero-drift

All three MIDIs read back with **equal track length 61440 ticks** (32 bars ×
1920). `validate()` passed for phase-1, perfect, and humanized composers.

## 10. Render + master (all three)

| Version | LUFS | target | true peak | silence | RMS mean/max |
|---|---|---|---|---|---|
| phase1 | −16.00 | −16.0 | −2.57 dBTP | 11.69% | 0.098 / 0.145 |
| perfect | −16.00 | −16.0 | −4.07 dBTP | 4.34% | 0.110 / 0.137 |
| humanized | −16.00 | −16.0 | −3.18 dBTP | 4.60% | 0.110 / 0.144 |

SoundFont `FluidR3_GM.sf2` (via `discover_soundfont()`), rendered dry
(`-R no -C no`). Folk target −16 LUFS hit to <0.01 dB; true peak ≤ −1 dBTP (a
dynamic folk piece — peaks sit 2.6–4 dB below the ceiling, correct for −16).
Phase-1 silence 11.7% reflects the sparse verse-1 firing (legitimate section
contrast, not a mid-track gap); phase-2 silence ≈ 4.5% (tail pad only).

## 11. Files

| Path | Size |
|---|---|
| `MIDI/323-folk-fhn-neural-spiking-phase1.mid` | 1 track |
| `MIDI/323-folk-fhn-neural-spiking-perfect.mid` | 5 tracks |
| `MIDI/323-folk-fhn-neural-spiking-humanized.mid` | 5 tracks |
| `Audio/323-folk-fhn-neural-spiking-phase1.ogg` | 585 KB |
| `Audio/323-folk-fhn-neural-spiking-perfect.ogg` | 505 KB |
| `Audio/323-folk-fhn-neural-spiking-humanized.ogg` | 509 KB |

All MIDI/OGG > 40 B. Raw WAVs removed post-master (kept OGG + MIDI only).

## 12. Fixes applied

- **Diatonic root mis-keyed (bug)**: `diatonic(...)` (canonical
  `Scale7ChordDegree.get_diatonic_note`) treats its first arg as the **tonic**
  (`key_root`), not a register anchor. Two misuses caused out-of-key/out-of-chord
  material: (a) rhythm root used base 45 (an A) instead of tonic D3 → power
  triads off-key; (b) lead used a *moving* verse register as the tonic → 64 scale
  + 330 chord violations. Fixed to `diatonic(d-1, 50)` (tonic D3) for roots and
  `diatonic(deg, LEAD_TONIC=62) + reg_offset` (fixed tonic + explicit octave
  register arc) for the lead → 0 scale / 0 chord violations.
- **Cross-bar onset leak (bug)**: the lead's collision-collapse pushed a spike
  onset across a bar boundary, so a note snapped to bar N's chord landed in bar
  N+1 and tripped the checker. Fixed to clamp onsets within the bar and **drop**
  duplicate 8th-slot spikes (fiddle doesn't need two notes per 8th).

## 13. Verdict

`verify.py` **PASS** — perfect 0 off-grid / 0 out-of-key, humanized > 0 off-grid
(jitter ran) / 0 out-of-key, zero-drift on all three, post-master LUFS ≈ −16.0
(target −16.0), true peak ≤ −1 dBTP.
