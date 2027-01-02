# -*- coding: utf-8 -*-
"""Tests for workflows.method_picker (MULTI_METHOD_VARIATION_PLAN.md P0)."""

from workflows.method_picker import pick_section_methods
from workflows.selector import family_of

NAMES = ["Intro", "Verse", "Chorus", "Bridge", "Outro"]


def test_pick_section_methods_five_distinct_families():
    sm = pick_section_methods(NAMES, style="pop", seed=7)
    assert set(sm) == set(NAMES)
    fams = [family_of(m) for m in sm.values()]
    # 6 families available; a 5-section piece should use 5 distinct ones.
    assert len(set(fams)) == 5, list(zip(NAMES, sm.values(), fams))


def test_pick_section_methods_neighbours_distinct():
    for seed in range(20):
        sm = pick_section_methods(NAMES, style="pop", seed=seed)
        for a, b in zip(NAMES, NAMES[1:]):
            assert family_of(sm[a]) != family_of(sm[b]), (seed, a, b, sm[a], sm[b])


def test_pick_section_methods_deterministic():
    a = pick_section_methods(NAMES, style="pop", seed=3)
    b = pick_section_methods(NAMES, style="pop", seed=3)
    assert a == b


def test_pick_section_methods_all_resolve_in_registry():
    from workflows.method_contract import registry_method
    sm = pick_section_methods(NAMES, style="pop", seed=11)
    for mid in sm.values():
        registry_method(mid)  # must not raise KeyError / NotImplementedError


def test_pick_section_methods_respects_custom_pool():
    # A restricted pool of 3 methods (2 families) must not crash and must keep
    # neighbour-distinctness even when families are exhausted.
    sm = pick_section_methods(NAMES, style="pop", seed=1,
                              methods=["002", "012", "018"])
    assert set(sm.values()) <= {"002", "012", "018"}
    for a, b in zip(NAMES, NAMES[1:]):
        assert family_of(sm[a]) != family_of(sm[b]), (a, b, sm[a], sm[b])
