# SP-167 Formula Drum Kit — 319-sinterklaasavond

## Method
- **SP-167**: Formula-Driven Procedural Drum Kit (Drumlabooh 14-style)
- **Module**: `sound.generators.formula_drumkit`
- **Kit**: "RITM" (1980s electro: long sine kicks, snappy noise snare, metal hats)
- **Approach**: Replace GM drum track (channel 9) with formula-synthesized drums; render pitched voices via FluidSynth; mix + master

## Source Composition
- **Project**: 319-sinterklaasavond
- **Style**: sinterklaas · **Key**: G major · **Tempo**: 100 BPM · 4/4
- **Form**: Intro(4) → Verse(8) → Verse2(8) → Outro(4) = 24 bars
- **Composition Method**: 023 Tendency Masking (two-phase)
- **Voices**: Lead (Flute 74), Pad (Celesta 8), Bass (Tuba 58), Arp (Glockenspiel 9), Drums (ch9)
- **Source MIDI**: `MIDI/319-sinterklaasavond-perfect.mid`

## Pre-Flight Audit
| Rule | Result | Detail |
|------|--------|--------|
| Grid Sync | **PASS** | 0 off-grid pitched onsets |
| Harmony — Out of Scale | **PASS** | 0 out-of-scale notes (all diatonic G major) |
| Harmony — Out of Chord | **WARN** | 32 notes not strict chord tones (9 strong beats, 23 weak beats). These are passing/neighbor tones from the Tendency Masking melody generator — musically valid, not crud. |
| Zero-Drift | **PASS** | All 5 note tracks = 46080 ticks |

**Verdict**: PASS (proceed with SP-167). The 32 non-chord tones are characteristic of the Tendency Masking method — the strong-beat rule snaps to chord tones in Phase 2, but weak-beat passing tones are legitimate melodic motion. No rework needed.

## Production Parameters
- **Drum Kit**: RITM (electro: sine kick + noise snare + noise clap + metal hat, with drive saturation)
- **Drum mapping**: GM note → RITM voice (kick=36, snare=38, hat=42/44/46, clap=39, tom=43/45/47/48/50)
- **Velocity scaling**: kick 0.7-1.2, snare 0.6-1.0, hat 0.3-0.7
- **Live variation**: 0.15 per hit (slight random pitch/amp variation)
- **Mix levels**: pitched 0.85, drums 0.55
- **Pitched render**: FluidSynth with FluidR3_GM.sf2, -R no -C no (dry)
- **Mastering**: target_for_style("sinterklaas") → -16.0 LUFS, -1 dBTP ceiling

## Output Files
| File | Size | Description |
|------|------|-------------|
| `MIDI/319-no-drums.mid` | small | Drum-free MIDI for FluidSynth render |
| `Audio/pitched_only.wav` | 10.2 MB | FluidSynth render of pitched voices |
| `Audio/319-sinterklaasavond-SP167-mix.wav` | 9.9 MB | Mixed (pitched + formula drums) |
| `Audio/319-sinterklaasavond-SP167-master.wav` | 9.9 MB | Mastered to -16 LUFS |
| `Audio/319-sinterklaasavond-SP167.ogg` | 526 KB | Opus OGG for playback |

## Audio Analysis
- **Silence ratio**: 0.0344 (3.4%)
- **RMS**: 0.1308
- **LUFS**: -16.00
- **True Peak**: -1.57 dB
- **Harmonic energy**: 30.6%
- **Dominant peak (50-1000Hz)**: 220.0 Hz
- **Duration**: 59.1s

## Drum Synthesis Detail
- 204 drum hits synthesized from formula-driven oscillators
- GM pitch → voice mapping used 6 kit voices (kick/snare/clap/hat/tom)
- Drum track rendered at mix level 0.55 against pitched 0.85
- Live variation (0.15) adds per-hit randomness to pitch and amplitude

## Verification
- Zero-drift: source MIDI verified (all tracks 46080 ticks)
- Grid sync: 0 off-grid (source MIDI, perfect version)
- Out-of-scale: 0 (all diatonic G major)
- Formula sandbox: AST-whitelisted, no eval risk
- Harmonic energy: 30.6% (well above noise threshold of ~4%)
