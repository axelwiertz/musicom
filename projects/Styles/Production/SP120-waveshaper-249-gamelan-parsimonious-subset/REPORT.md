# SP-120 waveshaper-voice — REPORT

**Random-style production job (SP method, layer-aligned) · 2026-12-26 · seed 120249**

## 1. Selection

| Field | Value |
|---|---|
| Source composition | **Styles/Gamelan/249-gamelan-parsimonious-subset** (nightly comp job 2026-10-17, method ABS-104 Parsimonious Subset Sequence) |
| Source MIDI | `249-gamelan-parsimonious-subset-perfect.mid` (grid-locked, 4 voices) |
| Method | **SP-120** — `sound.synthesis.waveshaper_voice` (Wavetable Scan + Nonlinear Wave-Shaper Voice, Roland n/vision-style) |
| Registry | `workflows.musicom_workflow.SP_METHODS` (126 methods; SP-120 = `sound.synthesis.waveshaper_voice`) |
| Selection | seeded random; method pool 118 (excluded recent 7-day methods SP-011/099/123/128/162/178/186 + baseline SP-001); composition from 116 `*-perfect.mid` candidates whose project was not in a recent 7-day production run |

Source DNA: D pentatonic (slendro-like) {D E F# A B} = pcs {2,4,6,9,11}, 108 BPM,
4/4, 480 TPB, 32 bars (Head 8 · Solo1 8 · Solo2 8 · HeadReprise 8). Voices:
Balungan (glockenspiel, ch0), Gender (vibraphone, ch1), Kenong (marimba, ch2),
Kendang (drum kit, ch9).

## 2. Preflight — RULES ADHERENCE GATE

Ran the project's own `verify.py` (mido readback + `workflows.pitch_audit`-style
grid/harmony audit). **Perfect MIDI verdict:**

| Rule | Ch0 Balungan | Ch1 Gender | Ch2 Kenong | Ch9 Kendang | Total |
|---|---|---|---|---|---|
| off-grid (16th=120) | 0 | 0 | 0 | 0 | **0** |
| out-of-scale | 0 | 0 | 0 | 0 | **0** |
| out-of-chord | 0 | 0 | 0 | 0 | **0** |
| tracks / zero-drift | — | — | — | — | 4 tracks, `zero_drift=True` |

**Verdict: PASS all three.** No rework required — the parsimonious-subset piece is
already clean (its own verify.py → all three rules 0, zero-drift intact). Phase-1
raw sidecar (`-phase1.mid`) intentionally off-grid + out-of-chord, as designed; not the production source.

## 3. Method application — SP-120 absolute layer

The FluidSynth/GM timbre layer is **replaced** by the WaveShaperVoice for all four
voices (absolute layer). Per-role wavetable + shaper assignment:

| Ch | Voice | wavetable | shaper | drive | position | blend | spread | release |
|---|---|---|---|---|---|---|---|---|
| 0 | Balungan | sine | cheby3 (3rd-harm) | 1.3 | 0.0 | 0.42 | 6¢ | 0.20 s |
| 1 | Gender | saw | soft_clip | 1.0 | 3.0 | 0.60 | 10¢ | 0.22 s |
| 2 | Kenong | saw | tanh | 2.2 | 9.0 | 0.50 | 4¢ | 0.70 s |
| 9 | Kendang | noise | asym (even-harm) | 3.0 | 0.0 | 0.50 | 0 | 0.06 s |

Each note rendered through `WaveShaperVoice.process()` (two-layer wavetable scan +
nonlinear transfer), then an impulse envelope (8 ms attack, per-role exponential
decay = struck-metallophone idiom) and velocity→gain scaling. Kendang pitch mapped
from GM drum keys to fixed low/texture fundamentals (kick 55 Hz, snare 180 Hz, hats
6–9 kHz) for a percussive noise hit. 940 notes rendered in 12.7 s synth.

## 4. Master + quality metrics

| Metric | Value |
|---|---|
| Target LUFS (`target_for_style("gamelan")`) | −14.0 |
| Integrated LUFS | **−14.09** |
| True peak | **−1.0 dBTP** |
| Sample rate / length | 44100 Hz / 72.31 s |
| Silence ratio (|x|<0.001) | **3.57 %** |
| Mid-track gap windows (>8× below peak RMS) | **0** |
| Harmonic energy @ D-pentatonic (8 harmonics / 3 octaves) | **86.0 %** |
| Dominant-peak pitch frames matching D-pentatonic pc (0.5 s FFT, 50–1000 Hz) | **143 / 143 = 100 %** |

Pitch verification **PASS** — a synthesis method render (not noise): harmonic energy
86 % (≫ 30 % noise floor), every 0.5 s dominant peak lands on a D-pentatonic pitch
class (sample peaks 148 Hz = D, 186/372 Hz = F#, 330 Hz = E, 496 Hz = B, …).

## 5. Artifacts (all under `Projects/Styles/Production/SP120-waveshaper-249-gamelan-parsimonious-subset/`)

| Path | Size |
|---|---|
| `Audio/SP120-waveshaper-249-gamelan-mix.wav` | 12.76 MB |
| `Audio/SP120-waveshaper-249-gamelan-mix.ogg` (Opus 48k) | 705 KB |
| `Audio/stem_voice_ch0_Balungan.wav` | 12.76 MB |
| `Audio/stem_voice_ch1_Gender.wav` | 12.76 MB |
| `Audio/stem_voice_ch2_Kenong.wav` | 12.76 MB |
| `Audio/stem_voice_ch9_Kendang.wav` | 12.76 MB |
| `Audio/render_result.json` | 1.6 KB |
| `MIDI/249-gamelan-parsimonious-subset-perfect.mid` (+ provenance) | 8.0 KB |
| `Analysis/pitch_verification.json` | full FFT peak table |
| `Scripts/render_sp120.py`, `Scripts/pitch_verify.py` | driver + verify |

## 6. Notes / next

- Shaper bank exercised: `cheby3`, `soft_clip`, `tanh`, `asym` (= 4 of 7
  `WAVESHAPERS`); step-LFO target (drive/position/pitch) not used this pass — a
  natural next variation is a 16-step position sweep on the Gender voice.
- Full mix + 4 stems + mastered LUFS + pitch-gate all green; no fixes required.
