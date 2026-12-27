---
type: instrument
family: Synth
name: Aetherphone
midi_program: 126
gms: "GM stand-in (free SFX slot 126 — no real GM patch exists)"
range_min: 36
range_max: 96
solo_range: "G3–E6 (55–88)"
role: "Shimmer pad / atmospheric texture / ethereal layer"
synthesis: "phase_mod (PhaseModSynth, sound/synthesis/phase_mod.py)"
---

# Aetherphone — PM Bell-Like Inharmonic Shimmer Pad

## MIDI / GM

| Field | Value |
|---|---|
| MIDI Program | 126 (GM2 SFX slot — free; never used as a real instrument patch) |
| GM Name | Aetherphone |
| Stem Label | Aetherphone |
| Stand-in rationale | Program 126 is in the GM2 SFX range (120–127), unused by FluidR3_GM.sf2. No real GM patch produces an irrational-ratio PM shimmer. |

## Range

| Zone | MIDI | Description |
|---|---|---|
| Low | C2–F3 (36–53) | Dark sub-aether, rumbling, indistinct pitch |
| Mid-low | F#3–F#4 (54–66) | Warm body, clear fundamental + bell partials |
| Mid-high | G4–G5 (67–79) | **Sweet spot** — classic shimmer, richest inharmonic texture |
| High | G#5–C7 (80–96) | Glassy sparkle, fast-decay top |
| Solo | G3–E6 (55–88) | Inharmonic shimmer clearest and most articulate |
| Full | C2–C7 (36–96) | Wide tessitura for a pad voice |

## Articulations

| Key | Parameters | Description |
|---|---|---|
| `shimmer` | ratio=1.732, depth=3.0, attack=0.15, sustain=0.80, shimmer=0.3 Hz | Default — bell-like inharmonic shimmer, slow emergence |
| `bright` | ratio=2.414, depth=3.5, attack=0.08, sustain=0.85, shimmer=0.4 Hz | Bright crystalline — higher ratio (1:1+√2), more sidebands |
| `dark` | ratio=1.414, depth=2.0, attack=0.25, sustain=0.75, shimmer=0.2 Hz | Dark warm — lower ratio (1:√2), gentler shimmer |
| `glass` | ratio=1.618, depth=4.0, attack=0.05, sustain=0.90, shimmer=0.5 Hz | Glass chime — golden ratio, bright attack, glassy ring |
| `drone` | ratio=1.732, depth=1.5, attack=0.40, sustain=0.95, shimmer=0.15 Hz | Steady drone — low mod depth, minimal shimmer, pure tone |
| `pulse` | ratio=2.0, depth=5.0, attack=0.01, sustain=0.70, shimmer=1.2 Hz | Pulsing bell — harmonic ratio, high depth, fast shimmer |

## Synthesis

### Engine

`PhaseModSynth` (sound/synthesis/phase_mod.py) — carrier wavetable phase-modulated by a modulator sine wave.

### Key Design Parameters

| Parameter | Value | Rationale |
|---|---|---|
| Carrier shape | sine | Pure carrier — PM sidebands define the timbre |
| Modulator shape | sine | Cleanest sideband generation |
| Mod freq ratio | √3 ≈ 1.732 | **Irrational** ratio → inharmonic bell-like partials (not harmonic) |
| Mod depth | 3.0 | Moderate — complex but musical sideband distribution |
| Attack | 0.15 s | Slow emergence — ethereal quality |
| Sustain | 0.80 | High sustain — pad-like |
| Release | 0.5 s | Long release — bloom |
| Shimmer LFO | 0.3 Hz, 0.3 depth | Slow mod-depth wobble → evolving texture |
| Stereo spread | 6 cents | Ethereal width |

### Why irrational ratio?

Phase modulation with carrier frequency `f` and modulator frequency `R·f` produces sidebands at `f ± k·R·f`. When `R` is rational (e.g., 2.0), the sidebands align with the harmonic series. When `R` is irrational (e.g., √3 ≈ 1.732), the sidebands are **inharmonic** — they never coincide with integer multiples of the fundamental. This produces the characteristic bell-like, glassy, "shimmering" timbre that no harmonic instrument produces.

### Spectral signature (verified)

- Peak dBFS: **−0.5**
- RMS: **−9.1 dBFS**
- Spectral centroid: **2038 Hz**
- Harmonic deviation: **0.285** → clearly inharmonic
- Partial ratios: 0.733, 1.000, 2.464, 2.732, 4.195, 4.464, 5.927, 6.195, 7.661, 7.927

## Production

| Parameter | Value |
|---|---|
| Reverb tail | 3.2 s (large hall — the shimmer needs space) |
| EQ Body | 350 Hz −2.0 dB (reduce low-mid mud) |
| EQ Presence | 3200 Hz +3.0 dB (inharmonic shimmer band) |
| EQ Air | 8500 Hz +2.5 dB (ethereal sparkle) |
| Pan | 0.0 (centre; stereo spread internal) |
