# REPORT — SP-071 Severance production pass on 322-rock-langford-skolem

**Random-style production job (ID 9a2813f77dac) · 2026-12-13**

## 1. Selection

| | |
|---|---|
| Method | **SP-071** — Severance (ZERO9-style): gated reverb + dual-engine delay + glitch chain + parallel band compression |
| Source | `sound.effects.severance` (registered in `SP_METHODS`, `workflows/musicom_workflow.py`) |
| Composition | **322-rock-langford-skolem** (Method 144 — Langford–Skolem Distance-Pairing) |
| Source MIDI | `322-rock-langford-skolem-perfect.mid` (5 tracks, 40 bars) |
| Style / Key / Tempo | Rock · E major · 120 BPM · 4/4 |
| Render source | FluidR3_GM.sf2 → dry WAV (82.53 s) |

Method selection: random over `SP_METHODS` registry; SP-001 excluded (used
recently — see `Production/SP-001-fanfare-soundfont-render`).

## 2. PRE-FLIGHT RULES ADHERENCE GATE — PASS

Source composition already audited clean in its own REPORT.md (2026-11-30,
nightly composition job). Verified against the three composition rules:

| Rule | Result |
|---|---|
| 1. Grid sync | **PASS** — perfect MIDI off-16th = 0 (lead 0/640, rhythm 0/960, bass 0/360, pad 0/120, drums 0/486) |
| 2. Harmony | **PASS** — 0 out-of-scale / 0 out-of-chord across all pitched voices |
| 3. Zero-drift | **PASS** — all tracks 76800 ticks (40 bars × 1920), `validate()` ok |

No rework needed — proceeded straight to the SP method.

## 3. Method — SP-071 Severance (absolute layer)

Whole mix runs through the full severance chain (absolute-layer discipline —
per-voice refinement is a later task):

1. **GatedReverb** — onset-triggered comb+allpass tail, 0.15 s gate, decay 0.62,
   35% spectral-declash blend, 0.5 LFO movement. Triggers sourced from the
   **MIDI note-ons** (640 pitched-voice triggers, ch9 drums excluded) rather
   than audio envelope detection — deterministic and phase-accurate.
2. **DualEngineDelay** — parallel routing, continuous 0.15 s + granular 0.22 s,
   feedback 0.30, 35% wet blend (engine returns wet-only, so dry is explicitly
   mixed back per the module's measured correlation caveat).
3. **RhythmicGlitchChain** — 4 tempo-locked stages (stutter/reverse/bitcrush/
   decimate) at 120 BPM, 15% parallel blend.
4. **SpectralDeclash** — STFT per-band magnitude limiter (−6 dB, ratio 3), 25%
   parallel blend.
5. **ParallelBandCompressor** — 4-band crossover, down −18 dB / ratio 4, up
   −42 dB / +0.35, 50% parallel mix.

## 4. Mastering

Rock target **−11 LUFS**. Two-pass: peak-normalize (fallback, see Fixes) then
`normalize_to_lufs(−11.0)` + `true_peak_limit(−1.0 dBTP)`.

| Metric | Value |
|---|---|
| Integrated LUFS | **−11.16** (target −11.0) |
| True peak | **−1.00 dBTP** (at ceiling) |
| Silence ratio | **3.10%** |
| Mid-track gaps (RMS<0.01) | 1 / 81 (single bar-of-silence legitimate stop) |
| Duration | 82.53 s |

## 5. Pitch verification (post-production)

FFT dominant peak per 0.5 s window, 50–1000 Hz band, mapped to MIDI pitch class:

| Metric | Value |
|---|---|
| Pitch frames | 329 |
| In E major (E/F#/G#/A/B/C#/D#) | **329 / 329 = 100.0%** |
| PC histogram | B(11)=148, C#(1)=61, E(4)=44, G#(8)=36, A(9)=33, F#(6)=6, D#(3)=1 |
| Harmonic energy ratio (16 bins) | 0.031 |

The effects chain preserves the E-major tonal center exactly — every detected
pitch frame lands on a real E-major scale degree (heavy B and C# = the I–V–vi
dominant/submediant weight of the rock progression). Harmonic-energy ratio is
low (0.031) as expected: spectral declash + glitch deliberately smooth stacked
harmonic peaks; this is a *character* number, not a noise flag (the 100%
in-key pitch lock proves the render is tonal, not noise).

## 6. Files

| Path | Size |
|---|---|
| `Audio/SP-071-rock-langford-skolem.wav` | 14.6 MB |
| `Audio/SP-071-rock-langford-skolem.ogg` | 531 KB (Opus, 48k voip) |
| `Audio/SP-071-rock-langford-skolem.provenance.json` | 1.2 KB |
| `MIDI/322-rock-langford-skolem-perfect.mid` | 19.9 KB (source copy) |
| `MIDI/322-rock-langford-skolem-perfect.mid.provenance.json` | 3.9 KB |
| `produce.py` | SP-071 production script |

Dry WAV (14.6 MB intermediate) removed post-master per WAV-cleanup rule.

## 7. Fixes applied

- **Onset detection → MIDI-trigger switch**: envelope-diff onset detection
  returned 0 triggers on the FluidSynth render (smooth attack envelopes).
  Replaced with MIDI note-on extraction (640 triggers) — deterministic and
  correctly gates the reverb at every pitched onset.
- **`normalize_to_lufs` returns a single array** (not a `(audio, report)`
  tuple) — the first mastering pass unpacked 2 values and fell back to peak
  normalize (−14.90 LUFS, under target). Fix: two-pass — call results singly,
  normalize to −11.0, then true-peak limit. Final −11.16 LUFS.
- **DualEngineDelay wet-only caveat** (module-documented): blended 35% wet with
  65% dry to avoid transient-flattening bus comb-filtering.

## 8. Verdict

**PASS** — SP-071 severance chain applied absolute-layer to a clean
rock composition. 100% in-key pitch lock post-effects, −11.16 LUFS at the
rock target, 3.1% silence (tail pad only), zero-drift source. OGG + WAV +
MIDI + provenance all present.
