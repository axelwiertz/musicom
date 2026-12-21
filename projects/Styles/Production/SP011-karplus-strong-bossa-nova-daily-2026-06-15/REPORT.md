# SP-011 Karplus-Strong — bossa-nova-daily-2026-06-15

Layer-aligned random-style production job · 2026-12-21 · seed `20261221`

## Selection

- **Method**: `SP-011` — Karplus-Strong String Synthesis
  - Registry: `workflows.musicom_workflow.SP_METHODS` (124 entries), pickable pool of **111** after exclusions.
  - Module: `sound.synthesis.karplus_strong`
  - Description: *"Physical modeling of plucked strings. Uses delay line feedback loop with low-pass filter (moving average) to simulate acoustic decay."*
  - Exclusions applied: recent-7d = `SP-037, SP-083, SP-090, SP-099, SP-111, SP-134, SP-162`; already-on-source = `SP-080, SP-090, SP-098, SP-107, SP-108, SP-111, SP-117`; baseline = `SP-001`.
- **Source composition**: `Styles/Latin/bossa-nova-daily-2026-06-15/composition.mid`
  - A-minor bossa-nova daily loop (Am7 vamp: A–C–E–G), 84 BPM, 480 TPB, 16th-note subdivision, 5.714 s.
  - Voices: track1 ch0 = 8× A1 (33) bass pedal · track2 ch1 = 36× Am7 comping (A3/C4/E4/G4) · track3 ch9 = 25× GM drums (side-stick 37 / cabasa 69).

## Pre-flight (3-rule) audit — FAIL → FIX → PASS

| Rule | Before | After | Verdict |
|---|---|---|---|
| Grid sync (16th = 120 t) | 0 off-grid | 0 off-grid | ✅ |
| Harmony (A-minor scale) | 0 out-of-scale | 0 out-of-scale | ✅ |
| Chord tones (Am7) | 0 out-of-chord | 0 out-of-chord | ✅ |
| **Zero-drift** | **FAIL** `3840/3720/3660` | **PASS** `3840/3840/3840` | ❌→✅ |

**Fix applied**: the three note tracks ended at 3840 / 3720 / 3660 ticks (no terminal landmark — progressive outro dropout without padding). Normalized every note track's `end_of_track` to the 3840-tick ceiling. No notes, pitches, or timings were altered — only the tail padding (audio-invariant; the render duration was already governed by track 1's 3840). Re-audited clean.

## Method application — absolute layer

SP-011 is a **synthesis** method: it replaces the production layer for ALL 69 notes (no SoundFont). Role mapping: channel 9 or pitch < 48 → `bass` (33 notes: bass pedal + percussive drum plucks), else `lead` (36 notes: comping).

Karplus-Strong parameters:
- excitation = 2-sample uniform noise burst × velocity/127 (seeded per pitch)
- delay line = `N = round(sr / f0)` **full cycle period** (no sign inversion → no octave drop, the documented KS correctness rule)
- loop filter = 2-point moving average `y[n] = 0.5·(y[n-N] + y[n-N-1])`
- loop gain = role-derived (`lead` 0.9985 / `bass` 0.9990) × spectral tilt `0.998 + 0.002·(f0/440)`
- gain = −2 dB lead / −6 dB bass; soft-knee bus; peak normalize −1 dBFS
- sr 44100

## Master

`master()` → target `target_for_style("latin")` = **−13.0 LUFS**, ceiling −1 dBTP.

**Result: integrated −20.07 LUFS, true peak −1.00 dBTP.** The −13 target was NOT reached — expected behaviour for this material: `render_melody` peak-normalizes to −1 dBFS, so the sparse plucked signal (fast decay + syncopation rests) sits at its true-peak ceiling and cannot gain toward −13 without clipping. This is the documented "true-peak is a ceiling, not a target" case — the limiter only pulls peaks *down*, never pushes quiet material *up*.

## Verification (synthesis → pitch must be checked)

- **Pitch**: dominant-FFT pitch-class hit rate **1.000** (12/12 active windows), all dominant fundamentals in A-minor. ✅
- **Harmonic energy**: **35.32%** in first 8 harmonics of the lowest fundamental (≥ 30% threshold) → tonal, not noise. ✅
- **Verdict: PASS**.
- LUFS −20.07 · peak 0.8913 · stereo width 0.206 · RMS 0.0604.

## Silence / RMS profile

- **Total silence 51.07%** — split: **body 25.57%** (normal bossa syncopation space, ≤ 30% threshold) + **3.0 s dead tail 99.8%** (the `render_melody` +3.0 s headroom, empty because KS plucks carry no reverb).
- RMS per second: `[0.075, 0.074, 0.077, 0.084, 0.061, 0.063, 0.0, 0.0, 0.0]` — six active music seconds, three silent tail seconds.

## Artifacts

| File | Path | Size |
|---|---|---|
| Fixed MIDI (zero-drift) | `MIDI/composition.mid` | — |
| Mastered WAV | `Audio/SP011-karplus-strong-bossa-nova-daily-2026-06-15.wav` | 1 537 244 B |
| Opus OGG | `Audio/SP011-karplus-strong-bossa-nova-daily-2026-06-15.ogg` | 61 411 B |
| Lead stem (36 notes) | `Audio/stems/SP011-lead.wav` | — |
| Bass stem (33 notes) | `Audio/stems/SP011-bass.wav` | — |
| Stats | `Analysis/render_stats.json` | — |
| Provenance | `provenance.json` | — |
| Script | `Scripts/produce_sp011_cron.py` | — |

## Notes / next steps

- Zero-drift was a real audit failure in the source daily-MIDI; consider a nightly sweep to pad missing terminal landmarks in older `*-daily-*` compositions.
- The 3 s dead tail is cosmetic (no reverb on plucked strings); a future pass could trim to a ~0.75 s decay headroom or add a damped FDN tail.
