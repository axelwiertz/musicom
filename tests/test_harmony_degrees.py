# -*- coding: utf-8 -*-
"""Regression tests for mode-aware roman-numeral degree parsing.

Locks in the fix for the static-harmony bug: the historical root lookup
did `MAJOR_DEGREES.index(deg.upper())`, so every uppercase minor-mode
degree (VI/III/VII in an aeolian progression) and every lowercase
major-mode degree (ii/iii/vi/vii) collapsed onto index 0. The result was
all-tonic harmony: e.g. i-VI-III-VII in D produced [38, 38, 38, 38].

Canonical implementation: rules/harmony.py (progression_roots and the
degree helpers), re-exported through workflows.paths.progression_roots.
"""
import pytest

from rules.harmony import (
    degree_offset, infer_mode, parse_degree, progression_roots,
    tonic_offset, degree_intervals, chord_interval, DIATONIC_QUALITY7,
    style_mode, degree_chord,
)
from workflows.paths import progression_roots as paths_progression_roots


# ------------------------------------------------------------ parse_degree --

def test_parse_degree_index_case_insensitive():
    assert parse_degree("I")[0] == 0
    assert parse_degree("i")[0] == 0
    assert parse_degree("vi")[0] == 5
    assert parse_degree("VI")[0] == 5
    assert parse_degree("VII")[0] == 6
    assert parse_degree("iii")[0] == 2


def test_parse_degree_accidentals_and_suffixes():
    assert parse_degree("bVII") == (6, -1)
    assert parse_degree("#IV") == (3, 1)
    # quality / extension suffixes are ignored
    assert parse_degree("ii°")[0] == 1
    assert parse_degree("V7")[0] == 4


def test_parse_degree_rejects_garbage():
    for bad in ("", "  ", "X", "VIII", "banana", None, 7):
        with pytest.raises(ValueError):
            parse_degree(bad)


# ----------------------------------------------------------- degree_offset --

def test_degree_offset_major():
    assert degree_offset("I", "major") == 0
    assert degree_offset("V", "major") == 7
    assert degree_offset("vi", "major") == 9
    assert degree_offset("vii", "major") == 11


def test_degree_offset_minor_aeolian():
    # aeolian: b3, b6, b7 relative to the tonic
    assert degree_offset("i", "minor") == 0
    assert degree_offset("III", "minor") == 3
    assert degree_offset("VI", "minor") == 8
    assert degree_offset("VII", "minor") == 10


def test_degree_offset_minor_flat_is_idempotent():
    # the aeolian table already carries the flat, so bIII == III
    assert degree_offset("bIII", "minor") == degree_offset("III", "minor")
    assert degree_offset("bVI", "minor") == degree_offset("VI", "minor")
    # a sharp still applies (harmonic-minor leading tone)
    assert degree_offset("#VII", "minor") == 11


def test_degree_offset_bad_mode():
    with pytest.raises(ValueError):
        degree_offset("I", "lydian")


# ------------------------------------------------------- mode / key wiring --

def test_infer_mode():
    assert infer_mode("D", ["i", "VI"]) == "minor"
    assert infer_mode("Dm", ["I", "V"]) == "minor"
    assert infer_mode("D", ["I", "V"]) == "major"
    assert infer_mode("C", None) == "major"


def test_tonic_offset_minor_key_uses_letter():
    assert tonic_offset("D") == 2
    assert tonic_offset("Dm") == 2
    assert tonic_offset("Am") == 9
    assert tonic_offset("F") == 5


# -------------------------------------------------------- progression_roots --

def test_minor_progression_roots_vary():
    """The bug: i-VI-III-VII in D used to be [38, 38, 38, 38]."""
    roots = progression_roots(["i", "VI", "III", "VII"], 4, "D")
    assert roots == [38, 46, 41, 48]          # D2, Bb2, F2, C3
    assert len(set(roots)) == 4, "harmony must not be static"


def test_minor_roots_tile_over_bars():
    roots = progression_roots(["i", "VI", "III", "VII"], 8, "D")
    assert roots == [38, 46, 41, 48, 38, 46, 41, 48]


