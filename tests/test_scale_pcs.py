# -*- coding: utf-8 -*-
"""scale_pcs_for_key — key-correct weak-note scale snap.

compose() historically hardcoded pattern="major" (C-major pitch classes) for the
weak-note scale snap, so any non-C key (F/G/D/Bb + relative minors) snapped
passing tones off-key. ``scale_pcs_for_key`` transposes the correct mode's
pitch-class set to the key's tonic; realize_spine consumes it via
``CellContext.scale_pcs`` (falling back to the C-anchored default when unset,
keeping key="C" byte-identical).
"""

from __future__ import annotations

import tempfile

from rules.harmony import scale_pcs_for_key


def test_scale_pcs_major_keys():
    assert set(scale_pcs_for_key("C")) == {0, 2, 4, 5, 7, 9, 11}
    assert set(scale_pcs_for_key("F")) == {0, 2, 4, 5, 7, 9, 10}   # Bb not B
    assert set(scale_pcs_for_key("G")) == {0, 2, 4, 6, 7, 9, 11}   # F#


def test_scale_pcs_minor_keys():
    # Am is the relative minor of C -> same pc set as C major
    assert set(scale_pcs_for_key("Am")) == {0, 2, 4, 5, 7, 9, 11}
    # Em = E natural minor {E F# G A B C D}
    assert set(scale_pcs_for_key("Em")) == {0, 2, 4, 6, 7, 9, 11}


def test_scale_pcs_distinguishes_major_from_its_minor():
    # C major vs C minor differ (E vs Eb, A vs Ab, B vs Bb)
    assert set(scale_pcs_for_key("C")) != set(scale_pcs_for_key("Cm"))
    assert set(scale_pcs_for_key("Cm")) == {0, 2, 3, 5, 7, 8, 10}


def test_compose_non_c_key_produces_in_key_weak_notes():
    """compose with key='F' must snap weak notes to F major (no stray B natural)."""
    import mido
    from workflows.musicom_workflow import compose_nightly

    f_pcs = {0, 2, 4, 5, 7, 9, 10}
    with tempfile.TemporaryDirectory() as d:
        r = compose_nightly(style="pop", method="002", key="F", seed=7,
                            out_dir=d, humanize=False)
        mid = mido.MidiFile(r.midi_path)
    # collect every pitched note's pitch class (exclude ch9 drums)
    pcs = set()
    for trk in mid.tracks[1:]:
        is_drum = any(m.type == "program_change" and m.channel == 9 for m in trk)
        if is_drum:
            continue
        for m in trk:
            if m.type == "note_on" and m.velocity > 0:
                pcs.add(m.note % 12)
    # weak + strong notes must all sit inside F-major pitch classes
    assert pcs <= f_pcs, (sorted(pcs), sorted(f_pcs))
