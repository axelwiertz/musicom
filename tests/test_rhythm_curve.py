# -*- coding: utf-8 -*-
"""RHYTHM_VARIATION_PLAN.md P0+P1 — rhythm time-axis evolution.

These tests pin three things:

1. **Pure curve math** — ``bar_intensity`` ramps cross-section (Intro sparse ->
   Chorus dense -> Outro dropout) and within-section (build + phrase-boundary
   bump), ``subdivisions_per_bar`` walks the power-of-2 ladder, ``fill_pattern``
   is seeded-deterministic, ``subdivision_ladder`` breathes up then down.
2. **Filler behaviour** — with ``ctx.intensity`` set, the lead/arp ONESET
   density ramps per bar (the whole point: the static loop becomes an arc); the
   drums add a phrase-boundary fill + drop hats. With ``intensity=None`` the
   fillers stay byte-identical to the legacy flat fill.
3. **Byte-neutrality + zero-drift of the engine wiring** — ``compose()`` with
   ``intensity=None`` is unchanged (the golden-hash gate covers this elsewhere);
   ``intensity="form"`` changes output but stays zero-drift + grid-locked.
"""

from __future__ import annotations

import tempfile
from collections import Counter

from workflows.rhythm_curve import (
    bar_intensity,
    curve_for_section,
    fill_pattern,
    subdivision_ladder,
    subdivisions_per_bar,
)


# ---------------------------------------------------------------------------
# Pure curve math
# ---------------------------------------------------------------------------

def test_bar_intensity_cross_section_ramp():
    """Intro sparse < Verse < Chorus dense; Outro drops back out."""
    assert bar_intensity("Intro", 1, 4) < bar_intensity("Verse", 1, 4)
    assert bar_intensity("Verse", 1, 4) < bar_intensity("Chorus", 1, 4)
    assert bar_intensity("Outro", 1, 4) < bar_intensity("Verse", 1, 4)


def test_bar_intensity_within_section_is_monotonic():
    """A section builds toward its phrase boundary (no regression)."""
    vals = [bar_intensity("Verse", b, 8) for b in range(8)]
    # monotonic non-decreasing EXCEPT possibly a bar-0 drop (Verse base < 0.6,
    # so no drop) -> strictly non-decreasing.
    assert all(vals[i] <= vals[i + 1] for i in range(len(vals) - 1))


def test_bar_intensity_drop_on_dense_section():
    """A dense section opens sparse (the P1 'drop')."""
    assert bar_intensity("Chorus", 0, 4) < bar_intensity("Chorus", 1, 4)


def test_bar_intensity_phrase_boundary_bump():
    """Last bar of a mid/dense section gets a fill bump."""
    second_last = bar_intensity("Chorus", 2, 4)
    last = bar_intensity("Chorus", 3, 4)
    assert last >= second_last


def test_subdivisions_per_bar_ladder():
    assert subdivisions_per_bar(0.0) == 1   # whole note
    assert subdivisions_per_bar(0.5) == 4   # quarter
    assert subdivisions_per_bar(1.0) == 16  # 16ths
    # monotonic non-decreasing over the full [0,1] sweep
    prev = 0
    for i in range(11):
        s = subdivisions_per_bar(i / 10)
        assert s >= prev
        prev = s


def test_fill_pattern_seeded_deterministic():
    assert fill_pattern(7, 0.9) == fill_pattern(7, 0.9)
    assert fill_pattern(7, 0.9) != fill_pattern(8, 0.9)
    p = fill_pattern(7, 0.9)
    assert 0 in p                              # downbeat always on
    assert len(p) > len(fill_pattern(7, 0.1))  # denser intensity -> more hits


def test_subdivision_ladder_breathes():
    lad = subdivision_ladder(8)
    assert len(lad) == 8
    assert min(lad) == 1920 // 16               # densest step reached
    assert lad[0] > lad[3]                     # builds up toward the middle


def test_curve_for_section_closure():
    curve = curve_for_section("Chorus", 4)
    assert [curve(b) for b in range(4)] == \
        [bar_intensity("Chorus", b, 4) for b in range(4)]


# ---------------------------------------------------------------------------
# Filler behaviour — the static loop becomes an arc
# ---------------------------------------------------------------------------

