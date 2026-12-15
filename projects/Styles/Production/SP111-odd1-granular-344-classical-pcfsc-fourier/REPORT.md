# REPORT — SP-111 Odd1 Granular Engine × 344-classical-pcfsc-fourier

**Job:** random-style production (SP) — layer-aligned (2026-12-15)
**Method:** SP-111 — Multi-Playhead Microsonic Granular Engine (`sound.synthesis.odd1_engine`, Oddment ODD-1-style)
**Source composition:** `Classical/344-classical-pcfsc-fourier` (Method 113 Pitch-Class Fourier Spectrum, F natural minor)
**Seed:** 20261215

---

## 1. Selection

| Field | Value |
|---|---|
| Registry source | `workflows.musicom_workflow.SP_METHODS` (119 implemented entries) |
| Method | **SP-111** → `sound.synthesis.odd1_engine.Odd1Microsonic` |
| Source MIDI | `Classical/344-classical-pcfsc-fourier/MIDI/344-classical-pcfsc-fourier-perfect.mid` (grid-locked) |
| Recent excluded (≤7 d) | SP-037, SP-071, SP-097, SP-123, SP-106, SP-094, SP-167, SP-135 |
| Pool size | 111 |

## 2. Source composition

| Field | Value |
|---|---|
| Style / key | Classical — **F natural minor** (pcs {0,1,3,5,7,8,10}) |
| Meter / BPM | 4/4 @ 90 BPM · 480 TPB (16th = 120, bar = 1920) |
| Length | 24 bars / 6 sections (S1..S6, 4 bars each), 46080 ticks ≈ 64 s notated (75.4 s rendered incl. tail) |
| Form | Through-composed — F aeolian · pentatonic · dorian · harmonic-minor · pentatonic · aeolian (PCFSC pitch-class trajectory) |
| Voices | Violin (40, ch0), String Ensemble (48, ch1), Cello (42, ch2), Harp (46, ch3), Drums (ch9) |

**Harmony note:** the piece's `section_pools` describe the PCFSC method's conceptual
pitch-class trajectory (dorian / harmonic-minor borrowings), but the composed notes
were post-processed to stay **globally diatonic to F natural minor** — no pc 2/4/6/9/11
appears anywhere. The in-scale audit therefore checks the global key scale.

## 3. Pre-flight — RULES ADHERENCE GATE

| Rule | Source (grid-locked) |
|---|---|
| 1. Grid sync (16th = 120) | **PASS — 0 off-grid** |
| 2. Harmony (in-key + chord-tone) | **PASS — 0 out-of-scale / 0 out-of-chord** |
| 3. Zero-drift | **PASS — 5 note tracks = 46080 ticks (1 distinct length)** |

**Verdict: PASS** on `344-classical-pcfsc-fourier-perfect.mid`
(2507 pitched / 48 drum onsets, 0 off-grid / 0 out-of-scale / zero-drift).
Fresh read-only audit `.mid` reproduces 0 off-grid / 0 out-of-scale vs F natural
minor; the in-chord half is covered by the source's own canonical `harmony_audit`
(summary.json: lead in-scale-only, harmony/bass/arp in-chord — all tracks `passes: true`,
0 untagged-out-of-scale / 0 strong violations). No rework needed → proceed to the SP method.

## 4. SP-111 method — granular microsonic engine (absolute layer)

**Layer: ABSOLUTE** — the whole grid-locked composition is rendered dry
(FluidSynth SP-001), then the ENTIRE stereo mix is fed through the Odd1Microsonic
granular engine (2 layers × 4 playheads, forward TIME PATH, independent per-playhead
pitch). A harmonic-shimmer playhead set (unison / +octave / −octave / +5th) turns the
string texture into a granular cloud while preserving the harmonic skeleton; a 30% dry
blend keeps the phrase and attack intelligible. Left/right channels are rendered
through independent-seed instances → decorrelated stereo grains (width 0.85).

| Param | Value |
|---|---|
| mode | synth (offline) |
| time_path | forward |
| grain size / spacing | 60 ms / 60 ms |
| playhead pitch (layer 0 · layer 1) | [0, +12, −12, +7] st · [0, 0, +12, −7] st |
| dry mix | 0.30 |
| wet mix | 0.85 |
| sample rate | 44100 Hz |

## 5. Results

| Metric | Value |
|---|---|
| Integrated LUFS | **−18.00** (target −18.0 classical) |
| True peak | **−4.83 dBTP** (ceiling −1.0; dynamic piece sits below ceiling — correct) |
| Silence ratio | **1.18%** |
| RMS (mono) | 0.0699 |
| Stereo width ratio | 0.847 (wide — per-channel granular decorrelation) |

**Silence geometry:** the per-second RMS map is uniform (0.05–0.085) across the full
75.4 s with a natural tail decay (0.048–0.052 over the last ~6 s). Silence is low not
because of gaps but because the granular cloud (60 ms grains every 60 ms → near-continuous
overlap) sustains low-level texture through the tail — the method's inherent character,
not a bug. No mid-track gaps.

## 6. Verification — granular fingerprint

Granular resynthesis should *preserve* the harmonic skeleton (not turn it to noise):
grains keep pitch, the unison playheads dominate, so the output stays tonal with a
cloud/timbre shift.

| Metric | Value |
|---|---|
| Spectral correlation (dry vs wet, per 0.5 s window) | **0.707** |
| Mean dominant-frequency shift | **57.5 Hz** |
| Windows measured (dry / wet) | 131 / 150 |

**Granular verdict: PASS** (correlation 0.707 ≫ 0.5, dominant frequency shift 57.5 Hz
≪ 80 Hz — the harmonic skeleton is intact; the ±octave/+5th shimmer playheads add
high-frequency grain without destroying the fundamental). Not a noise generator.

## 7. Files

| Path | Size | Role |
|---|---|---|
| `SP111-odd1-granular-344-classical-pcfsc-fourier.wav` | 13.31 MB | mastered full mix |
| `SP111-odd1-granular-344-classical-pcfsc-fourier.ogg` | 433 KB | Opus (voip 48k) listening render |
| `dry_full_mix_sp001_reference.wav` | 13.31 MB | SP-001 dry reference |
| `MIDI/344-classical-pcfsc-fourier-perfect.mid` | — | grid-locked source (copied) |
| `MIDI/344-classical-pcfsc-fourier-phase1.mid` | — | phase-1 raw Fourier draft (copied) |
| `provenance.json` | — | full sidecar |
| `Analysis/render_stats.json` | — | verification numbers |
| `Scripts/produce_sp111_cron.py` | — | reproducible generator |

## 8. Method notes

- Module API used directly (`Odd1Microsonic(seed=…).set_playhead(…).render(buffer, mode="synth", …)`)
  per its docstring — `produce()` only fully wires SP-001/SP-011/SP-075; SP-111 is self-contained.
- `render()` outputs mono → each stereo channel rendered by an independent-seed engine
  instance (stereo width preserved + widened via decorrelated grains).
- Pure-Python granular loop (8 playheads × ~1.1 k grains, `np.interp` + per-grain one-pole
  filter): ~32 s for 75 s of stereo. Acceptable for a one-off absolute-layer transform.
- `master()` LUFS metering dominated wall time (236 s — the known ~2.5×-realtime cost).
  Wall time total: 268 s.

## 9. Selection metadata

Deterministic date seed `20261215`; full selection record in
`Styles/_cron_tmp/prod_select_20261215.json`.
