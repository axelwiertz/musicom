# REPORT — SP-099 Impulse Response Designer (2026-12-20)

## Job
**random-style production (SP) layer-aligned** — nightly cron, seed `20261220`.

## Selections

| Item | Value |
|---|---|
| Method | `SP-099` → `sound.effects.ir_designer` |
| Method desc | Impulse Response Designer — 10 algorithmic IR synthesis techniques (Convolution Playground-style) |
| Registry source | `workflows.musicom_workflow.SP_METHODS` (122 implemented methods) |
| Source MIDI | `Styles/Experimental/032-prime-fractal-full/voice-leading-graph-search-example.mid` |
| Source project | Neo-Riemannian SATB voice-leading study, C major, 88 BPM, 480 TPB, 4 voices (all piano, program 0, ch 0–3) |
| Excluded (recent 7d) | SP-037, SP-071, SP-083, SP-090, SP-111, SP-134, SP-162 |
| Excluded (baseline) | SP-001 |
| Pool size | 114 |

## Source composition
- **Form**: 6 quarter-note chords = 2880 ticks (~4.09 s), all diatonic C major.
- **Progression**: I → vi → IV → ii → V → I (C → Am → F → Dm → G → C).
- **Voices** (SATB, minimal-motion voice leading): Soprano E E F E D E · Alto C C A A B C · Tenor G E A A G G · Bass C A F D G C.

## Pre-flight 3-rule audit (before any sound change)

| Rule | Result |
|---|---|
| Grid sync (8th = 240) | **0 off-grid** ✅ |
| Harmony (out-of-scale) | **0** ✅ |
| Harmony (out-of-chord) | **0** ✅ |
| Zero-drift (track ends) | **`{2880}` single value** ✅ |

**Verdict: clean on all three — no rework needed.** Source shipped as-is (copied to project MIDI).

## Method — absolute-layer application
SP-099 is an **effect** method → it replaces the production layer only. No
source notes changed. Pipeline:

1. FluidSynth dry render (SP-001 carrier, `-R 0 -C 0 -g 1.2`, FluidR3_GM.sf2).
2. Design IRs: primary **`reverb`** (rt60 1.5 s, dur 2.0 s, full density);
   alternate **`chord_body`** (C4 E4 G4 C5, decay_rate 8.0 — reinforces the
   C-major harmony) as a toolbox demonstration.
3. FFT convolution (`scipy.signal.fftconvolve`) of each channel with the
   primary IR → **wet** (2.0 s tail added).
4. Dry/wet blend 0.55/0.45 → **blended**.
5. `master()` → target `-14.0` LUFS, ceiling `-1.0` dBTP.

IR recipes available in the toolbox: `reverse_bloom, drawn_echoes, chord_body,
filter_sweep, vowel, spectral_delay, rain, reverb, metallic_bloom, fm_body`.

## Verification (real numbers)

| Metric | Dry | Final |
|---|---|---|
| Duration | 6.594 s | 8.594 s (**+2.000 s tail**) |
| Hit rate (C-major pcs) | 1.000 | **1.000** |
| Mean harmonic energy (8 harmonics) | 0.505 | **0.696** |
| HE retention | — | **1.377** (reverb boosted harmonics) |
| LUFS / peak | — | −14.00 LUFS / −1.88 dBTP |
| Silence | — | 42.66% (tail padding only) |
| RMS / width | — | 0.1016 / 0.615 |

**Pitch verdict: PASS** (hit 1.0 ≥ 0.60, HE 0.696 ≥ 0.30).

- **Silence profile**: rms/sec = `[0.1375, 0.1591, 0.1763, 0.11, 0.0354, 0.0005, 0, 0, 0]`
  — music continuous through the first ~5 s, then a clean reverb tail. **No
  mid-track gaps.** The 42.66% silence is the post-final-note convolution +
  FluidSynth tail (legitimate).
- **Effect fingerprint**: convolution reverb measurably raised harmonic energy
  (50.5% → 69.6%, ×1.38) and lengthened the render by 2.0 s — the reverb tail
  is real, not a no-op.

## Artifacts

| Path | Size |
|---|---|
| `Audio/SP099-ir-designer-032-voice-leading-graph-search.ogg` | 52 KB |
| `Audio/SP099-ir-designer-032-voice-leading-graph-search.wav` | 1.4 MB |
| `Audio/dry_full_mix_sp001_reference.wav` | 1.1 MB |
| `Audio/wet_convolution_reverb_raw.wav` | 1.5 MB |
| `MIDI/voice-leading-graph-search-example.mid` | 317 B |
| `Audio/stems/track0X_Acoustic_Grand_Piano.wav` ×4 | dry per-voice |
| `Analysis/render_stats.json`, `provenance.json`, `REPORT.md` | — |

Stems are the **dry** per-track render (4 piano voices) — the IR effect is a
master-bus treatment applied post-stem, per the absolute-layer contract.

## Notes
- Source is a very short (4.09 s) study; the reverb tail triples its perceived
  length. Fine for the SP-099 demonstration.
- Full parameter detail + audit numbers also in `provenance.json`.
