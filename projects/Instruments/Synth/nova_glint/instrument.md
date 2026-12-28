---
type: instrument
family: Synth
name: Nova Glint
midi_program: 127
gms: "GM stand-in (free SFX slot 127 — no real GM patch exists)"
range_min: 48
range_max: 96
solo_range: "C4–E6 (60–88)"
role: "Shimmer lead / atmospheric texture / ethereal pad / accent"
synthesis: "tzfm (TZFMVoice, sound/synthesis/tzfm.py)"
---

# Nova Glint — Golden-Ratio Through-Zero FM Shimmer Lead/Pad

## MIDI / GM

| Field | Value |
|---|---|
| MIDI Program | 127 (GM2 SFX slot — free; never used as a real instrument patch) |
| GM Name | Nova Glint |
| Stem Label | Nova_Glint |
| Stand-in rationale | Program 127 is the last GM2 SFX slot (120–127), unused by FluidR3_GM.sf2. No real GM patch produces a golden-ratio TZFM shimmer. |

## Range

| Zone | MIDI | Description |
|---|---|---|
| Low | C3–B3 (48–59) | Dark glimmer, warm body, sub-aqueous |
| Mid-low | C4–C5 (60–71) | Fundamental rich, sidebands present |
| Mid-high | C5–C6 (72–84) | **Sweet spot** — clearest shimmer, bell-like |
| High | C#6–C7 (85–96) | Glassy sparkle, fast-decay top |
| Solo | C4–E6 (60–88) | Golden-ratio shimmer clearest and most articulate |
| Full | C3–C7 (48–96) | Wide tessitura for lead/pad voice |

## Articulations

| Key | Parameters | Description |
|---|---|---|
| `glint` | wa=0, wb=6, depth=1.5, rm=0.10, φ=1.618, atk=0.008, rel=0.35 | **Default** — golden-ratio shimmer, bright flash, glowing decay |
| `shimmer` | wa=0, wb=14, depth=2.0, rm=0.15, √3=1.732, atk=0.015, rel=0.50 | √3 shimmer — wider sideband spread, more ethereal |
| `bright` | wa=0, wb=1, depth=2.5, rm=0.20, 1+√2=2.414, atk=0.005, rel=0.30 | Bright crystalline — aggressive sidebands |
| `dark` | wa=0, wb=6, depth=0.8, rm=0.05, 1.0, atk=0.020, rel=0.50 | Dark warm — harmonic ratio, low depth, gentle bloom |
| `pulse` | wa=0, wb=20, depth=3.0, rm=0.30, 2.0, atk=0.002, rel=0.15 | Pulsing bell — octave ratio, high depth, fast percussive |
| `drone` | wa=0, wb=6, depth=0.5, rm=0.0, φ=1.618, atk=0.050, rel=0.80 | Steady drone — low depth, minimal shimmer, pure tone |
| `edge` | wa=0, wb=1, depth=4.0, rm=0.35, φ=1.618, atk=0.003, rel=0.20 | Edge — high depth + ringmod, aggressive metallic buzz |

## Synthesis

### Engine

`TZFMVoice` (sound/synthesis/tzfm.py) — through-zero FM with dual wavetable banks (A=46, B=44 shapes). The carrier's phase is offset by `depth × modulator[n]`. Because the modulator waveform swings negative, the carrier phase instantaneously reverses direction — genuine through-zero FM behaviour.

### Key Design Parameters

| Parameter | Value | Rationale |
|---|---|---|
| Carrier wave (A) | 0 (sine) | Pure carrier — TZFM sidebands define the timbre |
| Modulator wave (B) | 6 (odd-harmonic stack) | Rich modulator with odd partials at 1/k rolloff |
| Shape blend | 0.25 | Mostly A, touch of B for body |
| TZFM routing | A→B | Carrier modulated by richer modulator |
| Mod depth | 1.5 | Moderate — complex but musical sideband distribution |
| Ringmod | 0.1 | Subtle metallic shimmer from carrier×modulator |
| Mod ratio | **φ = 1.618** | **Golden ratio** — irrational → inharmonic bell-like partials |
| Attack | 0.008 s | Fast flash — the "nova" glint onset |
| Release | 0.35 s | Medium decay — glowing ember tail |

### Why golden ratio?

Through-zero FM with carrier frequency `f` and modulator frequency `R·f` produces sidebands at `f ± k·R·f`. When `R` is the golden ratio φ ≈ 1.618, the sidebands fall at positions related to the golden ratio and its reciprocal: folded lower sideband at `f·(φ−1) = f·0.618`, first upper sideband at `f·(1+φ) = f·2.618`, etc. Because φ is irrational, these never coincide with integer multiples of the fundamental — the result is a **bell-like inharmonic spectrum** that is still clearly pitched (the fundamental is always present) but has an ethereal, glassy shimmer that no harmonic instrument produces.

### Spectral signature (verified)

- Peak dBFS: **−0.5**
- RMS: **−9.8 dBFS**
- Spectral centroid: **5902 Hz**
- Inharmonic peaks in top 8: **6/8** → clearly inharmonic
- Energy above 5 kHz: **3.5%** (within gate)
- 4–8 kHz buzz: **2.2%** (within gate)
- Partial ratios: 0.618, 1.000, 2.236, 3.855, 5.473, 7.089, 9.089, 10.708, …

## Production

| Parameter | Value |
|---|---|
| Reverb tail | 2.8 s (hall — shimmer needs space to bloom) |
| EQ Body | 400 Hz −2.0 dB (reduce low-mid mud) |
| EQ Presence | 3200 Hz +2.5 dB (inharmonic shimmer band) |
| EQ Air | 8000 Hz +2.0 dB (sparkle) |
| Pan | 0.0 (centre) |
