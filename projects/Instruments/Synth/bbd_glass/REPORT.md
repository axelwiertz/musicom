# BBD Glass — Bucket-Brigade Device Analog Resonator

## Report Date
2026-12-15

## Instrument Identity

**BBD Glass** is a lo-fi analog resonator whose tuned element is a clocked
bucket-brigade delay line (BBD) — the same technology that powered 1970s analog
chorus/flanger/echo units (Panasonic MN3000 series, Reticon SAD-1024). Unlike a
digital delay, the BBD's per-stage charge-transfer loss acts as a natural
lowpass that gets darker as the note rises, and the sample-and-hold output
between clock edges adds a characteristic analog grain.

The result is a glassy, ethereal tone — like striking a crystal glass *through*
a vintage analog delay: warm, slightly gritty, with subtle clock jitter pitch
wobble. It sits between a glass harmonica (pure) and a music box (tinkly), with
the unmistakable character of a 1970s bucket-brigade circuit.

## Synthesis Engine

**Engine:** `BBDResonatorVoice` from `sound.synthesis.bbd_resonator`

**Architecture:** A clocked BBD delay line of N=1024 stages is clocked at
`f_clk = N × f0`, so the loop delay equals exactly one period of the played
note. Feedback around the line makes it ring at that pitch. An analog exciter
(impulse) drives the resonator at note onset.

Key sonic signatures:
1. **Charge-transfer loss** — each BBD stage is a one-pole lowpass (`alpha=0.06`),
   making the tone darker with each pass through the line. Higher pitches
   experience more charge-transfer events per second → darker tone.
2. **Clock jitter** (`0.002`) — subtle random timing variation adds analog warmth.
3. **Sample-and-hold grain** — between clock edges, output is held at last value,
   adding the characteristic BBD grain.
4. **Pre-emphasis** — disabled (`0.0`) for natural, uncompensated BBD tone.

## Exact Synthesis Parameters

```python
BBD_GLASS_DEFAULTS = {
    "decay": 0.99,           # Feedback gain = 0.9985 → sustained ring
    "tone": 0.50,            # Output cutoff ~6 kHz
    "excite": "impulse",     # Clean impulse attack
    "stages": 1024,
    "stage_alpha": 0.06,     # Low charge-transfer loss
    "clock_jitter": 0.002,   # Subtle analog wobble
    "pre_emphasis": 0.0,     # Natural BBD charge loss
}
```

## Range, Role, Articulations

| Property | Value |
|---|---|
| Family | Synth |
| Role | lead, harmony, accent, texture, pad |
| Range | C2 (36) – C7 (96) |
| Solo range | C4 (60) – C6 (84) |
| Sweet spot | E4 (64) – G5 (80) |

Eight articulations: strike, glassy (default), warm, muffled, bright, bell,
pluck, pad — each varying (decay, tone, excite_type).

## GM Stand-in Program

**Program 98** (free FX slot 96–103 range). Verified free: `by_program(98)` did
not resolve before registration. Program 98 has no FluidSynth preset — audio
comes exclusively from `render_note()`.

## Registration Proof

```python
>>> from instrument_registry import by_name, by_program, BBD_GLASS, registry_table
>>> by_name('bbd_glass')
<Instrument BBD Glass (family=Synth, program=98, range=36-96)>
>>> by_program(98)
<Instrument BBD Glass (family=Synth, program=98, range=36-96)>
>>> BBD_GLASS.midi_program
98
```

Registry table row:
```
| Synth | BBD Glass | 98 | 36–96 | lead, harmony, accent |
```

## Verification Numbers

### Multi-note sweep (C3–C6, 1.5s notes, default params)

| Note | MIDI | Peak dBFS | Pitch err | Centroid | Sustain | Fund % |
|---|---|---|---|---|---|---|
| C3 | 48 | −7.8 | +0.6¢ | 8107 Hz | 0.709 | 1.9% |
| G3 | 55 | −7.8 | +0.0¢ | 7693 Hz | 0.635 | 3.1% |
| C4 | 60 | −7.8 | −4.5¢ | 7277 Hz | 0.576 | 4.5% |
| E4 | 64 | −7.8 | −2.7¢ | 7014 Hz | 0.484 | 6.1% |
| G4 | 67 | −7.8 | −7.7¢ | 6779 Hz | 0.430 | 7.7% |
| C5 | 72 | −7.8 | +5.8¢ | 6359 Hz | 0.352 | 11.4% |
| E5 | 76 | −7.9 | −2.7¢ | 6039 Hz | 0.283 | 15.5% |
| G5 | 79 | −7.9 | +7.7¢ | 5801 Hz | 0.236 | 19.8% |
| C6 | 84 | −7.9 | +5.8¢ | 5451 Hz | 0.173 | 28.6% |

**Key metrics:**
- **Peak dBFS:** −7.9 to −7.8 (consistent across range)
- **Pitch accuracy:** ±7.7 cents max error (autocorrelation)
- **Spectral centroid:** 5451–8107 Hz (decreasing with pitch — BBD charge-loss)
- **Sustain ratio (1s/0.2s):** 0.173–0.709 (higher notes sustain less — per-cycle charge loss)
- **Fundamental energy:** 1.9–28.6% (increasing with pitch)
- **Noise energy (8–12 kHz):** 3.1–11.9% (BBD clock jitter + sample-and-hold grain)

### Articulation comparison (C5, 1.5s)

| Articulation | Peak dBFS | RMS | Character |
|---|---|---|---|
| strike | −7.7 | 0.0095 | Clean glass strike |
| glassy | −7.8 | 0.0240 | Default glass tone |
| warm | −7.6 | 0.0488 | Darker, click attack |
| muffled | −9.3 | 0.0301 | Very dark |
| bright | −6.2 | 0.0199 | Brighter tone |
| bell | −7.4 | 0.0247 | Long ring |
| pluck | −6.1 | 0.0540 | Noise burst excite |
| pad | −7.1 | 0.0703 | Soft attack, medium ring |

### Motif WAV

`bbd_glass_motif.wav` — 5.5s, 10-note C4–C6 arpeggio, 485 KB, mono 44100 Hz 16-bit.

## Quirks

1. **Per-cycle charge loss:** Higher notes sustain less because the BBD loop is
   shorter (fewer samples per cycle), so the signal passes through the
   charge-transfer lowpass more times per second. At C3, sustain ratio is 0.709;
   at C6, it's 0.173. Composition should use overlapping tails or reverb for
   sustained high-register passages.
2. **No GM patch:** Program 98 has no FluidSynth preset. Audio comes exclusively
   from `render_note()`.
3. **BBD noise floor:** Clock jitter and sample-and-hold grain contribute 3–12%
   of total energy. This is authentic analog character, not a defect.
4. **Pitch tracking:** Frequency is converted to nearest MIDI pitch, then the
   BBD clock is derived from that pitch. Accuracy is ±7.7 cents across range.
5. **Monophonic resonator:** Single-voice only; polyphony requires multiple
   instantiations (handled by composition engine).
