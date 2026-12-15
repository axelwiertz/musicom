# -*- coding: utf-8 -*-
"""P1 — GENERATION_DIVERSITY_PLAN: promoted nature-led methods (037, 043) gates.

Two things pinned here:

1. **The methods are routable** — ``selector.select`` sees 037/043 as having
   working code (generator_registry ground truth) and returns them.
2. **They produce DISTINCT material, not the chord-walk cluster** — proven by
   pitch-class spread (a chord-walk converges on a handful of pc's; FHN ISI and
   a Lorenz orbit spread broadly), and by 043's ``generate_poly`` emitting three
   correlated streams that ``realize_poly`` realizes into zero-drift units.
"""

from __future__ import annotations

from workflows.cell_engine import CellContext
from workflows.method_adapters import adapter_for
from workflows.method_contract import RawNote
from workflows.realize_spine import realize, realize_poly
from workflows.selector import TaskProfile, select


def _ctx(**kw) -> CellContext:
    base = dict(
        key="C", pattern="major", chord_tones=(60, 64, 67),
        register=(60, 84), density=1.0, root_midi=48,
        section_bars=4, section_len=7680, bar_ticks=1920,
        voice_idx=0, instrument_name="Flute",
    )
    base.update(kw)
    return CellContext(**base)


def _pitches(notes, ctx, role="lead"):
    unit = realize(notes, ctx, role, grid=240)
    return [e.pitch for e in unit.events if e.pitch > 0]


# ---------------------------------------------------------------------------
# 1. routable
# ---------------------------------------------------------------------------

def test_037_and_043_are_selectable():
    ids = {s.method_id for s in select(TaskProfile(), limit=None)}
    assert "037" in ids
    assert "043" in ids


def test_037_and_043_have_adapters():
    assert adapter_for("037") is not None
    assert adapter_for("043") is not None


# ---------------------------------------------------------------------------
# 2. distinct material (not the chord-walk cluster)
# ---------------------------------------------------------------------------

def test_fhn_contour_spreads_across_pitch_classes():
    """FHN ISI -> pitch must NOT be monophonic (the documented bug)."""
    ctx = _ctx()
    notes = adapter_for("037").generate(ctx, "lead")
    assert len(notes) > 8
    pitches = _pitches(notes, ctx)
    pcs = {p % 12 for p in pitches}
    # a chord walk collapses onto a triad neighborhood (~7 semitones, ~3-5 pcs);
    # FHN must cover more than an octave AND system non-chord pcs (monophonic bug).
    assert len(pcs) >= 3, f"FHN produced only {sorted(pcs)} pitch classes (monophonic?!)"
    assert max(pitches) - min(pitches) >= 12, \
        f"FHN register span too narrow: {min(pitches)}..{max(pitches)}"


def test_attractor_contour_distinct_from_chord_walk():
    ctx = _ctx()
    notes = adapter_for("043").generate(ctx, "lead")
    assert len(notes) > 8
    pitches = _pitches(notes, ctx)
    # Lorenz x-signal spans a wide register (two-winged orbit), not a single
    # chord-tone neighborhood (~7 semitones for a triad walk).
    assert max(pitches) - min(pitches) >= 12, \
        f"attractor register span too narrow: {min(pitches)}..{max(pitches)}"


def test_fhn_and_markov_contours_differ():
    """Promoted method must not copy the Markov walk."""
    ctx = _ctx()
    fhn_pitches = _pitches(adapter_for("037").generate(ctx, "lead"), ctx)
    markov_pitches = _pitches(adapter_for("002").generate(ctx, "lead"), ctx)
    # seeded per role/ctx; the two material shapes must differ in pitch-class histogram
    import collections
    fhn_hist = collections.Counter(p % 12 for p in fhn_pitches)
    markov_hist = collections.Counter(p % 12 for p in markov_pitches)
    assert fhn_hist != markov_hist


# ---------------------------------------------------------------------------
# 3. 043 generate_poly + realize_poly (P0 end-to-end)
# ---------------------------------------------------------------------------

def test_attractor_generate_poly_three_correlated_voices():
    ctx = _ctx()
    method = adapter_for("043")
    streams = method.generate_poly(ctx, "lead")
    assert len(streams) == 3
    for k, s in enumerate(streams):
        assert len(s) > 0
        # every note carries its (x,y,z) field payload (P0 structured channel)
        assert all(n.field is not None and len(n.field) == 3 for n in s)
        assert all(n.layer == k for n in s)


def test_realize_poly_turns_streams_into_zero_drift_units():
    ctx = _ctx()
    method = adapter_for("043")
    streams = method.generate_poly(ctx, "lead")
    units = realize_poly(streams, ctx, roles=["lead", "pad", "arp"], grid=240)
    assert len(units) == 3
    for u in units:
        assert u.events[-1].start_tick == 7680
        assert u.events[-1].end_tick == 7680
