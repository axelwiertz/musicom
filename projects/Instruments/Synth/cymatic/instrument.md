---
type: instrument
family: Synth
name: Cymatic
midi_program: 102
gms: "FX 2 (soundtrack) — stand-in only; real audio from west_coast engine"
range_min: 36
range_max: 96
solo_range: "55–84 (G3–C6)"
role: "pad, texture, drone, atmosphere, accent"
synthesis: "west_coast (WestCoastVoice — wavefolder + LowpassGate)"
engine: "west_coast"
stand_in_program: 102
stand_in_name: "FX 2 (soundtrack)"
---

# Cymatic — West-Coast Wavefolded Fluid-Resonance Pad

## MIDI / GM

| Field | Value |
|---|---|
| GM Program | 102 (FX 2 [soundtrack] — stand-in) |
| GM Name | Cymatic |
| Stem Label | Cymatic |
| MIDI Channel | melodic (0–9) — channel 9 triggers the drum-kit map |

## Range

| Zone | MIDI | Note | Character |
|---|---|---|---|
| Low | 36–47 | C2–B2 | Dark sub-bass fold, rumbling |
| Mid-Low | 48–59 | C3–B3 | Warm pad body, moderate fold |
| Mid (sweet spot) | 60–79 | C4–G5 | Richest fold harmonics — the liquid zone |
| High | 80–96 | G#5–C7 | Glassy shimmer, fast LPG decay |

## Articulations

| Name | Description | Params (fold, cutoff, decay, wave, mod_rate) |
|---|---|---|
| evolve | Default — evolving fluid fold | fold=2.5, cutoff=3000, decay=0.55, saw, 0.25 Hz |
| bright | Bright, complex folding | fold=3.5, cutoff=5000, decay=0.40, saw, 0.30 Hz |
| dark | Dark, smooth, minimal fold | fold=1.5, cutoff=1500, decay=0.60, sine, 0.20 Hz |
| fold | Maximum folding — complex | fold=4.0, cutoff=3000, decay=0.50, saw, 0.15 Hz |
| liquid | Gentle, liquid, slow gate | fold=2.0, cutoff=2500, decay=0.70, tri, 0.35 Hz |
| spike | Aggressive, spiky fold | fold=3.0, cutoff=4000, decay=0.30, square, 0.20 Hz |
| drone | Smooth drone, long decay | fold=1.5, cutoff=1200, decay=0.85, sine, 0.12 Hz |

## Synthesis

### Engine: `west_coast` (`sound/synthesis/west_coast.py`)

The Cymatic models a vibrating fluid surface (cymatic standing-wave figures) as:

1. **Complex oscillator** — saw (default) / sine / square / triangle provides
   the base harmonic spectrum.
2. **Serge-style wavefolder** — the core of the cymatic character. Piecewise
   folding (y = 4·|x/2 − round(x/2)| − 1) at variable depth creates the
   "folding" of the fluid surface. Higher amounts produce richer odd/even
   harmonic stacks — the 5th harmonic typically dominates at moderate fold
   amounts (2.5×).
3. **Slow LFO on wavefolder amount** — a 0.25 Hz sine modulates the fold
   depth, creating the organic "fluid undulation" as harmonic complexity
   shifts over time.
4. **Vactrol-style Lowpass Gate** — exponentially decaying cutoff shapes the
   dynamics like a settling fluid surface after excitation.
5. **Stereo spread** — right channel detuned by +5 cents for a wide,
   immersive geometric spread.

### Default parameters

```python
CYMATIC_DEFAULTS = {
    "wavefolder_amount": 2.5,   # Moderate-heavy folding
    "cutoff": 3000.0,           # Bright attack → warm decay
    "decay": 0.55,              # Moderate LPG decay
    "waveform": "saw",          # Rich harmonics to fold
    "volume": 0.7,              # Output level
    "mod_rate": 0.25,           # LFO rate — slow undulation
    "mod_depth": 0.8,           # LFO depth on fold amount
    "spread_cents": 5.0,        # Stereo detune
    "attack": 0.05,             # Amplitude attack
    "release": 0.15,            # Amplitude release
}
```

## Production

| Parameter | Value |
|---|---|
| Reverb Tail | 3.5 s |
| EQ Body | 300 Hz / −2.5 dB |
| EQ Presence | 2800 Hz / +3.0 dB |
| EQ Air | 9000 Hz / +2.0 dB |
| Pan | 0.0 (centre; stereo spread handled internally) |

## Registration

Registered in `instrument_registry.py` as `CYMATIC` convenience constant.
- `by_name("cymatic")` → Cymatic
- `by_program(102)` → Cymatic
- `in_sweet_spot(72)` = True
- `in_sweet_spot(30)` = False

## Quirks

1. **No FluidSynth patch**: GM102 (FX 2) has no FluidSynth preset that sounds
   like this instrument. The audio ALWAYS comes from the `west_coast` engine.
   Composition jobs must route through the synthesis pipeline, not FluidSynth.

2. **Wavefolder character is amount-dependent**: at low amounts (< 1.5) the
   tone is near-sinusoidal; at moderate (2.0–3.0) the 5th harmonic dominates
   (the cymatic "star" pattern); at high (> 4.0) the spectrum becomes dense
   and chaotic. Choose per track.

3. **Polyphonic pad voice**: unlike line instruments, Cymatic works well as a
   pad with 2–4 note chords. The wavefolder treats each note independently;
   no cross-harmonic artifacts.

4. **Slow LPG attack is inherent**: the vactrol-style LPG has a natural attack
   slope. Short staccato notes (< 0.15 s) may not develop the full fold
   character. Use ≥ 0.3 s for sustained evolving tones.

5. **No unison doubling**: never unison-double with another melodic patch on
   the same pitches (2026-09-01 comb-filter rule). Octaves or different zones
   are fine.

## References

- Cymatics (Hans Jenny 1967, Evan Grant): the study of visible sound and
  vibration in fluid media.
- Serge Modular / Vannes Obsidian: wavefolder synthesis topology replicated
  by the west_coast engine.
- Lowpass Gate (Buchla 292): vactrol-based dynamics processor, the LPG
  circuit that gives west-coast synthesis its characteristic decay.
