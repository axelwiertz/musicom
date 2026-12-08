# REPORT: Lead 4 (chiff) — GM83 — Synth Family

**Date**: 2026-12-08
**Author**: Hermes Agent (nightly instrument research job)

---

## Instrument Overview

| Field | Value |
|---|---|
| **Name** | Lead 4 (chiff) |
| **Family** | Synth |
| **MIDI Program** | 83 (GM1 "Lead 4 (chiff)") |
| **GM Label** | `Lead 4 (chiff)` |
| **Stem Label** | `Lead_4_chiff` (sanitized from GM label: spaces→underscores, parens stripped) |
| **FluidR3 Preset** | "Chiff Lead" (cosmetic difference, no routing impact) |
| **Pipeline Quirk** | None — GM_PROGRAMS[83] = "Lead 4 (chiff)", STEM_LABEL matches sanitized form |

### GM Lead Series Position

| Program | Name | Character |
|---|---|---|
| 80 | Lead 1 (square) | Hollow, aggressive, odd-harmonic — the 8-bit monosynth |
| 81 | Lead 2 (sawtooth) | Warm, buzzy, full-spectrum — the singing polysynth |
| 82 | Lead 3 (calliope) | Mellow, pipe-like, near-sine — the carnival steamer |
| **83** | **Lead 4 (chiff)** | **Breathy, airy, chiffy — the pipe's first breath** |

## Range

| Zone | MIDI | Pitches | Description |
|---|---|---|---|
| Full range | 48–96 | C3–C7 | GM-patch idiomatic writing band |
| Low | 48–59 | C3–B3 | Breathy floor — dark drone, atmospheric texture |
| Mid | 60–71 | C4–B4 | **PRIMARY lead register** — chiff melody, breathy lines |
| High | 72–84 | C5–C6 | Bright chiff top — transient shortest here, pipe dominates |
| Top extension | 85–96 | C6–C7 | Thin sparkle — chiff mostly gone, pipe shimmer |

**Sweet spot**: 67–84 (G4–C6) — the chiff transient is most perceptible here

## Role in Arrangement

lead, melody, accent, ornament, texture, pad

## Synthesis Engine

**Primary**: PhaseModSynth (`sound/synthesis/phase_mod.py`) — sine carrier +
sine modulator at ratio 1.0, depth 1.5, attack 0.01 s (fast gate for chiff
transient), release 0.15 s, sustain 0.85. The chiff is modelled as a brief
noise burst (~50–80 ms) gated into the attack of the sine-based pipe tone.

**Secondary**: Polysynth (sine + noise blend, noise at 35% level gated in attack)

**Fallbacks**: Additive (pipe-like harmonic stack), AirPipe (physical pipe model)

## Constants (as defined in lead_4_chiff.py)

```
MIDI_PROGRAM = 83
GM_NAME = "Lead 4 (chiff)"
STEM_LABEL = "Lead_4_chiff"
RANGE_MIN = 48
RANGE_MAX = 96
SOLO_RANGE = (60, 84)
SWEET_SPOT = (67, 84)

ZONES = {
    "low": (48, 59),
    "mid": (60, 71),
    "high": (72, 84),
    "top_extension": (85, 96),
}

ARTICULATIONS = {
    "chiff": (78, 1.0),
    "breath": (68, 0.30),
    "pipe": (72, 0.95),
    "accent": (90, 0.70),
    "staccato": (70, 0.25),
    "trill": (76, 0.20),
    "marcato": (86, 0.85),
    "sfz": (95, 0.35),
}

SYNTHESIS = "phase_mod"

FM_DEFAULTS = {
    "carrier_shape": "sine",
    "mod_shape": "sine",
    "mod_freq_ratio": 1.0,
    "mod_depth": 1.5,
    "attack": 0.01,
    "release": 0.15,
    "sustain_level": 0.85,
}

POLYSYNTH_DEFAULTS = {
    "osc1_waveform": "sine",
    "osc2_waveform": "noise",
    "osc2_level": 0.35,
    "osc3_waveform": None,
    "osc3_level": 0.0,
    "filter_cutoff": 6000.0,
    "filter_resonance": 0.10,
    "filter_env_amount": 0.20,
    "env_attack": 0.008,
    "env_decay": 0.15,
    "env_sustain": 0.80,
    "env_release": 0.20,
    "unison_voices": 1,
}

ADDITIVE_DEFAULTS = {
    "harmonic_count": 6,
    "harmonic_weights": [1.0, 0.45, 0.25, 0.15, 0.08, 0.04],
    "attack": 0.008,
    "release": 0.15,
}

AIRPIPE_DEFAULTS = {
    "stopped": False,
    "pressure": 0.5,
    "length_scale": 1.0,
}

REVERB_TAIL = 2.2
EQ_BODY = (350, -1.5)
EQ_PRESENCE = (3500, 2.5)
EQ_AIR = (9500, 2.0)
PAN = 0.0
```

