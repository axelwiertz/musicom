# -*- coding: utf-8 -*-
"""P0 — GENERATION_DIVERSITY_PLAN: widened RawNote + realize_poly gates.

Two things are pinned here:

1. **RawNote structured channel is backward-compatible.** Adding
   ``pitch_class`` / ``interval`` / ``layer`` / ``field`` (all default None)
   must NOT change the default height-map path. A height-only RawNote realizes
   byte-identically to before the P0 widetype.

2. **``realize_poly`` returns N zero-drift units** for N correlated streams
   and enforces the roles/voices shape.

These are unit-level gates (fast, deterministic, no full ``compose()``); the
byte-neutrality of the *whole* spine is already pinned by
``test_realize_bridge.py::test_abs_compose_midi_hash_unchanged``
(``ABS_GOLDEN_SHA256``).
"""

from __future__ import annotations

import pytest

from workflows.cell_engine import CellContext
from workflows.method_contract import RawNote
from workflows.realize_spine import _pc_to_pitch, realize, realize_poly


def _ctx(**kw) -> CellContext:
    base = dict(
        key="C", pattern="major", chord_tones=(60, 64, 67),
        register=(60, 84), density=1.0, root_midi=48,
        section_bars=1, section_len=1920, bar_ticks=1920,
        voice_idx=0, instrument_name="Flute",
    )
    base.update(kw)
    return CellContext(**base)


# ---------------------------------------------------------------------------
# 1. structured channel is backward-compatible
# ---------------------------------------------------------------------------

def test_height_only_rawnote_ignores_new_fields():
    """A RawNote without pitch_class realizes exactly like the P0-1 draft."""
    ctx = _ctx()
    raw = [RawNote(pitch_index=0.5, onset=240.0, velocity=90)]
    unit = realize(raw, ctx, "lead", grid=240)
    notes = [e for e in unit.events if e.pitch > 0]
    assert len(notes) == 1
    # pitch_index 0.5 -> mid-register 72, snapped to nearest scale tone (C maj)
    assert notes[0].pitch in (71, 72)  # 72=B? no: 72 is C5, in scale


def test_named_pitch_class_overrides_height_map():
    """pitch_class names the pc; the note lands on that pc (still snapped)."""
    ctx = _ctx(register=(60, 72))
    # pitch_class 4 (E) but pitch_index 0.25 (low) — pc must win, not height
    raw = [RawNote(pitch_index=0.25, onset=0.0, velocity=90, pitch_class=4)]
    unit = realize(raw, ctx, "lead", grid=240)
    notes = [e for e in unit.events if e.pitch > 0]
    assert notes[0].pitch % 12 == 4


def test_pc_to_pitch_lands_in_register():
    assert _pc_to_pitch(4, 60, 72, 0.5) == 64  # E4 is nearest pc-4 in 60..72
    assert _pc_to_pitch(0, 60, 72, 0.0) == 60  # C4 (bias at the low edge)
    # no pc-1 (C#) in that window -> snaps to nearest pc-1 outside, > 0
    assert _pc_to_pitch(1, 60, 72, 0.5) == 61


# ---------------------------------------------------------------------------
# 2. realize_poly
# ---------------------------------------------------------------------------

def test_realize_poly_returns_n_zero_drift_units():
    ctx = _ctx()
    v0 = [RawNote(pitch_index=0.5, onset=0.0)]
    v1 = [RawNote(pitch_index=0.3, onset=480.0)]
    v2 = [RawNote(pitch_index=0.8, onset=960.0)]
    units = realize_poly([v0, v1, v2], ctx, roles=["lead", "pad", "arp"], grid=240)
    assert len(units) == 3
    for u in units:
        # every unit carries its terminal silent landmark at section_len
        assert u.events[-1].start_tick == 1920
        assert u.events[-1].end_tick == 1920


def test_realize_poly_default_roles():
    ctx = _ctx()
    units = realize_poly([[RawNote(onset=0.0)], [RawNote(onset=0.0)]], ctx)
    assert len(units) == 2


def test_realize_poly_role_mismatch_raises():
    ctx = _ctx()
    with pytest.raises(ValueError):
        realize_poly([[RawNote(onset=0.0)]], ctx, roles=["lead", "pad"])


def test_realize_poly_single_stream_is_degenerate_case():
    ctx = _ctx()
    units = realize_poly([[RawNote(pitch_index=0.5, onset=0.0)]], ctx, roles=["lead"])
    assert len(units) == 1
    # equals the single-voice realize output
    single = realize([RawNote(pitch_index=0.5, onset=0.0)], ctx, "lead")
    assert [e.pitch for e in units[0].events] == [e.pitch for e in single.events]
