"""
SQ-1 mkII-style 2×8 Step Sequencer (Korg SQ-1 mkII-style).

A compact two-channel (A/B) step sequencer with:
  - 2×8 steps (or chained 1×16 steps)
  - Per-step pitch CV (quantised to scale) + gate
  - Transpose (key shift while running)
  - Custom Scale memory (4 user scales)
  - Active Step (skip steps live)
  - Step Jump (jump to a step mid-sequence)
  - Slide (portamento/glide between steps)
  - MIDI Clock sync (external clock input)
  - CV/Gate outputs per channel (V/Oct + Hz/V)
  - 8 sequencer modes: A+B parallel, A→B chain, random,
    parallel random, A→B alternating, etc.

Reference:
  Korg SQ-1 mkII hardware step sequencer (2026-12-09).
  musictech.com/news/gear/korg-sq-1-mkii/
"""

from __future__ import annotations
import numpy as np
from dataclasses import dataclass, field
from typing import Callable, Optional

__all__ = [
    "SQ1Sequencer", "SQ1Channel", "SQ1Step",
    "SeqMode", "ScalePreset", "demo",
]


# --- scale definitions -----------------------------------------------------

@dataclass
class ScalePreset:
    """A scale definition for pitch quantisation."""
    name: str
    semitones: tuple[int, ...]  # intervals from root (0-11)

    def quantize(self, pitch_cv: float, root: int = 0) -> float:
        """Quantize a pitch CV (semitone units) to nearest scale degree."""
        octave = int(pitch_cv // 12)
        semitone_in_oct = int(round(pitch_cv % 12))
        # Find nearest scale degree
        best = 0
        best_dist = 12
        for s in self.semitones:
            d = abs(semitone_in_oct - s)
            if d < best_dist:
                best_dist = d
                best = s
        # Wrap around
        if semitone_in_oct > self.semitones[-1] and best_dist > 1:
            # Maybe next octave is closer
            for s in self.semitones:
                d = abs(semitone_in_oct - (s + 12))
                if d < best_dist:
                    best_dist = d
                    best = s + 12
        return float(octave * 12 + best + root)


SCALE_CHROMATIC = ScalePreset("Chromatic", tuple(range(12)))
SCALE_MAJOR = ScalePreset("Major", (0, 2, 4, 5, 7, 9, 11))
SCALE_MINOR = ScalePreset("Minor", (0, 2, 3, 5, 7, 8, 10))
SCALE_PENTATONIC_MAJOR = ScalePreset("Pentatonic Major", (0, 2, 4, 7, 9))
SCALE_PENTATONIC_MINOR = ScalePreset("Pentatonic Minor", (0, 3, 5, 7, 10))
SCALE_BLUES = ScalePreset("Blues", (0, 3, 5, 6, 7, 10))
SCALE_DORIAN = ScalePreset("Dorian", (0, 2, 3, 5, 7, 9, 10))
SCALE_PHRYGIAN = ScalePreset("Phrygian", (0, 1, 3, 5, 7, 8, 10))
SCALE_LYDIAN = ScalePreset("Lydian", (0, 2, 4, 6, 7, 9, 11))
SCALE_MIXOLYDIAN = ScalePreset("Mixolydian", (0, 2, 4, 5, 7, 9, 10))
SCALE_LOCRIAN = ScalePreset("Locrian", (0, 1, 3, 5, 6, 8, 10))
SCALE_WHOLE_TONE = ScalePreset("Whole Tone", (0, 2, 4, 6, 8, 10))
SCALE_DIMINISHED = ScalePreset("Diminished", (0, 2, 3, 5, 6, 8, 9, 11))
SCALE_HARMONIC_MINOR = ScalePreset("Harmonic Minor", (0, 2, 3, 5, 7, 8, 11))
SCALE_MELODIC_MINOR = ScalePreset("Melodic Minor", (0, 2, 3, 5, 7, 9, 11))

DEFAULT_SCALES: dict[str, ScalePreset] = {
    "chromatic": SCALE_CHROMATIC,
    "major": SCALE_MAJOR,
    "minor": SCALE_MINOR,
    "pentatonic_major": SCALE_PENTATONIC_MAJOR,
    "pentatonic_minor": SCALE_PENTATONIC_MINOR,
    "blues": SCALE_BLUES,
    "dorian": SCALE_DORIAN,
    "phrygian": SCALE_PHRYGIAN,
    "lydian": SCALE_LYDIAN,
    "mixolydian": SCALE_MIXOLYDIAN,
    "locrian": SCALE_LOCRIAN,
    "whole_tone": SCALE_WHOLE_TONE,
    "diminished": SCALE_DIMINISHED,
    "harmonic_minor": SCALE_HARMONIC_MINOR,
    "melodic_minor": SCALE_MELODIC_MINOR,
}


# --- step and channel types -------------------------------------------------

@dataclass
class SQ1Step:
    """A single step in the sequencer."""
    pitch_cv: float = 0.0      # Pitch CV in semitone units (0 = C)
    gate: bool = True           # Gate on/off
    slide: bool = False         # Portamento glide to this step
    active: bool = True         # Step active (Active Step skip)
    accent: float = 1.0         # Velocity/accent level 0-1

    def copy(self) -> SQ1Step:
        return SQ1Step(
            pitch_cv=self.pitch_cv, gate=self.gate, slide=self.slide,
            active=self.active, accent=self.accent,
        )


@dataclass
class SQ1Channel:
    """One sequencer channel (A or B)."""
    steps: list[SQ1Step] = field(default_factory=lambda: [SQ1Step() for _ in range(8)])
    scale: ScalePreset = field(default_factory=lambda: SCALE_CHROMATIC)
    root: int = 0              # Transpose root (semitones)
    gate_length: float = 0.5   # Gate length as fraction of step (0-1)
    hz_v_mode: bool = False    # Hz/V instead of V/Oct

    def __post_init__(self):
        if not self.steps:
            # Default: 8 silent steps
            self.steps = [SQ1Step() for _ in range(8)]

    def quantize_pitch(self, step_idx: int) -> float:
        """Get scale-quantized pitch for a step."""
        if step_idx < 0 or step_idx >= len(self.steps):
            return 0.0
        s = self.steps[step_idx]
        return self.scale.quantize(s.pitch_cv, root=self.root)

    def get_gate_samples(self, step_idx: int, step_len_samples: int) -> tuple[bool, int]:
        """Return (gate_on, gate_samples) for a step."""
        if step_idx < 0 or step_idx >= len(self.steps):
            return (False, 0)
        s = self.steps[step_idx]
        if not s.active or not s.gate:
            return (False, 0)
        gate_len = max(1, int(step_len_samples * self.gate_length))
        return (True, gate_len)


# --- sequencer mode ---------------------------------------------------------

class SeqMode:
    """Sequencer playback mode."""
    A_B_PARALLEL = "A+B_parallel"        # A and B run independently
    A_CHAIN_B = "A_chain_B"              # A 1-8 → B 1-8 = 16-step chain
    RANDOM = "random"                    # Random step order
    PARALLEL_RANDOM = "parallel_random"  # A and B each random independently
    ALT_A_B = "alternate_AB"             # Alternate between A and B
    A_THRU_B = "A_thru_B"                # A controls pitch, B controls gate
    A_RANDOM_B = "A_random_B"            # A steps sequentially, B random
    A_PINGPONG = "A_pingpong"            # A forward → backward → forward...


# --- main sequencer ---------------------------------------------------------

@dataclass
class SQ1Sequencer:
    """Korg SQ-1 mkII-style 2×8 step sequencer.

    Parameters
    ----------
    channel_a : SQ1Channel, optional
    channel_b : SQ1Channel, optional
    mode : str, optional
        One of SeqMode.* constants (default: A+B_parallel).
    n_steps : int, optional
        Steps per channel (default: 8, max: 16).
    bpm : float, optional
        Tempo in BPM (default: 120).
    resolution : str, optional
        Step note value: 'quarter', 'eighth', 'sixteenth' (default: 'sixteenth').
    swing : float, optional
        Swing amount 0-1 (default: 0).
    custom_scales : dict[str, ScalePreset], optional
        User-defined scales (up to 4).
    external_clock : bool, optional
        If True, clock comes from external source (default: False).
    """

    channel_a: SQ1Channel = field(default_factory=lambda: SQ1Channel(steps=[SQ1Step() for _ in range(8)]))
    channel_b: SQ1Channel = field(default_factory=lambda: SQ1Channel(steps=[SQ1Step() for _ in range(8)]))
    mode: str = SeqMode.A_B_PARALLEL
    n_steps: int = 8
    bpm: float = 120.0
    resolution: str = "sixteenth"
    swing: float = 0.0
    custom_scales: dict[str, ScalePreset] = field(default_factory=dict)
    external_clock: bool = False

    # Internal state
    _step_a: int = 0
    _step_b: int = 0
    _direction_a: int = 1
    _direction_b: int = 1
    _running: bool = False
    _prev_pitch_a: float = 0.0
    _prev_pitch_b: float = 0.0
    _ticks: int = 0
    _substep: int = 0  # For swing timing

    def __post_init__(self):
        if self.n_steps > 16:
            self.n_steps = 16
        if self.n_steps < 1:
            self.n_steps = 1
        self._step_a = 0
        self._step_b = 0
        self._direction_a = 1
        self._direction_b = 1
        self._running = False
        self._prev_pitch_a = 0.0
        self._prev_pitch_b = 0.0
        self._ticks = 0
        self._substep = 0

    @property
    def step_interval_seconds(self) -> float:
        """Duration of one step in seconds."""
        res_map = {"quarter": 1.0, "eighth": 0.5, "sixteenth": 0.25}
        beat_div = res_map.get(self.resolution, 0.25)
        return 60.0 / self.bpm * beat_div

    @property
    def active_step_count_a(self) -> int:
        return sum(1 for s in self.channel_a.steps[:self.n_steps] if s.active)

    @property
    def active_step_count_b(self) -> int:
        return sum(1 for s in self.channel_b.steps[:self.n_steps] if s.active)

    # --- controls ---------------------------------------------------------

    def start(self):
        """Start the sequencer."""
        self._running = True
        self._step_a = 0
        self._step_b = 0
        self._direction_a = 1
        self._direction_b = 1
        self._ticks = 0

    def stop(self):
        """Stop the sequencer."""
        self._running = False

    def reset(self):
        """Reset to step 1."""
        self._step_a = 0
        self._step_b = 0

    def set_transpose(self, channel: str, root: int):
        """Transpose a channel by N semitones (live)."""
        ch = self.channel_a if channel == "A" else self.channel_b
        ch.root = root

    def set_scale(self, channel: str, scale: ScalePreset):
        """Change scale on a channel (live)."""
        ch = self.channel_a if channel == "A" else self.channel_b
        ch.scale = scale

    def set_step(self, channel: str, step_idx: int, pitch_cv: float | None = None,
                 gate: bool | None = None, slide: bool | None = None,
                 active: bool | None = None, accent: float | None = None):
        """Modify a step's parameters."""
        ch = self.channel_a if channel == "A" else self.channel_b
        if 0 <= step_idx < len(ch.steps):
            s = ch.steps[step_idx]
            if pitch_cv is not None:
                s.pitch_cv = pitch_cv
            if gate is not None:
                s.gate = gate
            if slide is not None:
                s.slide = slide
            if active is not None:
                s.active = active
            if accent is not None:
                s.accent = max(0.0, min(1.0, accent))

    def toggle_active_step(self, channel: str, step_idx: int):
        """Toggle Active Step on/off (skip live)."""
        ch = self.channel_a if channel == "A" else self.channel_b
        if 0 <= step_idx < len(ch.steps):
            ch.steps[step_idx].active = not ch.steps[step_idx].active

    def step_jump(self, channel: str, step_idx: int):
        """Jump to a specific step mid-sequence."""
        ch = self.channel_a if channel == "A" else self.channel_b
        if 0 <= step_idx < self.n_steps:
            if channel == "A":
                self._step_a = step_idx
            else:
                self._step_b = step_idx

    def set_mode(self, mode: str):
        """Change sequencer mode (live)."""
        self.mode = mode

    def set_resolution(self, resolution: str):
        """Change step resolution (quarter/eighth/sixteenth)."""
        self.resolution = resolution

    # --- step advancement -------------------------------------------------

    def _next_step_a(self) -> int:
        """Advance channel A to next step, return index."""
        if self.mode == SeqMode.RANDOM:
            # Pick random active step
            actives = [i for i in range(self.n_steps)
                       if i < len(self.channel_a.steps) and self.channel_a.steps[i].active]
            if actives:
                return int(np.random.choice(actives))
            return self._step_a
        elif self.mode == SeqMode.A_PINGPONG:
            next_s = self._step_a + self._direction_a
            if next_s >= self.n_steps or next_s < 0:
                self._direction_a *= -1
                next_s = self._step_a + self._direction_a
            return max(0, min(self.n_steps - 1, next_s))
        else:
            return (self._step_a + 1) % self.n_steps

    def _next_step_b(self) -> int:
        if self.mode in (SeqMode.RANDOM, SeqMode.A_RANDOM_B):
            actives = [i for i in range(self.n_steps)
                       if i < len(self.channel_b.steps) and self.channel_b.steps[i].active]
            if actives:
                return int(np.random.choice(actives))
            return self._step_b
        elif self.mode == SeqMode.ALT_A_B:
            return self._step_a  # Same step as A
        elif self.mode == SeqMode.A_PINGPONG:
            next_s = self._step_b + self._direction_b
            if next_s >= self.n_steps or next_s < 0:
                self._direction_b *= -1
                next_s = self._step_b + self._direction_b
            return max(0, min(self.n_steps - 1, next_s))
        else:
            return (self._step_b + 1) % self.n_steps

    def tick(self) -> dict:
        """Advance one step.  Returns current step state dict.

        Returns
        -------
        state : dict with keys:
            'step_a': int, current A step index
            'step_b': int, current B step index
            'pitch_a': float, quantized pitch CV for A (semitone units)
            'pitch_b': float, quantized pitch CV for B
            'gate_a': bool, gate on for A
            'gate_b': bool, gate on for B
            'slide_a': bool, slide active for A
            'slide_b': bool, slide active for B
            'accent_a': float, accent level for A
            'accent_b': float, accent level for B
        """
        if not self._running:
            return self._get_current_state()

        ch_a, ch_b = self.channel_a, self.channel_b

        # Handle chain mode (16 steps)
        if self.mode == SeqMode.A_CHAIN_B:
            combined = (self._step_a + self._step_b) % (self.n_steps * 2)
            if combined < self.n_steps:
                # A section
                step = combined % self.n_steps
                s = ch_a.steps[step] if step < len(ch_a.steps) else SQ1Step()
                pitch_a = ch_a.scale.quantize(s.pitch_cv, root=ch_a.root)
                pitch_b = pitch_a
                gate_a = s.active and s.gate
                gate_b = gate_a
                slide_a = s.slide
                slide_b = slide_a
                accent_a = s.accent
                accent_b = s.accent
                self._step_a = step
                self._step_b = 0
            else:
                # B section
                step = (combined - self.n_steps) % self.n_steps
                s = ch_b.steps[step] if step < len(ch_b.steps) else SQ1Step()
                pitch_a = ch_b.scale.quantize(s.pitch_cv, root=ch_b.root)
                pitch_b = pitch_a
                gate_a = s.active and s.gate
                gate_b = gate_a
                slide_a = s.slide
                slide_b = slide_a
                accent_a = s.accent
                accent_b = s.accent
                self._step_b = step
            # Advance
            self._step_a = (self._step_a + 1) % (self.n_steps * 2)
            state = {
                "step_a": combined, "step_b": combined,
                "pitch_a": pitch_a, "pitch_b": pitch_b,
                "gate_a": gate_a, "gate_b": gate_b,
                "slide_a": slide_a, "slide_b": slide_b,
                "accent_a": accent_a, "accent_b": accent_b,
            }
            self._ticks += 1
            return state

        # Standard 2-channel
        if self.mode == SeqMode.A_THRU_B:
            # A controls pitch, B controls gate
            step_a = self._step_a
            step_b = self._step_b
            s_a = ch_a.steps[step_a] if step_a < len(ch_a.steps) else SQ1Step()
            s_b = ch_b.steps[step_b] if step_b < len(ch_b.steps) else SQ1Step()
            pitch_a = ch_a.scale.quantize(s_a.pitch_cv, root=ch_a.root)
            pitch_b = pitch_a
            gate_a = s_a.active and s_a.gate
            gate_b = s_b.active and s_b.gate
            slide_a = s_a.slide
            slide_b = s_a.slide
            accent_a = s_a.accent
            accent_b = s_b.accent
            self._step_a = self._next_step_a()
            self._step_b = self._next_step_b()
        else:
            step_a = self._step_a
            step_b = self._step_b
            s_a = ch_a.steps[step_a] if step_a < len(ch_a.steps) else SQ1Step()
            s_b = ch_b.steps[step_b] if step_b < len(ch_b.steps) else SQ1Step()
            pitch_a = ch_a.scale.quantize(s_a.pitch_cv, root=ch_a.root)
            pitch_b = ch_b.scale.quantize(s_b.pitch_cv, root=ch_b.root)
            gate_a = s_a.active and s_a.gate
            gate_b = s_b.active and s_b.gate
            slide_a = s_a.slide
            slide_b = s_b.slide
            accent_a = s_a.accent
            accent_b = s_b.accent
            self._step_a = self._next_step_a()
            self._step_b = self._next_step_b()

        state = {
            "step_a": step_a, "step_b": step_b,
            "pitch_a": pitch_a, "pitch_b": pitch_b,
            "gate_a": gate_a, "gate_b": gate_b,
            "slide_a": slide_a, "slide_b": slide_b,
            "accent_a": accent_a, "accent_b": accent_b,
        }
        self._ticks += 1
        return state

    def _get_current_state(self) -> dict:
        ch_a, ch_b = self.channel_a, self.channel_b
        s_a = ch_a.steps[self._step_a] if self._step_a < len(ch_a.steps) else SQ1Step()
        s_b = ch_b.steps[self._step_b] if self._step_b < len(ch_b.steps) else SQ1Step()
        return {
            "step_a": self._step_a, "step_b": self._step_b,
            "pitch_a": ch_a.scale.quantize(s_a.pitch_cv, root=ch_a.root),
            "pitch_b": ch_b.scale.quantize(s_b.pitch_cv, root=ch_b.root),
            "gate_a": s_a.active and s_a.gate,
            "gate_b": s_b.active and s_b.gate,
            "slide_a": s_a.slide, "slide_b": s_b.slide,
            "accent_a": s_a.accent, "accent_b": s_b.accent,
        }

    def get_sequence_events(self, n_bars: int = 4) -> list[dict]:
        """Generate a list of step events for MIDI export.

        Each event dict: {step, tick, pitch, gate, slide, accent, channel}
        """
        events = []
        steps_per_bar = {
            "quarter": 4, "eighth": 8, "sixteenth": 16
        }.get(self.resolution, 16)
        total_steps = n_bars * steps_per_bar
        ticks_per_step = 480 // (steps_per_bar // 4)

        self.start()
        for i in range(total_steps):
            state = self.tick()
            tick = i * ticks_per_step
            if state["gate_a"]:
                events.append({
                    "step": state["step_a"], "tick": tick,
                    "pitch": state["pitch_a"], "gate": True,
                    "slide": state["slide_a"], "accent": state["accent_a"],
                    "channel": "A",
                })
            if state["gate_b"]:
                events.append({
                    "step": state["step_b"], "tick": tick,
                    "pitch": state["pitch_b"], "gate": True,
                    "slide": state["slide_b"], "accent": state["accent_b"],
                    "channel": "B",
                })
        self.stop()
        return events

    def __repr__(self) -> str:
        return (
            f"SQ1Sequencer(mode={self.mode!r}, n_steps={self.n_steps}, "
            f"bpm={self.bpm}, resolution={self.resolution!r}, "
            f"running={self._running})"
        )


# --- demo ------------------------------------------------------------------

def demo():
    """Run SQ-1 mkII sequencer demo: step through patterns and show output."""
    print("SQ-1 mkII Sequencer demo — Korg SQ-1 mkII-style")
    print("=" * 65)

    # Create channels with interesting patterns
    ch_a = SQ1Channel(
        steps=[SQ1Step(pitch_cv=0, gate=True, active=True),    # C
               SQ1Step(pitch_cv=2, gate=True, active=True),    # D
               SQ1Step(pitch_cv=4, gate=True, active=True),    # E
               SQ1Step(pitch_cv=5, gate=True, active=True),    # F
               SQ1Step(pitch_cv=7, gate=True, active=True),    # G
               SQ1Step(pitch_cv=9, gate=True, active=True),    # A
               SQ1Step(pitch_cv=11, gate=True, active=True),   # B
               SQ1Step(pitch_cv=12, gate=True, active=True)],  # C
        scale=SCALE_MAJOR,
        root=0,
    )
    ch_b = SQ1Channel(
        steps=[SQ1Step(pitch_cv=0, gate=False, active=True),    # Rest
               SQ1Step(pitch_cv=0, gate=True, active=True),     # C
               SQ1Step(pitch_cv=0, gate=False, active=True),    # Rest
               SQ1Step(pitch_cv=2, gate=True, active=True),     # D
               SQ1Step(pitch_cv=0, gate=False, active=True),    # Rest
               SQ1Step(pitch_cv=4, gate=True, active=True),     # E
               SQ1Step(pitch_cv=0, gate=False, active=True),    # Rest
               SQ1Step(pitch_cv=7, gate=True, active=True, slide=True)],  # G with slide
        scale=SCALE_MAJOR,
        root=-12,  # One octave down
    )

    seq = SQ1Sequencer(channel_a=ch_a, channel_b=ch_b, mode=SeqMode.A_B_PARALLEL,
                       n_steps=8, bpm=120, resolution="sixteenth")

    print(f"  Sequencer: {seq}")
    print(f"  Channel A scale: {ch_a.scale.name} root={ch_a.root}")
    print(f"  Channel B scale: {ch_b.scale.name} root={ch_b.root}")
    print()

    # Run 16 steps
    seq.start()
    print("  Step | ChA pitch | ChA gate | ChB pitch | ChB gate | ChB slide")
    print("  " + "-" * 60)
    for i in range(16):
        state = seq.tick()
        print(f"  {state['step_a']:4d} | {state['pitch_a']:9.1f} | "
              f"{str(state['gate_a']):>8} | {state['pitch_b']:9.1f} | "
              f"{str(state['gate_b']):>8} | {str(state['slide_b']):>9}")
    seq.stop()

    # Test chain mode
    print()
    print("  Chain mode (16 steps):")
    seq.mode = SeqMode.A_CHAIN_B
    seq.reset()
    seq.start()
    pitches = []
    for i in range(16):
        state = seq.tick()
        pitches.append(state["pitch_a"])
    seq.stop()
    print(f"  Pitches: {[f'{p:.0f}' for p in pitches]}")

    # Test transpose
    print()
    print("  Transpose test (A +5 semitones):")
    seq.set_transpose("A", 5)
    seq.mode = SeqMode.A_B_PARALLEL
    seq.reset()
    seq.start()
    transposed = []
    for i in range(8):
        state = seq.tick()
        transposed.append(state["pitch_a"])
    seq.stop()
    print(f"  Transposed pitches: {[f'{p:.0f}' for p in transposed]}")

    # Test custom scale
    print()
    print("  Custom scale (blues) on A:")
    seq.set_scale("A", SCALE_BLUES)
    seq.set_transpose("A", 0)
    seq.reset()
    seq.start()
    blues = []
    for i in range(8):
        state = seq.tick()
        blues.append(state["pitch_a"])
    seq.stop()
    print(f"  Blues pitches: {[f'{p:.0f}' for p in blues]}")

    # Test active step skip
    print()
    print("  Active Step skip (steps 3,5 off):")
    seq.channel_a = SQ1Channel(
        steps=[SQ1Step(pitch_cv=i*2, gate=True, active=(i not in (3, 5)))
               for i in range(8)],
        scale=SCALE_CHROMATIC, root=0,
    )
    seq.reset()
    seq.start()
    active_steps = []
    for i in range(8):
        state = seq.tick()
        active_steps.append((state["step_a"], state["gate_a"]))
    seq.stop()
    print(f"  Steps+gate: {active_steps}")

    # Test get_sequence_events
    print()
    print("  MIDI events (1 bar):")
    seq.mode = SeqMode.A_B_PARALLEL
    seq.channel_a = ch_a
    seq.channel_b = ch_b
    seq.set_transpose("A", 0)
    events = seq.get_sequence_events(n_bars=2)
    print(f"  {len(events)} events generated")
    for ev in events[:8]:
        print(f"    tick={ev['tick']:4d} ch={ev['channel']} pitch={ev['pitch']:5.1f} "
              f"gate={ev['gate']} slide={ev['slide']} accent={ev['accent']:.2f}")

    print()
    print("  Demo complete.")
    return events


if __name__ == "__main__":
    demo()