# Method 153: Fibonacci-Golden Section Composition (FGSC)

**Layer**: concrete | **Paradigm**: Rules-Based

## Extended Write-up

### Mathematical Foundation

The golden ratio φ = (1+√5)/2 ≈ 1.6180339887 is the unique positive root of x² − x − 1 = 0, with the property φ² = φ + 1 and continued fraction [1; 1, 1, 1, …] — the slowest-converging continued fraction, making φ the "most irrational" number. This irrationality ensures that golden-section divisions of a musical duration never align with simple beat subdivisions (except at the exact point), giving natural asymmetry.

The Fibonacci sequence F_n is defined by:
- F_0 = 0, F_1 = 1
- F_{n+2} = F_{n+1} + F_n

Binet closed form: F_n = (φⁿ − ψⁿ)/√5, where ψ = −1/φ = (1−√5)/2 ≈ −0.618

The Lucas sequence L_n is the companion:
- L_0 = 2, L_1 = 1
- L_{n+2} = L_{n+1} + L_n
- L_n = φⁿ + ψⁿ

### Python Implementation Sketch

```python
"""
fibonacci_golden.py — Fibonacci-Golden Section Composition (FGSC)
Layer: concrete → feeds UnitMatrix cells with pitch, rhythm, form, texture.

Usage:
    from generators.fibonacci_golden import fgsc_compose
    umc = fgsc_compose(voices=5, sections=[8, 13, 21, 13, 8], key=60, bpm=120)
    ok, msg = umc.validate()
    umc.to_midi('fgsc_demo.mid')
"""

from structures import MusicUnit, MusicEvent, UnitMatrix, MidiInstrument
from workflows.unitmatrix_composer import UnitMatrixComposer, create_note_unit
import math
from typing import List, Tuple, Optional

# ── sequence generators ───────────────────────────────────────────────

def fibonacci(n: int) -> List[int]:
    """Return first n Fibonacci numbers (F₁..Fₙ)."""
    seq = [1, 1]
    while len(seq) < n:
        seq.append(seq[-1] + seq[-2])
    return seq[:n]

def lucas(n: int) -> List[int]:
    """Return first n Lucas numbers (L₁..Lₙ)."""
    seq = [1, 3]
    while len(seq) < n:
        seq.append(seq[-1] + seq[-2])
    return seq[:n]

def golden_section(total: float) -> Tuple[float, float]:
    """Return (GS_climax, GS_complement) for a given total duration."""
    phi = (1 + math.sqrt(5)) / 2
    return (total / phi, total / phi**2)

# ── Schillinger pitch mapping ─────────────────────────────────────────

def schillinger_pitch(seed: int, steps: int, direction: int = 1) -> List[int]:
    """
    Generate pitch trajectory using Schillinger's alternating Fibonacci-
    semitone mapping.
    
    Args:
        seed: starting MIDI pitch class (0–11, or absolute 0–127)
        steps: number of events to generate
        direction: +1 for ascending first, −1 for descending first
    
    Returns:
        List of MIDI pitches (absolute, octave-preserving)
    """
    fibs = fibonacci(steps)
    pitches = [seed]
    octave = (seed // 12) * 12
    base = seed % 12
    for k in range(steps - 1):
        interval = fibs[k] % 12  # reduce to pitch-class distance
        step_dir = direction * (-1) ** k  # alternate each step
        base = (base + step_dir * interval) % 12
        # maintain the original octave; allow octave wrap at user's discrection
        pitch = base + octave
        # resolve octave: if the pitch jumped too far from the seed, nudge
        pitches.append(pitch)
        octave = (pitch // 12) * 12
        base = pitch % 12
    return pitches

# ── Fibonacci density envelope ────────────────────────────────────────

def fib_density_envelope(seq_len: int, max_voices: int) -> List[int]:
    """
    Generate texture density over `seq_len` sections.
    Density follows a φ-proportional arc: rise to GS point, then fall.
    """
    fibs = fibonacci(seq_len)
    phi = (1 + math.sqrt(5)) / 2
    gs_idx = int(seq_len / phi)  # golden-section index
    densities = []
    for i in range(seq_len):
        if i <= gs_idx:
            # rising: map to 1..max_voices
            frac = i / gs_idx if gs_idx > 0 else 1.0
            densities.append(max(1, int(frac * max_voices)))
        else:
            # falling: mirror the rise
            mirrored = seq_len - 1 - i
            frac = mirrored / gs_idx if gs_idx > 0 else 1.0
            densities.append(max(1, int(frac * max_voices)))
    # ensure max is exactly max_voices at GS point
    densities[gs_idx] = max_voices
    return densities

# ── Main composer function ────────────────────────────────────────────

def fgsc_compose(
    voices: int = 5,
    section_lengths: List[int] = None,
    key: int = 60,
    bpm: int = 120,
    ticks_per_beat: int = 480,
    beats_per_bar: int = 4,
    use_lucas: bool = False,
) -> UnitMatrixComposer:
    """
    Compose a piece using Fibonacci-Golden Section Composition.
    
    Args:
        voices: number of voices (M used directly; section density still GS-controlled)
        section_lengths: list of section lengths in bars (Fibonacci/Lucas numbers)
        key: tonic MIDI pitch
        bpm: beats per minute
        ticks_per_beat: resolution
        beats_per_bar: meter (e.g. 4 for 4/4)
        use_lucas: if True, use Lucas numbers instead of Fibonacci for lengths
    
    Returns:
        UnitMatrixComposer with filled cells (call .validate() before export)
    """
    if section_lengths is None:
        section_lengths = [8, 13, 21, 13, 8]  # A-B-A' golden form
    
    bar_ticks = ticks_per_beat * beats_per_bar
    phi = (1 + math.sqrt(5)) / 2
    
    # total duration in bars
    total_bars = sum(section_lengths)
    gs_climax_bar = total_bars / phi  # GS climax at ~61.8%
    
    # Build composer shell, voices, sections
    num_sections = len(section_lengths)
    composer = UnitMatrixComposer(bpm=bpm, ticks_per_beat=ticks_per_beat,
                                  beats_per_bar=beats_per_bar)
    composer.create_matrix(num_voices=voices, num_sections=num_sections)
    
    # Add voice labels (will use generic names)
    voice_names = []
    for v in range(voices):
        name = f"Voice_{v+1}"
        voice_names.append(name)
        composer.add_voice(name, program=MidiInstrument.PIANO if v == 0 
                           else MidiInstrument.VIBRAPHONE if v < 3
                           else MidiInstrument.PIZZICATO_STRINGS if v < 5
                           else MidiInstrument.STRING_ENSEMBLE_2,
                           channel=v)
    
    # Add sections with Fibonacci/Lucas lengths
    seq_source = lucas if use_lucas else fibonacci
    for s, bars in enumerate(section_lengths):
        section_name = f"S{s+1}"
        composer.add_section(section_name, bars=bars)
    
    # Density envelope
    densities = fib_density_envelope(len(section_lengths), voices)
    
    # Fill each voice-section cell with Schillinger-generated events
    for v in range(voices):
        seed = key + v * 7  # spread voices by perfect fifths
        for s in range(num_sections):
            bars = section_lengths[s]
            section_len_ticks = bars * bar_ticks
            steps = max(1, bars * densities[s])  # total notes in this cell
            
            # Generate pitch trajectory
            pitches = schillinger_pitch(seed, steps, direction=1 if v % 2 == 0 else -1)
            
            # Generate Fibonacci durations
            dur_seq = fibonacci(steps)
            total_ticks = 0
            events = []
            for k in range(steps):
                dur_ticks = max(60, dur_seq[k % len(dur_seq)] * 120)  # scale to ms
                if total_ticks + dur_ticks > section_len_ticks:
                    dur_ticks = section_len_ticks - total_ticks
                if dur_ticks <= 0:
                    break
                vel = min(127, 60 + k * 5)  # Fibonacci ramp
                events.append(MusicEvent(
                    pitch=pitches[k],
                    velocity=vel,
                    start_tick=total_ticks,
                    end_tick=total_ticks + dur_ticks
                ))
                total_ticks += dur_ticks
            
            # Pack into MusicUnit
            if total_ticks < section_len_ticks and events:
                events[-1]._replace(end_tick=section_len_ticks)  # pad last event
            
            unit = MusicUnit(events)
            # Use the composer's API to set the cell
            composer._matrix._set_cell(v, s, unit)  # internal workaround
    
    return composer


# ── Quick test block ──────────────────────────────────────────────────

if __name__ == "__main__":
    composer = fgsc_compose(voices=5, section_lengths=[8, 13, 21, 13, 8],
                            key=60, bpm=120)
    ok, msg = composer.validate()
    print(f"Validate: {ok} — {msg}")
    if ok:
        composer.to_midi("/tmp/fgsc_demo.mid")
        import os
        size = os.path.getsize("/tmp/fgsc_demo.mid")
        print(f"MIDI written: {size} bytes (expected >40, got {size})")
        assert size > 40, "Empty file"
```

