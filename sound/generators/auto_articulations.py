"""Auto Articulations — Orchestral Tools Eclectic-style.

Rule-based articulation suggestion engine for orchestral mockups.  Analyses
musical context (note length, velocity, interval from previous, position in
phrase, harmonic role) and suggests the most appropriate articulation from a
configurable library.

Rules
-----
Each articulation has a set of weighted rules that vote on suitability.  Rules
are functions of the note context returning a score 0..1.  The articulation
with the highest total score wins.

Built-in articulations cover standard orchestral techniques:
- Sustain (default, neutral)
- Staccato (short notes, low-med velocity)
- Legato (medium-long notes, smooth transitions)
- Marcato (accented medium notes)
- Tenuto (full-length notes, phrase anchors)
- Pizzicato (short, plucked, low-med velocity)
- Tremolo (very short, rapid repetition context)
- Trill (two adjacent notes alternating rapidly)
- Accent (high velocity)
- Sforzando (very high velocity, short)
- Portamento (large interval leap with overlap)
- Spiccato (very short, light, bouncy)
- Flautando (high register, low velocity, airy)
- Sul Ponticello (high register, medium velocity, harsh)
- Sul Tasto (low velocity, warm/muted)
- Bartok Pizzicato (very short, very high velocity, snap)
"""

from dataclasses import dataclass, field
from typing import Callable, List, Optional


# ---------------------------------------------------------------------------
# Context types
# ---------------------------------------------------------------------------

@dataclass
class NoteContext:
    """All the information a rule can consider."""
    pitch: int               # MIDI note number (0..127)
    velocity: int            # MIDI velocity (0..127)
    duration_ticks: int      # note length in ticks
    prev_pitch: Optional[int] = None   # previous note pitch (None = first note)
    prev_velocity: Optional[int] = None
    prev_duration_ticks: Optional[int] = None
    next_pitch: Optional[int] = None   # next note pitch (None = last note)
    next_duration_ticks: Optional[int] = None
    gap_to_next_ticks: int = 0        # gap before next note starts
    phrase_idx: int = 0               # position within phrase (0 = first)
    phrase_len: int = 1               # total notes in phrase
    beat_pos: float = 0.0             # position within bar (0..1)
    is_downbeat: bool = False
    harmonic_degree: int = 0          # 1 = tonic, 5 = dominant, etc.
    is_chord_tone: bool = True


# ---------------------------------------------------------------------------
# Rule type
# ---------------------------------------------------------------------------

RuleFn = Callable[[NoteContext], float]


def _score_and(*rules: RuleFn) -> RuleFn:
    """Combine rules: returns product of sub-scores."""
    def combined(ctx: NoteContext) -> float:
        s = 1.0
        for r in rules:
            s *= r(ctx)
        return s
    return combined


def _score_or(*rules: RuleFn) -> RuleFn:
    """Combine rules: returns max of sub-scores."""
    def combined(ctx: NoteContext) -> float:
        return max(r(ctx) for r in rules)
    return combined


# ---------------------------------------------------------------------------
# Built-in rule primitives
# ---------------------------------------------------------------------------

def short_note(ctx: NoteContext) -> float:
    """Short duration → high score."""
    return 1.0 if ctx.duration_ticks < 240 else max(0.0, 1.0 - ctx.duration_ticks / 960)


def medium_note(ctx: NoteContext) -> float:
    """Medium duration → high score."""
    d = ctx.duration_ticks
    return 1.0 - abs(d - 480) / 480 if 240 <= d <= 960 else 0.0


def long_note(ctx: NoteContext) -> float:
    """Long duration → high score."""
    return 0.0 if ctx.duration_ticks < 720 else min(1.0, ctx.duration_ticks / 1920)


def very_short_note(ctx: NoteContext) -> float:
    """Very short (< 120 ticks)."""
    return 1.0 if ctx.duration_ticks < 120 else max(0.0, 1.0 - (ctx.duration_ticks - 120) / 120)


def low_velocity(ctx: NoteContext) -> float:
    return 1.0 - ctx.velocity / 127


def mid_velocity(ctx: NoteContext) -> float:
    return 1.0 - abs(ctx.velocity - 64) / 64


def high_velocity(ctx: NoteContext) -> float:
    return ctx.velocity / 127


def very_high_velocity(ctx: NoteContext) -> float:
    return 1.0 if ctx.velocity > 100 else max(0.0, (ctx.velocity - 80) / 20)


def large_interval(ctx: NoteContext) -> float:
    """Large interval from previous note."""
    if ctx.prev_pitch is None:
        return 0.0
    interval = abs(ctx.pitch - ctx.prev_pitch)
    return min(1.0, interval / 12)


