# -*- coding: utf-8 -*-
"""Tests for the composition path layer (workflows/paths.py) — build step 1.

Covers:
- level registry: every method has a level, levels are the 4 valid ones,
  implementation status matches generator_registry reality (no routing to
  spec-only dead ends).
- Path C middle-out orchestrator: deterministic (same seed -> byte-identical
  MIDI), zero-drift gate passes, all 5 voices equal length, non-empty output,
  provenance sidecar written, chain metadata present.
"""
import hashlib
import os
import sys

import pytest

sys.path.insert(0, "/opt/data/projects/Instruments")

from workflows.paths import (
    METHOD_LEVELS, LEVELS, MIDDLE_OUT_CHAIN,
    methods_by_level, level_of, impl_status, level_table,
    compose_middle_out, PathResult, POP_FORM,
)


# --------------------------------------------------------------- LEVEL ---

def test_levels_valid():
    for mid, (lv, impl) in METHOD_LEVELS.items():
        assert lv in LEVELS, f"{mid} has invalid level {lv}"
        assert isinstance(impl, bool)


def test_level_has_all_four_levels():
    assert methods_by_level("L4"), "L4 empty"
    assert methods_by_level("L3"), "L3 empty"
    assert methods_by_level("L2"), "L2 empty"
    assert methods_by_level("L1"), "L1 empty"


def test_level_counts_match_plan():
    # plan §1: 13 L4, 25 L3, 20 L2, 9 L1 — L3 has 26 rows in the plan table
    # (the doc's count column says 25; the table lists 26). Step 2 added 003
    # (Genetic, L3) → L3 = 27. Registry matches the table + later additions.
    # LAYER_ARCHITECTURE.md added 5 ABS abstract-layer methods:
    # ABS-001/002 at L4 (+2 → 15), ABS-003/004/005 at L3 (+3 → 30).
    # Weekly registration (2026-09-06) added 071/072/073/074/075 at L4
    # (+5 → 20) and 076/077/078 at L3 (+3 → 33).
    # HC weekly registration added HC-020/HC-024 at L4 (+2 → 22), and
    # HC-018/019/021/022/023/025/026/027 at L3 (+8 → 41).
    # Weekly registration (2026-09-13) added 083/084/085 at L4 (+3 → 25),
    # 079/080/081/082 at L3 (+4 → 45); HC-028/029/030/031/032/033/034
    # added HC-029/030/031/032 at L4 (+4 → 29) and HC-028/033/034 at L3
    # (+3 → 48). Registry now routes 079 (tintinnabuli, first 07x with code).
    # Weekly registration (2026-09-20) added 088/089/090/091 at L4 (+4 → 33),
    # 086/087 at L3 (+2 → 50); HC-035..HC-040 added HC-036/037/038/040 at L4
    # (+4 → 37) and HC-035/039 at L3 (+2 → 52).
    # Weekly registration (2026-09-27) added 097 at L4 and HC-041/HC-046 at L4
    # (+3 → 40); 093/094/ABS-095/096 at L3 and HC-042/043/044/045/047 at L3
    # (+9 → 61). ABS-095 is the first abstract-layer numeric method (CTC),
    # routed to rules.subset_network like ABS-001..005.
    # Weekly registration (2026-10-04) added 098/ABS-099/100/101/102/103/ABS-104
    # at L4 (+7 → 47) and HC-049/051/054 at L4 (+3 → 50); HC-048/050/052/053 at L3
    # (+4 → 65). ABS-099 (SSMC) and ABS-104 (PSSC) are abstract-layer numeric
    # methods routed to rules.subset_network like ABS-001..005 and ABS-095.
    # Weekly registration (2026-10-11) added 106/107/108/110/111 at L4 and
    # HC-055/056/060 at L4 (+8 → 58); 105/109 at L3 and HC-057/058/059/061 at L3
    # (+6 → 71). All spec-only (no generator modules yet).
    # Weekly registration (2026-10-18) added 114/115/117/118 at L4 and
    # HC-062/065/066 at L4 (+7 → 65); 112/ABS-113/116 at L3 and
    # HC-063/064/067/068 at L3 (+7 → 78). ABS-113 (PCFSC) is abstract-layer,
    # routed to rules.subset_network like ABS-001..005/095/099/104.
    # Weekly registration (2026-11-01) added 126/128/129 at L4 and
    # HC-075/076/078/079 at L4 (+7 → 77); ABS-127 at L3 and HC-077/080 at L3
    # (+3 → 84); 130 at L1 (+1 → 13). ABS-127 (SGNC) is abstract-layer,
    # routed to rules.subset_network like ABS-001..005/095/099/104/113.
    # Weekly registration (2026-11-15) added 132/135/137/138/141/142 at L4,
    # ABS-133/134/139 at L4, and HC-081/082/085/086/092 at L4 (+14 → 91);
    # 140 at L3, ABS-131 at L3, and HC-083/084/087/088/089/090/091 at L3
    # (+9 → 93); 136 at L1 (+1 → 14). ABS-131/133/134/139 are abstract-layer,
    # routed to rules.subset_network like ABS-001..005/095/099/104/113/127.
    # Weekly registration (2026-12-06) added 147/152/153/154 at L4, ABS-145
    # at L4, and HC-096/097/101/102/105/106 at L4 (+11 → 102); 148/150/155/156
    # at L3, ABS-143/146/151 at L3, and HC-093/094/095/098/099/100/103/104/107
    # at L3 (+16 → 109); 144/149 at L1 (+2 → 16). ABS-143/145/146/151 are
    # abstract-layer, routed to rules.subset_network.
    # Weekly registration (2026-12-13) added 163 at L4 and HC-111 at L4
    # (+2 → 104); 158/159/161 at L3 and HC-108/109/110/112/113/114 at L3
    # (+9 → 118); 157/160/162 at L1 (+3 → 19). All spec-only (no generator
    # modules yet).
    # Weekly registration (2026-12-20) added 164/165/167/ABS-168/170 at L4
    # and HC-115/118/120 at L4 (+8 → 112); HC-116/117/119/121 at L3
    # (+4 → 122); 166/169 at L1 (+2 → 21). ABS-168 (MTC) is abstract-layer,
    # routed to rules.subset_network. Numeric concrete methods are spec-only
    # (SCALE only); HC methods spec-only (SCALE + GENERATOR_REGISTRY).
    # Weekly registration (2026-12-27) added 171/173/174/176/177 at L4 and
    # HC-122/124/127 at L4 (+8 → 120); HC-123/125/126/128 at L3 (+4 → 126);
    # 172/175 at L1 (+2 → 23). All spec-only (no generator modules yet).
    assert len(methods_by_level("L4")) == 120
    assert len(methods_by_level("L3")) == 126
    assert len(methods_by_level("L2")) == 22
    assert len(methods_by_level("L1")) == 23


