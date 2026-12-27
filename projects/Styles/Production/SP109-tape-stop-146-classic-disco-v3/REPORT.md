# REPORT — SP-109 Tape-Stop (2026-12-27)

## Job
**random-style production (SP) layer-aligned** — nightly cron, seed `20261227`.

## Selection

| Item | Value |
|---|---|
| Method | **SP-109** → `sound.effects.tape_stop` (Cableguys TimeStop-style) |
| Method desc | Tape-Stop / Turntable-Stop Processor — Classic (rate-ramp resample: pitch+time drop together), Modern (granular pitch-only drop, time-locked), Loop (capture+retrigger stutter) |
| Registry source | `workflows.musicom_workflow.SP_METHODS` (126 implemented methods) |
| Source MIDI | `Styles/Disco/classic/v3/classic_disco_v3.mid` (project 146) |
| Source project | Classic Disco v3 — D minor, 120 BPM, 480 TPB, 32 bars (8 × 4-bar sections), 5 voices: Drums ch9 / Bass ch0 / Arpeggios ch1 / Strings ch2 / Brass ch3. Methods 011 Euclidean Groove + 026 DPSM Phase-Shift Minimalism. Static Dm7/Gm7 harmony |
| Selection | seeded random; pool 118 (excluded recent 7-day: SP-011/099/120/123/128/178/186 + baseline SP-001; composition of 477 well-formed candidates not in a recent 7-day production run) |

## Pre-flight — RULES ADHERENCE GATE

| Rule | Source verdict |
|---|---|
| Grid sync (16th = 120 ticks) | **FAIL — 488 off-grid** (DPSM arpeggio phase offsets 160/320 ticks = residues 40/80 mod 120) |
| Harmony — out-of-scale (D natural minor {2,4,5,7,9,10,0}) | **0** ✅ |
| Harmony — out-of-chord | 64 (idiomatic walking-bass perfect-4th passing tones, in-scale) |
| Zero-drift (track ends) | `{61440}` single value ✅ |

The piece shipped off-grid: Method 026 DPSM drives three arpeggio layers at
phase offsets `[0, 160, 320]` (third-of-beat phase shifts) — layers 2 and 3
sit at tick residues 40/80 mod 120, outside the 16th grid. **Rework required
before any sound change.**

## Rework (two-phase, gate-mandated)

1. Copied raw source → `MIDI/classic_disco_v3-phase1.mid` (raw pre-rules sidecar, off-grid character preserved).
2. Snapped every pitched (non-ch-9) note onset to the nearest 16th grid
   (120-tick) multiple, shifts applied to the matched note_off (duration
   preserved). Per-pitch FIFO queue pairing handles the overlapping same-pitch
   arpeggio notes across the three phase layers. Drums untouched.
3. Result: phases collapse to grid-aligned `{0, 120, 360}` (a 16th lead/lag
   around the grid) — the polyrhythmic "flow" survives, now 0 off-grid.

**Re-audit verdict:**

| Rule | After rework |
|---|---|
| Grid sync | **0 off-grid** ✅ (was 488) |
| out-of-scale | **0** ✅ |
| out-of-chord | **64** (idiomatic passing tones left in place — in-scale, not "crud") |
| Zero-drift | **`{61440}`** ✅ |

`classic_disco_v3.mid` re-exported (9268 B) with passing zero-drift gate.

## Method — absolute-layer application

SP-109 is an **effect** method → it replaces the production layer only; no
source notes changed by the effect itself. Pipeline:

1. FluidSynth dry render (SP-001 carrier, `-R 0 -C 0 -g 1.2`, FluidR3_GM.sf2) → 71.82 s (carries a ~7.8 s release/silence tail past the 64 s musical length).
2. **Trim to content end** (last 50 ms-window RMS > 0.003 + 0.4 s grace) = 66.15 s — so the stop lands on the music's ending, not the dead tail.
3. Rate curve: `1.0` for the body, exponential ramp → `0.02` over the final **2.5 s** (`default_rate_curve`).
4. `TapeStop.process(mode=…)` on both channels, `gain_comp=True`:
   - **classic** (primary) — rate-ramp resample, pitch+time drop together
   - **modern** — granular pitch-only drop, time-locked (grain 40 ms)
   - **loop** — 0.25 s slice capture + retrigger under the ramp
5. `master()` → target **−11.0 LUFS** (disco), ceiling −1.0 dBTP.

## Verification (real numbers — classic/primary)

| Metric | Dry | Classic (mastered) |
|---|---|---|
| Duration | 71.822 s | 66.150 s (trimmed) |
| LUFS / peak | — | **−11.08 / −1.00 dBTP** |
| Pitch hit rate (D-min pcs) | 1.000 | **0.977** |
| Mean harmonic energy (8 harmonics) | 0.3607 | **0.3787** |
| HE retention | — | **1.050** (effect-neutral, as expected) |
| Silence | — | **0.51%** (tail removed) |
| RMS / stereo width | — | 0.1703 / 0.638 |

**Pitch verdict: PASS** (hit 0.977 ≥ 0.60, HE 0.379 ≥ 0.30).

- **Effect fingerprint — descending tail pitch sweep (the tape-stop proof):**
  dominant-freq per 0.2 s window over the final 2.5 s:
  `500 → 485 → 435 → 410 → 290 → 265 → 240 → 190 → 165 → 150 → 120 → 105 → 85 → 70 → 65 → 50 → 40 Hz`.
  A clear monotone downward glide ≈ one octave+ (500→40 Hz) as the playback
  rate ramps to 0.02 — exactly the classic turntable-stop behaviour.
- **Silence profile**: 0.51% — the pre-master silence tail was removed by the
  trim; no mid-track gaps. Music runs continuous to the stop.

## Artifacts

| File | Size |
|---|---|
| `MIDI/classic_disco_v3.mid` (reworked, grid-clean) | 9,268 B |
| `MIDI/classic_disco_v3-phase1.mid` (raw pre-rules) | 9,740 B |
| `Audio/SP109-tape-stop-146-classic-disco-v3.wav` / `.ogg` | 11,668,904 / 453,302 B |
| `Audio/SP109-tape-stop-modern-146-classic-disco-v3.wav` / `.ogg` | 11,668,904 / 453,291 B |
| `Audio/SP109-tape-stop-loop-146-classic-disco-v3.wav` / `.ogg` | 11,668,904 / 438,224 B |
| `Audio/dry_full_mix_sp001_reference.wav` | 12,669,484 B |
| `Audio/stems/*.wav` (5 tracks: Drums / Electric Bass finger / Pad 1 new age / String Ensemble 2 / Trombone) | 11.6–12.7 MB each |
| `Analysis/render_stats.json`, `provenance.json`, `Scripts/produce_sp109_cron.py` | — |

## Notes / decisions

- **Why grid rework first**: the gate requires a clean composition before
  changing sound — a tape-stop on an off-grid piece still sounds off-grid.
  The 488-→-0 snap is the single rule fix; harmony (out-of-scale 0) and
  zero-drift already held.
- **out-of-chord=64 left as-is**: these are the bass voice's "and-of-beat"
  perfect-4th walking tones (`bass + 5`) — deliberate passing/neighbour
  motion between root and fifth, all in-scale. Not "non-chord crud" under the
  rule's intent; flagged transparently in provenance rather than flattened.
- **Trim was essential**: the raw FluidSynth render ends ~7.8 s after the
  music; applying the ramp to the file tail would have stopped the *silence*,
  not the music (v1 of this pass -> sweep all-`None`). Trimming to the
  content end made the stop audible and let the sweep fingerprint show.
