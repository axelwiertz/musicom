# REPORT — 321-balfolk-hmm-latent

**Nightly composition job (ID 1fc3fd65d359) · 2026-11-30 · Method 086 (concrete layer).**

## 1. Selection (LAYERED METHODOLOGY)

Seeded `20261130` random selection:

| | |
|---|---|
| Style | **Balfolk** (random over 47 genre folders; Axel + Kinderlied excluded — 320/319/318 just shipped) |
| Method | **086 — Hidden Markov Model Latent-State Composition (HMM-C)** (Stochastic) |
| Layer | **concrete** (weekly abstract cadence ~1/7; this draw was concrete) |
| Form | **strophic** → `Verse × 4`, bars `[8,8,8,8]` = **32 bars** (from `pick_form("balfolk")`) |
| Key | **D major** (ionian) — balfolk convention |
| Tempo | **118 BPM**, 4/4, 480 TPB |

Methods excluded (used last ~7 days): 007, 019, 023, 025, 035, 036, 067, 069,
075, 077, 126, 132, 134, 139.

## 2. Method 086 — HMM-C (self-contained model)

Hidden Markov chain over the **seven tonal functions** (latent states I–vii°):
- **Transition matrix A** = the harmonic grammar (functional pull: ii→V, V→I,
  vii°→I …). Sampling the hidden path = the chord progression.
- **Emission matrix B** = per-state scale-degree distribution (chord tones
  weighted 4× over passing degrees). Emitting = the melody.
- Composition = *sample the hidden chain, then emit* (the method's generative
  contract; Viterbi/Baum–Welch are the decode/learn generalizations).
- Verse cadences pinned V→I (bars 7→8, 15→16, 23→24, 31→32).

## 3. Harmoniser (method-driven, 2026-11-23 contract)

- **Chosen**: `method:086` — the HMM latent-state chain **is** the tonal-function
  progression (source = method). This is the faithful HMM reading of 002 Markov's
  method-source profile.
- Note: `select_harmonizer("086")` drew `"abstract"` from the four templates
  (086 has no `HARMONY_PROFILES` entry yet); overridden to method-source for
  faithfulness, since an HMM's hidden state is harmonic by construction.
- **Why it differs from last night**: last piece (317, 11-21) used a hand-written
  `ii–V–I` turnaround + `IV–V–iii–vi…` bridge. This one derives the whole 32-bar
  progression from a *single* sampled functional-state walk, so chord flow is
  emergent (e.g. the rare `C#m7b5` at bar 19 resolving to `Dmaj7`) rather than a
  fixed loop tiled over sections.

## 4. Voices + instruments (registry)

| Voice | Instrument | Program | Channel | Register |
|---|---|---|---|---|
| Lead | Fiddle | 110 | 0 | 62–86 |
| Pad | String Ensemble | 48 | 1 | 48–76 |
| Bass | Double Bass | 43 | 2 | 36–57 |
| Arp | Dulcimer | 15 | 3 | 55–79 |
| Drums | Drum Kit | 0 | 9 | — |

## 5. Full progression (per-bar, 32 bars)

```
Dmaj7 Gmaj7 Dmaj7 A7  F#m7 Dmaj7 A7  Dmaj7   (Verse1)
A7    F#m7  Em7   A7  F#m7 Em7   A7  Dmaj7   (Verse2)
A7    Dmaj7 Gmaj7 C#m7b5 Dmaj7 Em7 A7 Dmaj7  (Verse3)
F#m7  Bm7   Em7   A7  Dmaj7 Em7   A7  Dmaj7   (Verse4)
```

## 6. Grid audit (perfect == 0 off-grid)

| Voice | perfect off-16th | perfect off-8th | humanized off-16th |
|---|---|---|---|
| Lead (fiddle) | 0/192 | 0/192 | 192 (all jittered) |
| Pad (strings) | 0/96 | 0/96 | 96 |
| Bass | 0/96 | 0/96 | 96 |
| Arp (dulcimer) | 0/192 | 0/192 | 192 |
| Drums | 0/256 | 0/256 | 98 |

`verify.py` readback: perfect `off120 = 0 / 576 pitched`, humanized `off120 = 674`
(jitter ran; > 0 proves the humanizer executed).

## 7. Harmony audit (tiered `audit_voice`, per pitched voice)