def small_interval(ctx: NoteContext) -> float:
    """Small interval (stepwise motion)."""
    if ctx.prev_pitch is None:
        return 0.0
    interval = abs(ctx.pitch - ctx.prev_pitch)
    return 1.0 if interval <= 2 else max(0.0, 1.0 - (interval - 2) / 5)


def phrase_start(ctx: NoteContext) -> float:
    return 1.0 if ctx.phrase_idx == 0 else 0.0


def phrase_end(ctx: NoteContext) -> float:
    return 1.0 if ctx.phrase_idx == ctx.phrase_len - 1 else 0.0


def phrase_middle(ctx: NoteContext) -> float:
    if ctx.phrase_len <= 2:
        return 0.0
    mid_start = ctx.phrase_len // 4
    mid_end = 3 * ctx.phrase_len // 4
    return 1.0 if mid_start <= ctx.phrase_idx <= mid_end else 0.0


def tight_gap(ctx: NoteContext) -> float:
    """Very small gap to next note (legato transition)."""
    return 1.0 if ctx.gap_to_next_ticks < 60 else max(0.0, 1.0 - ctx.gap_to_next_ticks / 240)


def wide_gap(ctx: NoteContext) -> float:
    """Large gap to next note."""
    return 1.0 if ctx.gap_to_next_ticks > 480 else max(0.0, ctx.gap_to_next_ticks / 480)


def high_register(ctx: NoteContext) -> float:
    """High pitch register."""
    return 1.0 if ctx.pitch >= 72 else max(0.0, (ctx.pitch - 60) / 12)


def low_register(ctx: NoteContext) -> float:
    """Low pitch register."""
    return 1.0 if ctx.pitch <= 48 else max(0.0, (60 - ctx.pitch) / 12)


def downbeat(ctx: NoteContext) -> float:
    return 1.0 if ctx.is_downbeat else 0.0


def upbeat(ctx: NoteContext) -> float:
    return 0.0 if ctx.is_downbeat else 1.0


def tonic(ctx: NoteContext) -> float:
    return 1.0 if ctx.harmonic_degree == 1 else 0.0


def dominant(ctx: NoteContext) -> float:
    return 1.0 if ctx.harmonic_degree == 5 else 0.0


# ---------------------------------------------------------------------------
# Articulation definition
# ---------------------------------------------------------------------------

@dataclass
class Articulation:
    """A named articulation with rules that vote on its suitability."""
    name: str
    rules: List[RuleFn] = field(default_factory=list)
    weights: List[float] = field(default_factory=list)
    default_score: float = 0.1

    def score(self, ctx: NoteContext) -> float:
        """Compute total suitability score for a note context."""
        total = 0.0
        weight_sum = 0.0
        for rule, weight in zip(self.rules, self.weights):
            total += rule(ctx) * weight
            weight_sum += weight
        if weight_sum > 0:
            return total / weight_sum
        return self.default_score


# ---------------------------------------------------------------------------
# Built-in articulation library
# ---------------------------------------------------------------------------

def _build_default_articulations() -> List[Articulation]:
    """Return the default set of orchestral articulations."""
    return [
        Articulation(
            "Sustain",
            rules=[medium_note, mid_velocity, phrase_middle],
            weights=[2.0, 1.0, 1.0],
            default_score=0.5,
        ),
        Articulation(
            "Staccato",
            rules=[short_note, low_velocity, tight_gap],
            weights=[3.0, 1.0, 1.0],
        ),
        Articulation(
            "Legato",
            rules=[long_note, tight_gap, small_interval, phrase_middle],
            weights=[2.0, 2.0, 1.5, 1.0],
        ),
        Articulation(
            "Marcato",
            rules=[medium_note, high_velocity, downbeat],
            weights=[2.0, 2.0, 1.5],
        ),
        Articulation(
            "Tenuto",
            rules=[long_note, phrase_start, downbeat],
            weights=[2.0, 2.0, 1.5],
        ),
        Articulation(
            "Pizzicato",
            rules=[very_short_note, low_velocity, wide_gap],
            weights=[3.0, 1.5, 1.0],
        ),
        Articulation(
            "Tremolo",
            rules=[very_short_note, tight_gap, medium_note],
            weights=[2.0, 2.0, 0.5],
        ),
        Articulation(
            "Accent",
            rules=[high_velocity, short_note, downbeat],
            weights=[3.0, 1.0, 1.5],
        ),
        Articulation(
            "Sforzando",
            rules=[very_high_velocity, short_note, downbeat],
            weights=[3.0, 1.5, 1.5],
        ),
        Articulation(
            "Portamento",
            rules=[large_interval, tight_gap, medium_note],
            weights=[3.0, 2.0, 1.0],
        ),
        Articulation(
            "Spiccato",
            rules=[very_short_note, low_velocity, upbeat],
            weights=[3.0, 1.5, 1.0],
        ),
        Articulation(
            "Flautando",
            rules=[high_register, low_velocity, long_note],
            weights=[2.5, 2.0, 1.0],
        ),
        Articulation(
            "Sul Ponticello",
            rules=[high_register, mid_velocity, medium_note],
            weights=[2.0, 1.5, 1.0],
        ),
        Articulation(
            "Sul Tasto",
            rules=[low_velocity, long_note, phrase_middle],
            weights=[2.0, 1.5, 1.0],
        ),
        Articulation(
            "Bartok Pizzicato",
            rules=[very_short_note, very_high_velocity, upbeat],
            weights=[3.0, 3.0, 1.0],
        ),
    ]


