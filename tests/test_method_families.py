# -*- coding: utf-8 -*-
"""P2 — GENERATION_DIVERSITY_PLAN: method-family fake-diversity guard.

The audit found 5 of the 9 (originally) concrete adapters are near-identical
chord-tone walks (001/002/003/023/079 + 010 alias). Tagging them as ONE output
family lets the selector collapse them so a multi-method chain can't stack
near-identical walks. Family is the *audible output* axis; paradigm
(style_variation.PARADIGM_BY_METHOD) is the *generative process* axis.
"""

from __future__ import annotations

from workflows.selector import TaskProfile, family_of, generative_signature, select
from workflows.style_variation import PARADIGM_BY_METHOD


def test_walk_cluster_shares_one_family():
    for mid in ("001", "002", "003", "023", "079"):
        assert family_of(mid) == "tonal-walk"
    # 010 was de-aliased from Markov on 2027-01-02 (P2) — now its own family
    assert family_of("010") == "diffusion"


def test_distinct_methods_get_own_family():
    # promoted nature methods and distinct rhythm methods are their own family
    assert family_of("037") == "037"
    assert family_of("043") == "043"
    assert family_of("012") == "012"
    assert family_of("018") == "018"
    assert family_of("040") == "040"
    assert family_of("049") == "049"
    assert family_of("053") == "053"


def test_dedupe_families_keeps_one_walk():
    all_methods = select(TaskProfile(), dedupe_families=False)
    deduped = select(TaskProfile(), dedupe_families=True)
    walks = [s.method_id for s in all_methods if family_of(s.method_id) == "tonal-walk"]
    assert len(walks) >= 5  # the cluster is real
    dedup_walks = [s.method_id for s in deduped if family_of(s.method_id) == "tonal-walk"]
    assert len(dedup_walks) == 1
    # highest-scoring member wins (001 — lowest id ties first)
    assert dedup_walks[0] == "001"


def test_dedupe_families_is_default_off():
    # byte-neutral: default (no dedupe) still returns the full set
    default = select(TaskProfile())
    walks = [s.method_id for s in default if family_of(s.method_id) == "tonal-walk"]
    assert len(walks) >= 5


def test_promoted_methods_are_nature_paradigm():
    assert PARADIGM_BY_METHOD["037"] == "nature"
    assert PARADIGM_BY_METHOD["043"] == "nature"
    assert PARADIGM_BY_METHOD["049"] == "nature"
    assert PARADIGM_BY_METHOD["053"] == "nature"


def test_generative_signature_describes_walks_vs_nature():
    # the whole point: distinguish the near-identical walks from the distinct methods
    for mid in ("001", "002", "003", "023", "079"):
        assert "@ 8th" in generative_signature(mid)  # walk cluster shares grid
    assert generative_signature("037") != generative_signature("002")
    assert "ISI" in generative_signature("037")
    assert "attractor" in generative_signature("043")
    assert "Euclidean" in generative_signature("012")
    assert "Schillinger" in generative_signature("018")


def test_generative_signature_unknown_falls_back_to_id():
    assert generative_signature("099") == "099"