### References

1. Lendvai, E. (1971). *Béla Bartók: An Analysis of His Music.* London: Kahn and Averill.
2. Howat, R. (1983). *Debussy in Proportion: A Musical Analysis.* Cambridge: Cambridge University Press.
3. Howat, R. (1983). "Bartók, Lendvai and the Principles of Proportional Analysis." *Music Analysis* 2(1), 69–95.
4. Schillinger, J. (1941). *The Schillinger System of Musical Composition.* New York: Carl Fischer.
5. Schillinger, J. (1948). *The Mathematical Basis of the Arts.* New York: Philosophical Library.
6. Kramer, J. (1973). "The Fibonacci Series in Twentieth-Century Music." *Journal of Music Theory* 17(1), 110–148.
7. Livio, M. (2002). *The Golden Ratio: The Story of Phi, the World's Most Astonishing Number.* New York: Broadway Books.
8. Bachmann, T. (1979). "Music Through Fibonaccian Numbers and The Golden Mean." *The Fibonacci Quarterly* 17.
9. Griffiths, P. (1994). "Numbers in music." In *Grove Music Online.*
10. Somfai, L. (1996). *Béla Bartók: Composition, Concepts and Autograph Scores.* Berkeley: University of California Press.

### DB Context
- **Next free ID**: 154
- **Line count delta**: 33534 → 33616 (+82)
- **Distinct from**: 069 CWCC (Sturmian words use φ only for word balance), 076 PTM-ASC (Thue-Morse substitution), 152 WNBSC (Beatty φ/φ² for onset indexing), 049 IFSMG (contraction-maps, not proportion)