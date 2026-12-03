"""
Orchid Chord Engine — Telepathic Instruments Orchid V-style chord generator.

Maps single-note or two-finger MIDI input to complex chords with configurable
types, extensions, inversions, key modes, and performance articulations.

Chord types: Major, Minor, Suspended, Diminished
Extensions: 6, m7, M7, 9
Voicing: independent Chord and Bass inversion dials (step through inversions)
Key Mode: locks to any of 12 major/minor keys
Performance modes: Strum, Slop, Harp, Arpeggiate, Pattern

Reference: Telepathic Instruments Orchid V (MusicTech 2026-12-01,
           synthtopia.com, soundonsound.com)
"""

from __future__ import annotations
import random
from typing import List, Optional, Tuple

# --- Interval maps (semitones from root) -----------------------------------

CHORD_TYPES: dict[str, tuple[int, ...]] = {
    "major":       (0, 4, 7),
    "minor":       (0, 3, 7),
    "suspended":   (0, 5, 7),      # sus4
    "diminished":  (0, 3, 6),
}

EXTENSION_INTERVALS: dict[str, tuple[int, ...]] = {
    "none": (),
    "6":     (9,),                  # major 6th
    "m7":    (10,),                 # minor 7th
    "M7":    (11,),                 # major 7th
    "9":     (2, 14),               # 9th (2 above root, 14 above root+octave)
}

# 12 major and minor key pitch-class sets (0 = C)
KEY_PITCHES: dict[str, tuple[int, ...]] = {
    "C_major":   (0, 2, 4, 5, 7, 9, 11),
    "C_minor":   (0, 2, 3, 5, 7, 8, 10),
    "C#_major":  (1, 3, 5, 6, 8, 10, 0),
    "C#_minor":  (1, 3, 4, 6, 8, 9, 11),
    "D_major":   (2, 4, 6, 7, 9, 11, 1),
    "D_minor":   (2, 4, 5, 7, 9, 10, 0),
    "D#_major":  (3, 5, 7, 8, 10, 0, 2),
    "D#_minor":  (3, 5, 6, 8, 10, 11, 1),
    "E_major":   (4, 6, 8, 9, 11, 1, 3),
    "E_minor":   (4, 6, 7, 9, 11, 0, 2),
    "F_major":   (5, 7, 9, 10, 0, 2, 4),
    "F_minor":   (5, 7, 8, 10, 0, 1, 3),
    "F#_major":  (6, 8, 10, 11, 1, 3, 5),
    "F#_minor":  (6, 8, 9, 11, 1, 2, 4),
    "G_major":   (7, 9, 11, 0, 2, 4, 6),
    "G_minor":   (7, 9, 10, 0, 2, 3, 5),
    "G#_major":  (8, 10, 0, 1, 3, 5, 7),
    "G#_minor":  (8, 10, 11, 1, 3, 4, 6),
    "A_major":   (9, 11, 1, 2, 4, 6, 8),
    "A_minor":   (9, 11, 0, 2, 4, 5, 7),
    "A#_major":  (10, 0, 2, 3, 5, 7, 9),
    "A#_minor":  (10, 0, 1, 3, 5, 6, 8),
    "B_major":   (11, 1, 3, 4, 6, 8, 10),
    "B_minor":   (11, 1, 2, 4, 6, 7, 9),
}

KEY_NAMES = sorted(KEY_PITCHES.keys())

# --- Chord Voicing Engine ---------------------------------------------------

