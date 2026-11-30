# REPORT — 322-rock-langford-skolem

**Nightly composition job (ID 1fc3fd65d359) · 2026-11-30 · Method 144 (concrete layer).**

## 1. Selection (LAYERED METHODOLOGY)

Seeded `2026113023` random selection:

| | |
|---|---|
| Style | **Rock** (random over 47 genre folders; Axel + Kinderlied excluded) |
| Method | **144 — Langford–Skolem Distance-Pairing Composition (LSPC)** (Rules-Based) |
| Layer | **concrete** (weekly abstract cadence ~1/7; this draw was concrete) |
| Form | **verse-chorus** → `Intro(4) Verse(8) Chorus(8) Verse2(8) Chorus2(8) Outro(4)` = **40 bars** |
| Key | **E major** (ionian) — rock convention |
| Tempo | **120 BPM**, 4/4, 480 TPB |

Methods excluded (used last ~7 days): 007, 011, 019, 023, 025, 026, 035, 036,
053, 067, 069, 075, 077, 086, 126, 132, 134, 139.

## 2. Method 144 — Langford–Skolem Distance-Pairing (self-contained)

A **Langford pairing of order n** partitions 2n slots into n pairs where symbol
k's two occurrences sit **k+1 slots apart**. Density is exactly 1.0 (every slot
struck) and the lag spectrum {2 … n+1} is **complete** — so the block is a
"canon at every delay": each symbol re-enters on its own unique lag.

