# -*- coding: utf-8 -*-
"""P2 — promoted methods emit DISTINCT material (not another chord-tone walk).

GENERATION_DIVERSITY_PLAN.md §3 / MULTI_METHOD_VARIATION_PLAN.md P2.2: a
registry row with real code is NOT evidence of an audible method — count
DISTINCT output shapes. These three were promoted 2027-01-02 (010 de-aliased
from Markov; 049 IFS + 053 Lévy flight promoted from spec). Each must emit a
contour whose realized register span is >= 12 semitones AND reach pitch classes
outside the current chord — a chord-walk clusters on a ~7-semitone triad
neighbourhood.
"""

from __future__ import annotations

from workflows.cell_engine import CellContext
from workflows.method_adapters import adapter_for
from workflows.realize_spine import realize
from workflows.selector import TaskProfile, family_of, select


def _ctx(seed=7) -> CellContext:
    return CellContext(
        key="C", pattern="major", chord_tones=(60, 64, 67),
        register=(48, 84), density=1.0, root_midi=48,
        section_bars=4, section_len=4 * 1920, bar_ticks=1920,
        voice_idx=0, instrument_name="Flute", seed=seed,
    )


def _realized(method_id, seed=7):
    ctx = _ctx(seed)
    method = adapter_for(method_id)
    role = method.resolve_role(ctx)
    notes = method.generate(ctx, role)
    unit = realize(notes, ctx, role, grid=240)
    pitches = [e.pitch for e in unit.events if e.pitch > 0]
    return notes, pitches


PROMOTED = ("010", "049", "053")


def test_p2_methods_resolve_in_selector():
    ids = {s.method_id for s in select(
        TaskProfile(headless=True, determinism=True))}
    for mid in PROMOTED:
        assert mid in ids, mid


def test_p2_methods_have_own_family():
    assert family_of("010") == "diffusion"
    assert family_of("049") == "049"
    assert family_of("053") == "053"


def test_p2_methods_emit_enough_notes():
    for mid in PROMOTED:
        notes, _ = _realized(mid)
        assert len(notes) > 8, (mid, len(notes))


def test_p2_methods_are_distinct_not_walks():
    chord_pcs = {0, 4, 7}  # C major triad
    for mid in PROMOTED:
        for seed in (0, 1, 42):
            _, pitches = _realized(mid, seed)
            span = max(pitches) - min(pitches)
            non_chord = {p % 12 for p in pitches} - chord_pcs
            assert span >= 12, (mid, seed, span)
            assert non_chord, (mid, seed, sorted(non_chord))


def test_generators_are_deterministic_per_seed():
    from generators.nature_sim import levy_flight, ifs_points, \
        midpoint_displacement
    import random
    a = levy_flight(32, rng=random.Random(7))
    b = levy_flight(32, rng=random.Random(7))
    assert a == b
    a = ifs_points(32, rng=random.Random(7))
    b = ifs_points(32, rng=random.Random(7))
    assert a == b
    a = midpoint_displacement(32, rng=random.Random(7))
    b = midpoint_displacement(32, rng=random.Random(7))
    assert a == b
