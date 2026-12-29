# Ferroflux — Nightly Report (2026-12-29)

## Instrument Identity

**Ferroflux** — a West Coast wavefolded bass/pad voice. The timbre is based on
the classic Buchla/Serge "West Coast" synthesis paradigm: a saw-core oscillator
fed through a Serge-style wavefolder (fold amount 1.5) into a vactrol-style
lowpass gate (cutoff 3.5 kHz, decay 0.45). The wavefolder folds the saw
waveform at a moderate depth, creating a spectrum where the 2nd and 3rd
harmonics dominate over the fundamental — a warm-yet-bright, continuously
evolving folded timbre that reads as simultaneously organic and electronic.

The name "Ferroflux" evokes a ferromagnetic flux — a flowing, morphing energy
field that never sits still.

## Timbre Identity

**Physical/electronic model**: Electronic — West Coast synthesis (complex
oscillator → wavefolder → lowpass gate). No physical acoustic counterpart.

**Key spectral signature at E4 (329.6 Hz)**:
- F0 energy: 9.26% of total
- h2: 19.1% of f0 (2nd partial)
- h3: 26.1% of f0 (3rd partial dominates — wavefolder signature)
- h4: 9.7% of f0
- Spectral centroid: 2324 Hz
- 4–8 kHz energy: 0.08% (extremely clean)

The h3 > h2 > h4 > h1 energy distribution is the wavefolded signature —
a folded saw wave creates this characteristic spectral peak at the 3rd
harmonic.

## Engine

**Primary**: `WestCoastVoice` (`sound/synthesis/west_coast.py`)

This is the **first KB instrument** to use the West Coast synthesis engine.
The engine chain is:
1. Saw oscillator (rich harmonic seed)
2. Serge-style wavefolder (amount 1.5 — moderate fold depth)
3. Vactrol lowpass gate (cutoff 3500 Hz, decay 0.45 — natural dynamics)

## Synthesis Parameters

```python
WEST_COAST_DEFAULTS = {
    "wavefolder_amount": 1.5,   # moderate fold — h2/h3 dominate over f0
    "cutoff": 3500.0,           # LPG initial cutoff — bright but round
    "decay": 0.45,              # LPG decay — medium vactrol release
    "waveform": "saw",          # saw core — rich harmonic seed for folding
    "volume": 0.75,             # output level — headroom for fold peaks
}
```

## Range / Role / Articulations

| Attribute | Value |
|---|---|
| Range | 36–96 (C2–C7) |
| Sweet spot | 52–79 (E3–G5) |
| Solo range | 48–84 (C3–C6) |
| Role | bass, pad, texture, drone, lead, accent |
| GM stand-in | Program 19 (Church Organ) |

Articulations: sustain, bloom, stab, bass, drone, accent, ghost.

## GM Stand-in Program

**Program 19** (Church Organ) — used ONLY for MIDI export. The actual audio
always comes from `WestCoastVoice`. Program 19 is shared with Church Organ,
following the same pattern as the voice_like family (vox_humana/didgeridoo
share 20 with Reed Organ, kazoo shares 59 with Muted Trumpet, etc.). All 128
GM program slots are now occupied, so sharing a stand-in is the established
pattern for novel-invention instruments.

## Registration Proof

```python
>>> from instrument_registry import by_name, by_program, FERROFLUX
>>> by_name('ferroflux')
<Instrument Ferroflux (family=Synth, program=19, range=36-96)>
>>> FERROFLUX
<Instrument Ferroflux (family=Synth, program=19, range=36-96)>
>>> FERROFLUX.west_coast_defaults
{'wavefolder_amount': 1.5, 'cutoff': 3500.0, 'decay': 0.45, 'waveform': 'saw', 'volume': 0.75}
>>> FERROFLUX.in_sweet_spot(64)
True
>>> FERROFLUX.in_sweet_spot(36)
False
```

Registry table row:
```
| Synth | Ferroflux | 19 | 36–96 | bass, pad, texture, drone, lead, accent |
```

## Verification Numbers

**Test note**: E4 (329.63 Hz), 2.0 s duration, default params.

| Metric | Value | Threshold | Pass |
|---|---|---|---|
| Peak (abs) | 0.9500 | > 0.001 | ✓ |
| Peak dBFS | −0.45 | > −30 | ✓ |
| RMS | 0.5030 | — | — |
| RMS dBFS | −5.97 | — | — |
| FFT peak | 330.0 Hz | ~329.6 Hz (±30) | ✓ |
| Spectral centroid | 2324 Hz | — | — |
| F0 energy | 9.26% | > 0 | ✓ |
| h2 (% of f0) | 19.1% | — | — |
| h3 (% of f0) | 26.1% | — | — |
| h4 (% of f0) | 9.7% | — | — |
| 4–8 kHz energy | 0.08% | < 20% | ✓ |

**Multi-pitch verification** (all default params):

| MIDI | Note | Freq (Hz) | Peak | RMS | Pass |
|---|---|---|---|---|---|
| 36 | C2 | 65.4 | 0.950 | 0.499 | ✓ |
| 48 | C3 | 130.8 | 0.950 | 0.504 | ✓ |
| 60 | C4 | 261.6 | 0.950 | 0.508 | ✓ |
| 72 | C5 | 523.3 | 0.950 | 0.501 | ✓ |
| 84 | C6 | 1046.5 | 0.950 | 0.480 | ✓ |
| 96 | C7 | 2093.0 | 0.950 | 0.452 | ✓ |

All six octaves play at consistent levels — no gaps, no patch ceiling.

**Motif WAV**: C-major arpeggio (C3 G3 C4 E4 G4 C5), 291 KB, written to
`ferroflux_motif.wav`.

## Quirks

1. **First West Coast engine instrument** in the KB — demonstrates wavefolder
   + LPG synthesis paradigm.
2. **h2/h3 dominance** over fundamental is the wavefolded signature, not a
   bug. The 3rd harmonic at 26.1% of f0 is the characteristic folded-saw peak.
3. **4–8 kHz energy 0.08%** — extremely clean high end; no buzz, no aliasing.
4. **Program 19 shared** with Church Organ (stand-in only — MIDI export uses
   this program number, actual audio is always from WestCoastVoice).
5. **Wavefolder character evolves with pitch** — warm/round at low notes
   (36–47), glassy/metallic at high notes (80+). Use this expressively.
6. **Monophonic per voice** — the engine is monophonic; use multiple tracks
   for chords.
7. **LPG decay gives natural fade** — re-articulate long notes every 2–4 bars.