def test_level_of_known_and_unknown():
    assert level_of("001") == "L4"
    assert level_of("002") == "L1"
    assert level_of("HC-012") == "L3"
    assert level_of("nope") is None


def test_impl_status_reflects_registry():
    # implemented methods (in generator_registry with real code)
    assert impl_status("001") is True
    assert impl_status("012") is True
    assert impl_status("023") is True
    assert impl_status("002") is True
    # spec-only methods must NOT be routable
    assert impl_status("026") is False
    assert impl_status("048") is False
    assert impl_status("034") is False
    assert impl_status("HC-007") is False


def test_level_table_is_markdown():
    t = level_table()
    assert t.startswith("| Method ID | Level | Implemented |")
    assert "| 001 | L4 |" in t
    assert "spec-only" in t


# ----------------------------------------------------------- MIDDLE-OUT ---

@pytest.fixture(scope="module")
def middle_out():
    return compose_middle_out(style="pop", key="C", bpm=120, seed=42)


def test_result_shape(middle_out):
    assert isinstance(middle_out, PathResult)
    assert middle_out.path == "C"
    assert middle_out.seed == 42
    assert middle_out.key == "C"
    assert middle_out.bpm == 120
    assert middle_out.style == "pop"


def test_midi_exists_nonempty(middle_out):
    assert os.path.exists(middle_out.midi_path)
    assert os.path.getsize(middle_out.midi_path) > 40, "empty/corrupt MIDI"


def test_provenance_written(middle_out):
    assert middle_out.provenance_path
    assert os.path.exists(middle_out.provenance_path)


def test_chain_has_five_steps():
    assert len(MIDDLE_OUT_CHAIN) == 5
    scales = [s for s, _, _ in MIDDLE_OUT_CHAIN]
    assert scales == ["L3", "L3", "L4", "L2", "L1"]


def test_chain_methods_implemented():
    # Path C must only route to methods with working code
    for sc, mid, _ in MIDDLE_OUT_CHAIN:
        assert impl_status(mid), f"{mid} is spec-only — must not be in Path C"


def test_zero_drift_equal_tracks(middle_out):
    import mido
    m = mido.MidiFile(middle_out.midi_path)
    # track 0 = tempo; remaining must all be identical length
    voice_lens = [sum(msg.time for msg in t) for t in m.tracks[1:]]
    assert len(set(voice_lens)) == 1, f"track drift: {voice_lens}"


def test_deterministic_same_seed():
    import tempfile
    with tempfile.TemporaryDirectory() as td:
        r1 = compose_middle_out(seed=7, out_dir=td)
        r2 = compose_middle_out(seed=7, out_dir=td)
        h1 = hashlib.sha256(open(r1.midi_path, "rb").read()).hexdigest()
        h2 = hashlib.sha256(open(r2.midi_path, "rb").read()).hexdigest()
        assert h1 == h2, "same seed must give byte-identical MIDI"


def test_different_seed_different_output():
    import tempfile
    with tempfile.TemporaryDirectory() as td:
        r1 = compose_middle_out(seed=1, out_dir=td)
        r2 = compose_middle_out(seed=2, out_dir=td)
        h1 = hashlib.sha256(open(r1.midi_path, "rb").read()).hexdigest()
        h2 = hashlib.sha256(open(r2.midi_path, "rb").read()).hexdigest()
        assert h1 != h2, "different seeds should differ"


def test_form_default_pop():
    assert POP_FORM == [("Intro", 4), ("Verse", 8), ("Chorus", 8),
                        ("Bridge", 4), ("Outro", 4)]
