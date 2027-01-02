# -*- coding: utf-8 -*-
"""Integration tests: compose_nightly per-section method routing (P0).

Verifies the realised piece records a family-diverse per-section method map in
provenance when called with ``method=None``, and stays uniform when an explicit
concrete method is passed (backward-compat). Exercises the full compose pipeline
(realize -> validate -> to_midi), not just the picker.
"""

import json
from pathlib import Path

from workflows.musicom_workflow import compose_nightly
from workflows.selector import family_of

NAMES = ["Intro", "Verse", "Chorus", "Bridge", "Outro"]


def _prov_section_methods(result):
    return json.loads(Path(result.provenance_path).read_text())[
        "parameters"]["section_methods"]


def test_compose_nightly_method_none_is_family_diverse(tmp_path):
    r = compose_nightly(style="pop", method=None, key="C", sections=NAMES,
                        out_dir=tmp_path, seed=5, humanize=False,
                        emit_phase1=False)
    smap = _prov_section_methods(r)
    assert set(smap) == set(NAMES)
    fams = [family_of(m) for m in smap.values()]
    assert len(set(fams)) == 5, list(zip(NAMES, smap.values(), fams))
    # every returned method must be a real registry adapter
    from workflows.method_contract import registry_method
    for mid in smap.values():
        registry_method(mid)


def test_compose_nightly_explicit_method_stays_uniform(tmp_path):
    r = compose_nightly(style="pop", method="002", key="C", sections=NAMES,
                        out_dir=tmp_path, seed=5, humanize=False,
                        emit_phase1=False)
    smap = _prov_section_methods(r)
    assert set(smap.values()) == {"002"}
