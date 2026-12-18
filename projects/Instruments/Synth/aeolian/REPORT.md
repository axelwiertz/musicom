# Aeolian — Wind Harp (Noise-Excited Resonator Instrument)

## Instrument Identity

**Aeolian** is a noise-excited resonator instrument based on the aeolian harp
principle — a stringed instrument played by the wind. The wind (modelled as a
noise source) passes over tuned strings (modelled as parallel resonators),
producing a shifting, breathy, ethereal tone whose harmonic content changes
with the "wind" character.

Unlike any General MIDI instrument, the aeolian harp has no physical actuator
(pick, bow, hammer, reed, breath) — the excitation is fluid dynamics (vortex
shedding from wind passing over a string), which the noise_resonator engine
captures as noise-through-resonance.

## Synthesis Engine

**`noise_resonator.NoiseResonatorVoice`** (`sound/synthesis/noise_resonator.py`)

Architecture:
1. **Noise source** (metallic bandpassed noise = wind through metal strings)
2. **Resonator 0**: VA oscillator (detuned saw pair = string fundamental + edge)
3. **Resonator 1**: Harmonic stack (6 partials = string body resonance)
4. **Lowpass filter** (1800 Hz, gentle Q 0.8 = wind's tonal body)
5. **Soft clipper** (drive 0.25 = gentle tube warmth)

## Exact Synthesis Parameters

```python
AEOLIAN_DEFAULTS = {
    "noise_kind": "metallic",     # bandpassed ~3 kHz metallic wind
    "res0_mode": "va",            # VA oscillator (string fundamental)
    "res0_param": 0.2,            # near-sine, slight detune
    "res0_offset": 0.0,           # at pitch
    "res1_mode": "harmonic",      # harmonic partial stack (string body)
    "res1_param": 0.4,            # 6 partials, gentle rolloff
    "res1_offset": 0.0,           # at pitch
    "filter_mode": "lp",          # lowpass — fundamental dominant
    "cutoff": 1800.0,             # Hz
    "q": 0.8,                     # gentle resonance
    "drive": 0.25,                # light soft-clip
    "expression": 0.9,            # wind intensity
}
```

## Range / Role / Articulations

| Aspect | Value |
|---|---|
| Family | Synth |
| Range | C3–C7 (48–96) |
| Sweet Spot | C4–C6 (60–84) |
| Role | pad, texture, ethereal lead, accent |
| GM Stand-in | 101 (FX 1 [rain]) |

Articulations: wind (default), gust (metallic), hollow (dark), bright (shimmer),
pulse (AM-burst).

## Registration Proof

```
by_name("aeolian") → <Instrument Aeolian (family=Synth, program=101, range=48-96)>
by_program(101) → <Instrument Aeolian (family=Synth, program=101, range=48-96)>
AEOLIAN.in_sweet_spot(72) = True
AEOLIAN.in_sweet_spot(30) = False
```

Registry table row: `| Synth | Aeolian | 101 | 48–96 | pad, texture, ethereal lead, accent |`

## Verification Numbers

**Note**: A4 (440 Hz), duration 1.5 s, default params

| Metric | Value |
|---|---|
| Peak | 0.950 |
| Peak dBFS | -0.45 dBFS |
| RMS | 0.337 |
| RMS dBFS | -9.44 dBFS |
| Spectral centroid | 2153.9 Hz |
| FFT peak (DC-removed) | 440.00 Hz (fundamental ✓) |
| Pitch accuracy | 100.0% |
| 4–8 kHz buzz | 0.1% |

**Partial structure (DC-removed):**

| Harmonic | Frequency | Amplitude (% of fundamental) |
|---|---|---|
| h1 (fundamental) | 440.0 Hz | 100.0% |
| h2 | 880.0 Hz | 12.7% |
| h3 | 1320.0 Hz | 18.4% |
| h4 | 1760.0 Hz | 23.9% |
| h5 | 2200.0 Hz | 17.7% |
| h6 | 2640.0 Hz | 9.7% |
| h7 | 3080.0 Hz | 4.7% |

Fundamental dominant with a rich harmonic series (h2–h7 present, tapering
naturally). The harmonic structure is characteristic of a string excited by
broadband noise — all harmonics present with a gentle rolloff, no inharmonic
partials.

**Motif WAV**: C4–C6 arpeggio rendered (441,044 bytes, ~10 s) — placed in
instrument folder as `aeolian_motif.wav`.

## Quirks

1. **No FluidSynth patch**: GM101 has no FluidSynth preset for this timbre.
   Audio ALWAYS comes from the noise_resonator engine.
2. **Wind character is noise-dependent**: the `noise_kind` parameter drastically
   changes character — metallic for edgy wind, white for smooth, brown for dark,
   blue for bright.
3. **Monophonic line instrument**: noise-through-resonance produces a single
   pitch per voice. Dense chords muddy due to noise exciting multiple pitches.
4. **Slow attack is inherent**: wind takes time to excite strings. Short notes
   (< 0.2 s) may not fully develop. Use ≥ 0.3 s for sustained ethereal tones.
5. **No unison doubling**: never unison-double with another melodic patch on the
   same pitches (2026-09-01 comb-filter rule).
