# REPORT — SP-128 QuadraMorph × 333-landal-bollo-koos-rework

**Job:** random-style production (SP) — layer-aligned (2026-12-25)
**Method:** SP-128 — Four-Corner XY Morph Multi-Effect (`sound.effects.quadra_morph`, Sample Logic Quadra-style)
**Source composition:** `Hybrid/333-landal-bollo-koos-rework` (Dutch Children / Minidisco-Folk hybrid, Bb major)
**Seed:** 20261225

---

## 1. Selection

| Field | Value |
|---|---|
| Registry source | `workflows.musicom_workflow.SP_METHODS` (126 implemented entries) |
| Method | **SP-128** → `sound.effects.quadra_morph` |
| Source MIDI | `Hybrid/333-landal-bollo-koos-rework/MIDI/333-landal-bollo-koos-rework-perfect.mid` (grid-locked) |
| Recent excluded (≤7 d) | SP-011, SP-083, SP-099, SP-123, SP-162, SP-178, SP-186 |
| Already-on-source | (none) |
| Pool size | 118 |
| Candidates | 583 scanned → 469 well-formed |

## 2. Source composition

| Field | Value |
|---|---|
| Style / key | Hybrid (Dutch Children / Minidisco-Folk) — **Bb major** (`{Bb,C,D,Eb,F,G,A}`) |
| Meter / BPM | **4/4** @ 110 BPM · 480 TPB · bar = 1920 ticks |
| Length | 32 bars / 8 sections, 61440 ticks ≈ 69.8 s (80.4 s dry render w/ tail) |
| Form | Intro · FolkA · FolkA2 · DiscoB · DiscoB2 · Bridge · HybridD · Outro (4 bars each) |
| Voices | Flute (74, ch0) · Lead 1 square (80, ch1) · Pad 1 new age (88, ch2) · Acoustic Guitar steel (25, ch3) · Electric Bass finger (33, ch4) · Drums (ch9) |
| Harmony | 1 chord/bar: I I I I · I IV V I · IV ii V I · vi IV I V · I V vi IV · ii V iii vi · I vi IV V · V V I I |
| DNA | Polo Beer motif (1-3-5-4-2 flute) · root-fifth walking bass (Bb-F) · Euclidean kick + clap 2&4 · anthemic synth hook |

## 3. Pre-flight — RULES ADHERENCE GATE

| Rule | Source (grid-locked) |
|---|---|
| 1. Grid sync (16th = 120) | **PASS — 0 off-grid** |
| 2. Harmony (in-scale / in-chord) | **PASS — 0 out-of-scale / 0 out-of-chord** |
| 3. Zero-drift | **PASS — 6 note tracks = 61440 ticks (1 distinct length)** |

**Verdict: PASS** on `333-landal-bollo-koos-rework-perfect.mid`
(1188 notes = 784 pitched / 404 drums; 0 off-grid / 0 out-of-scale / 0 out-of-chord,
zero-drift). No rework needed → proceed straight to the SP method.

## 4. SP-128 method — four-corner XY morph (absolute layer)

**Layer: ABSOLUTE** — the whole grid-locked composition is rendered dry
(FluidSynth SP-001 reference, `-R 0 -C 0`), then ONE `QuadraMorph` moves
continuously through the XY pad across the ENTIRE mix (stereo-linked positions).
Four corners, each an ordered effect chain of the 10 implemented processors:

| Corner | Name | Chain |
|---|---|---|
| 0 (BL) | forest | reverb (decay 0.55 / mix 0.35) → chorus (0.4 Hz / mix 0.25) |
| 1 (BR) | minidisco | delay (170 ms / fb 0.45 / mix 0.4) → phaser (0.45 Hz / mix 0.3) |
| 2 (TL) | sunday-crush | drive (gain 3.0) → chorus (0.6 Hz / mix 0.5) |
| 3 (TR) | stutter | gate (8 Hz / duty 0.5) → tremolo (6 Hz / depth 0.5) |

**Motion:** `auto` Lissajous orbit, 3.0 cycles over the piece, 8 ms weight
smoothing (click-free gestures). Bilinear weights always sum to 1.0.

## 5. Results

| Metric | Value |
|---|---|
| Integrated LUFS | **−14.00** (target −14.0 hybrid) |
| True peak | **−1.27 dBTP** (ceiling −1.0) |
| Output peak | 0.8640 |
| Silence ratio | **11.10%** |
| RMS (mono) | 0.1469 |
| Render length | 80.42 s (3546432 samples, no tail change) |

| Artifact | Path | Size |
|---|---|---|
| Final WAV | `Audio/SP128-quadra-morph-333-landal-bollo-koos-rework.wav` | 14,185,772 B |
| Final OGG (Opus 48k) | `Audio/SP128-quadra-morph-333-landal-bollo-koos-rework.ogg` | 469,830 B |
| Dry reference | `Audio/dry_full_mix_sp001_reference.wav` | 14,185,772 B |
| Morph raw | `Audio/quadra_morph_raw.wav` | on disk |
| Stems (×6) | `Audio/stems/` | 6 track WAVs |

## 6. Verification — pitch + morph fingerprint

| Metric | Dry | Final | Δ |
|---|---|---|---|
| Pitch hit-rate | 1.0000 | 0.9931 | −0.007 |
| Mean harmonic energy | 0.4352 | 0.4798 | **+0.045 (+10.3%)** |
| Stereo width (side/mid) | 0.1607 | 0.1494 | −0.011 |
| Per-sample max jump | 0.375 | 0.701 | gate/tremolo AM (not zipper) |

**Pitch verdict: PASS** (hit-rate 0.993 ≥ 0.60, harmonic energy 0.480 ≥ 0.30;
HE retention 1.10 — the morph *adds* harmonic energy, no noise reduction).

**Morph fingerprint (the SP-128 signature) — temporal timbre movement:**
spectral centroid sweeps **2414 → 5688 Hz** (spread **4242 Hz**) and stereo
width swings **0.016 → 0.286** (spread 0.286) across the piece — the XY pad
visibly travels through the crushed/phaser/delay corners, not a static stamp.

The 11.10% silence is the final ~4 s decay tail (RMS 0.16 → 0.00 after the
last note) — legitimate outro pad, no mid-track gaps (per-second RMS holds
0.09–0.29 through s≈76).

## 7. Preflight record (before/after)

| Metric | Before | After |
|---|---|---|
| off-grid | 0 | 0 (no rework needed) |
| out-of-scale | 0 | 0 |
| out-of-chord | 0 | 0 |
| zero-drift | PASS (61440) | PASS (61440) |

No composition fixes required — source `-perfect.mid` was already rule-clean
(composition cron 1fc3fd65d359 output).

## 8. Wall-clock

| Stage | Seconds |
|---|---|
| Dry FluidSynth render | ~9 |
| QuadraMorph corner render + motion (8 corner passes, per-sample) | ~long |
| master() LUFS pass | ~260 |
| Stems + verification | ~15 |

Full details in `provenance.json`; per-second RMS map, centroid/width series in
`Analysis/render_stats.json`.
