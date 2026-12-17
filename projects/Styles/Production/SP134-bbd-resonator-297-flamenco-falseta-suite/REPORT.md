# SP-134 BBD Resonator Voice — Flamenco / 297-flamenco-falseta-suite

**Date (UTC):** 2026-12-17 (nightly autonomous production job, seed 20261217)
**Output root:** `/opt/data/repos/musicom/projects/Styles/Production/SP134-bbd-resonator-297-flamenco-falseta-suite/`
**Status:** PASS — pitch verification PASS (median tuning error 1.0 cent, 0.0 % unpitched frames), silence 18.47 %, no mid-track gaps, LUFS −19.18 (dynamic, see §7).

---

## 1. Method + selection (which registry source)

| Field | Value |
|---|---|
| Method | **SP-134** — BBD Resonator Voice (Morphor ECHON 6-style) |
| Registry source | `workflows.musicom_workflow.SP_METHODS` — the **implemented** dict (NOT the spec-only `methods_db.md`) |
| Registered module | `sound.synthesis.bbd_resonator` → `BBDResonatorVoice`, `estimate_f0` |
| Registry entries at pick time | **119+** implemented SP methods |
| Already used in last 7 days (excluded) | SP-037, SP-071, SP-090, SP-094, SP-097, SP-106, SP-111, SP-123 |
| Baseline excluded | SP-001 (FluidSynth reference only, never the "method") |
| Eligible pool after exclusion | 114 methods |
| Selection record | `Production/select_job_20261217.py` + `Production/.selection_cron.json` |

Method is **new to the production corpus** — no prior `SP134-*` directory existed.

## 2. Source composition

