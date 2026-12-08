# REPORT — SP-167 FormulaDrumKit × 079-minimalism-isorhythm

**Job:** random-style production (SP) — layer-aligned (2026-12-08)
**Method:** SP-167 — Formula-Driven Procedural Drum Kit (`sound.generators.formula_drumkit`, Drumlabooh 14-style)
**Source composition:** `Minimalism/079-minimalism-isorhythm` (Method 032 Isorhythmic Talea-Color, Pärt holy-minimalism)
**Seed:** 20261208

---

## 1. Selection

| Field | Value |
|---|---|
| Registry source | `workflows.musicom_workflow.SP_METHODS` (115 implemented entries) |
| Method | **SP-167** → `sound.generators.formula_drumkit` |
| Source MIDI (selected) | `Minimalism/079-minimalism-isorhythm/MIDI/079-minimalism-isorhythm.mid` |
| Recent excluded (≤7 d) | SP-135 |
| Already-on-source | (none) |
| Pool size | 113 |

## 2. Source composition

| Field | Value |
|---|---|
| Style / key | Minimalism — **E natural minor** (pcs {4,6,7,9,11,0,2}) |
| Origin | Method 032 Isorhythmic Talea-Color Mapping (`generators.tintinnabuli`) |
| BPM / meter / TPB | 92 · 4/4 · 480 TPB (16th = 120, bar = 1920) |
| Length | 24 bars / 6 sections, 62.6 s = 46080 ticks |
| Voices | M-Voice Viola (41, ch0), T-Voice Cello (42, ch1), Violin pad (40, ch2), Bass drone (43, ch3), Bells (9, ch4), Drums (ch9) |

## 3. Pre-flight — RULES ADHERENCE GATE

| Rule | Source (grid-locked) |
|---|---|
| 1. Grid sync (16th = 120) | **PASS — 0 off-grid** |
| 2. Harmony (in-scale + chord-tone) | **PASS — 0 / 0** |
| 3. Zero-drift | **PASS — 6 tracks = 46080** |

**Verdict: PASS** on `079-minimalism-isorhythm.mid` (0 off-grid / 0 out-of-scale /
0 out-of-chord / zero-drift, `pitched` = 396). No rework needed.

## 4. SP-167 method — formula voices (absolute layer)

**Layer: ABSOLUTE** — every voice re-synthesized from the FormulaDrumKit engine
primitives (AST-whitelisted formulas over `t`, waveforms sine/tri/square/metal/noise).
No FluidSynth / GM samples. Note material (pitches + 16th grid) preserved 1:1.

The engine is nominally a *drum kit*, but its `Formula` + `DrumVoice` primitives are a
general formula synthesizer, so the whole Pärt texture is expressed as formula voices:

| Role | Waveform / formula | Character |
|---|---|---|
| M-Voice (vla) | tri + sine octave partial, `exp(-t*3.2)` | bowed-string warmth |
| T-Voice (cello) | tri + sine 1.5× partial, `exp(-t*2.6)` | darker shadow line |
| Violin pad | sine+tri, `0.60*exp(-t*0.7)+0.40` | sustained organum |
| Bass drone | sub sine + square octave, sustained | root drone |
| Bells | sine + 2.4× inharmonic partial, `exp(-t*5.5)` | bell sonority (tingtinnabuli) |
| Drums (ch9) | RITM kick/snare/hat formulas + metal ride | soft pulse |

Formula sandbox is AST-whitelisted (arith + exp/sin/cos/tanh/abs/min/max/sqrt only;
attribute access rejected). Per-note pitch is a constant-frequency formula; bells get a
2.4× partial to keep a slightly-chiming, Pärt-appropriate inharmonic tint.

Pipeline: preflight → per-note formula render (44100 Hz, overlap-add, register pan) →
`master()` (target -18.0 LUFS, −1 dBTP) → WAV + Opus OGG → pitch/silence/RMS
verification → per-role stems → provenance + report.

## 5. Verification (pitch mandatory check)

| Metric | Value |
|---|---|
| Pitch hit rate (0.5 s windows, harmonic-match k=1..8) | **0.9921** — 126 valid windows |
| Mean harmonic energy (8 harmonics of dominant peak) | **0.4879** |
| **Pitch verdict** | **PASS** — tonal, not noise |
| Integrated LUFS | -18.00 (target -18.0) |
| True peak | 0.644 |
| Silence ratio | **3.44%** |
| RMS | 0.0890 |
| Stereo width (side/mid RMS) | 0.316 |

## 6. Artifacts

| File | Size |
|---|---|
| `SP167-formula-drumkit-079-minimalism-isorhythm.wav` | 11397016 B |
| `SP167-formula-drumkit-079-minimalism-isorhythm.ogg` | 576593 B (Opus 48k voip) |
| `SP167_formula_raw.wav` | 11397016 B (pre-master) |
| `MIDI/079-minimalism-isorhythm.mid` | 5679 B (source) |
| `MIDI/079-minimalism-isorhythm-phase1.mid` | 1074 B (phase-1 sidecar) |
| `Audio/stems/` (6 per-role WAVs) | — |
| `Analysis/render_stats.json`, `provenance.json` | — |

## 7. Notes

- **Absolute-layer formula re-synthesis**: no GM samples. The `Formula` engine parses
  per-note frequency/cutoff/amp expressions with an AST whitelist (no blind eval), so the
  render is fully deterministic and safe.
- **Bell sonority fits Pärt**: the 2.4× inharmonic partial on the bells voice gives the
  tintinnabuli bell quality; the tri+partial string voices keep the bowed-pad warmth.
- **Drums fully procedural** from the engine's own `RITM` kit formulas (sine kick sweep,
  noise+tri snare, metal hat) + a custom metal `ride` for the dense-movement pulse.
- `master()` true-peak is a ceiling; minimalism target −18 LUFS.
- File sizes all `> 40 B`; OGG `> 10 KB`.
