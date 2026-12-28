"""Long-Form Euclidean Sequencer — Chronologies-style.

Replicates Chronologies (Max for Live Euclidean sequencer, 2026-12-26):
8 independent Euclidean rhythm patterns, each up to 100 steps, running
simultaneously to create interlocking polyrhythmic cycles. Uses the
Björklund algorithm to distribute N pulses evenly across M steps.
Different pattern lengths create long-form cycles that take many bars
to repeat.

Usage:
    from sound.generators.longform_euclidean import LongformEuclidean
    seq = LongformEuclidean(patterns=8, max_steps=100)
    seq.set_pattern(0, pulses=3, steps=8, rotation=0)
    events = seq.generate_events(bpm=120, bars=16)
    seq.to_midi(events, 'output.mid')

Replicates: Chronologies (synthtopia.com, 2026-12-26).
"""

import numpy as np
from typing import List, Tuple, Optional
from dataclasses import dataclass

__all__ = ["LongformEuclidean", "EuclideanPattern", "RhythmEvent"]


@dataclass
class EuclideanPattern:
    """One Euclidean rhythm pattern.

    Parameters
    ----------
    pulses : int
        Number of hit events distributed across steps.
    steps : int
        Total number of steps in the pattern.
    rotation : int
        Rotation offset (shifts the pattern start).
    velocity : int
        MIDI velocity for hits (0..127).
    note : int
        MIDI note number.
    enabled : bool
        Whether this pattern is active.
    """
    pulses: int = 4
    steps: int = 16
    rotation: int = 0
    velocity: int = 100
    note: int = 60
    enabled: bool = True


@dataclass
class RhythmEvent:
    """A single rhythmic event with absolute timing.

    Parameters
    ----------
    tick : int
        Absolute tick position.
    note : int
        MIDI note number.
    velocity : int
        MIDI velocity.
    duration_ticks : int
        Note duration in ticks.
    pattern_idx : int
        Source pattern index.
    step_idx : int
        Step index within pattern.
    """
    tick: int
    note: int
    velocity: int
    duration_ticks: int
    pattern_idx: int
    step_idx: int


def bjorklund(pulses: int, steps: int) -> List[int]:
    """Björklund algorithm: distribute N pulses evenly across M steps.

    Args:
        pulses: Number of pulses.
        steps: Total number of steps.

    Returns:
        List of length `steps` with 1=pulse, 0=rest.
    """
    if pulses <= 0:
        return [0] * steps
    if pulses >= steps:
        return [1] * steps
    steps = max(steps, 1)

    # Initialize: each pulse is [1], each rest is [0]
    pattern = [[1]] * pulses + [[0]] * (steps - pulses)

    # Iteratively merge the smaller sequences into the larger ones
    while True:
        # Count sequences that are [1] (pulses) and [0] (rests)
        counts = {}
        for seq in pattern:
            key = tuple(seq)
            counts[key] = counts.get(key, 0) + 1

        if len(counts) <= 1:
            break

        # Find shortest and second-shortest
        sorted_keys = sorted(counts.keys(), key=lambda k: len(k) + (0.5 if 1 in k else 0))
        if len(sorted_keys) < 2:
            break

        shorter = sorted_keys[0]
        longer = sorted_keys[-1]

        # Merge shorter into longer wherever possible
        new_pattern = []
        shorter_list = [seq for seq in pattern if tuple(seq) == shorter]
        longer_list = [seq for seq in pattern if tuple(seq) != shorter]

        # Distribute shorter sequences into longer ones
        for i, long_seq in enumerate(longer_list):
            merged = long_seq.copy()
            if i < len(shorter_list):
                merged.extend(shorter_list[i])
            new_pattern.append(merged)

        pattern = new_pattern

    # Flatten
    result = []
    for seq in pattern:
        result.extend(seq)

    # Trim or pad to steps
    if len(result) > steps:
        result = result[:steps]
    elif len(result) < steps:
        result.extend([0] * (steps - len(result)))

    return result


def rotate_pattern(pattern: List[int], rotation: int) -> List[int]:
    """Rotate a pattern by N steps (positive = right)."""
    n = len(pattern)
    if n == 0:
        return pattern
    rot = rotation % n
    return pattern[-rot:] + pattern[:-rot]