def _voicing_from_root(root: int, chord_type: str, extension: str,
                       chord_inversion: int = 0, bass_inversion: int = 0,
                       key_mode: Optional[str] = None) -> List[int]:
    """Build a chord pitch list from root, type, extension, and inversions.

    Parameters
    ----------
    root : int
        Root MIDI note number (0-127).
    chord_type : str
        One of CHORD_TYPES keys.
    extension : str
        One of EXTENSION_INTERVALS keys.
    chord_inversion : int
        How many notes to move from bottom to top (0 = root position).
    bass_inversion : int
        Which note in the chord gets placed at the bottom (independent
        of chord voicing).
    key_mode : str or None
        Key name from KEY_NAMES, or None for chromatic.

    Returns
    -------
    List[int]
        MIDI note numbers for the chord.
    """
    # Build raw pitch set
    intervals = list(CHORD_TYPES[chord_type])
    ext_ints = EXTENSION_INTERVALS.get(extension, ())
    intervals = sorted(set(intervals) | set(ext_ints))

    # Apply key mode: snap each interval to nearest key pitch
    if key_mode and key_mode in KEY_PITCHES:
        key_set = set(KEY_PITCHES[key_mode])
        snapped = []
        for i in intervals:
            pc = (root + i) % 12
            if pc in key_set:
                snapped.append(i)
            else:
                # Find nearest key pitch
                best = min(key_set, key=lambda k: min(abs(k - pc), 12 - abs(k - pc)))
                diff = (best - pc) % 12
                if diff > 6:
                    diff -= 12
                snapped.append(i + diff)
        intervals = sorted(set(snapped))

    # Generate pitches in root position, spanning ~1 octave
    pitches = [root + i for i in intervals]
    # Ensure all within an octave range by adjusting upper notes down
    base = pitches[0]
    normalized = [base]
    for p in pitches[1:]:
        while p - normalized[-1] > 12:
            p -= 12
        while p <= normalized[-1]:
            p += 12
        normalized.append(p)
    pitches = normalized

    # Chord inversion: rotate
    n = len(pitches)
    if n > 1:
        ci = chord_inversion % n
        pitches = pitches[ci:] + [p + 12 for p in pitches[:ci]]

    # Bass inversion: pick a specific note for the bottom
    if n > 1 and bass_inversion != 0:
        bi = bass_inversion % n
        bass_note = pitches[bi]
        if bass_note < pitches[0]:
            bass_note += 12
        # Move bass to bottom octave
        while bass_note >= pitches[1]:
            bass_note -= 12
        pitches = [bass_note] + [p for p in pitches if p != bass_note]

    return pitches


def generate_chord(root: int, chord_type: str = "major",
                   extension: str = "none",
                   chord_inversion: int = 0,
                   bass_inversion: int = 0,
                   key_mode: Optional[str] = None) -> List[int]:
    """Generate a chord from a single root note.

    Parameters
    ----------
    root : int
        MIDI note number for the root.
    chord_type : str
        'major', 'minor', 'suspended', or 'diminished'.
    extension : str
        'none', '6', 'm7', 'M7', or '9'.
    chord_inversion : int
        Voicing inversion index.
    bass_inversion : int
        Separate bass-note selection.
    key_mode : str or None
        Key name (e.g. 'C_major') to snap to, or None.

    Returns
    -------
    List[int]
        MIDI notes for the chord.
    """
    return _voicing_from_root(root, chord_type, extension,
                              chord_inversion, bass_inversion, key_mode)


def generate_two_finger_chord(note1: int, note2: int,
                              key_mode: Optional[str] = None,
                              chord_inversion: int = 0,
                              bass_inversion: int = 0) -> List[int]:
    """Generate a chord from a two-finger interval on the keyboard.

    The interval between note1 and note2 determines the chord type:
    - minor 3rd  (3 semitones) -> minor triad + extension from context
    - major 3rd  (4 semitones) -> major triad
    - perfect 4th (5 semitones) -> suspended
    - tritone     (6 semitones) -> diminished

    Parameters
    ----------
    note1, note2 : int
        MIDI notes played.
    key_mode : str or None
        Key for pitch snapping.
    chord_inversion, bass_inversion : int
        Voicing parameters.

    Returns
    -------
    List[int]
        Chord notes.
    """
    interval = abs(note2 - note1) % 12
    root = min(note1, note2)

    if interval <= 2 or interval >= 10:
        chord_type = "major"
    elif interval <= 4:
        chord_type = "minor" if interval == 3 else "major"
    elif interval == 5:
        chord_type = "suspended"
    elif interval == 6:
        chord_type = "diminished"
    else:
        chord_type = "major"

    return generate_chord(root, chord_type, "none",
                          chord_inversion, bass_inversion, key_mode)


# --- Performance Modes ------------------------------------------------------

def apply_strum(pitches: List[int], direction: str = "up",
                jitter_ms: float = 20.0, bpm: int = 120) -> List[Tuple[int, int]]:
    """Apply strum timing to chord notes.

    Parameters
    ----------
    pitches : List[int]
        Chord MIDI notes.
    direction : str
        'up' (low->high) or 'down' (high->low).
    jitter_ms : float
        Max delay between successive notes in ms.
    bpm : int
        Beats per minute for tick conversion.

    Returns
    -------
    List[Tuple[int, int]]
        (pitch, delay_ticks) — cumulative delay for each note.
    """
    ticks_per_ms = (bpm * 480) / (60 * 1000)  # at 480 ticks/beat
    n = len(pitches)
    if n <= 1:
        return [(p, 0) for p in pitches]

    delays = [int(i * jitter_ms * ticks_per_ms) for i in range(n)]
    if direction == "down":
        delays = delays[::-1]

    return list(zip(pitches, delays))


