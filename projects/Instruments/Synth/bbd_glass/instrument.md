---
type: synth
family: Synth
name: BBD Glass
midi_program: 98
gms: false
range_min: 36
range_max: 96
solo_range: "60–84"
role: lead, pad, accent, texture, countermelody
synthesis: bbd_resonator
---

# BBD Glass — Bucket-Brigade Device Analog Resonator

## MIDI / GM

| Field | Value |
|---|---|
| MIDI Program | 98 (stand-in — free FX slot) |
| GM Name | BBD Glass |
| Stem Label | BBD_Glass |
| GM Compatible | **No** — this is a synthesised timbre, not a GM soundfont patch |
| Program Note | Program 98 is a GM FX slot with no FluidSynth preset. The stand-in number is used only for MIDI export compatibility; actual audio always comes from `BBDResonatorVoice`. |

## Range

| Register | MIDI | Note Range | Character |
|---|---|---|---|
| Full | 36–96 | C2–C7 | Full compass |
| Solo | 60–84 | C4–C6 | The glassy BBD ring is most pronounced here |
| Sweet spot | 64–80 | E4–G5 | Fullest glassy resonance, clearest partials |
| Low zone | 36–53 | C2–F3 | Dark BBD thrum, sub-aqueous, most charge loss |
| Mid-low | 54–66 | F#3–F#4 | Warm glass body, cello-like BBD ring |
| Mid-high | 67–79 | G4–G5 | The classic BBD singing register |
| High zone | 80–96 | Ab5–C7 | Shimmer top, BBD clock grain most audible |

## Articulations

| Articulation | decay | tone | excite | Character |
|---|---|---|---|---|
| `strike` | 0.85 | 0.65 | impulse | Clean glass strike — bell-like attack |
| `glassy` | 0.80 | 0.75 | impulse | Bright, ethereal — the default glass tone |
| `warm` | 0.75 | 0.40 | click | Darker, softer attack — vintage analog warmth |
| `muffled` | 0.65 | 0.25 | click | Very dark — maximum BBD charge loss character |
| `bright` | 0.82 | 0.85 | impulse | Shimmering — pre-emphasis pushes the highs |
| `bell` | 0.88 | 0.70 | impulse | Long ring — bell-like sustain |
| `pluck` | 0.60 | 0.60 | noise | Noise burst excite — lo-fi pluck |
| `pad` | 0.78 | 0.50 | click | Medium ring, soft attack — pad texture |

## Synthesis

**Engine:** `BBDResonatorVoice` from `sound.synthesis.bbd_resonator`

**Architecture:** The instrument is a clocked bucket-brigade delay line used as a tuned resonator. A BBD delay line of N stages is clocked at `f_clk = N × f0`, so the loop delay equals exactly one period of the played note. Feedback around the line makes it ring at that pitch. An analogue exciter (impulse/click/noise burst) drives the resonator at note onset.

The key sonic signatures of the BBD resonator are:
1. **Charge-transfer loss** — each BBD stage acts as a one-pole lowpass, so the tone gets progressively darker with each pass through the line. Parameter `stage_alpha` controls this: higher = darker.
2. **Clock jitter** — the BBD clock has slight random timing variation, adding a subtle pitch wobble and analog warmth.
3. **Sample-and-hold grain** — between clock edges, the output is held at the last value, adding the characteristic BBD "grain".
4. **Pre-emphasis** — a HF boost in the feedback loop compensates the BBD treble droop, letting the high partials ring.

**Default Parameters:**

```python
BBD_GLASS_DEFAULTS = {
    "decay": 0.99,           # Feedback gain ~0.9985 → sustained ring
    "tone": 0.50,            # Output cutoff ~6 kHz
    "excite": "impulse",     # Clean impulse attack
    "stages": 1024,          # BBD stage count
    "stage_alpha": 0.06,     # Low charge-transfer loss = cleaner tone
    "clock_jitter": 0.002,   # Minimal clock jitter for stable pitch
    "pre_emphasis": 0.0,     # No HF compensation — natural BBD charge loss
}
```

## Production

| Parameter | Value |
|---|---|
| REVERB_TAIL | 2.5 s |
| EQ_BODY | 500 Hz, -2.0 dB (cut low-mid mud) |
| EQ_PRESENCE | 3200 Hz, +2.8 dB (glass shimmer) |
| EQ_AIR | 8000 Hz, +1.5 dB (BBD clock grain air) |
| PAN | 0.0 (centre) |

## Quirks

- **Monophonic resonator:** The BBDResonatorVoice is a single-voice resonator. For polyphonic usage, multiple voices must be instantiated (handled by the composition engine).
- **Pitch tracking:** Frequency is converted to the nearest MIDI pitch. The BBD resonator rings at the exact clock-derived frequency — pitch accuracy is within ±6 cents across the full range.
- **Velocity sensitivity:** Velocity maps to amplitude via `(vel/127)^1.5`. The excite type does not change with velocity (a real BBD circuit would); articulation selection controls the excite character.
- **Charge-transfer darkening:** As pitch rises, the clock rate increases, so the BBD stages see more charge-transfer events per second, slightly darkening the tone at the high end — an authentic BBD behaviour.
- **No GM patch:** Program 98 has no FluidSynth preset. Audio comes exclusively from `render_note()`.
