# -*- coding: utf-8 -*-
"""Bar-level rhythm evolution (RHYTHM_VARIATION_PLAN.md P0+P1).

Rhythm is the one layer that did NOT vary through time — ``style_rhythm.py``
fills the same bar pattern every bar of every section (a static loop). This
module supplies the missing *time axis* for rhythm: a per-bar intensity value
(derived from a per-section tension arc) that drives subdivision depth,
phrase-boundary fills, and section-opening drops.

The design is deliberately **generation-layer, not post-hoc**: each filler asks
``bar_intensity(...)`` for the scalar that governs *how much* it plays in a
given bar, instead of re-arranging already-realized events (which cannot ADD
material — fills, sub-division changes, ghost notes).

Everything here is pure (stdlib only — ``random`` for seeded fills) and
deterministic. No engine deps, no mido, no numpy, so it can be unit-tested in
isolation and cannot introduce drift.

API (all functions take/return plain values, no CellContext needed):

  bar_intensity(section_name, bar, section_bars, section_index=0) -> float
      The [0,1] intensity for ONE bar inside a section. Cross-section baseline
      (Intro sparse -> Verse mid -> Chorus dense -> Outro dropout) plus a
      within-section arc (build toward the phrase boundary) plus a
      section-opening drop. This is the "reuse form_controller's tension math"
      intent, extracted from the orphaned ``FormPlanController`` into a plain
      function the fill spine can call.

  curve_for_section(section_name, section_bars, section_index=0) -> callable
      Closes ``bar_intensity`` over one section -> ``lambda bar: intensity``,
      the exact shape ``CellContext.intensity`` expects (a bar->float fn).

  subdivisions_per_bar(intensity) -> int
      Maps intensity to a subdivision count per bar on the power-of-2 ladder
      (1 whole .. 16 16ths). Higher intensity -> more onsets per bar.

  fill_pattern(seed, intensity, slots=16) -> list[int]
      A seeded per-bar accent mask ("on" 16th slots) for phrase-boundary fills.
      Always includes the downbeat; hit count scales with intensity.

  subdivision_ladder(section_bars, bar_ticks=1920) -> list[float]
      A per-bar subdivision step that walks half->quarter->8th->16th then back
      (the "breathe" arc), in ticks per step — ready to feed an arp/lead voice.
"""

from __future__ import annotations

import random
from typing import Callable, Dict, List

__all__ = [
    "SECTION_BASE",
    "bar_intensity",
    "curve_for_section",
    "subdivisions_per_bar",
    "fill_pattern",
    "subdivision_ladder",
]

# ---------------------------------------------------------------------------
# Cross-section intensity baseline — the macrostructure's groove contour.
# ---------------------------------------------------------------------------

# Intro opens sparse, Verse fills 8ths, Chorus peaks 16ths, Bridge stays warm,
# Outro drops back out. Unknown/missing section falls back to DEFAULT.
SECTION_BASE: Dict[str, float] = {
    "intro": 0.25,
    "verse": 0.55,
    "chorus": 0.90,
    "bridge": 0.70,
    "outro": 0.30,
    "head": 0.55,    # jazz form: head ~ verse density
    "solo": 0.75,    # jazz solo: lifted, not full chorus
    "drop": 0.35,    # EDM/breakdown drop-out
}
DEFAULT_INTENSITY = 0.50


def _norm_section(name: str) -> str:
    """Map a section name to its canonical family key ('' if unknown)."""
    s = str(name).lower()
    for key in SECTION_BASE:
        if key in s:
            return key
    return ""


def bar_intensity(section_name: str, bar: int, section_bars: int,
                  section_index: int = 0) -> float:
    """Per-bar intensity in [0,1] — the time-axis scalar the fillers consume.

    Composition of three terms, all deterministic and monotonic within a
    section (so the per-bar onset-density histogram shows a *ramp*, not a
    flat line):

      1. **baseline** from the section type (Intro 0.25 .. Chorus 0.90).
      2. **within-section build** — ramps up toward the phrase boundary
         (``+0.25 * progress``), so the LAST bar of a phrase is the busiest.
      3. **section-opening drop** — a dense section's first bar thins out
         (drums+bass only is the P1 "drop"); the last bar of a mid/dense
         section gets a phrase-boundary fill bump.

    ``section_index`` is accepted for forward-compat (cross-section shaping,
    e.g. second chorus hotter than the first) and currently unused.
    """
    base = SECTION_BASE.get(_norm_section(section_name), DEFAULT_INTENSITY)
    if section_bars <= 1:
        return round(min(1.0, max(0.05, base)), 4)

    progress = bar / (section_bars - 1)
    iv = base + 0.25 * progress            # build toward phrase boundary

    if bar == 0 and base >= 0.60:          # dense section opens sparse (drop)
        iv = base - 0.35
    if bar == section_bars - 1 and base >= 0.50:  # phrase-boundary fill
        iv = min(1.0, iv + 0.15)

    return round(min(1.0, max(0.05, iv)), 4)


def curve_for_section(section_name: str, section_bars: int,
                      section_index: int = 0) -> Callable[[int], float]:
    """Close ``bar_intensity`` over one section -> ``lambda bar: intensity``.

    This is the exact shape ``CellContext.intensity`` expects (a callable
    ``bar -> float``), so ``compose(intensity="form")`` can hand each section's
    fillers their own arc.
    """
    return lambda bar: bar_intensity(section_name, bar, section_bars,
                                     section_index)


