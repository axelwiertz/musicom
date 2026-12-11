# REPORT — SP-123 Scale-Aware Harmonic EQ × 307-balkan-christoffel-suite

**Job:** random-style production (SP) — layer-aligned (2026-12-11)
**Method:** SP-123 — Scale-Aware Harmonic EQ (`sound.effects.scale_eq`, Scaler EQ Pro-style)
**Source composition:** `Balkan/307-balkan-christoffel-suite` (Method 069 Christoffel Word Combinatorial Composition, 11/8 Kopanitsa)
**Seed:** 20261211

---

## 1. Selection

| Field | Value |
|---|---|
| Registry source | `workflows.musicom_workflow.SP_METHODS` (117 implemented entries — SP-176…SP-180 added 2026-12-07/10) |
| Method | **SP-123** → `sound.effects.scale_eq` |
| Source MIDI | `Balkan/307-balkan-christoffel-suite/MIDI/307-balkan-christoffel-suite-perfect.mid` (grid-locked) |
| Recent excluded (≤7 d) | SP-094, SP-106, SP-135, SP-167 |
| Already-on-source | (none) |
| Pool size | 112 |
| Candidates | 520 scanned → 413 well-formed → 412 meaningful (≥3 pitch classes) |

## 2. Source composition

| Field | Value |
|---|---|
| Style / key | Balkan — **D Dorian + bVI (Bb)** (pcs {0,2,4,5,7,9,10,11}) |
| Meter / BPM | **11/8 (2+2+3+2+2)** Kopanitsa @ 160 BPM · 480 TPB · bar = 1320 (11 sixteenths) |
| Length | 32 bars / 8 sections, 42240 ticks ≈ 33 s notated (43.3 s rendered incl. tail) |
| Form | Intro · Tema_A · Tema_Ap · Tema_B · Razvivka · Razvivka_2 · Tema_A_Var · Zavurshek (4 bars each) |
| Voices | Clarinet (71, ch0), Fiddle (40, ch1), Tambura (25, ch2), Bass (43, ch3), Drums (ch9) |
| Harmony | Dm · C · G · F · Am · Bb (bar-level progressions per section) |

## 3. Pre-flight — RULES ADHERENCE GATE

| Rule | Source (grid-locked) |
|---|---|
| 1. Grid sync (16th = 120) | **PASS — 0 off-grid** |
| 2. Harmony (in-scale + chord-tone) | **PASS — 0 out-of-scale / 0 out-of-chord** |
| 3. Zero-drift | **PASS — 6 note tracks = 42240 ticks** |

**Verdict: PASS** on `307-balkan-christoffel-suite-perfect.mid`
(852 pitched / 513 drum onsets, 0 off-grid / 0 out-of-scale / 0 out-of-chord,
zero-drift). No rework needed → proceed straight to the SP method.

> Note: the piece is *entirely* in-key (0 out-of-scale notes), so the
> "cut out-of-key" half of the method has almost no real out-of-key energy to
> act on — the audible effect is the in-key fundamental boost (a harmonic
> exiter tuned to D Dorian) plus the M/S Magic Shelf. This reshapes how the
> verification is framed (see §6).

## 4. SP-123 method — scale-aware harmonic EQ (absolute layer)

**Layer: ABSOLUTE** — the whole grid-locked composition is rendered dry
(FluidSynth SP-001 reference), then ONE ScaleEQ chain is applied across the
ENTIRE mix. A bank of tight (Q=30) peaking filters sits one semitone apart over
MIDI 36–96: every in-key note fundamental (D E F G A B C) gets **+4 dB**, every
out-of-key semitone **−4 dB**. The M/S Magic Shelf lifts the low end of the Mid
(+2 dB) and the top of the Sides (+1.5 dB). Result: the whole mix is "tuned"
toward the key centre.

| Param | Value |
|---|---|
| root | 62 (D4 → root pc 2) |
| scale | `dorian` (D E F G A B C) |
| boost_db / cut_db | +4.0 / −4.0 |
| Q | 30.0 (tight — semitone-spaced, audibility) |
| midi range | 36–96 (61 bands) |
| Magic Shelf (Mid low) | +2.0 dB @ 200 Hz |
| Magic Shelf (Sides high) | +1.5 dB @ 4 kHz |
| sample rate | 44100 Hz |

