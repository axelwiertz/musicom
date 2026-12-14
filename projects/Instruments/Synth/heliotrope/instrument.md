---
type: instrument
family: Synth
name: Heliotrope
midi_program: 97
gms: "Heliotrope"
range_min: 48
range_max: 96
solo_range: "60–84"
role: accent, melody, ornament, texture, fx
synthesis: mass_spring
---

# Heliotrope — Coupled Mass-Spring Resonator

## MIDI / GM

| Field | Value |
|---|---|
| Program | 97 (stand-in — free FX slot; real audio = mass_spring engine) |
| GM Name | Heliotrope |
| Stem label | `Heliotrope` |
| Range | C3 (48) – C7 (96) |
| Sweet spot | C4 (60) – C6 (84) |
| Solo range | C4 (60) – C6 (84) |

The GM program 97 is a stand-in number used only for MIDI export compatibility.
The actual audio is synthesized entirely by the MassSpringSystem engine —
there is no GM SoundFont patch for a coupled-resonator percussion instrument.

## Range

The Heliotrope is a 4-octave pitched instrument from C3 (48, ~131 Hz) to C7
(96, ~2093 Hz). The sweet spot C4–C6 is where the coupled-resonator warble
is most audible and musically useful. Below C3 the coupled modes merge into
a single low thump; above C7 the energy transfer between masses is too fast
to produce the characteristic beating.

| Zone | MIDI | Hz | Character |
|---|---|---|---|
| Low | 48–60 | 131–262 | Deep chime, slow warble |
| Mid | 60–79 | 262–698 | Full coupled resonance, optimal beating |
| High | 79–96 | 698–2093 | Bright ping, fast decay |

## Articulations

| Name | damping | coupling | coupling_ratio | Effect |
|---|---|---|---|---|
| `strike` | 0.003 | 0.7 | 1.03 | Default: balanced chime with two-mode warble |
| `warble` | 0.002 | 0.9 | 1.05 | Tight coupling, slow decay → pronounced beating |
| `ping` | 0.005 | 0.5 | 1.01 | Loose coupling, fast decay → clean percussive ping |
| `muffled` | 0.015 | 0.6 | 1.02 | Heavy damping → deadened chime |

## Synthesis

**Engine**: `MassSpringSystem` (3D mass-spring physical modelling)

**Architecture**: Two free masses coupled by springs in a chain:
`anchor → spring1 → mass1 → spring2 → mass2`

- **mass1** (primary): connected to the fixed anchor by spring k1. This is the
  main resonant body.
- **mass2** (coupled): connected only to mass1 by spring k2. Energy flows
  between mass1 and mass2, creating two normal modes at different frequencies.

The primary spring stiffness k1 is analytically computed so that the *lower*
normal mode of the coupled system matches the desired MIDI pitch. The coupling
spring k2 determines the frequency split and energy exchange rate.

**Physics**:
- Normal mode 1 (lower): both masses move in-phase → ~f0
- Normal mode 2 (upper): masses move out-of-phase → f0 × √(1 + 2k2/k1)
- Energy beats at rate Δf = f_upper - f_lower

**Default parameters**:
```python
HELIOTROPE_DEFAULTS = {
    "damping": 0.003,       # Spring damping (higher = faster decay)
    "coupling": 0.7,        # Coupling stiffness fraction (0–1)
    "coupling_ratio": 1.03, # Extra detuning factor
    "mass": 1.0,            # Body mass
    "excitation_strength": 1.0,  # Strike impulse
}
```

## Production

| Parameter | Value | Notes |
|---|---|---|
| REVERB_TAIL | 2.0 s | Medium room — lets the warble breathe |
| EQ_BODY | 400 Hz, −2.0 dB | Cut low-mid boxiness from coupled modes |
| EQ_PRESENCE | 3.2 kHz, +2.5 dB | Boost metallic chime presence |
| EQ_AIR | 9 kHz, +1.5 dB | Air shelf for shimmer |
| PAN | 0.0 | Centre (stereo spread in context) |

## Writing Quirks

1. **Inharmonic**: the Heliotrope is NOT a harmonic instrument — its partials
   are non-integer multiples of the fundamental. Write single-note lines and
   sparse intervals (octaves, fifths); avoid dense chords (the coupled modes
   clash).
2. **Monophonic**: the mass-spring system renders one note at a time.
   Arpeggios and single-note lines are idiomatic.
3. **Articulation IS the performance**: the `warble` articulation gives a
   slow-beating, almost vocal quality; `ping` gives a clean metallic chime.
4. **Attack transient**: the strike is instantaneous (impulse excitation).
   There is no slow attack — the sound blooms immediately.
5. **No unison doubling** with another melodic patch on the same pitches
   (comb-filter rule).