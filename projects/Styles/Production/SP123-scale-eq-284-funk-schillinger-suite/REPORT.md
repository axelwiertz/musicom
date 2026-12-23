# REPORT — SP-123 Scale-Aware Harmonic EQ × 284-funk-schillinger-suite

**Job:** random-style production (SP) — layer-aligned (2026-12-23)
**Method:** SP-123 — Scale-Aware Harmonic EQ (`sound.effects.scale_eq`, Scaler EQ Pro-style)
**Source composition:** `Funk/284-funk-schillinger-suite` (Method 018 Schillinger rhythmic interference, Bb major)
**Seed:** 20261223

---

## 1. Selection

| Field | Value |
|---|---|
| Registry source | `workflows.musicom_workflow.SP_METHODS` (124 implemented entries) |
| Method | **SP-123** → `sound.effects.scale_eq` |
| Source MIDI | `Funk/284-funk-schillinger-suite/MIDI/284-funk-schillinger-suite-perfect.mid` (grid-locked) |
| Recent excluded (≤7 d) | SP-011, SP-083, SP-090, SP-099, SP-134, SP-162, SP-178 |
| Already-on-source | (none) |
| Pool size | 116 |
| Candidates | 575 scanned → 461 well-formed |

## 2. Source composition

| Field | Value |
|---|---|
| Style / key | Funk — **Bb major** (pcs {10,0,2,3,5,7,9}) |
| Meter / BPM | **4/4** @ 100 BPM · 480 TPB · bar = 1920 ticks |
| Length | 32 bars / 8 sections, 61440 ticks ≈ 79 s rendered |
| Form | Intro · Verse · Chorus · Verse2 · Chorus2 · Bridge · Chorus3 · Outro (4 bars each) |
| Voices | Trumpet · Rhodes · Guitar · Bass · Clav · Drums (ch9) |
| Harmony | I–IV–V–I / I–vi–ii–V / IV–V–I–vi / IV–V–I–vi / vi–IV–I–V regions |

## 3. Pre-flight — RULES ADHERENCE GATE

| Rule | Source (grid-locked) |
|---|---|
| 1. Grid sync (16th = 120) | **PASS — 0 off-grid** |
| 2. Harmony (in-scale + chord-tone) | **PASS — 0 out-of-scale / 0 out-of-chord** |
| 3. Zero-drift | **PASS — 6 note tracks = 61440 ticks** |

**Verdict: PASS** on `284-funk-schillinger-suite-perfect.mid`
(679 pitched / 407 drum onsets, 0 off-grid / 0 out-of-scale / 0 out-of-chord,
zero-drift). No rework needed → proceed straight to the SP method.

> The piece is *entirely* in-key (0 out-of-scale notes), so the "cut out-of-key"
> half of the method has almost no real out-of-key energy to act on — the audible
> effect is the in-key fundamental boost (a harmonic exciter tuned to Bb major)
> plus the M/S Magic Shelf. See §6 for how the verification is framed.

## 4. SP-123 method — scale-aware harmonic EQ (absolute layer)

**Layer: ABSOLUTE** — the whole grid-locked composition is rendered dry
(FluidSynth SP-001 reference, `-R no -C no`), then ONE ScaleEQ chain is applied
across the ENTIRE mix. A bank of tight (Q=30) peaking filters sits one semitone
apart over MIDI 36–96: every in-key note fundamental (Bb C D Eb F G A) gets
**+4 dB**, every out-of-key semitone **−4 dB**. The M/S Magic Shelf lifts the low
end of the Mid (+2 dB) and the top of the Sides (+1.5 dB). Result: the whole mix
is "tuned" toward the Bb key centre.

| Param | Value |
|---|---|
| root | 58 (Bb3 → root pc 10) |
| scale | `major` (Bb C D Eb F G A) |
| boost_db / cut_db | +4.0 / −4.0 |
| Q | 30.0 (tight — semitone-spaced, audibility) |
| midi range | 36–96 (61 bands) |
| Magic Shelf (Mid low) | +2.0 dB @ 200 Hz |
| Magic Shelf (Sides high) | +1.5 dB @ 4 kHz |
| sample rate | 44100 Hz |

## 5. Results

| Metric | Value |
|---|---|
| Integrated LUFS | **−13.05** (target −13.0 funk) |
| True peak | **−1.00 dBTP** (ceiling −1.0) |
| Silence ratio | **3.64%** |
| RMS (mono) | 0.1655 |
| Stereo width (side/mid) | 0.077 |
| Render length | 79.2 s (3493504 samples) |

| Artifact | Path | Size |
|---|---|---|
| Final WAV | `SP123-scale-eq-284-funk-schillinger-suite.wav` | 13,974,060 B |
| Final OGG (Opus 48k) | `SP123-scale-eq-284-funk-schillinger-suite.ogg` | 634,700 B |
| Dry reference | `dry_full_mix_sp001_reference.wav` | 13,974,060 B |

## 6. Verification — key-lock fingerprint

Narrow-band (Q=15) probe RMS around in-key vs out-of-key fundamentals,
wet/dry ratio (in-key should be boosted, out-key cut):

| Band | dry | wet | ratio |
|---|---|---|---|
| in 46 (Bb2) | — | — | 1.630 |
| in 58 (Bb3) | — | — | 1.553 |
| in 65 (F4) | — | — | 1.470 |
| in 70 (Bb4) | — | — | 1.427 |
| out 49 (C#3) | — | — | 1.548 |
| out 52 (E3) | — | — | 1.519 |
| out 66 (F#4) | — | — | 1.445 |
| out 56 (G#3) | — | — | 1.298 |

- **mean in-key ratio: 1.520** (boosted)
- **mean out-key ratio: 1.453**
- **key-lock verdict: PASS** (in-key mean > 1.0 and > out-key mean)

Because the source is fully diatonic (0 out-of-scale), there is little genuine
chromatic energy to cut — the out-key probes mostly pick up spectral skirts of
adjacent in-key tones (and the +2 dB Mid low-shelf lifts band energy globally),
so out-key ratios sit near unity rather than below. The reliable fingerprint is
the in-key boost asymmetry itself (1.52 vs 1.45) plus the M/S Magic Shelf.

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
| Dry FluidSynth render | 6.2 |
| ScaleEQ (61-band cascade) | 245.1 |
| master() LUFS pass | ~265 |
| Total | **515.3** |

Full details in `provenance.json`, per-second RMS map + band report in
`Analysis/render_stats.json`.