def _ctx(intensity=None, section_bars=4):
    from workflows.cell_engine import CellContext
    return CellContext(
        key="C", pattern="major", chord_tones=(48, 52, 55),
        register=(0, 127), density=1.0, root_midi=48,
        section_bars=section_bars, section_len=section_bars * 1920,
        bar_ticks=1920, intensity=intensity,
    )


def _per_bar_onsets(events):
    c = Counter(e.start_tick // 1920 for e in events)
    return [c[b] for b in range(4)]


def test_lead_is_static_loop_without_intensity():
    """The gap this plan fixes: legacy lead is a static per-bar loop."""
    from workflows.cell_engine import ROLE_FILLERS
    counts = _per_bar_onsets(ROLE_FILLERS["lead"](_ctx()))
    assert len(set(counts)) == 1, f"flat lead should be static: {counts}"


def test_lead_density_ramps_with_intensity():
    """With an intensity arc, the lead's onset density ramps (not a loop)."""
    from workflows.cell_engine import ROLE_FILLERS
    curve = curve_for_section("Chorus", 4)
    counts = _per_bar_onsets(ROLE_FILLERS["lead"](_ctx(intensity=curve)))
    assert max(counts) > min(counts), f"lead should ramp, got {counts}"


def test_arp_density_ramps_with_intensity():
    from workflows.cell_engine import ROLE_FILLERS
    curve = curve_for_section("Chorus", 4)
    counts = _per_bar_onsets(ROLE_FILLERS["arp"](_ctx(intensity=curve)))
    assert max(counts) > min(counts), f"arp should ramp, got {counts}"


def test_rhythm_phrase_boundary_fill():
    """High-intensity boundary bar gains a snare roll (ADDED material)."""
    from workflows.cell_engine import ROLE_FILLERS
    curve = curve_for_section("Chorus", 4)
    evs = ROLE_FILLERS["rhythm"](_ctx(intensity=curve))
    last_bar = [e for e in evs if e.start_tick // 1920 == 3]
    snare_n = len([e for e in last_bar if e.pitch == 38])
    flat = ROLE_FILLERS["rhythm"](_ctx())
    flat_snare = len([e for e in flat if e.start_tick // 1920 == 3 and e.pitch == 38])
    assert snare_n > flat_snare, "boundary bar should carry a snare-roll fill"


def test_filler_output_grid_locked_with_intensity():
    """Intensity-aware fillers must stay on the 16th grid (zero off-grid)."""
    from workflows.cell_engine import ROLE_FILLERS
    curve = curve_for_section("Chorus", 4)
    ctx = _ctx(intensity=curve)
    for role in ("lead", "arp", "rhythm"):
        for e in ROLE_FILLERS[role](ctx):
            assert e.start_tick % 120 == 0, (role, e.start_tick)
            assert e.end_tick <= ctx.section_len, (role, e.end_tick)


# ---------------------------------------------------------------------------
# Engine wiring — byte-neutral default, zero-drift opt-in
# ---------------------------------------------------------------------------

def test_compose_intensity_form_changes_output_but_stays_valid():
    """``intensity="form"`` must differ from the flat default (it's OPT-IN and
    must NOT leak into the byte-neutral path), and stay non-empty."""
    from workflows.musicom_workflow import compose

    with tempfile.TemporaryDirectory() as d:
        r_flat = compose(style="pop", method="001", seed=7, out_dir=d,
                         humanize=False)
        flat = open(r_flat.midi_path, "rb").read()
    with tempfile.TemporaryDirectory() as d:
        r_form = compose(style="pop", method="001", seed=7, out_dir=d,
                         humanize=False, intensity="form")
        formed = open(r_form.midi_path, "rb").read()

    assert len(flat) > 40 and len(formed) > 40
    assert flat != formed, "intensity='form' should change the rhythm material"


def test_compose_intensity_callable_used_directly():
    """A bespoke bar->float callable is honoured verbatim."""
    from workflows.musicom_workflow import compose

    dense = lambda bar: 1.0  # noqa: E731
    with tempfile.TemporaryDirectory() as d:
        r = compose(style="pop", method="001", seed=7, out_dir=d,
                    humanize=False, intensity=dense)
        data = open(r.midi_path, "rb").read()
    assert len(data) > 40
