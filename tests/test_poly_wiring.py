# -*- coding: utf-8 -*-
"""P3 — generate_poly wiring: a poly method fills N CORRELATED voices.

GENERATION_DIVERSITY_PLAN.md §2b. Before this, ``compose()`` only ever called
``method.generate()`` (single voice), so a poly method's identity — the
*correlation between voices* — was silently dropped. ``_fill_poly_section`` now
maps one ``generate_poly`` call's N streams onto N method-driven pitch voices
(lead/bass/arp), realized into each role's register.
"""

from __future__ import annotations

import tempfile
from pathlib import Path

import mido  # READING ONLY (analysis)

from workflows.cell_engine import CellContext
from workflows.method_adapters import adapter_for
from workflows.musicom_workflow import compose


def _ctx() -> CellContext:
    return CellContext(
        key="C", pattern="major", chord_tones=(60, 64, 67),
        register=(48, 84), density=1.0, root_midi=48,
        section_bars=4, section_len=4 * 1920, bar_ticks=1920,
        voice_idx=0, instrument_name="Flute", seed=7,
    )


def test_flocking_generate_poly_returns_correlated_streams():
    m = adapter_for("031")
    streams = m.generate_poly(_ctx(), "lead")
    assert len(streams) == 3
    assert all(len(s) > 8 for s in streams)
    # correlation = the streams emit at the SAME onsets (one flock, aligned slots)
    onset_sets = [tuple(sorted(int(n.onset) for n in s)) for s in streams]
    assert len(set(onset_sets)) == 1, "flocking streams must share onset grid"


def _non_drum_tracks(midi_path):
    mid = mido.MidiFile(midi_path)
    tracks = []
    for trk in mid.tracks[1:]:
        if any(mm.type == "program_change" and mm.channel == 9 for mm in trk):
            continue
        acc = 0
        notes = []
        for mm in trk:
            acc += mm.time
            if mm.type == "note_on" and mm.velocity > 0:
                notes.append((mm.note, acc))
        if notes:
            tracks.append(notes)
    return tracks


def test_poly_method_fills_multiple_distinct_voices():
    names = ["Intro", "Verse", "Chorus", "Bridge", "Outro"]
    out = Path(tempfile.mkdtemp())
    r = compose(style="pop", key="C", sections=names,
                section_methods={n: "031" for n in names},
                out_dir=out, seed=7, humanize=False)
    tracks = _non_drum_tracks(r.midi_path)
    # flocking -> 3 correlated streams -> at least 3 non-drum voices with notes
    assert len(tracks) >= 3, len(tracks)
    # distinct voices (different registers) — not all the same pitch line
    mid_registers = {min(n for n, _ in t) // 12 for t in tracks}
    assert len(mid_registers) >= 2, mid_registers


def test_single_voice_method_still_fills_pitched_voices():
    names = ["Intro", "Verse", "Chorus", "Bridge", "Outro"]
    out = Path(tempfile.mkdtemp())
    r = compose(style="pop", key="C", sections=names,
                section_methods={n: "002" for n in names},
                out_dir=out, seed=7, humanize=False)
    tracks = _non_drum_tracks(r.midi_path)
    assert len(tracks) >= 3, len(tracks)


def test_poly_and_single_methods_differ():
    names = ["Intro", "Verse", "Chorus", "Bridge", "Outro"]
    import hashlib

    def sig(method):
        out = Path(tempfile.mkdtemp())
        r = compose(style="pop", key="C", sections=names,
                    section_methods={n: method for n in names},
                    out_dir=out, seed=7, humanize=False)
        mid = mido.MidiFile(r.midi_path)
        pitches = []
        for trk in mid.tracks[1:]:
            if any(mm.type == "program_change" and mm.channel == 9 for mm in trk):
                continue
            for mm in trk:
                if mm.type == "note_on" and mm.velocity > 0:
                    pitches.append(mm.note)
        return hashlib.md5(bytes(pitches)).hexdigest()

    assert sig("031") != sig("002") != sig("043")
