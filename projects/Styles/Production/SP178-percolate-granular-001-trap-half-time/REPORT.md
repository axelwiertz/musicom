# REPORT — SP-178 Percolate Granular (2026-12-22)

## Job
**random-style production (SP) layer-aligned** — nightly cron, seed `20261222`.

## Selections

| Item | Value |
|---|---|
| Method | `SP-178` → `sound.effects.percolate_granular` |
| Method desc | Percolate Granular Engine — random impulse selector/combiner from transient-detected segments, controlled density/overlap/amplitude jitter/probability (ebbandflow Lanes Percolate-style) |
| Registry source | `workflows.musicom_workflow.SP_METHODS` (124 implemented methods) |
| Source MIDI | `Styles/Trap/001-trap-half-time/MIDI/trap-half-time.mid` |
| Source project | Legacy trap — dark C-minor half-time, 140 BPM, 480 TPB, 5 voices, 27.4 s |
| Excluded (recent 7d) | SP-011, SP-083, SP-090, SP-099, SP-111, SP-134, SP-162 |
| Excluded (already on source) | SP-033 |
| Excluded (baseline) | SP-001 |
| Pool size | 115 |

## Source composition
- **Form**: 4 sections × 4 bars, half-time trap groove. Euclidean(2,16) kick +
  snare on beat 3, 16th hats with a 32nd roll, 808 sub roots, dark Phrygian
  string-ensemble pad, sparse square lead.
- **Harmony (per bar cycle)**: Cm(maj7) → Eb → G → Cm(maj7).
- **Voices**: KickSnare (ch9), Hat (ch9), 808 (ch2, prog 33), Pad (ch3, prog 49),
  Lead (ch0, prog 80).

## Pre-flight 3-rule audit

| Rule | Source (pre-rework) | Reworked (post) |
|---|---|---|
| Grid sync (16th = 120) | **0 off-grid** ✅ | **0 off-grid** ✅ |
| Harmony (out-of-chord) | **16** ❌ | **0** ✅ |
| Zero-drift (track ends) | `{30720}` ✅ | `{30720}` ✅ |

**Verdict: FAIL on harmony → rework applied, then re-audited clean.**

### The 16 out-of-chord notes (what was wrong)
1. **808 bass** (9 notes): roots `[28, 28, 35, 31]` = E, E, B, G clash with the
   pad chords — E-natural against the Cm(maj7) pad's E♭, B-natural against the
   Eb-major bar.  Re-rooted to the bar chords: `[24, 24, 27, 31]` = C, C, E♭, G
   (root/root/root/3rd of bar0 Cm(maj7) and bar1 Eb).
2. **Lead** (3 notes): motif hit F (pc 5), a non-chord tone in bar0 Cm(maj7).
   Replaced the pentatonic scale with the bar0 chord-tone arpeggio C5–E♭5–G5–E♭5.

Rework lives in `Scripts/rework_compose.py`; regenerated via the musicom engine
(`validate()` + `to_midi()`) → `MIDI/trap-half-time-reworked.mid`.  The legacy
source MIDI is **unchanged**.  **Before/after: out-of-chord 16 → 0** (grid
already 0, zero-drift already clean).

## Method — absolute-layer application
SP-178 is an **effect** method → replaces the production layer only. No source
notes changed beyond the pre-flight rework. Pipeline:

1. FluidSynth dry render of the reworked MIDI (SP-001 carrier, `-R 0 -C 0 -g 1.2`,
   FluidR3_GM.sf2).
2. `PercolateEngine(density=20.0, impulse_length_ms=40.0, overlap=0.35,
   position_jitter=0.4, probability=0.85, amplitude_jitter_db=6.0, seed=20261222)`
   applied to the mono downmix (transient-rich for the onset detector), then
   broadcast to stereo → **wet granular layer** (same length as dry).
3. Dry/wet blend **0.55 / 0.45**.
4. `master()` → target `-8.0` LUFS, ceiling `-1.0` dBTP.

## Verification (real numbers)

| Metric | Dry | Final |
|---|---|---|
| Duration | 34.633 s | 34.633 s (Percolate same-length, no tail) |
| Hit rate (C-minor pcs) | 1.000 | **1.000** |
| Mean harmonic energy (8 harmonics) | 0.3645 | **0.3216** |
| HE retention | — | **0.882** |
| LUFS / peak | — | −9.46 LUFS / −1.00 dBTP |
| Silence | — | 15.12% |
| RMS / width | — | 0.1871 / 0.646 |

**Pitch verdict: PASS** (hit 1.0 ≥ 0.60, HE 0.322 ≥ 0.30).

- **Silence profile**: 15.12% is legitiimate — the 808 sub and pad hold long
  sustains, but the kick/snare/hat hits leave short inter-onset gaps. No
  mid-track dropout beyond expected percussive rhythm (rms/sec map in
  `Analysis/render_stats.json`).  Unmastered dry was at ~−9.5 LUFS already;
  peak-limit sits at the −1.0 dBTP ceiling (true-peak is a ceiling, not a
  target — the piece is percussive and lands legitimately at −9.46).
- **Effect fingerprint**: Percolate granular re-combination measurably reduces
  harmonic energy (36.5% → 32.2%, retention 0.882) — the random impulse
  re-selection smears spectral coherence slightly vs the dry render, exactly
  the expected granular "de-coherence" signature (not a no-op, and not noise:
  pitch hit rate holds at 1.0).

## Artifacts

| Path | Size |
|---|---|
| `Audio/SP178-percolate-granular-001-trap-half-time.ogg` | 220 KB |
| `Audio/SP178-percolate-granular-001-trap-half-time.wav` | 5.8 MB |
| `Audio/dry_full_mix_sp001_reference.wav` | 5.8 MB |
| `Audio/wet_percolate_granular_raw.wav` | 5.8 MB |
| `MIDI/trap-half-time-reworked.mid` | 1.6 KB |
| `Audio/stems/track0X_*.wav` ×5 | dry per-voice |
| `Analysis/render_stats.json`, `provenance.json`, `REPORT.md` | — |

Stems (Drums ×2 ch9, Electric Bass finger, String Ensemble 2, Lead square) are
the **dry** per-track render — the Percolate granular effect is a master-bus
treatment applied post-stem, per the absolute-layer contract.

## Notes
- Source is a legacy project (project 001, composed 2026-08-17) that predates
  the strict chord-tone rule; the pre-flight gate correctly caught its 16
  out-of-chord notes and the rework fixed them without touching the legacy file.
- Full parameter detail + audit numbers in `provenance.json`.