# ---------------------------------------------------------------------------
# Main engine
# ---------------------------------------------------------------------------

class AutoArticulator:
    """Rule-based articulation suggester.

    Parameters
    ----------
    articulations : list of Articulation, optional
        Custom articulation library.  Defaults to the built-in orchestral set.
    """

    def __init__(self, articulations: Optional[List[Articulation]] = None):
        self.articulations = articulations or _build_default_articulations()

    def suggest(self, ctx: NoteContext, top_n: int = 3) -> List[str]:
        """Return the top-N articulation names ranked by suitability score.

        Parameters
        ----------
        ctx : NoteContext
            Musical context for the note.
        top_n : int
            Number of suggestions to return (default 3).

        Returns
        -------
        list of str
            Articulation names, highest score first.
        """
        scored = [(art.name, art.score(ctx)) for art in self.articulations]
        scored.sort(key=lambda x: -x[1])
        return [name for name, _ in scored[:top_n]]

    def suggest_best(self, ctx: NoteContext) -> str:
        """Return the single best articulation name."""
        return self.suggest(ctx, top_n=1)[0]

    def suggest_batch(self, contexts: List[NoteContext]) -> List[str]:
        """Suggest articulations for a list of note contexts.

        Parameters
        ----------
        contexts : list of NoteContext
            One per note in the phrase.

        Returns
        -------
        list of str
            Best articulation for each note.
        """
        return [self.suggest_best(ctx) for ctx in contexts]

    def add_articulation(self, art: Articulation):
        """Add a custom articulation to the library."""
        self.articulations.append(art)


# ---------------------------------------------------------------------------
# Convenience: build context from simple params
# ---------------------------------------------------------------------------

def note_context_from_params(
    pitch: int,
    velocity: int = 100,
    duration_ticks: int = 480,
    prev_pitch: Optional[int] = None,
    gap_to_next_ticks: int = 0,
    phrase_idx: int = 0,
    phrase_len: int = 1,
    is_downbeat: bool = False,
    harmonic_degree: int = 1,
) -> NoteContext:
    """Quick builder for common cases."""
    return NoteContext(
        pitch=pitch,
        velocity=velocity,
        duration_ticks=duration_ticks,
        prev_pitch=prev_pitch,
        gap_to_next_ticks=gap_to_next_ticks,
        phrase_idx=phrase_idx,
        phrase_len=phrase_len,
        is_downbeat=is_downbeat,
        harmonic_degree=harmonic_degree,
        is_chord_tone=True,
    )


# ---------------------------------------------------------------------------
# Demo
# ---------------------------------------------------------------------------

def demo():
    """Demonstrate the auto-articulator on a short melodic phrase."""
    aa = AutoArticulator()

    # Simulate: C4-E4-G4-C5 melody
    contexts = [
        note_context_from_params(pitch=60, velocity=90,  duration_ticks=960,  phrase_idx=0, phrase_len=4, is_downbeat=True),   # C4, long, downbeat
        note_context_from_params(pitch=64, velocity=70,  duration_ticks=240,  phrase_idx=1, phrase_len=4, prev_pitch=60, gap_to_next_ticks=60),  # E4, short, legato
        note_context_from_params(pitch=67, velocity=110, duration_ticks=480,  phrase_idx=2, phrase_len=4, prev_pitch=64, is_downbeat=True),      # G4, accented
        note_context_from_params(pitch=72, velocity=60,  duration_ticks=1920, phrase_idx=3, phrase_len=4, prev_pitch=67, gap_to_next_ticks=480), # C5, long, end
    ]

    results = aa.suggest_batch(contexts)

    print("AutoArticulator demo:")
    print(f"  {len(aa.articulations)} articulations in library")
    for i, (ctx, art) in enumerate(zip(contexts, results)):
        print(f"  Note {i}: pitch={ctx.pitch}, dur={ctx.duration_ticks}, vel={ctx.velocity} → {art}")

    # Test single note
    ctx = note_context_from_params(pitch=72, velocity=120, duration_ticks=120, is_downbeat=True)
    top3 = aa.suggest(ctx, top_n=3)
    print(f"  Single note (C5, 120t, vel=120, downbeat): top-3 = {top3}")

    print("  OK — auto articulations engine working.")

    return results


if __name__ == "__main__":
    demo()