def subdivisions_per_bar(intensity: float) -> int:
    """Map intensity [0,1] -> subdivision count per bar (power-of-2 ladder).

    Low intensity = sparse (1 whole note / bar), high = dense (16 16ths).
    The number of subdivisions is the primary lever a filler uses to "breathe"
    — more subdivisions means more onsets in the same bar.
    """
    if intensity < 0.20:
        return 1      # whole note
    if intensity < 0.40:
        return 2      # half notes (beats 1 & 3)
    if intensity < 0.60:
        return 4      # quarter notes
    if intensity < 0.80:
        return 8      # 8th notes
    return 16         # 16th notes


def fill_pattern(seed: int, intensity: float, slots: int = 16) -> List[int]:
    """Seeded per-bar accent mask — the "on" slots for a phrase-boundary fill.

    Returns a sorted list of ``slots``-grid indices (0 .. slots-1) that are ON.
    Always includes slot 0 (the downbeat, so the fill stays groove-locked); the
    remaining hits are spread pseudo-randomly, scaled by ``intensity`` (0 = just
    the downbeat, 1 = a dense roll). Deterministic per seed.
    """
    rng = random.Random(seed)
    n_hits = max(1, min(slots, int(round(intensity * slots))))
    hits = {0}
    pool = list(range(1, slots))
    while len(hits) < n_hits and pool:
        hits.add(pool.pop(rng.randrange(len(pool))))
    return sorted(hits)


def subdivision_ladder(section_bars: int, bar_ticks: int = 1920) -> List[int]:
    """Per-bar subdivision step that builds up then releases ("breathe").

    Returns ``section_bars`` entries, each the tick step for one bar, walking
    half (2/bar) -> quarter -> 8th -> 16th -> 8th -> quarter -> half and
    repeating. A voice that places one onset per step per bar rises in density
    to the phrase midpoint, then thins back out.
    """
    levels = [2, 4, 8, 16, 8, 4, 2]  # subdivisions per bar (build then release)
    return [bar_ticks // levels[i % len(levels)] for i in range(section_bars)]


# ---------------------------------------------------------------------------
# P2 — rhythm-NATIVE transforms (RHYTHM_VARIATION_PLAN.md P2)
# ---------------------------------------------------------------------------
#
# P1 gave rhythm a *time axis* (intensity → subdivision depth). P2 gives it
# *shape* — moves that change the groove's character, not just its density.
# All are pure + deterministic; none run unless a filler/realize asks for them.

_SWING_STYLES = ("jazz", "blues", "swing", "bebop", "ragtime", "big band",
                 "shuffle", "latin")


def swing_offbeat(fraction: float, beat: int = 480) -> int:
    """Map a swing fraction [0,1] to the off-beat 8th tick for a given beat.

    ``0`` = straight off-beat (``beat // 2``), ``1`` = full 2:1 swing
    (``2 * beat // 3``, i.e. 320 at 480 TPB). Linear between.
    """
    straight = beat // 2
    full = 2 * beat // 3
    return int(straight + fraction * (full - straight))


def swing_curve(section_bars: int, style: str = "", seed: int = 0) -> List[float]:
    """Per-bar swing fraction [0,1] — a *curve*, not a fixed ``SWING`` constant.

    Swing genres (jazz/blues/bebop/...) stay at full swing (1.0) every bar.
    Straight genres get a swell: straight at the section edges, ~0.4 in the
    middle — the "straight -> swung -> straight" drift that makes a groove
    breathe without changing key or density.

    ``seed`` is accepted for forward-compat and currently unused (the swell is
    deterministic from the bar index).
    """
    if _is_swung(style) or section_bars <= 1:
        full = 1.0 if _is_swung(style) else 0.0
        return [full] * max(1, section_bars)
    out = []
    for b in range(section_bars):
        frac = 2.0 * (b / (section_bars - 1)) - 1.0   # -1 .. +1
        out.append(round(0.4 * (1.0 - frac * frac), 4))  # 0 at edges, 0.4 mid
    return out


def polyrhythm_crossfade(bar: int, section_bars: int, num: int = 3,
                         den: int = 4) -> float:
    """Weight [0,1] cross-fading a ``num``-feel into a ``den``-feel.

    Returns the ``den``-weight for one bar: 0 at the section start (pure
    ``num``-feel, e.g. a 3-against-4 triplet grid) rising to 1 at the end (pure
    ``den``-feel, the straight 4 grid). A voice interpolates its subdivision or
    accent grid between the two across the phrase — the "hybridize
    chaotic/physical systems" cross-fade.
    """
    if section_bars <= 1:
        return 0.0
    return round(min(1.0, bar / (section_bars - 1)), 4)


def _is_swung(style: str) -> bool:
    return (style or "").lower() in _SWING_STYLES


if __name__ == "__main__":
    # smoke: the curve ramps, the ladder breathes, the fill is seeded-stable.
    print("chorus arc:", [bar_intensity("Chorus", b, 4) for b in range(4)])
    print("intro arc: ", [bar_intensity("Intro", b, 4) for b in range(4)])
    print("subdiv: ", [subdivisions_per_bar(i / 10) for i in range(11)])
    print("ladder(8):", subdivision_ladder(8))
    print("fill(seed=7, 0.9):", fill_pattern(7, 0.9))
    assert fill_pattern(7, 0.9) == fill_pattern(7, 0.9)  # deterministic
    print("rhythm_curve smoke OK")