| Field | Value |
|---|---|
| Project | `Styles/Flamenco/297-flamenco-falseta-suite/` |
| MIDI | `297-flamenco-falseta-suite-perfect.mid` (grid-locked; copied to `MIDI/` alongside humanized + phase1) |
| Genre | Flamenco — "falseta suite" |
| Key | A major (`{A B C# D E F# G#}` = pc `{9,11,1,2,4,6,8}`) |
| Tempo | 130 BPM, 4/4, 480 TPB (bar = 1920) |
| Length | 32 bars / **58.94 s** |
| Form | Intro · Falseta I · Letra I · Falseta II · Letra II · Falseta III · Cierre |
| Progression | `I I I V | I vi IV V | V V V I | vi vi IV V | IV IV ii V | I V vi IV | V I IV V | I I V I` |
| Voices | Flute (73, 108 notes) · Acoustic steel guitar (25, 288) · Double bass (43, 64) · Violin (40, 20) · Drums (ch9, 324) |
| Core motif | ascending triad arpeggio 1→3→5 (A→C#→E) |

**Total material:** 480 pitched notes + 324 percussion onsets = **804 notes** (all resolved via FIFO same-pitch pairing).

## 3. Preflight — rules adherence gate (before any sound change)

The three composition rules, re-audited on the source MIDI **before** the SP method ran:

| Rule | Perfect MIDI | Verdict |
|---|---|---|
| Grid sync (16th = 120 ticks) | **0** off-grid of 480 pitched onsets | PASS |
| Harmony (in-key AND chord-tone-per-bar) | **0** out-of-scale, **0** out-of-chord | PASS |
| Zero-drift | 5 tracks, all 61440 ticks | PASS |

Humanized companion (reference only): 0 scale violations, 14 chord violations (jittered onsets cross bar seams — expected, not the render source).

**Verdict: PASS — no redesign required.** The source is already clean; the SP-134 pass proceeded directly to the absolute-layer synthesis.

## 4. Layer discipline (absolute)

SP-134 is an **absolute-layer synthesis method**: every voice is re-synthesised through the tuned clocked BBD resonator. No SoundFont timbre survives — the SoundFont is only used for the dry reference mix + dry stems (DAW/comparison artifacts).

```
297-flamenco-falseta-suite-perfect.mid
  -> dry SoundFont reference mix (fluidsynth -ni -g 1.2 -R no -C no)
       dry_full_mix_sp001_reference.wav
  -> dry per-track stems (RenderPipeline.render_stems, FX off)
       track00_Flute / track01_Acoustic_Guitar_steel / track02_Contrabass /
       track03_Violin / track04_Drums
  -> per-voice BBDResonatorVoice render (impulse/click exciter, per-role
     decay / tone / gain / pan) -> stereo bus -> peak-normalize 0.89
  -> master() to -14 LUFS / -1 dBTP  (lands -19.18, see §7)
  -> WAV + Opus OGG
```

Resonator core (per the module spec): `stages=1024`, `clock_target=96000` Hz, per-stage charge-transfer lowpass `stage_alpha=0.16`, seeded clock jitter `0.008`, ZOH grain. Loop delay `d = sr/f0` so each voice rings at its played pitch.

### Voice profiles

| Voice | GM | notes | decay | tone | excite | gain | pan |
|---|---|---|---|---|---|---|---|
| Flute (lead) | 73 | 108 | 0.90 | 0.72 | impulse | 1.00 | −0.25 |
| Guitar (comp) | 25 | 288 | 0.85 | 0.55 | impulse | 0.85 | +0.25 |
| Bass | 43 | 64 | 0.90 | 0.40 | impulse | 0.95 | 0.00 |
| Violin | 40 | 20 | 0.97 | 0.75 | impulse | 0.90 | +0.35 |
| Drums (palmas+kit) | ch9 | 324 | 0.20 | 0.60 | click | 0.70 | 0.00 |

## 5. Fix applied during this run — loop-gain collapse (important for future SP-134 uses)

**First render was rejected** (pitch FAIL, 68.16 % silence, LUFS −22.8). Root cause was **not** a composition defect but a module behaviour:

- The resonator's loop input is pre-emphasised and normalised by `1 + 2k` where `k = pre_emphasis`. With the module default `pre_emphasis=0.6`, the normalisation divides the feedback by 2.2, collapsing the effective loop gain so the ring dies in **~60–90 ms regardless of the `decay` argument** (measured sweep: `decay 0.6→0.995` all ring ≤ 0.089 s).
- **Fix:** instantiate with `pre_emphasis=0.0`. Loop gain is then governed by `decay` alone (`g = 0.90 + 0.0995·decay`), restoring decay control (`pre=0.0, decay 0.9 → 0.55 s ring; decay 0.99 → 2.0 s`). Brightness is still shaped by the `tone` output lowpass, so nothing is lost.

Result: silence 68.16 % → **18.47 %**, LUFS −22.8 → −19.2, pitch PASS. This is recorded in provenance (`params.pre_emphasis = 0.0`, `note_on_pre_emphasis_fix`).

## 6. Pitch / tonal-content verification — PASS

Three independent checks, all on the **delivered** file (the SP-035 GENDYN "noise passes size asserts" trap is the reason these are mandatory):

| Metric | Result | Gate | Verdict |
|---|---|---|---|
| **Tuning** (autocorrelation f0 on an isolated render of every distinct pitch, 30 pitches) | **median 1.0 cent**, max 25.2 cents | median < 30 ¢ | **PASS** |
| **Autocorrelation unpitched-frame rate** (0.5 s windows over the full mix) | **0.0 %** unpitched (117/117 active frames detect a valid 40–2000 Hz fundamental) | < 30 % | **PASS** |
| FFT dominant-peak hit rate vs A-major pitch classes | **0.872** (102/117) | ≥ 0.60 (observation) | strong |
| Harmonic energy in 8 harmonics of dominant peak | **0.182** | — (near-pure resonator: energy concentrates at f0, not spread across a harmonic series; reported for honesty, not gated) | observation |

The resonator rings **in tune at the played pitch** (median 1 cent) and there are **zero noise frames**. Harmonic energy is lower than a SoundFont render by construction (a resonant delay line is spectrally a strong fundamental + modest partials), not because of noise — the 100 % autocorrelation pitch-hit is the definitive anti-noise test here.

## 7. Silence ratio, RMS profile, level

| Metric | Value |
|---|---|
| Full-mix silence (< 0.001) | **18.47 %** (down from 68.16 % in the rejected first pass) |
| Peak | 0.8913 (−1.0 dBTP) |
| LUFS (integrated) | **−19.18** (target −14.0) |
| Per-second RMS | min 0.064 / median 0.082 / max 0.095 |
| Seconds below 0.01 RMS | **none** — no mid-track gaps (silence is fine-grained decay-tail/interstitial, not empty bars) |

**LUFS note:** the absolute-layer resonator reinterpretation is an *excited decaying* instrument (plucked/resonator), and the flamenco material is dense 16th-note falseta runs plus sharp palmas — a high crest factor. The `master()` chain (high-pass → glue comp → mono-safe → LUFS-normalise → true-peak limit −1 dBTP) hit the true-peak ceiling before reaching −14 LUFS, landing at −19.18. Per engine behaviour this is the correct result for a dynamic/percussive piece, not a defect — the true-peak *ceiling* does not push quiet material up. Reported as-is rather than over-compressed.

## 8. Files + sizes

| File | Bytes | Role |
|---|---|---|
| `SP134-bbd-resonator-297-flamenco-falseta-suite.ogg` (Opus 48k voip) | 540 095 | deliverable |
| `SP134-bbd-resonator-297-flamenco-falseta-suite.wav` | 10 396 788 | full mix (mastered) |
| `dry_full_mix_sp001_reference.wav` | 11 852 844 | SoundFont reference |
| `Audio/stems_dry/track00..04_*.wav` | 5 stems | DAW import |
| `MIDI/297-flamenco-falseta-suite-{perfect,humanized,phase1}.mid` | — | source MIDI (copied) |
| `Analysis/render_stats.json` | 2 596 | metric record |
| `provenance.json` | — | full parameter + verdicts |
| `Scripts/produce_sp134_cron.py` | — | renderer |

## 9. Quality gate

- [x] MIDI present for the audio render (all three source MIDIs copied to `MIDI/`)
- [x] OGG non-empty (540 095 B), full length (~59 s, Opus 48k stereo)
- [x] Pitch verification run and reported — **PASS** (tuning 1.0 ¢ median, 0 % unpitched)
- [x] Silence ratio + per-second RMS measured; **no mid-track gaps**
- [x] Full mix WAV + per-track dry stems
- [x] `provenance.json` + `Analysis/render_stats.json`
- [x] Preflight three-rule audit PASS (0 off-grid / 0 out-of-scale / 0 out-of-chord, zero-drift)
- [x] No hardcoded soundfont (`discover_soundfont()` → FluidR3_GM.sf2)
- [x] Registry source is the implemented `SP_METHODS` dict

## 10. Listening guide

- **Every falseta run** now rings as a tuned BBD resonator "pluck" — a slightly wonky, analog-clock timbre where each note's pitch wobbles a whisper (±0.8 % clock jitter) before settling, like a nervous music box.
- **Palmas & kit** become short bright resonator *clicks* (2 ms noise exciter through the line), the kick a low resonant thud — the flamenco foot-stomp survives but as a *ringing* hit rather than a thud.
- **The bass** (decay 0.90) rings longest at its register; **the violin** (decay 0.97) sustains almost through each note, giving the counterline a lingering sigh against the percussive lead.
- **End of phrases** expose the characteristic BBD decay — a fast, clean exponential ring with a faint clock-grain, not a sample tail.
