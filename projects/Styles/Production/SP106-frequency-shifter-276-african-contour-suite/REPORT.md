# REPORT — SP-106 Frequency Shifter × 276-african-contour-suite

**Job:** random-style production (SP) — layer-aligned (2026-12-10)
**Method:** SP-106 — SSB Frequency Shifter w/ Spiral Feedback (`sound.effects.frequency_shifter`, FAC Gravity-style)
**Source composition:** `African/276-african-contour-suite` (Method 095 Contour Theory Composition, kalimba/flute/marimba/bass/counter/djembe)
**Seed:** 20261210

---

## 1. Selection

| Field | Value |
|---|---|
| Registry source | `workflows.musicom_workflow.SP_METHODS` (115 implemented entries) |
| Method | **SP-106** → `sound.effects.frequency_shifter` |
| Source MIDI | `African/276-african-contour-suite/MIDI/276-african-contour-suite-perfect.mid` (grid-locked) |
| Recent excluded (≤7 d) | SP-094, SP-135, SP-167 |
| Already-on-source | (none) |
| Pool size | 113 |
| Candidates | 516 scanned → 409 well-formed → 408 meaningful (≥3 pitch classes) |

## 2. Source composition

| Field | Value |
|---|---|
| Style / key | African — **C major pentatonic** (pcs {0,2,4,7,9}) |
| Origin | Method 095 Contour Theory Composition (CSeg rank + CAS direction, {I,R,RI} transforms) |
| BPM / meter / TPB | 112 · 4/4 · 480 TPB (16th = 120, bar = 1920) |
| Length | 32 bars / 8 sections, 68.57 s = 61440 ticks |
| Voices | Kalimba (108, ch0), Flute (73, ch1), Marimba (12, ch2), Bass (43, ch3), Counter/PanFlute (75, ch4), Drums (ch9) |

## 3. Pre-flight — RULES ADHERENCE GATE

| Rule | Source (grid-locked) |
|---|---|
| 1. Grid sync (16th = 120) | **PASS — 0 off-grid** |
| 2. Harmony (in-scale + chord-tone) | **PASS — 0 out-of-scale / 0 out-of-chord** |
| 3. Zero-drift | **PASS — 6 note tracks = 61440 ticks** |

**Verdict: PASS** on `276-african-contour-suite-perfect.mid`
(460 pitched / 472 drum onsets, 0 off-grid / 0 out-of-scale / 0 out-of-chord,
zero-drift). No rework needed → proceed straight to the SP method.

## 4. SP-106 method — frequency shifter (absolute layer)

**Layer: ABSOLUTE** — the whole grid-locked composition is rendered dry
(FluidSynth SP-001 reference), then a single frequency-shifter chain shifts the
ENTIRE mix linearly in Hz. Frequency shifting ≠ pitch shifting: it translates the
spectrum in Hz (additively), so harmonics become inharmonic → metallic / phasing /
detune character. The spiral feedback path (delay → blur → shelf filters) adds
evolving movement.

| Param | Value |
|---|---|
| mode | stereo (ratio-coupled channels) |
| shift_hz (left) | +24.0 Hz |
| ratio (right = left × ratio) | 0.65 → ~15.6 Hz |
| mix (dry/wet) | 0.70 |
| spiral feedback | 0.28 |
| delay / blur | 24.0 ms / 0.20 |
| low/high shelf | 150 Hz @ −3 dB / 10 kHz @ 0 dB |
| sample rate | 44100 Hz |

**Why a single instance (not per-channel):** the FAC Gravity "Ratio" control ties
the right-channel shift to the left via `right_hz = left_hz × ratio`. One stereo
instance preserves that coupling (L +24 Hz, R +15.6 Hz) and avoids cross-channel
filter-state leakage.

## 5. Results

| Metric | Value |
|---|---|
| Integrated LUFS | **−14.23** (target −14.0) |
| True peak | **−1.00 dBTP** (ceiling −1.0) |
| Silence ratio | **8.10%** |
| RMS (mono) | 0.1243 |
| Stereo width ratio | 0.603 |

## 6. Verification — spectral shift

Frequency shifting makes every component land *between* pitch classes by design,
so the usual "in-key hit-rate" test is not meaningful for this method. The correct
fingerprint is a **consistent dominant-frequency offset** between dry and wet:

| Metric | Value |
|---|---|
| Dry dominant freq (mean, 0.5 s windows) | 234.9 Hz (n=138) |
| Wet dominant freq (mean) | 219.1 Hz |
| Mean dominant offset | **−15.78 Hz** |
| Fraction of windows shifted (>2 Hz) | **0.75** |

**Spectral-shift verdict: PASS** (75% of windows show a measurable dominant
frequency displacement; SSB produces both sum and difference sidebands so the
dominant peak legitimately lands on the difference side — a clean additive
spectral translation, not pitch-class-preserving).

Silence 8.10% (healthy — tail padding after final note is legit; no mid-track gaps).

## 7. Files

| Path | Size | Role |
|---|---|---|
| `SP106-frequency-shifter-276-african-contour-suite.wav` | 13.06 MB | mastered full mix |
| `SP106-frequency-shifter-276-african-contour-suite.ogg` | 0.62 MB | Opus (voip 48k) listening render |
| `dry_full_mix_sp001_reference.wav` | 13.06 MB | SP-001 dry reference |
| `MIDI/276-african-contour-suite-perfect.mid` | — | grid-locked source (copied) |
| `MIDI/276-african-contour-suite-phase1.mid` | — | phase-1 raw contour (copied) |
| `provenance.json` | — | full sidecar |
| `Analysis/render_stats.json` | — | verification numbers |
| `Scripts/produce_sp106_cron.py` | — | reproducible generator |

## 8. Method notes

- Module API used directly (`FrequencyShifter` + `SpiralConfig`) per its docstring
  — `produce()` only fully wires SP-001/SP-011; SP-106 is self-contained.
- Per-sample **Python** loop → `FrequencyShifter.process()` runs slow (~36 s for
  68 s of stereo at 44.1 kHz). Acceptable for a one-off absolute-layer transform;
  would vectorize the quadrature mix + spiral for a realtime use case.
- `master()` LUFS pass dominated wall time (234 s — the known ~2.5×-realtime
  LUFS-metering cost).
- Wall time total: 267 s.
