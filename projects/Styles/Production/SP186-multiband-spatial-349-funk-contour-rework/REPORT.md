# REPORT — SP-186 Multiband Spatial Processor × 349-funk-contour-rework

**Job:** random-style production (SP) — layer-aligned (2026-12-24)
**Method:** SP-186 — 5-Band Multiband Spatial Processor (`sound.effects.multiband_spatial`, PhotonDSP 3D WideEngine-style)
**Source composition:** `Funk/349-funk-contour-rework` (Method 095 Contour Theory, E minor — pentatonic melody over aeolian harmony)
**Seed:** 20261224

---

## 1. Selection

| Field | Value |
|---|---|
| Registry source | `workflows.musicom_workflow.SP_METHODS` (126 implemented entries) |
| Method | **SP-186** → `sound.effects.multiband_spatial` |
| Source MIDI | `Funk/349-funk-contour-rework/MIDI/349-funk-contour-rework-perfect.mid` (grid-locked) |
| Recent excluded (≤7 d) | SP-011, SP-083, SP-099, SP-123, SP-134, SP-162, SP-178 |
| Already-on-source | (none) |
| Pool size | 118 |
| Candidates | 579 scanned → 465 well-formed |

## 2. Source composition

| Field | Value |
|---|---|
| Style / key | Funk — **E minor** (pentatonic pcs {4,7,9,11,2} over aeolian {4,6,7,9,11,0,2}) |
| Meter / BPM | **4/4** @ 100 BPM · 480 TPB · bar = 1920 ticks |
| Length | 32 bars / 8 sections, 61440 ticks ≈ 79.4 s rendered |
| Form | contour-8: Intro · Theme · Variation · Development · Bridge · Climax · Coda · Outro (4 bars each) |
| Voices | Lead (Trumpet 56) · Counter (Tenor Sax 66) · Pad (Clavi 7) · Bass (Double Bass 43) · Drums (ch9) |
| Harmony | chordarp harmoniser, harmony-first; per-bar chord pcs (Em/Bm/G/Am/C regions) |

## 3. Pre-flight — RULES ADHERENCE GATE

| Rule | Source (grid-locked) |
|---|---|
| 1. Grid sync (16th = 120) | **PASS — 0 off-grid** |
| 2. Harmony (in-scale / in-chord) | **PASS — 0 out-of-scale / 0 out-of-chord** |
| 3. Zero-drift | **PASS — 5 note tracks = 61440 ticks (1 distinct length)** |

**Verdict: PASS** on `349-funk-contour-rework-perfect.mid`
(1782 pitched / 736 drum onsets, 0 off-grid / 0 out-of-scale / 0 out-of-chord,
zero-drift). No rework needed → proceed straight to the SP method.

Audit mirrors the source's own harmony convention: Lead/Counter (ch0/ch1) are
pentatonic *in-scale-only*; Pad/Bass (ch2/ch3) are *in-chord* per-bar; drums
(ch9) unpitched.

## 4. SP-186 method — 5-band multiband spatial (absolute layer)

**Layer: ABSOLUTE** — the whole grid-locked composition is rendered dry
(FluidSynth SP-001 reference, `-R no -C no`), then ONE MultibandSpatialProcessor
is applied across the ENTIRE mix. LR8 crossovers (150/400/2000/6000 Hz) split the
M/S field into 5 bands; each band gets pan / Haas delay / detune / width; then
Advanced Spatial (early reflections + phase decorrelation) plus transient-aware
reduction (attack transients pulled back toward centre to keep funk punch).

| Band | Range | pan | width | haas/detune |
|---|---|---|---|---|
| 0 | < 150 Hz | 0.0 | 0.5 (narrow low-end) | — |
| 1 | 150–400 Hz | −0.15 | 1.15 | 4 ms |
| 2 | 400–2000 Hz | 0.0 | 1.35 | 7 ms |
| 3 | 2000–6000 Hz | +0.20 | 1.5 | 3 cents |
| 4 | > 6000 Hz | 0.0 | 1.7 | 11 ms / 5 cents |

Advanced Spatial: enabled · nonlinear_drive 0.08 · comb_feedback 0 ·
early_reflections 0.18 · phase_decorrelation 0.12 · 16 reflections · room 0.5.
Transient reduction 0.6 · master width 1.0 · mix 1.0.

## 5. Results

| Metric | Value |
|---|---|
| Integrated LUFS | **−13.62** (target −13.0 funk) |
| True peak | **−1.00 dBTP** (ceiling −1.0) |
| Output peak | 0.8913 (correctly below ceiling) |
| Silence ratio | **4.16%** |
| RMS (mono) | 0.1547 |
| Render length | 79.37 s (3500032 samples) |

| Artifact | Path | Size |
|---|---|---|
| Final WAV | `SP186-multiband-spatial-349-funk-contour-rework.wav` | 14,000,172 B |
| Final OGG (Opus 48k) | `SP186-multiband-spatial-349-funk-contour-rework.ogg` | 633,722 B |
| Dry reference | `dry_full_mix_sp001_reference.wav` | 14,000,172 B |

## 6. Verification — spatial fingerprint

| Metric | Dry | Final | Δ |
|---|---|---|---|
| Stereo width (side/mid RMS) | 0.1290 | 0.2298 | **+0.101 (+78%)** |
| Stereo correlation (L·R) | 0.9675 | 0.9016 | **−0.066 (decorrelated)** |

**Spatial verdict: PASS** (width ratio up, correlation down).

Per-band side/mid width profile on the final stereo (module's own LR8 split):

| Band | Range | width |
|---|---|---|
| 0 | < 150 Hz | 0.360 |
| 1 | 150–400 Hz | 0.423 |
| 2 | 400–2000 Hz | 0.249 |
| 3 | 2000–6000 Hz | 0.194 |
| 4 | > 6000 Hz | 0.242 |

> The measured per-band profile reflects the *source's* own stereo-energy
> distribution (low-mid band carries the most side content in the dry render),
> not a monotonic high-boost. The reliable fingerprint is the global width
> doubling (+78%) and the correlation drop — the mix is audibly widened and
> de-correlated while transients stay anchored via transient_reduction 0.6.
> Intermediate wet peak reached 1.89 in float; mastering re-normalised to −1 dBTP
> (final peak 0.89) with no clipping.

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
| Dry FluidSynth render | 9.0 |
| SP-186 multiband spatial (8 biquad passes × M/S) | 60.2 |
| master() LUFS pass | ~261 |
| Total | **330.8** |

Full details in `provenance.json`, per-second RMS map + band width profile in
`Analysis/render_stats.json`.
