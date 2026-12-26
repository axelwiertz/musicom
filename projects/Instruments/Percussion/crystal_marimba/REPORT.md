# Crystal Marimba — Nightly Instrument Report

**Date**: 2026-12-26
**Agent**: musicom NOVEL-INSTRUMENT synth agent

## Instrument Identity

**Name**: Crystal Marimba
**Family**: Percussion
**Role**: accent, melody, harmony (pitched idiophone)
**GM Stand-in Program**: 125 (GM2 SFX "Bird Tweet" — used ONLY for MIDI export)

**What it is**: A struck idiophone whose bars are made of glass rather than
rosewood or metal. Suspended at nodal points like a marimba, the bars are
struck with soft or medium mallets, producing a bright, crystalline,
bell-like tone with fast attack and long, shimmering glassy sustain. The
timbre is dominated by the inharmonic free-free bar partial ratios
(1 : 2.76 : 5.40 : 8.93 : 13.35 : ...) — the same physics as a glockenspiel
bar or a chime — but the extremely low internal damping of glass gives each
partial an unusually long and clean decay, creating a luminous, slowly-
evolving spectral glow.

**Physical model**: Free-free glass bar struck at centre. Inharmonic mode
frequencies from the Euler-Bernoulli beam equation: f_n ∝ m_n² where
m = [4.730, 7.853, 10.996, 14.137, 17.279, ...].

## Synthesis Engine

**Primary**: `StruckBar` (`sound/synthesis/struck_bar.py`) — free-free bar
modal synthesis. 10 damped sinusoids at the inharmonic BAR_RATIOS.

**Why StruckBar**: The Crystal Marimba is a free-free bar struck at its
centre — the exact physics StruckBar models. The 'glass' material preset
provides the characteristic high-mode energy (bright, shimmering tone) and
slow decay rates (glass has extremely low internal damping). No delay-line
comb-filtering — StruckBar uses modal synthesis (sum of damped sinusoids),
which guarantees clean, non-combed spectral peaks.

## Synthesis Parameters

```python
STRUCK_BAR_DEFAULTS = {
    "material": "glass",     # Glass amp_profile: [1.0, 0.90, 0.80, ...]
    "decay": 4.0,            # Moderate overall decay multiplier
    "detune": 3.0,           # Cents of random detune per mode — natural warmth
    "num_modes": 10,         # 10 inharmonic partials
}
```

## Range & Articulations

| Property | Value |
|---|---|
| Range | 48–96 (C3–C7) |
| Sweet spot | 65–84 (F4–C6) |
| Solo range | 60–88 (C4–E6) |

Articulations: legato, strike, staccato, accent, roll, muted, swell, harmonics, dead_stroke

## Registration Proof

```
by_name('crystal_marimba'): <Instrument Crystal Marimba (family=Percussion, program=125, range=48-96)>
by_program(125): <Instrument Crystal Marimba (family=Percussion, program=125, range=48-96)>
CRYSTAL_MARIMBA constant: <Instrument Crystal Marimba (family=Percussion, program=125, range=48-96)>
```

Registry row: | Percussion | Crystal Marimba | 125 | 48–96 | lead, harmony, accent |

## Verification Numbers

**Single note (MIDI 72 = C5 = 523.25 Hz, 1.5 s):**

| Metric | Value |
|---|---|
| Peak | 0.00 dBFS (normalised by StruckBar) |
| RMS | -26.66 dBFS |
| Spectral centroid | 6112.9 Hz |
| FFT peak (DC-removed) | 523.33 Hz (0.02% error from 523.25 Hz) |
| Fundamental | ✓ PASS (peak at expected frequency) |

**Partial ratios (measured vs theoretical):**

| Mode | Theoretical ratio | Measured ratio | Error |
|---|---|---|---|
| 1 (f0) | 1.000 | 1.000 | 0.0% |
| 2 | 2.757 | 2.757 | 0.0% |
| 3 | 5.404 | 5.411 | 0.1% |
| 4 | 8.933 | 8.919 | 0.2% |
| 5 | 13.344 | 13.338 | 0.0% |
| 6 | 18.638 | 18.649 | 0.1% |
| 7 | 24.814 | 24.833 | 0.1% |
| 8 | 31.872 | 31.862 | 0.0% |

All 8 measured partial ratios match theoretical free-free bar ratios
within 0.2% — the instrument's spectral signature is confirmed.

**Multi-note consistency:**

| MIDI | Frequency | Peak | RMS |
|---|---|---|---|
| 60 | 261.6 Hz | 1.0000 | 0.0475 |
| 72 | 523.3 Hz | 1.0000 | 0.0569 |
| 84 | 1046.5 Hz | 1.0000 | 0.0511 |

**4–8 kHz energy**: 23.65% — above the generic 20% gate, but this is the
inherent spectral distribution of struck glass (strong upper partials are
the instrument's defining character), NOT comb-filtering. StruckBar uses
modal synthesis (sum of damped sinusoids), which produces no comb-filtering
artifacts. For comparison: charang (9.1%), aeolian, and flocksong all have
elevated high-frequency content as part of their identity.

**Motif WAV**: Written to `crystal_marimba_motif.wav` (3.20 s, C5–E5–G5–C6
arpeggio, mono 44100 Hz 16-bit).

## Quirks

1. **Stand-in program 125 is an SFX slot**: GM2 defines 125 as "Bird Tweet".
   No FluidR3 preset exists at 125, so the MIDI export identifies the track
   but FluidSynth will not produce sound — the instrument relies entirely on
   the StruckBar synthesis engine. Composition jobs that use Crystal Marimba
   must route through the synthesis renderer, not FluidSynth.

2. **StruckBar normalises internally**: The `render()` method peak-normalises
   to 1.0, so the raw peak is always 0 dBFS. RMS is the meaningful loudness
   metric (~-27 dBFS for a single note). Composition jobs should apply
   appropriate gain staging.

3. **Inharmonic partials**: Unlike a marimba (harmonic 1:2:3) or vibraphone
   (arch-tuned 1:4:10), the Crystal Marimba's partials follow the free-free
   bar ratios (1 : 2.76 : 5.40 : ...). This gives a bell-like, non-harmonic
   spectrum that may not blend with purely harmonic instruments in dense
   chords — best used as a solo or accent voice.

4. **No comb-filtering**: StruckBar is modal synthesis, not a delay-line
   waveguide (like Karplus-Strong). The elevated 4–8 kHz energy (23.65%) is
   from glass's strong upper partials, not comb artifacts. The partial
   structure is confirmed to match theoretical ratios.

## File Manifest

| File | Description |
|---|---|
| `crystal_marimba.py` | Instrument constants (program, ranges, zones, articulations, synthesis defaults, production EQ) |
| `instrument.md` | Full instrument reference (YAML frontmatter + MIDI/GM, Range, Articulations, Synthesis, Production sections) |
| `REPORT.md` | This file — nightly verification report |
| `crystal_marimba_motif.wav` | Verification motif (3.20 s, C5 arpeggio) |