def apply_slop(pitches: List[int], amount: float = 0.3,
               seed: int = 0) -> List[Tuple[int, int]]:
    """Apply random timing slop to chord notes (humanisation).

    Parameters
    ----------
    pitches : List[int]
        Chord MIDI notes.
    amount : float
        Slop amount in ticks (0 = none, ~10 = heavy).
    seed : int
        Random seed.

    Returns
    -------
    List[Tuple[int, int]]
        (pitch, delay_ticks).
    """
    rng = random.Random(seed)
    return [(p, int(rng.uniform(-amount, amount))) for p in pitches]


def apply_harp(pitches: List[int], arp_interval_ticks: int = 120) -> List[Tuple[int, int]]:
    """Spread chord notes across a full bar (harp-style rolling chord).

    Parameters
    ----------
    pitches : List[int]
        Chord MIDI notes.
    arp_interval_ticks : int
        Ticks between successive notes.

    Returns
    -------
    List[Tuple[int, int]]
        (pitch, delay_ticks).
    """
    return [(p, i * arp_interval_ticks) for i, p in enumerate(pitches)]


def apply_arpeggiate(pitches: List[int], pattern: str = "up",
                     octaves: int = 1, step_ticks: int = 240) -> List[Tuple[int, int]]:
    """Arpeggiate chord notes across octaves.

    Parameters
    ----------
    pitches : List[int]
        Chord MIDI notes.
    pattern : str
        'up', 'down', 'updown', or 'random'.
    octaves : int
        Number of octaves to span.
    step_ticks : int
        Ticks between each arp note.
    seed : int
        Random seed for 'random' pattern.

    Returns
    -------
    List[Tuple[int, int]]
        (pitch, delay_ticks) sequence.
    """
    if not pitches:
        return []

    sequence = []
    base = pitches[0]  # reference for octave shifting
    for octave in range(octaves):
        seq = list(pitches)
        if pattern == "down":
            seq = seq[::-1]
        elif pattern == "updown":
            seq = seq + seq[-2::-1]
        elif pattern == "random":
            rng = random.Random(octave)
            rng.shuffle(seq)

        for p in seq:
            shifted = p + (octave * 12) if (p + (octave * 12) - base) < 48 else p
            sequence.append(shifted)

    return [(p, i * step_ticks) for i, p in enumerate(sequence)]


# --- Demo -------------------------------------------------------------------

def demo():
    """Demonstrate the Orchid chord engine."""
    print("=== Orchid Chord Engine Demo ===")

    # Basic chord generation
    print("1. Basic chords (root=60, C4):")
    for ct in ["major", "minor", "suspended", "diminished"]:
        ch = generate_chord(60, ct)
        print(f"   {ct:12s}: {ch}")

    print("\n2. With extensions (root=60, major):")
    for ext in ["none", "6", "m7", "M7", "9"]:
        ch = generate_chord(60, "major", ext)
        print(f"   +{ext:4s}: {ch}")

    print("\n3. Inversions (C major, chord_inversion 0-3):")
    for inv in range(4):
        ch = generate_chord(60, "major", "none", chord_inversion=inv)
        print(f"   inv {inv}: {ch}")

    print("\n4. Key mode (C major, E = root 64):")
    for key in ["C_major", "F_major", "A_minor"]:
        ch = generate_chord(64, "major", "M7", key_mode=key)
        print(f"   {key:12s}: {ch}")

    print("\n5. Two-finger input:")
    for pair in [(60, 63), (60, 64), (60, 65), (60, 66)]:
        ch = generate_two_finger_chord(*pair)
        print(f"   notes {pair} -> {ch}")

    print("\n6. Performance mode timing (C major, root=60):")
    ch = generate_chord(60, "major", "M7")
    strummed = apply_strum(ch, "up", 30.0, 120)
    print(f"   strum up:  {[(p, d) for p, d in strummed]}")
    arpeggiated = apply_arpeggiate(ch, "up", 2, 240)
    print(f"   arp up x2: {len(arpeggiated)} notes")
    print(f"   first 6:   {arpeggiated[:6]}")

    # Assert determinism
    a = generate_chord(60, "minor", "m7", key_mode="C_major")
    b = generate_chord(60, "minor", "m7", key_mode="C_major")
    assert a == b, "determinism violation"
    print("\n✅ Determinism check passed")
    print("✅ Demo complete")


if __name__ == "__main__":
    demo()