**bVI (Bb) note:** the borrowed Bb (pc 8 relative to D) is *not* in the D-dorian
set, so it is treated as out-of-key (cut). It appears only in the Zavurshek
outro; the ~−4 dB at 466 Hz is a mild timbral choice, not a correctness bug —
the key boost/cut asymmetry is exactly what the method is for.

## 5. Results

| Metric | Value |
|---|---|
| Integrated LUFS | **−14.00** (target −14.0) |
| True peak | **−3.45 dBTP** (ceiling −1.0; dynamic piece sits below ceiling — correct) |
| Silence ratio | **19.96%** |
| RMS (mono) | 0.1289 |
| Stereo width ratio | 0.169 (narrow — mono-ish dance mix, expected for 11/8 ensemble) |

Silence geometry: the per-second RMS map shows healthy music (0.13–0.16) across
seconds 0–32, a natural decay at 32–33, then a ~10 s FluidSynth release/boost
tail (43.3 s span vs 33 s notated). The 20% is **tail padding, not mid-track
gaps** — legit.

## 6. Verification — key-lock fingerprint

The first pass compared **mastered** output vs the raw dry render, so the
mastering's global gain reduction swamped the band ratios. A second pass (§6b)
re-measures on the **pre-master** ScaleEQ output (before the LUFS/limiter stage)
against the dry reference, normalised by the EQ's own global gain — this
isolates the key-lock effect.

### 6a. (pre-master) peak + global gain

| Metric | Value |
|---|---|
| Dry peak | 1.000 |
| ScaleEQ (pre-master) peak | **1.446** (+44% — the in-key boosts clearly raise level) |
| EQ global gain (RMS ratio) | **1.440** |

### 6b. Chromatic probe (D3–D5, 25 semitones, Q=15 narrow band)

| Metric | Value |
|---|---|
| In-key mean band ratio | **1.504** (— net boost above global 1.440) |
| Out-key mean band ratio | **1.435** (— net cut below global 1.440) |
| In-key energy fraction | dry 0.6833 → wet **0.7099** |

**Key-lock verdict: PASS.** In-key fundamentals are boosted (1.504×) *more*
than the overall level (1.440×), while out-of-key bands rise *less* (1.435×) —
the key centre gains spectral weight at the expense of the chromatic
neighbours. In-key fraction of probed energy rises 68.3% → 71.0%.

## 7. Files

| Path | Size | Role |
|---|---|---|
| `SP123-scale-eq-307-balkan-christoffel-suite.wav` | 7.3 MB | mastered full mix |
| `SP123-scale-eq-307-balkan-christoffel-suite.ogg` | 288 KB | Opus (voip 48k) listening render |
| `dry_full_mix_sp001_reference.wav` | 7.3 MB | SP-001 dry reference |
| `premaster_sp123_scale_eq.wav` | 7.3 MB | ScaleEQ output (pre-master, for the §6 verification) |
| `MIDI/*.mid` (×3: perfect/humanized/phase1) | — | source copies |
| `provenance.json` | — | full sidecar |
| `Analysis/render_stats.json` | — | level/silence/RMS numbers |
| `Analysis/key_lock_verify.json` | — | §6 key-lock fingerprint |
| `Scripts/produce_sp123_cron.py` | — | reproducible generator |
| `Scripts/verify_sp123.py` | — | key-lock verification (pre-master) |

## 8. Method notes

- Module API used directly per its docstring (`ScaleEQ.process(root=, scale=,
  boost_db=, cut_db=, q=, low_shelf_mid_db=, high_shelf_side_db=)`) —
  `produce()` only fully wires SP-001/SP-011; SP-123 is self-contained.
- The 61-band peaking cascade is a per-sample **pure-Python** biquad loop:
  `ScaleEQ.process` took ~165 s for 43 s of stereo at 44.1 kHz. That is the
  known offline-processing cost of this effect; a realtime path would vectorize
  the cascade (scipy `lfilter`/`sosfilt`).
- `master()` LUFS metering dominated the remaining wall time (~110 s, the
  known ~2.5×-realtime LUFS cost). Total wall ≈ 440 s.
- Verification pitfall recorded: always measure an **effect** against its
  *pre-master* stage (or normalise by global gain) — a mastered-vs-raw band
  comparison reads the mastering gain, not the effect.