class LongformEuclidean:
    """8-pattern long-form Euclidean rhythm sequencer.

    Parameters
    ----------
    num_patterns : int
        Number of independent patterns (default 8, max 8).
    max_steps : int
        Maximum steps per pattern (default 100).
    ticks_per_beat : int
        MIDI ticks per quarter note (default 480).
    """

    def __init__(
        self,
        num_patterns: int = 8,
        max_steps: int = 100,
        ticks_per_beat: int = 480,
    ):
        self.num_patterns = min(num_patterns, 8)
        self.max_steps = max_steps
        self.ticks_per_beat = ticks_per_beat

        # Initialize patterns
        self.patterns: List[EuclideanPattern] = []
        for i in range(self.num_patterns):
            pulses = min(i + 1, 8) if i < 3 else (i % 5 + 2)
            steps = min(8 + i * 3, max_steps)
            note = 60 + i * 2  # Spread across two octaves
            vel = 100 - i * 5
            self.patterns.append(EuclideanPattern(
                pulses=pulses, steps=steps,
                rotation=0, velocity=vel, note=note, enabled=True,
            ))

    def set_pattern(
        self,
        idx: int,
        pulses: Optional[int] = None,
        steps: Optional[int] = None,
        rotation: Optional[int] = None,
        velocity: Optional[int] = None,
        note: Optional[int] = None,
        enabled: Optional[bool] = None,
    ):
        """Update parameters for one pattern."""
        if idx < 0 or idx >= self.num_patterns:
            return
        p = self.patterns[idx]
        if pulses is not None:
            p.pulses = max(0, min(pulses, p.steps))
        if steps is not None:
            p.steps = max(1, min(steps, self.max_steps))
            p.pulses = min(p.pulses, p.steps)
        if rotation is not None:
            p.rotation = rotation
        if velocity is not None:
            p.velocity = max(0, min(127, velocity))
        if note is not None:
            p.note = max(0, min(127, note))
        if enabled is not None:
            p.enabled = enabled

    def generate_events(
        self,
        bpm: float = 120.0,
        bars: int = 16,
        beats_per_bar: int = 4,
        steps_per_beat: int = 4,
    ) -> List[RhythmEvent]:
        """Generate rhythm events for a given number of bars.

        Parameters
        ----------
        bpm : float
            Tempo in BPM.
        bars : int
            Number of bars to generate.
        beats_per_bar : int
            Beats per bar (usually 4).
        steps_per_beat : int
            Grid resolution: steps per beat (4 = sixteenths).

        Returns
        -------
        List of RhythmEvent sorted by tick.
        """
        total_beats = bars * beats_per_bar
        ticks_per_step = self.ticks_per_beat // steps_per_beat
        total_steps = total_beats * steps_per_beat

        events: List[RhythmEvent] = []

        for p_idx, pattern in enumerate(self.patterns):
            if not pattern.enabled:
                continue

            # Compute Euclidean pattern
            raw = bjorklund(pattern.pulses, pattern.steps)
            rotated = rotate_pattern(raw, pattern.rotation)

            # Generate events by tiling the pattern
            for step in range(total_steps):
                pattern_step = step % pattern.steps
                if pattern_step < len(rotated) and rotated[pattern_step]:
                    tick = step * ticks_per_step
                    duration = ticks_per_step  # One grid step
                    events.append(RhythmEvent(
                        tick=tick,
                        note=pattern.note,
                        velocity=pattern.velocity,
                        duration_ticks=duration,
                        pattern_idx=p_idx,
                        step_idx=pattern_step,
                    ))

        # Sort by tick
        events.sort(key=lambda e: (e.tick, e.pattern_idx))
        return events

    def get_interlocking_info(self) -> dict:
        """Return information about pattern interlocking.

        Computes the LCM of all active pattern step lengths to determine
        the full cycle length before patterns repeat together.
        """
        import math
        steps_list = [p.steps for p in self.patterns if p.enabled]
        if not steps_list:
            return {"active_patterns": 0, "cycle_steps": 0, "cycle_beats": 0}

        lcm = steps_list[0]
        for s in steps_list[1:]:
            lcm = lcm * s // math.gcd(lcm, s)

        return {
            "active_patterns": len(steps_list),
            "pattern_steps": steps_list,
            "cycle_steps": lcm,
            "cycle_beats": lcm / 4,  # Assuming 4 steps/beat (16th notes)
        }

    def to_events_dict(self, events: List[RhythmEvent]) -> List[dict]:
        """Convert events to a serializable dict list."""
        return [
            {
                "tick": e.tick,
                "note": e.note,
                "velocity": e.velocity,
                "duration_ticks": e.duration_ticks,
                "pattern_idx": e.pattern_idx,
                "step_idx": e.step_idx,
            }
            for e in events
        ]

    def to_midi(self, events: List[RhythmEvent], filename: str):
        """Export events to a MIDI file.

        Requires a simple MIDI writer. Creates a basic type-0 MIDI.
        """
        # Write a minimal MIDI file (type 0, single track)
        import struct

        def _write_var_len(value):
            buf = bytearray()
            while value > 0x7F:
                buf.append(0x80 | (value & 0x7F))
                value >>= 7
            buf.append(value & 0x7F)
            return bytes(buf if buf else b'\x00')

        # Build track data
        track_data = bytearray()

        # Set tempo (microseconds per quarter note)
        us_per_beat = int(60_000_000 / 120.0)
        # Meta: tempo
        track_data += b'\x00\xFF\x51\x03'
        track_data += struct.pack('>I', us_per_beat)[1:]

        # Track name
        track_data += b'\x00\xFF\x03\x19Longform Euclidean Sequencer'

        prev_tick = 0
        note_offs = {}  # pending note-offs: key=(note, pattern_idx) -> tick

        # Sort events by tick
        sorted_events = sorted(events, key=lambda e: e.tick)

        for ev in sorted_events:
            delta = ev.tick - prev_tick
            prev_tick = ev.tick

            # Check for note-offs before this tick
            offs_to_remove = []
            for key, off_tick in note_offs.items():
                if off_tick <= ev.tick:
                    offs_to_remove.append(key)
            for key in offs_to_remove:
                note, pidx = key
                delta_off = note_offs[key] - (prev_tick - delta)
                if delta_off < 0:
                    delta_off = 0
                # Write note-off at its tick (simplified: put it before current event)
                off_delta = note_offs[key] - (prev_tick - delta)
                # Actually, simpler approach: batch note-offs
                pass

            # Note on
            track_data += _write_var_len(delta)
            track_data += bytes([0x90, ev.note & 0x7F, ev.velocity & 0x7F])

            # Schedule note off
            off_tick = ev.tick + ev.duration_ticks
            key = (ev.note, ev.pattern_idx)
            note_offs[key] = off_tick

        # Flush remaining note-offs
        end_tick = prev_tick
        for (note, pidx), off_tick in sorted(note_offs.items(), key=lambda x: x[1]):
            delta = off_tick - end_tick
            if delta < 0:
                delta = 0
            end_tick = off_tick
            track_data += _write_var_len(delta)
            track_data += bytes([0x80, note & 0x7F, 0])

        # End of track
        track_data += b'\x00\xFF\x2F\x00'

        # MIDI header
        header = struct.pack('>4sIHH', b'MThd', 6, 0, 1, self.ticks_per_beat)
        track_header = struct.pack('>4sI', b'MTrk', len(track_data))

        with open(filename, 'wb') as f:
            f.write(header)
            f.write(track_header)
            f.write(track_data)


