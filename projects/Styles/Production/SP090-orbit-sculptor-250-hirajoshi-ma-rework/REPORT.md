# SP-090 Orbital Stereo Sculptor / AutoPanner — 250-hirajoshi-ma-rework

| Field | Value |
|---|---|
| Job | random-style production (SP) layer-aligned |
| Date / seed | 2026-12-16 / 20261216 |
| Method | `SP-090` → `sound.effects.orbit_sculptor` (OrbitalStereoSculptor) |
| Method desc | 3-Band Orbital Stereo Sculptor / AutoPanner (SoundGhost Orbit-style) |
| Layer | ABSOLUTE — whole dry mix, not per-voice |
| Source composition | `Styles/Japanese/250-hirajoshi-ma-rework` |
| Source MIDI (render) | `…-perfect.mid` (grid-locked) + `-humanized.mid` / `-phase1.mid` sidecars |
| Key / BPM / meter | D hirajoshi (pcs {0,2,3,7,8}) / 70 BPM / 4/4, 480 TPB |
| Form | 8 sections × 4 bars = 32 bars (Jo|Ha|Ha2|Kyu|Bridge|Kyu2|Develop|Jo2) |
| Voices | Koto (107) · Shakuhachi (77) · Shamisen (106) · Taiko (ch9) |
| Master target | −18.0 LUFS (classical/dynamic — source paradigm), −1.0 dBTP ceiling |

## Selection

Written by `select_job_20261216.py` (seed 20261216). 540 candidate `.mid`
files scanned → 433 well-formed → 432 meaningful (≥3 pitch classes). Method
pool of 111 after excluding the last-7-day methods (SP-037/071/094/097/106/
111/123) and baseline SP-001. `random.choice` landed on **SP-090**, applied to
**250-hirajoshi-ma-rework** (no prior SP method already used this source).

## Preflight (3-rule adherence gate) — PASS

Audited both rendered variants before touching sound (mido read-only):

| Rule | perfect | humanized |
|---|---|---|
| Grid sync (16th=120) | 0 off-grid (440 pitched onsets) | 387 off-grid (humanization jitter, expected) |
| Harmony (in key + chord tone) | 0 out-of-scale, 0 out-of-chord | 0 out-of-scale, 3 out-of-chord (jitter) |
| Zero-drift | 4 tracks all = 61440 ticks | 4 tracks all = 61440 ticks |

**Verdict: the perfect source is clean (0/0/0) → no rework required.** The
humanized companion's off-grid/chord deltas are the intentional style+instrument
humanization layer, not composition errors. Render source = `-perfect.mid`
(grid-locked compositional truth).

## Method — SP-090 (absolute layer)

`OrbitalStereoSculptor` splits the whole dry mix into Low (<250 Hz), Mid
(250 Hz–3.5 kHz) and High (>3.5 kHz) bands via Linkwitz-Riley 4th-order (24
dB/oct) crossover, then sculpts each band independently (pan law + mid/side
width + gain), optionally driven by tempo-synced LFO modulators.

Config (tuned for a sparse "ma" 70 BPM hōgaku texture):

| Band | pan | width | gain | pan_mod |
|---|---|---|---|---|
| Low | 0.0 | 0.0 (mono) | 0 dB | —  (taiko/shamisen low stays anchored) |
| Mid | 0.0 | 1.2 | 0 dB | sine, 1/1 (whole-note), depth 0.40, saturated |
| High | 0.0 | 1.55 | 0 dB | sine, 1/2 (half-note), depth 0.35 |

Pipeline: dry FluidSynth (FX off, `-R no -C no`, −g 1.2) → orbit sculpt whole
mix → `master()` (−18 LUFS) → WAV + Opus OGG + dry per-track stems.

## Verification

| Metric | Dry (SP-001 ref) | Wet (SP-090) |
|---|---|---|
| Stereo width (side/mid) | 0.027 | **0.259** |
| Mono correlation | 0.999 | **0.875** |
| Pitch hit-rate (dom FFT → key pc) | 0.8773 | **0.9318** |
| Mean harmonic energy (8 harmonics) | 0.6127 | **0.6320** |
| HE retention vs dry | — | 1.032 |

- **Pitch verdict: PASS** (hit 0.93 ≥ 0.60, HE retention 1.03 ≥ 0.40). Orbit
  sculpting is linear pan/width — the mono downmix retains the source's pitch,
  confirmed by a *higher* hit-rate than dry (mid/side width effectively
  decorrelates competing pitch classes so each window resolves cleaner).
- **Width/self-fingerprint: PASS** — mono correlation 0.999 → 0.875 and width
  0.027 → 0.259 proves the effect measurably widened the (near-mono) dry render.
  The FluidSynth hōgaku instruments all default to center pan, so the dry mix
  was essentially mono; SP-090 was the entire stereo image.
- **Loudness/level:** LUFS −18.00 (on target), true peak −1.45 dBTP (≤ −1.0),
  peak 0.846, RMS 0.1015.
- **Silence: 4.25%** — far under the 30% suspect threshold. Despite the "ma"
  (sparse) idiom, sustaining koto/shamisen/shakuhachi lines + taiko keep the
  mix continuous (no mid-track gaps; per-second RMS map in render_stats.json).

## Artifacts

| File | Size |
|---|---|
| `SP090-orbit-sculptor-250-hirajoshi-ma-rework.wav` | 19,904,812 B |
| `SP090-orbit-sculptor-250-hirajoshi-ma-rework.ogg` | 882,620 B |
| `dry_full_mix_sp001_reference.wav` | 19,904,812 B |
| `Audio/stems_dry/track0{0,1,2,3}_{Koto,Shakuhachi,Shamisen,Drums}.wav` | 4 stems |
| `MIDI/*-perfect/-humanized/-phase1.mid` | reference sidecars |
| `Analysis/render_stats.json`, `provenance.json` | numeric record |

No rework was needed (preflight clean), so no composition fixes were applied —
only the production layer change.

## Next

A useful contrast iteration: run the same source through a *pitch-affecting*
SP method (e.g. SP-028 LPC or SP-026 phase-vocoder) so the same hōgaku DNA is
heard through an inharmonic/timbre-warped lens vs. this stereo-sculpted one.
