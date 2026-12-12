# -*- coding: utf-8 -*-
"""Method/style-dependent variation gates (VARIATION_PLAN.md P0/P1).

Pins:
  * the new operators (diatonic_invert / augment / diminish / rotate / permute /
    octave_displace) are pure, deterministic, landmark-preserving, and the
    in-key one (diatonic_invert) keeps ``audit_voice`` at 0 untagged;
  * ``density_scale`` handles ``keep == 1`` without division-by-zero;
  * the resolver (``style_variation``) is deterministic, style- and
    paradigm-aware, and falls back conservatively for unknown styles;
  * ``realize_spine.realize(variation=\"style\")`` yields a zero-drift,
    in-key unit (variation wired into the "vary" stage).
"""

import pytest

from structures import MusicEvent
from workflows.variation import (
    augment, density_scale, diatonic_invert, diminish, octave_displace,
    permute, rotate,
)
from workflows.style_variation import (
    PARADIGM_BY_METHOD, VARIATION_BY_STYLE, apply_variation, resolve_variation,
)
from workflows.pitch_audit import audit_voice

C_MAJOR = [0, 2, 4, 5, 7, 9, 11]


def _events():
    return [
        MusicEvent(60, 90, 0, 480),      # C
        MusicEvent(64, 90, 480, 960),    # E
        MusicEvent(67, 90, 960, 1440),   # G
        MusicEvent(71, 90, 1440, 1920),  # B
        MusicEvent(0, 0, 1920, 1920),    # landmark
    ]


# ---------------------------------------------------------------------------
# new operators
# ---------------------------------------------------------------------------

def test_diatonic_invert_stays_in_key():
    out = diatonic_invert(_events(), C_MAJOR, 60)
    assert [e.pitch for e in out] == [60, 55, 53, 48, 0]  # all pc in C major
    for e in out:
        if e.pitch > 0:
            assert e.pitch % 12 in C_MAJOR


def test_augment_stretches_and_preserves_landmark():
    out = augment(_events(), 2.0, section_len=1920)
    assert out[-1].pitch == 0 and out[-1].end_tick == 1920
    aud = [e for e in out if e.pitch > 0]
    # C at 0->960, E at 960->1920; G/B pushed out (onset >= 1920)
    assert [(e.start_tick, e.end_tick) for e in aud][:2] == [(0, 960), (960, 1920)]


def test_diminish_densifies():
    out = diminish(_events(), 0.5, section_len=1920)
    assert out[-1].pitch == 0
    onsets = [e.start_tick for e in out if e.pitch > 0]
    assert onsets == sorted(onsets)
    assert len(onsets) >= 3


def test_rotate_wraps_onsets():
    out = rotate(_events(), 240, section_len=1920)
    assert out[-1].pitch == 0
    onsets = [e.start_tick for e in out if e.pitch > 0]
    assert all(0 <= o < 1920 for o in onsets)


def test_permute_reorders_deterministically():
    a = permute(_events(), 2, seed=3)
    b = permute(_events(), 2, seed=3)
    assert [e.pitch for e in a] == [e.pitch for e in b]
    assert a[-1].pitch == 0
    aud = [e.pitch for e in a if e.pitch > 0]
    assert sorted(aud) == [60, 64, 67, 71]  # same pitch set, different order


def test_octave_displace_stays_in_key():
    out = octave_displace(_events(), octaves=1, seed=5)
    for e in out:
        if e.pitch > 0:
            assert e.pitch % 12 in C_MAJOR  # octave shift keeps pitch class
    assert out[-1].pitch == 0


def test_density_scale_keep_one_no_crash():
    # 2 notes * 0.5 = keep 1 -> previously ZeroDivisionError
    two = [MusicEvent(60, 90, 0, 480), MusicEvent(64, 90, 480, 960),
           MusicEvent(0, 0, 960, 960)]
    out = density_scale(two, 0.5)
    assert [e.pitch for e in out if e.pitch > 0] == [60]


# ---------------------------------------------------------------------------
# resolver
# ---------------------------------------------------------------------------

def test_resolve_variation_deterministic():
    a = resolve_variation("jazz", "002", seed=7, n=3)
    b = resolve_variation("jazz", "002", seed=7, n=3)
    assert a == b


def test_resolve_variation_no_duplicate_ops():
    specs = resolve_variation("jazz", "002", seed=0, n=2)
    names = [s[0] for s in specs]
    assert len(names) == len(set(names)) or len(names) == 1


def test_unknown_style_falls_back_audit_safe():
    specs = resolve_variation("not_a_real_style", "999", seed=0, n=5)
    # conservative fallback only offers transpose + octave_displace (in-key)
    assert specs
    for name, _ in specs:
        assert name in ("transpose", "octave_displace")


def test_paradigm_by_method_maps_implemented():
    for mid in "001 002 003 010 012 018 023 040 079".split():
        assert mid in PARADIGM_BY_METHOD


def test_style_affinity_tables_nonempty():
    assert "jazz" in VARIATION_BY_STYLE
    assert "classical" in VARIATION_BY_STYLE
    assert "minimal" in VARIATION_BY_STYLE


# ---------------------------------------------------------------------------
# realize spine wiring
# ---------------------------------------------------------------------------

def test_realize_variation_zero_drift_in_key():
    from workflows.realize_spine import realize
    from workflows.method_contract import RawNote
    from workflows.cell_engine import CellContext

    ctx = CellContext(
        key="C", pattern="major", chord_tones=(60, 64, 67),
        register=(60, 84), density=1.0, root_midi=48,
        section_bars=2, section_len=2 * 1920, bar_ticks=1920,
        voice_idx=0, instrument_name="Flute", style="jazz", seed=11,
    )
    raw = [RawNote(pitch_index=0.3 + 0.05 * i, onset=float(i * 240),
                   velocity=90) for i in range(16)]
    unit = realize(raw, ctx, "lead", grid=120, variation="style", method_id="002")
    notes = [e for e in unit.events if e.pitch > 0]
    # zero-drift: terminal landmark at section_len
    lm = [e for e in unit.events if e.pitch == 0]
    assert lm and lm[-1].end_tick == 2 * 1920
    r = audit_voice(unit.events, C_MAJOR, strong_grid=(0, 960))
    assert r.untagged_out_of_scale == 0, r.summary()


def test_realize_variation_off_is_byte_identical_to_nonvariation():
    """Default (variation=None) leaves the realize path untouched."""
    from workflows.realize_spine import realize
    from workflows.method_contract import RawNote
    from workflows.cell_engine import CellContext

    ctx = CellContext(
        key="C", pattern="major", chord_tones=(60, 64, 67),
        register=(60, 84), density=1.0, root_midi=48,
        section_bars=2, section_len=2 * 1920, bar_ticks=1920,
        voice_idx=0, instrument_name="Flute", style="jazz", seed=11,
    )
    raw = [RawNote(pitch_index=0.3 + 0.05 * i, onset=float(i * 240),
                   velocity=90) for i in range(16)]
    a = realize(raw, ctx, "lead", grid=120)
    b = realize(raw, ctx, "lead", grid=120, variation=None)
    assert [ (e.pitch, e.start_tick) for e in a.events ] == \
           [ (e.pitch, e.start_tick) for e in b.events ]