| Voice | audible | untagged_out_of_scale | tagged_non_resolving | strong_violations |
|---|---|---|---|---|
| Lead | 192 | 0 | 0 | 0 |
| Pad | 96 | 0 | 0 | 0 |
| Bass | 96 | 0 | 0 | 0 |
| Arp | 192 | 0 | 0 | 0 |

All pitched voices: **0 / 0 / 0** (STRICT chord discipline — every note snaps to
its own bar's chord tone; no chromatic ornaments needed). Phase-1 raw draft is
intentionally imperfect (65 untagged out-of-scale + 2 strong violations — the
chromatic jitter that Phase 2 removes).

## 8. Humanization (dual-version, style-derived, seeded)

`hz_seed = 2214` (md5 of style+key+bpm+bars+project). Style `balfolk` profile
(timing σ 9.0 ms, velocity σ 6.5, phrase_corr 0.5, layback 1 ms) + per-instrument
`humanize_dna`:

| Voice | seed | notes | mean abs shift (ticks) | max shift | mean vel Δ | timing σ (ticks) |
|---|---|---|---|---|---|---|
| Lead (fiddle) | 223614 | 192 | 6.26 | 23 | 4.45 | 8.50 |
| Pad (strings) | 223615 | 96 | 3.81 | 18 | 4.45 | 8.50 |
| Bass | 223616 | 96 | **8.31** | 38 | 4.93 | **9.44** (lays back) |
| Arp (dulcimer) | 223617 | 192 | 5.39 | 21 | 3.87 | 8.50 |
| Drums | 223618 | 256 | **1.21** | 5 | 3.20 | **1.89** (anchors) |

Drums tightest (1.2 ticks), bass lays back (8.3 ticks) — the expected role
profile. Zero-drift intact on both exports (all tracks 61440 ticks).

## 9. Zero-drift

All three MIDIs read back with **equal track length 61440 ticks** (32 bars ×
1920). `validate()` passed for phase-1, perfect, and humanized composers.

## 10. Render + master (all three)

| Version | LUFS | target | true peak | silence | RMS mean/max |
|---|---|---|---|---|---|
| phase1 | −16.01 | −16.0 | −1.00 dBTP | 18.96% | 0.087 / 0.119 |
| perfect | −16.00 | −16.0 | −3.18 dBTP | 6.05% | 0.091 / 0.132 |
| humanized | −16.00 | −16.0 | −3.50 dBTP | 6.09% | 0.091 / 0.151 |

SoundFont `FluidR3_GM.sf2` (via `discover_soundfont()`). Peaks sit below the −1
dB ceiling (master `true_peak_limit` is a ceiling, not a target — correct for a
dynamic −16 LUFS folk piece). Silence ≈ 6% (tail pad only; no mid-track gaps).

## 11. Files

| Path | Size |
|---|---|
| `MIDI/321-balfolk-hmm-latent-phase1.mid` | 193 events |
| `MIDI/321-balfolk-hmm-latent-perfect.mid` | 5 tracks, 832 events |
| `MIDI/321-balfolk-hmm-latent-humanized.mid` | 5 tracks, 832 events |
| `Audio/321-balfolk-hmm-latent-phase1.ogg` | 537 KB |
| `Audio/321-balfolk-hmm-latent-perfect.ogg` | 461 KB |
| `Audio/321-balfolk-hmm-latent-humanized.ogg` | 463 KB |

All MIDI/OGG > 40 B (no empty artifacts). Raw WAVs removed post-master (kept
compressed OGG + MIDI only).

## 12. Fixes applied

- **Bass fifth interval bug**: `build_bass` hard-coded `root + 7` (perfect 5th),
  which mis-pitched the **diminished fifth** of `vii°` (C#m7b5 → G#, pc 8, out of
  key) at bar 19. Fixed to `root + QUALITY[d][2]` (6 for the half-diminished vii°,
  7 otherwise). Re-ran → 0 scale / 0 chord violations.

## 13. Verdict

`verify.py` **PASS** — perfect 0 off-grid / 0 out-of-key, humanized > 0 off-grid
(jitter ran) / 0 out-of-key, zero-drift on all three, post-master LUFS ≈ −16.0
(target −16.0), true peak ≤ −1 dBTP.
