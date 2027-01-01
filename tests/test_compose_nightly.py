# -*- coding: utf-8 -*-
"""compose_nightly() — the generic cron entry point (option A).

Pins three things:

1. Concrete methods (registry adapter) route uniformly through the shared
   spine + emit a phase-1 draft + stay zero-drift.
2. Spec-only methods route through an injected ``raw_fn`` — no bespoke fill.
3. Spec-only without ``raw_fn`` refuses (raises) rather than silently
   collapsing onto a default method (the false-diversity trap).

All engineered for a byte-neutral default compose(): the golden gates (test
_realize_bridge / test_harness_golden) must stay green, so these tests only
exercise the opt-in path.
"""

from __future__ import annotations

import tempfile

import pytest

from workflows.method_contract import RawNote
from workflows.musicom_workflow import compose, compose_nightly


def _spec_raw_fn(ctx, sname, section_idx, role):
    """A minimal spec-only method's raw generation (prose -> code)."""
    n = ctx.section_bars * 4
    return [RawNote(pitch_index=0.3 + 0.08 * (i % 5), onset=float(i * 240),
                    velocity=90) for i in range(n)]


def test_compose_nightly_concrete_method():
    with tempfile.TemporaryDirectory() as d:
        r = compose_nightly(style="pop", method="002", seed=7, out_dir=d,
                            humanize=False)
        assert len(open(r.midi_path, "rb").read()) > 40
        # phase-1 draft emitted alongside
        assert r.phase1_midi_path
        assert open(r.phase1_midi_path, "rb").read()


def test_compose_nightly_differs_from_style_filler_default():
    """Routing a method must actually change the material (not the default fill)."""
    with tempfile.TemporaryDirectory() as d1, tempfile.TemporaryDirectory() as d2:
        r_def = compose(style="pop", method="001", seed=7, out_dir=d1,
                        humanize=False, intensity="form")
        r_meth = compose_nightly(style="pop", method="002", seed=7, out_dir=d2,
                                 humanize=False, intensity="form")
        a = open(r_def.midi_path, "rb").read()
        b = open(r_meth.midi_path, "rb").read()
    assert a != b


def test_compose_nightly_is_zero_drift():
    import mido
    with tempfile.TemporaryDirectory() as d:
        r = compose_nightly(style="pop", method="002", seed=7, out_dir=d,
                            humanize=False)
        mid = mido.MidiFile(r.midi_path)
        lens = {sum(m.time for m in t) for t in mid.tracks[1:]}
    # voice tracks all equal length (track 0 is the conductor)
    assert len(lens) == 1, lens


def test_compose_nightly_spec_only_via_raw_fn():
    with tempfile.TemporaryDirectory() as d:
        r = compose_nightly(style="pop", method="999", seed=5, out_dir=d,
                            humanize=False, raw_fn=_spec_raw_fn)
        assert len(open(r.midi_path, "rb").read()) > 40
        assert r.phase1_midi_path          # raw draft emitted from raw_fn


def test_compose_nightly_spec_only_without_raw_fn_raises():
    with pytest.raises(ValueError):
        compose_nightly(style="pop", method="999", seed=5, humanize=False)


def test_compose_unchanged_default_still_byte_neutral_path():
    """compose() with the new raw_fn/section_methods params but OFF stays sane."""
    with tempfile.TemporaryDirectory() as d:
        r = compose(style="pop", method="001", seed=7, out_dir=d, humanize=False)
        assert len(open(r.midi_path, "rb").read()) > 40


def test_method_driven_lead_ramps_with_intensity():
    """The intensity arc reaches METHOD-driven voices, not just drums.

    Regression for the flat-ramp bug (cron piece 381): a concrete method used
    to emit at flat density, so the per-bar onset count was ~constant. The
    fix threads ctx.intensity into each method adapter's density gate.
    """
    import mido
    from collections import Counter

    with tempfile.TemporaryDirectory() as d:
        r = compose_nightly(style="pop", method="002", seed=7, out_dir=d,
                            humanize=False)
        mid = mido.MidiFile(r.midi_path)
    for trk in mid.tracks[1:]:  # first pitched (non-drum) track = lead
        if any(m.type == "program_change" and m.channel == 9 for m in trk):
            continue
        t = 0
        ons = []
        for m in trk:
            t += m.time
            if m.type == "note_on" and m.velocity > 0:
                ons.append(t)
        if not ons:
            continue
        c = Counter(o // 1920 for o in ons)
        seq = [c[b] for b in range(max(c) + 1)]
        assert len(set(seq)) > 1, f"method lead should ramp, got {seq}"
        break
