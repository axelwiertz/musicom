# REPORT — SP-135 ModboxCV × 290-funk-hawkes-suite

**Job:** random-style production (SP) — layer-aligned (2026-12-07)
**Method:** SP-135 — Multi-Mode CV Generator (WMD Modbox MKII-style)
**Source composition:** `Funk/290-funk-hawkes-suite` (Method 045 Hawkes Process self-exciting)
**Seed:** 20261207

---

## 1. Selection

| Field | Value |
|---|---|
| Registry source | `workflows.musicom_workflow.SP_METHODS` (115 implemented entries) |
| Method | **SP-135** → `sound.modular.modbox_cv` |
| Source MIDI (selected) | `Funk/290-funk-hawkes-suite/MIDI/290-funk-hawkes-suite-humanized.mid` |
| Render source | `-perfect.mid` (grid-locked) |
| Recent excluded (≤7 d) | (none) |
| Pool size | 114 |

## 2. Source composition

| Field | Value |
|---|---|
| Style / key | Funk — **F natural minor** (pcs {0,1,3,5,7,8,10}) |
| Origin | Method 045 Hawkes Self-Exciting Point Process (rework) |
| BPM / meter / TPB | 100 · 4/4 · 480 TPB (16th = 120, bar = 1920) |
| Length | 32 bars / 8 sections (Intro-Verse-Chorus-Break-Verse2-Chorus2-Bridge-Outro), 76.8 s = 61440 ticks |
| Voices | Lead Trumpet (56, ch0), Alto Sax (65, ch1), Cello (42, ch2), Piano (1, ch3), Double Bass (43, ch4), Drums (ch9) |

## 3. Pre-flight — RULES ADHERENCE GATE

| Rule | Perfect source | Humanized companion |
|---|---|---|
| 1. Grid sync (16th = 120) | **PASS — 0 off-grid** | FAIL (humanization: 788) |
| 2. Harmony (in-scale + chord-tone) | **PASS — 0 / 0** | PASS — 0 / 0 |
| 3. Zero-drift | **PASS — 6 tracks = 61440** | PASS |

**Verdict: PASS on `-perfect.mid`** (0 off-grid / 0 out-of-scale / 0 out-of-chord /
zero-drift). No rework needed. Humanized + phase-1 sidecars preserved in `MIDI/`.

## 4. SP-135 method — ModboxCV (absolute CV-modulation layer)

**Layer: ABSOLUTE** — the whole piece's timbre is re-synthesized from ModboxCV
primitives.  No FluidSynth / GM samples in the mix.  Note material (pitches +
16th grid) preserved 1:1.

The ModboxCV is a pure modulation source, so the production layer is built from
its parts and its modulation outputs shape every voice:

| Role | Oscillator (ThreePhaseLFO) | Modulation |
|---|---|---|
| Lead (ch0) | freq_spread 2x (octave stack) | Turing morph + 1V/oct detune; SkewLFO tremolo 4.5 Hz |
| Sax (ch1) | phase_offset (120/240° chorus) | Turing morph + detune; tremolo 5.5 Hz |
| Cello (ch2) | phase_offset (triangle pad) | Turing morph + detune |
| Piano (ch3) | phase_mod (cascading phase distortion) | Turing morph + detune |
| Bass (ch4) | freq_spread 2x (saw) | Turing morph + detune |
| Drums (ch9) | sine burst (kick) | noise bursts (snare/clap) + one-pole HP noise (hat/crash) |

- **Turing machine** (`SampleHold`, loop 16, prob_new 0.55) feeds each pitched
  note a waveform-morph value (saw→sine→tri→ramp) AND a 1V/oct detune (±1.5%) —
  timbre + tuning evolve note-to-note in a repeating-but-mutating pattern.
- **SkewLFO** amplitude-modulates the melodic voices (tremolo).

Pipeline: preflight → per-note Modbox render (44100 Hz, overlap-add, register
pan) → `master()` (target -13.0 LUFS, −1 dBTP) → WAV + Opus OGG →
pitch/silence/RMS verification → per-role stems → provenance + report.

## 5. Verification (pitch mandatory check)

| Metric | Value |
|---|---|
| Pitch hit rate (0.5 s windows, harmonic-match k=1..8) | **0.9935** — 154 valid windows |
| Mean harmonic energy (8 harmonics of dominant peak) | **0.5730** |
| **Pitch verdict** | **PASS** — tonal, not noise |
| Integrated LUFS | -13.14 (target -13.0) |
| True peak | 0.891 |
| Silence ratio | **3.06%** |
| RMS | 0.1603 |
| Stereo width (side/mid RMS) | 0.275 |

## 6. Artifacts

| File | Size |
|---|---|
| `SP135-modbox-cv-290-funk-hawkes-suite.wav` | 13900364 B |
| `SP135-modbox-cv-290-funk-hawkes-suite.ogg` | 718443 B (Opus 48k voip) |
| `SP135_modbox_raw.wav` | 13900364 B (pre-master) |
| `MIDI/290-funk-hawkes-suite-perfect.mid` | 11422 B (render source) |
| `MIDI/290-funk-hawkes-suite-humanized.mid` | 11386 B (original selected) |
| `MIDI/290-funk-hawkes-suite-phase1.mid` | 2106 B (raw phase-1) |
| `Audio/stems/` (6 per-role WAVs) | — |
| `Analysis/render_stats.json`, `provenance.json` | — |

## 7. Notes

- **Absolute-layer CV re-synthesis**: every voice is a ThreePhaseLFO run at
  audio rate (the module's documented audio-rate mode). freq_spread uses ONLY
  octave stacks (2x / 1/2x) so the spectrum stays harmonic — pitch verification
  reads real fundamentals, not noise. phase_mod adds foldy harmonics but keeps
  the fundamental.
- **Turing morph is the "modular" fingerprint**: waveform morph + ±1.5% 1V/oct
  detune evolve note-to-note — the same patch sounds slightly different each
  pass, like a patched modular sitting slightly out of tune.
- **Drums fully synthesized** from the module's noise output + sine bursts (no
  GM drum samples): hat/crash are one-pole high-passed white noise, snare/clap
  are noise bursts (+190 Hz tone), kick is a decaying 55 Hz sine burst.
- `master()` true-peak is a ceiling, not a target; funk target −14/−13 LUFS.
- File sizes all `> 40 B`; OGG `> 10 KB`.