## Registration Proof

Registry table row:
```
| Synth | Lead 4 (chiff) | 83 | 48–96 | lead, harmony, accent |
```

```
by_name('lead_4_chiff') → <Instrument Lead 4 (chiff) (family=Synth, program=83, range=48-96)>
by_program(83)         → <Instrument Lead 4 (chiff) (family=Synth, program=83, range=48-96)>
LEAD_4_CHIFF           → ALL_INSTRUMENTS["lead_4_chiff"]
```

Total instruments in registry: **110** (was 109 before this addition)

## Verification Results

### UnitMatrixComposer (1 bar, 1 section, chiff lead solo)

- **Voices**: 1 (ChiffLead, program 83, channel 0)
- **Melody**: G4–C5–E5–D5–C5–G4 (sweet-spot line)
- **Zero-drift**: True (OK)
- **MIDI size**: 102 bytes ( > 40 ✓)

### FluidSynth Render (SOLO — no doubling)

- **WAV size**: 759,596 bytes (~760 KB)
- **Spectral check (4–8 kHz buzz)**: 0.3% — well below 20% gate ✓
- **No comb-filtering** confirmed (single voice render)

### PhaseModSynth Engine Smoke Test

- **Peak**: 0.797
- **Onset RMS (first 50 ms — chiff transient)**: 0.367
- **Body RMS (200–400 ms — pipe sustain)**: 0.332
- Both onset and body have significant energy ✓

### Humanize DNA

```
(None, 4.0, None, 0.01)
```

- timing_sigma = None (melodic synth: style governs timing)
- velocity_sigma = 4.0 (Synth family default)
- layback = None (melodic synth: style governs layback)
- duration_sigma = 0.01 (Synth family default)

## Stem Label / Quirks

| Check | Result |
|---|---|
| GM_PROGRAMS[83] | `"Lead 4 (chiff)"` |
| STEM_LABEL | `"Lead_4_chiff"` |
| Sanitized pipeline label | `Lead_4_chiff` (spaces→underscores, parens stripped) |
| FluidR3 preset 83 | "Chiff Lead" (cosmetic difference only) |
| Pipeline quirk? | **None** — labels match after sanitization |

### Known Quirks

1. **Channel quirk**: melodic channel (0–9). Channel 9 with program 83 would
   trigger the drum-kit map and the program-0 fallback label
   `Acoustic_Grand_Piano` (standard ch9 quirk).

2. **Minimum duration**: chiff character is lost if note < 30 ms (the transient
   hasn't finished speaking). Minimum idiomatic duration for a full chiff note:
   ~60 ms. For pure breath stabs (30–60 ms), only the transient is audible.

3. **Monophonic nature**: the chiff transient re-triggers per note. Rapid
   repeated notes in the same channel cause envelope re-triggering that sounds
   like machine-gunning. Use portamento/legato or space notes ≥ 100 ms apart.

4. **Chiff envelope**: the critical parameter is the NOISE-TO-TONE crossfade
   time (50–80 ms). Too short (<30 ms) = chiff disappears into plain sine.
   Too long (>150 ms) = note sounds like white noise before tone arrives.

5. **`MidiInstrument` enum**: has NO chiff-lead constant — use raw GM 83; the
   registry is the full KB.

## Files Created

| File | Path |
|---|---|
| instrument.md | `Synth/lead_4_chiff/instrument.md` |
| Python constants | `Synth/lead_4_chiff/lead_4_chiff.py` |
| Verify script | `Synth/lead_4_chiff/verify_lead_4_chiff.py` |
| REPORT.md | `Synth/lead_4_chiff/REPORT.md` |

## Registry Updates

| File | Change |
|---|---|
| `instrument_registry.py` | Added `"Synth.lead_4_chiff.lead_4_chiff": "lead_4_chiff"` to `_INSTRUMENT_MODULES`, added `LEAD_4_CHIFF` convenience constant |
| `registry.md` | Added dated changelog entry for Lead 4 (chiff) addition |

## Remaining Missing GM Programs

The 2026-12-04 census identified 26 missing programs. With this addition,
**25 remain**:

- **Synth Leads (GM84–87)**: Lead 5 (charang), Lead 6 (voice), Lead 7 (fifths),
  Lead 8 (bass + lead)
- **Synth Pads (GM93–95)**: Pad 6 (metallic), Pad 7 (halo), Pad 8 (sweep)
- **Synth FX (GM96–103)**: FX 1–8 (rain through sci-fi)
- **Misc (GM118, GM119)**: Synth Drum, Reverse Cymbal
- **SFX (GM120–127)**: Guitar Fret Noise, Breath Noise, Seashore, Bird Tweet,
  Telephone Ring, Helicopter, Applause, Gunshot