# SP-037 Sub-Harmonic Generator — Production Pass

## Method + Selection

- **Method:** SP-037 — Pitch-Tracked 3-Band Sub-Harmonic Generator (Penteo 8
  Synthesized LFE-style). Absolute-layer effect applied across the whole mix.
- **Registry source:** `SP_METHODS` in
  `workflows/musicom_workflow.py` (the implemented-registry single source of
  truth — NOT the research methods DB). Module `sound.effects.subharmonic`.
- **Selection procedure:** random choice over the implemented registry pool,
  excluding methods already run within the last 7 days (excluded: SP-071,
  SP-097, SP-123, SP-106, SP-094, SP-167, SP-135).

## Source Composition

- **Project:** `/opt/data/projects/Styles/Rock/223-rock-euclidean-extended/`
- **MIDI:** `MIDI/223-rock-euclidean-extended.mid` (phase 2, grid-locked — no
  humanized twin in this project).
- **DNA:** Rock × Method 012 (Euclidean Groove Locking). E aeolian, 128 BPM,
  4/4, 8 sections × 4 bars = 32 bars. Voices: fiddle lead, flute counterline,
  guitar, piano, organ, bass, drums (ch9).

## Pre-flight RULES GATE (3 rules — all PASS, no rework needed)

| Rule | Verdict | Number |
|---|---|---|
| Grid sync (onset % 120 == 0, pitched voices) | **PASS** | 0 off-grid / 896 |
| Harmony — in-scale (E aeolian pc) | **PASS** | 0 out-of-scale / 896 |
| Harmony — in-chord (per-bar diatonic triad) | **PASS** | 0 out-of-chord / 896 |
| Zero-drift (all tracks equal length) | **PASS** | 7 tracks = 61440 ticks |

Audit scripts: `_cron_tmp/audit_223.py`, `_cron_tmp/audit_chord_223.py`
(chord map reconstructed from `compose.py` PROG_DEG + aeolian diatonic triads).

## Production Method (SP-037)

Pipeline: `FluidSynth render → sub-octave LFE synthesis → mix → master → Opus OG`.

1. **Render:** `fluidsynth -ni -g 1.2 -F full_mix_raw.wav FluidR3_GM.sf2 <mid>`
   (stereo 44.1 kHz, 72.9 s).
2. **Sub-Harmonic Generator** (`sound.effects.subharmonic.SubHarmonicGenerator`,
   frame 2048 / hop 512): per-frame normalized-autocorrelation pitch track in
   40–160 Hz, three LFE bands (sub 20–60 / low 60–120 / mid 120–240), each
   driven by the input band one octave above, phase-continuous sub-octave sine
   oscillators (f0/2), envelope-followed (5 ms attack / 120 ms release) so the
   sub swells with the music. `depth=1.0`, `add_fifth=False`, `sub_sub=False`.
   Applied to the whole mix (downmixed for analysis) — absolute layer.
3. **Mix back:** mono sub → stereo at `mix_gain=0.6`.
4. **Master:** `master(target_lufs=-11.0, ceiling_db=-1.0)` (rock target
   `target_for_style('rock')`).

## Verification

- **Effect fingerprint — low-band (20–60 Hz) energy:** before 4.37e9 →
  after 6.40e9 = **1.47×** (real sub-octave weight added below the band the
  source carried). Sub signal RMS 0.0367, peak 0.182.
- **Pitch verification:** N/A as a tone-generation gate — SP-037 is an effect
  layer; primary pitch comes from the trusted FluidSynth render. Effect
  correctness proven by the low-band energy delta (the synthesis-method pitch
  check does not apply to an additive sub layer).
- **Mastering:** integrated LUFS −11.48 (target −11), true peak −1.0 dBTP.
- **Silence ratio:** 14.2 % (under the 30 % suspect threshold; mostly outro
  decay + tail padding). Per-second RMS min 0.0 (final tail) / max 0.220 /
  mean 0.163 — no mid-track gaps.

## Artifacts

| File | Size | Role |
|---|---|---|
| `full_mix.wav` | 13 MB | Mastered subharmonic mix (deliverable) |
| `full_mix.ogg` | 477 KB | Opus 48k voip (Telegram playback) |
| `provenance.json` | — | Parameters + verification |
| `REPORT.md` | — | this file |

Per-track stems: not generated — SP-037 is an absolute-layer whole-mix effect
(stems would be the un-effected FluidSynth render; low-end synthesis is
meaningful only on the full mix). Full-mix WAV + OGG are the deliverables.

## Notes / Decisions

- Excluded 7 recently-used methods (last 7 d) so the nightly production pass
  keeps rotating the catalog.
- Pre-flight gate passed with zero rework: the 223 composition was already a
  verified rework (0 off-grid / 0 scale / 0 chord / zero-drift), confirmed
  independently here.