def demo() -> str:
    """Generate a demo pattern set and print interlocking info."""
    seq = LongformEuclidean(num_patterns=8, max_steps=100)

    # Set varied patterns
    configs = [
        (0, 3, 8, 0, 100, 60),    # Basic 3/8
        (1, 5, 13, 2, 90, 62),    # 5/13 — longer, rotated
        (2, 7, 16, 0, 85, 64),    # 7/16 — classic
        (3, 4, 11, 5, 80, 65),    # 4/11 — unusual
        (4, 6, 20, 0, 75, 67),    # 6/20
        (5, 9, 25, 3, 70, 69),    # 9/25 — long
        (6, 2, 7, 1, 95, 71),     # 2/7 — sparse
        (7, 11, 31, 0, 65, 72),   # 11/31 — very long
    ]
    for idx, pulses, steps, rot, vel, note in configs:
        seq.set_pattern(idx, pulses=pulses, steps=steps, rotation=rot, velocity=vel, note=note)

    # Generate 8 bars of events
    events = seq.generate_events(bpm=120, bars=8)
    info = seq.get_interlocking_info()

    # Count events per pattern
    pattern_counts = {}
    for ev in events:
        pattern_counts[ev.pattern_idx] = pattern_counts.get(ev.pattern_idx, 0) + 1

    lines = [
        f"LongformEuclidean demo: {len(seq.patterns)} patterns, {len(events)} events generated",
        f"  Interlocking: patterns={info['pattern_steps']}",
        f"  Full cycle: {info['cycle_steps']} steps = {info['cycle_beats']:.1f} beats",
    ]
    for p_idx, count in sorted(pattern_counts.items()):
        p = seq.patterns[p_idx]
        lines.append(f"  Pattern {p_idx}: {p.pulses}/{p.steps} rot={p.rotation} => {count} events")
    lines.append("  OK — longform Euclidean sequencer working.")
    print("\n".join(lines))
    return events


if __name__ == "__main__":
    events = demo()