For this rock piece:
- **n = 8 → Langford(8) = 16 slots = one bar of 16th notes.**
- Symbol k maps to a **chord-tone register ladder** (8 ascending chord tones of
  the bar's 7th chord; symbol 1 = root, symbol 8 = 7th+octave). Both occurrences
  of symbol k share that SAME pitch, so the echo survives through phase 2.
- Lanford base sequence (seeded): `[1,4,1,5,7,8,4,3,6,5,2,3,7,2,8,6]` (bars
  alternate with its reversal — reversal preserves the law).

Phase-2 keeps the pairing's *rhythm* (identical lag structure) while snapping
pitches onto chord tones — the two-phase contract: algorithmic character from
the pairing, harmonic grammar from musicom rules.

## 3. Harmoniser (2026-11-23 contract)

- **Chosen**: `functional` (template source). `select_harmonizer("144")` drew
  from the four templates — 144 has no `HARMONY_PROFILES` entry, so the
  method-source option was correctly dropped.
- **Progression**: `I–V–vi–IV` (E–B–C#m–A) tiled per bar. ("rock" substring does
  not match the `PROGRESSIONS` "blues-rock" flavor, so functional falls back to
  the pop template — which is itself the ubiquitous rock I–V–vi–IV.)
- **Why it differs from last night**: last piece (321, HMM-C) derived its whole
  32-bar progression from a *single sampled tonal-function walk* (method-source).
  This one uses a *template* I–V–vi–IV tiled per bar, with the method's
  identity living entirely in the **rhythm/pitch pairing** rather than the
  harmonic flow.

## 4. Voices + instruments (registry)

| Voice | Instrument | Program | Channel | Register |
|---|---|---|---|---|
| Lead | Distortion Guitar | 30 | 0 | 45–76 (E3 verse, E4 chorus) |
| Rhythm | Overdriven Guitar | 29 | 1 | 40–64 (power chords) |
| Bass | Electric Bass | 33 | 2 | 28–55 |
| Pad | Rock Organ | 18 | 3 | 48–76 |
| Drums | Drum Kit | 0 | 9 | — |

## 5. Full progression (per-bar, 40 bars)

```
Emaj7 B7 C#m7 Amaj7   (Intro)  ×1
Emaj7 B7 C#m7 Amaj7   (Verse)  ×2
Emaj7 B7 C#m7 Amaj7   (Chorus) ×2
Emaj7 B7 C#m7 Amaj7   (Verse2) ×2
Emaj7 B7 C#m7 Amaj7   (Chorus2)×2
Emaj7 B7 C#m7 Amaj7   (Outro)  ×1
```

(I–V–vi–IV cycled over all 40 bars. The Langford pairing + register arc supply
the section contrast, not the chord plan.)

## 6. Grid audit (perfect == 0 off-grid)

| Voice | perfect off-16th | perfect off-8th | humanized off-16th |
|---|---|---|---|
| Lead (distortion) | 0/640 | 320* | 640 |
| Rhythm (overdriven) | 0/960 | 0/960 | 960 |
| Bass | 0/360 | 0/360 | 360 |
| Pad (organ) | 0/120 | 0/120 | 120 |
| Drums | 0/486 | 0/486 | 486 |

*Lead's 16th-note riff legitimately has onsets off the 8th grid (odd 16ths)
— the 16th grid is the binding grid; 0 off-16th is the gate.

`verify.py` readback: perfect `off120 = 0 / 2080 pitched`, humanized
`off120 = 2272` (jitter ran; > 0 proves the humanizer executed).

## 7. Harmony audit (tiered `audit_voice`, per pitched voice)

| Voice | audible | untagged_out_of_scale | tagged_non_resolving | strong_violations |
|---|---|---|---|---|
| Lead | 640 | 0 | 0 | 0 |
| Rhythm | 960 | 0 | 0 | 0 |
| Bass | 360 | 0 | 0 | 0 |
| Pad | 120 | 0 | 0 | 0 |

All pitched voices: **0 / 0 / 0** (STRICT chord discipline — every note snaps to
its own bar's chord tone). Phase-1 raw draft is intentionally imperfect (259
un-tagged out-of-scale + 2 strong violations — the chromatic jitter Phase 2
removes).

## 8. Humanization (dual-version, style-derived, seeded)

`hz_seed = 93817` (md5 of style+key+bpm+bars+project). Style `rock` profile
(timing σ 8.0 ms, velocity σ 6.0, phrase_corr 0.40, layback 2 ms) +
per-instrument `humanize_dna`:

| Voice | seed | notes | mean abs shift (ticks) | max shift | mean vel Δ | timing σ (ticks) |
|---|---|---|---|---|---|---|
| Lead (distortion) | 9475517 | 640 | 5.07 | 20 | 4.77 | 7.68 |
| Rhythm (overdriven) | 9475518 | 960 | 5.97 | 20 | 4.64 | 7.68 |
| Bass | 9475519 | 360 | **7.74** | 20 | 3.03 | **4.80** (lays back) |
| Pad (organ) | 9475520 | 120 | 4.48 | 13 | 3.52 | 7.68 |
| Drums | 9475521 | 486 | **1.25** | 5 | 3.32 | **1.92** (anchors) |

Drums tightest (1.25 ticks), bass lays back (7.74 ticks) — the expected role
profile. Zero-drift intact on both exports (all tracks 76800 ticks).

## 9. Zero-drift

All three MIDIs read back with **equal track length 76800 ticks** (40 bars ×
1920). `validate()` passed for phase-1, perfect, and humanized composers.

## 10. Render + master (all three)

| Version | LUFS | target | true peak | silence | RMS mean/max |
|---|---|---|---|---|---|
| phase1 | −11.18 | −11.0 | −1.00 dBTP | 3.14% | 0.202 / 0.246 |
| perfect | −11.07 | −11.0 | −1.00 dBTP | 3.39% | 0.202 / 0.223 |
| humanized | −11.08 | −11.0 | −1.00 dBTP | 3.38% | 0.202 / 0.223 |

SoundFont `FluidR3_GM.sf2` (via `discover_soundfont()`). Loud rock target −11
LUFS hit within 0.18 dB; true peak pinned at the −1 dB ceiling (a loud piece —
correct to sit AT the ceiling, unlike the dynamic −16 LUFS folk piece last
night). Silence ≈ 3.4% (tail pad only; no mid-track gaps).

## 11. Files

| Path | Size |
|---|---|
| `MIDI/322-rock-langford-skolem-phase1.mid` | 1 track |
| `MIDI/322-rock-langford-skolem-perfect.mid` | 5 tracks |
| `MIDI/322-rock-langford-skolem-humanized.mid` | 5 tracks |
| `Audio/322-rock-langford-skolem-phase1.ogg` | 854 KB |
| `Audio/322-rock-langford-skolem-perfect.ogg` | 551 KB |
| `Audio/322-rock-langford-skolem-humanized.ogg` | 539 KB |

All MIDI/OGG > 40 B. Raw WAVs removed post-master (kept OGG + MIDI only).

## 12. Fixes applied

- **Rhythm root mis-keyed** (bug): `diatonic(d-1, 45)` used base 45 (an A,
  scale degree IV) instead of the tonic E — shifted every power chord out of
  key (160 scale + 560 chord violations). Fixed to `diatonic(d-1, 40)` (E2).
  Re-ran → 0 scale / 0 chord violations.

## 13. Verdict

`verify.py` **PASS** — perfect 0 off-grid / 0 out-of-key, humanized > 0 off-grid
(jitter ran) / 0 out-of-key, zero-drift on all three, post-master LUFS ≈ −11.1
(target −11.0), true peak ≤ −1 dBTP.