def test_harmonic_rhythm_holds_each_chord():
    roots = progression_roots(["i", "VI", "III", "VII"], 8, "D",
                              harmonic_rhythm=2)
    assert roots == [38, 38, 46, 46, 41, 41, 48, 48]


def test_major_progression_roots():
    assert progression_roots(["I", "V", "vi", "IV"], 4, "C") == [36, 43, 45, 41]
    assert progression_roots(["I", "V", "vi", "IV"], 4, "D") == [38, 45, 47, 43]


def test_minor_key_suffix_equivalent_to_bare_key():
    a = progression_roots(["i", "VI", "III", "VII"], 4, "D")
    b = progression_roots(["i", "VI", "III", "VII"], 4, "Dm")
    assert a == b


def test_paths_reexport_matches_canonical():
    prog = ["i", "VI", "III", "VII"]
    assert paths_progression_roots(prog, 8, "D") == \
        progression_roots(prog, 8, "D")


def test_empty_progression_rejected():
    with pytest.raises(ValueError):
        progression_roots([], 4, "C")


# ------------------------------------------------- degree intervals (dim 5th) --

def test_chord_interval_fifth_dim_on_seventh_degree():
    """The bug: `root + 7` for the bass fifth, which mis-pitches vii°'s
    diminished fifth (+6, out of key) — 321-balfolk-hmm-latent bar 19."""
    assert chord_interval(1, 2) == 7     # maj  -> perfect 5th
    assert chord_interval(4, 2) == 7     # maj  -> perfect 5th
    assert chord_interval(5, 2) == 7     # maj  -> perfect 5th
    assert chord_interval(2, 2) == 7     # min  -> perfect 5th
    assert chord_interval(7, 2) == 6     # dim  -> DIMINISHED fifth (the fix)


def test_degree_intervals_seventh_forms():
    assert degree_intervals(7) == (0, 3, 6)
    assert degree_intervals(7, sevenths=True) == (0, 3, 6, 10)  # half_dim7
    assert degree_intervals(5, sevenths=True) == (0, 4, 7, 10)  # dom7
    assert degree_intervals(1, sevenths=True) == (0, 4, 7, 11)  # maj7


def test_degree_intervals_rejects_out_of_range():
    for bad in (0, 8, -1):
        with pytest.raises(ValueError):
            degree_intervals(bad)


def test_diatonic_quality_seven_maps():
    assert DIATONIC_QUALITY7[7] == "half_dim7"
    assert DIATONIC_QUALITY7[5] == "dom7"


# ------------------------------------------------- style mode / degree chord --

def test_style_mode_maps_minor_and_major_flavors():
    assert style_mode("cinematic") == "minor"
    assert style_mode("metal") == "minor"
    assert style_mode("trap") == "minor"
    assert style_mode("latin") == "minor"
    assert style_mode("rock") == "major"
    assert style_mode("jazz") == "major"
    assert style_mode("blues") == "major"
    assert style_mode("minimalism") is None          # no registered flavor


def test_degree_chord_mode_aware_roots_and_quality():
    # minor key: i/VI/III/VII resolve aeolian (min/maj/maj/maj)
    assert degree_chord("i", "Am") == (57, "min")
    assert degree_chord("VI", "Am") == (65, "maj")
    assert degree_chord("III", "Am") == (60, "maj")
    assert degree_chord("VII", "Am") == (67, "maj")
    # major key: I/V/vi/IV resolve ionian
    assert degree_chord("I", "C") == (48, "maj")
    assert degree_chord("V", "C") == (55, "maj")
    assert degree_chord("vi", "C") == (57, "min")
    assert degree_chord("IV", "C") == (53, "maj")


def test_degree_chord_diminished_seventh_in_major():
    # vii in a major key is diminished, not minor (case-based rule would err)
    assert degree_chord("vii", "C") == (59, "dim")
    assert degree_chord("VII", "C") == (59, "dim")   # case-agnostic degree
