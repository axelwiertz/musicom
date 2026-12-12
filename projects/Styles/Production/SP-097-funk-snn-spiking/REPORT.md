# SP-097 — MegaMorph production pass (absolute layer)

**Job:** random-style production (SP), layer-aligned · **Date:** 2026-12-12
**Method:** SP-097 `sound.effects.mega_morph` — Multi-Segment Envelope Generator
for Parameter Modulation (Sync Audio MegaMorph-style)
**Source composition:** Funk/271-funk-snn-spiking (humanized MIDI)

## Method selection

- Registry source: `workflows.musicom_workflow.SP_METHODS` (single source of
  truth), 111 pickable methods in pool after exclusions.
- Recent (≤7 d) excluded: SP-094, SP-106, SP-123, SP-135, SP-167.
- Baseline excluded: SP-001. `already_on_source`: none.
- Selection seed 20261212 → source `271-funk-snn-spiking-humanized.mid`,
  method `SP-097`.

## Composition (pre-flight rules gate)

Audited against the three composition rules (numbers from the composition's own
`Analysis/verify_report.json` + `pitch_audit.json`, which already passed its
composition-job gate, re-confirmed here):

| Rule | Result |
|---|---|
| **Grid sync** | `-perfect.mid` = 0 off-grid (915 pitched notes). PASS |
| **Harmony** | `pitch_audit all_pass=true`, 0 strong violations, 4 weak out-of-scale *tagged* chromatic ornaments/resolutions. PASS |
| **Zero-drift** | all 5 voice tracks equal length (38400 ticks), `validate()` pass. PASS |

Note: the selected `-humanized.mid` reads 849 off-grid onsets — 100% intentional
humanization (funk timing σ 4 ms, per-instrument DNA, max shift 10 ticks), not a
composition defect. The concrete `-perfect` layer is grid-locked 0 off-grid.

**Verdict: PASS all three — no rework needed, proceed to SP method.**

## Production method application

SP-097 is a parameter-modulation envelope host (absolute layer). Applied as a
tempo-synced, multi-lane modulation of the WHOLE mix:

- **Lane `pump`** (LOOP, beat-synced @ 105 BPM): per-beat sidechain pump —
  exponential duck to 0.32 over 0.125 beat, smoothstep recover over 0.375 beat,
  hold 1.0 for 0.5 beat.
- **Lane `swell`** (ONESHOT): intro swell 0.80 → 1.0 over first 2 bars.

Pipeline:
1. FluidSynth render of `-humanized.mid` → `raw_mix.wav` (FluidR3_GM.sf2).
2. MegaMorph lanes rendered at audio rate (44.1 kHz) over full 48.29 s.
3. Gain = `pump * swell`, applied multiplicatively to both channels.
4. Peak-normalize to 0.89, write WAV, encode Opus OGG.

This is a clean amplitude-only transform — no synthesis engine, no pitch change.

## Verification

- **Tonal content present**: dominant-pitch detection (FFT, 50–1000 Hz, 0.5 s
  windows) = **1.0** frames detected (96/96) — no noise.
- **Pitch faithfulness**: 88.5% of windows match source dominant pitch within
  2 Hz → mega_morph preserved the source pitch/harmony (expected: amplitude
  modulation cannot remove partials).
- **Harmonic energy (8 harmonics of lowest f0)**: 4.6% processed vs 3.5%
  source — the low absolute value is a property of the dense polyphonic full
  mix (many fundamentals spread energy), NOT noise; processed ≈ source.
- **Silence ratio**: 5.57% (mid-track gaps none; tail only).
- **RMS profile**: mean 0.127, max 0.158 per second.

## Files

| File | Size |
|---|---|
| `Audio/SP-097-funk-snn-spiking.wav` | 8,518,188 B |
| `Audio/SP-097-funk-snn-spiking.ogg` | 360,598 B |
| `Audio/raw_mix.wav` (pre-mega_morph reference) | — |
| `provenance.json` | full params |

## Parameters (summary)

bpm=105 · soundfont=FluidR3_GM.sf2 · 2 lanes (pump loop / swell oneshot) ·
duration 48.29 s · sr 44100 · peak 0.997 → normalized to 0.89.
