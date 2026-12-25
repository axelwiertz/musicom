---
type: instrument
family: Synth
name: Fulgur Vox
midi_program: 124
gms: false
range_min: 48
range_max: 96
solo_range: 60-84
sweet_spot: 64-79
role: lead, accent, texture, drone, countermelody
synthesis: noise_resonator
---

# Fulgur Vox — Plasma-Arc Aeolian Voice

## Identity

**Fulgur Vox** (Latin: "Lightning Voice") is an electronic aeolian instrument in
which a high-voltage plasma arc (Tesla-coil discharge) excites tuned resonant
cavities, producing a singing, crackling, continuously-pitched tone.  The arc's
chaotic electrical discharge is filtered through two resonant structures — a
harmonic partial stack (the "singing body") and a VA saw oscillator (the
"electrical buzz" character) — and shaped by a bandpass filter and soft
clipper.

The result is a timbre that is **part electrical storm, part singing flame** —
a pitched, buzzing, ethereal voice that no acoustic instrument produces.  It
evokes the singing Tesla coil ("Zeusaphone"), electrical arcing in sci-fi
soundtracks, and the noise-through-resonance paradigm of the Expressive E Noisy.

**No GM equivalent exists** — this timbre is unique to the synthesizer.  Program
124 is a stand-in for MIDI export only; the actual audio always comes from the
NoiseResonatorVoice engine.

## MIDI / GM

| Field | Value |
|---|---|
| MIDI Program | 124 (stand-in, free SFX slot) |
| GM Name | Fulgur Vox |
| Stem Label | Fulgur_Vox |
| GM Equivalent | None (novel timbre) |
| MIDI Channel | Melodic (0-9, not channel 9) |

Program 124 is in the GM2 SFX range (120-127), which is unused by real
instruments.  `by_program(124)` resolves to Fulgur Vox after registration.

## Range

| Register | MIDI | Frequency | Character |
|---|---|---|---|
| Low | 48-59 (C3-B3) | 130.8–246.9 Hz | Dark, rumbling arc, more noise than pitch |
| **Mid (sweet spot)** | **60-79 (C4-G5)** | **261.6–784.0 Hz** | **Singing plasma, articulate crackle** |
| High | 80-96 (G#5-C7) | 830.6–2093.0 Hz | Thin, sizzling arc shriek |

Solo range: 60-84 (C4-C6) — the plasma arc sings most clearly here.

## Articulations

| Key | Parameters | Character |
|---|---|---|
| `sing` | frying, 3500 Hz BP, drive 0.45 | Default — singing plasma arc |
| `crackle` | frying, 5000 Hz BP, drive 0.60 | Bright, more crackle, higher drive |
| `dark` | metallic, 2000 Hz BP, drive 0.35 | Darker arc, metallic noise character |
| `hollow` | frying, 2800 Hz BP, drive 0.40, fifth detune | Hollow fifth — resonant cavity |
| `breathy` | white, 3000 Hz BP, drive 0.25 | More noise, less resonator |
| `shriek` | frying, 6000 Hz BP, drive 0.70 | Piercing arc shriek |
| `pulse` | frying, 2500 Hz BP, drive 0.50 | Pulsed arc, moderate everything |

## Synthesis

### Engine: NoiseResonatorVoice (`sound/synthesis/noise_resonator.py`)

**Noise source:** `"frying"` — AM-burst noise chopped at ~220 Hz, modelling the
chaotic, crackling discharge of a high-voltage plasma arc.

**Resonator 1:** `mode="harmonic"`, `param=0.35` — ~8 partials with gentle 1/n^0.7
rolloff.  This is the **singing body**: the arc excites the resonant cavity's
harmonic modes, producing a clear pitched core.

**Resonator 2:** `mode="va"`, `param=0.50` — sawtooth oscillator.  This is the
**electrical buzz**: the saw's rich harmonics add the characteristic sizzle and
edge of a raw electrical discharge.

**Filter:** Bandpass, cutoff ~3500 Hz, Q=1.5.  Focuses the energy into the
vocal-like midrange, removing both subsonic rumble and harsh ultrasonic content.

**Drive:** 0.45 — moderate soft-clipping for the electrical saturation character
of an overdriven arc.

### Default parameters

```python
SYNTHESIS_DEFAULTS = {
    "instrument": "fulgur_vox",
    "noise_kind": "frying",
    "n_resonators": 2,
    "filter_mode": "bp",
    "filter_slope": 12,
    "cutoff": 3500.0,
    "q": 1.5,
    "drive": 0.45,
    "seed": 0xFA57,
    "sample_rate": 44100,
}
```

### Verification (MIDI note 72 = C5, ~523.3 Hz, 1.5 s)

Rendered via `render_note(freq=523.25, duration=1.5, **SYNTHESIS_DEFAULTS)`:

- **Peak amplitude:** 0.950 (peak-normalized to 0.95)
- **Peak dBFS:** -0.45 dB ✓ (well above -30 dB threshold)
- **RMS amplitude:** 0.149
- **RMS dBFS:** -16.53 dB ✓
- **DC offset after removal:** -0.00000148 (essentially zero)
- **FFT peak (DC-removed):** Fundamental at 522.7 Hz ✓ (expected 523.3 Hz, < 0.2% error)
- **Spectral centroid:** 5778 Hz (mid-high focused — the bandpass at 3500 Hz and
  strong 5th harmonic push centroid upward)
- **Harmonic structure:** Strong odd-harmonic emphasis (h3 at 1571 Hz = 1.25× f0,
  h5 at 2619 Hz = 1.69× f0, h7 at 3659 Hz = 1.39× f0) — the **plasma-arc
  signature**: upper harmonics carry more energy than the fundamental due to the
  bandpass filter's midrange focus
- **Noise floor > 8 kHz:** 3.7% of total energy (clean — the frying noise is
  concentrated in the 0-5 kHz band)
- **Non-silent:** True ✓
- **Result:** VERIFIED — correct pitch, rich harmonic spectrum, characteristic
  plasma-arc noise signature

Motif WAV (C4-E4-G4-C5 arpeggio) written to `fulgur_vox_motif.wav`.

## Production

| Parameter | Value |
|---|---|
| REVERB_TAIL | 2.0 s (medium hall) |
| EQ_BODY | 350 Hz, -3.0 dB (reduce low-mid mud) |
| EQ_PRESENCE | 3200 Hz, +3.0 dB (singing arc character) |
| EQ_AIR | 7500 Hz, +1.5 dB (electrical sizzle shimmer) |
| PAN | 0.0 (centre) |

## Quirks

1. **Noise character is inherent** — the frying noise source always contributes
   some crackle/sizzle.  This is the instrument's identity, not a defect.
   For cleaner tones, use the `breathy` articulation (white noise) or `dark`
   (metallic noise).

2. **Monophonic line instrument** — the plasma arc is a continuous discharge;
   dense chords lose the crackle articulation.  Best used for single-note
   lines, melodic leads, or sustained textural pads.

3. **220 Hz AM modulation** — the frying noise source chops at ~220 Hz,
   producing a subtle amplitude tremolo.  This is intentional (the arc
   flickers), but can cause intermodulation with notes near 220 Hz (A3).

4. **Stand-in program** — MIDI program 124 is a GM2 SFX stand-in.  FluidSynth
   will play silence or a default sound if channel 124 is triggered — the
   actual audio always comes from the NoiseResonatorVoice engine via the
   synthesis pipeline.
