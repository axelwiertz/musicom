# SP-146 Feedback-Loop Echo + Codec Loss — 295-blues-aco-suite

## Method
- **SP-146**: Feedback-Loop Echo + Codec Loss (RC-20 V2-style tape character)
- **Module**: `sound.effects.feedback_loop_fx` (`FeedbackLoopFX`)
- **Approach**: absolute-layer production pass — render the whole composition dry
  via FluidSynth, then run the entire mix through a feedback-loop echo whose
  character stages (wobble/flutter/drive/tone/all-pass smear) sit inside the
  feedback path, plus an offline lossy-codec bit-depth stage for lo-fi grit.
  Master to genre LUFS target.

## Source Composition
- **Project**: 295-blues-aco-suite · **Style**: blues · **Key**: E blues (`{2,4,7,9,10,11}`)
- **Tempo**: 100 BPM · **Meter**: 4/4 · **Length**: 40 bars (10 sections)
- **Composition Method**: 041 ACOPF (ant-colony optimal path), 5 voices
- **Voices**: Piano (ch0), Double Bass (ch1), Harmonica lead (ch2), Trumpet counterline (ch3), Drums (ch9)
- **Source MIDI**: `MIDI/295-blues-aco-suite-perfect.mid` (grid-locked)

## Pre-Flight Audit (three rules)
| Rule | Result | Detail |
|------|--------|--------|
| Grid Sync | **PASS** | 852 pitched onsets, 0 off-grid (16th = 120-tick grid) |
| Harmony — Out of Scale | **PASS** | 0 of 852 pitched notes out of E-blues `{2,4,7,9,10,11}` |
| Zero-Drift | **PASS** | all 5 note tracks padded to 76800 ticks (40 × 1920) |

**Verdict**: PASS — no rework needed, proceed with SP-146. (Notes 468/668 in
channels 0/2/3/1 + 388 unpitched channel-9 drums, consistent with the source.)

## Production Parameters
- **Dry render**: FluidSynth CLI `-ni -g 1.2 -R no -C no`, FluidR3_GM.sf2 (141 MB)
- **Effect** (`FeedbackLoopFX`, 44.1 kHz):
  - delay_ms 375 · feedback 0.62 · mix 0.35 (dry/wet)
  - wobble 6.0 cents @ 0.5 Hz + flutter (0.25×) @ 6.3 Hz + per-sample random drift
  - drive 0.15 (tanh, gain-compensated) · tone LPF 6 kHz · all-pass smear 0.15
  - codec ON · codec_bitrate 96 kbps (in-loop bit-depth reduction)
  - deterministic (rng seed 12345)
- **Mastering**: `master(target_lufs=-14.0, ceiling_db=-1.0)` → high-pass 30 Hz →
  glue → mono-safe stereo → LUFS normalize → true-peak limit −1 dBTP
- Note: delay/echo tail renders ~1.0 s extra; source is 40 bars = 96 s nominal,
  100.9 s rendered.

## Output Files
| File | Size | Description |
|------|------|-------------|
| `Audio/295-blues-aco-suite-SP146-master.wav` | 17.8 MB | effect + master, -14 LUFS / -1 dBTP |
| `Audio/295-blues-aco-suite-SP146.ogg` | 826 KB | Opus 48 kbps voip (playback) |
| `provenance.json` | 1.9 KB | full params + steps + analysis |

## Audio Analysis (mastered)
- **Duration**: 100.87 s
- **Silence ratio**: 5.03%  (healthy — not noise, not hollow)
- **RMS**: 0.137
- **Mid-track gap silence**: 3.06% (sparse intro "augmentation" section; no pathological gaps)
- **LUFS**: −14.03 · **True Peak**: −1.00 dB
- **Dominant peak (50–1000 Hz)**: 97.9 Hz (bass/tonal content present)
- **Harmonic energy (8 harmonics of dominant f0)**: 8.8% — above the ~4% noise
  floor; expected to be modest because the measure spreads energy across a
  full 5-voice blues band + drums + lo-fi codec bandwidth, not a single synth note.

## Verification
- Zero-drift: source MIDI readback — all 5 note tracks = 76800 ticks (PASS)
- Grid sync: 0 off-grid pitched onsets (flat perfect version)
- Out-of-scale: 0 (all diatonic E-blues)
- Render present + tonal (dominant peak 97.9 Hz, silence 5%, not noise)
- Effect is deterministic (fixed rng), pure-numpy feedback path, no eval

## Notes
- Fastest loop stage was the per-sample `FeedbackLoopFX.process` (~8.9 M sample
  iterations) and `master()`'s repeated LUFS metering — run in background
  (total ~10 min wall).
- No composition rework needed: the source suite already passed all three
  composition rules in its own build (README: "all 6 standards pass").
