# -*- coding: utf-8 -*-
"""Regression tests for the P0/P1 layered-composition fixes (2027-01-02).

F1: abstract subset-walk harmonizer transposes to the key (not C-anchored).
F2: dynamic section count + unique section names (6-section & repeated forms).
F3: strong notes stay in-chord after time-transforming variation.
"""

import tempfile
from pathlib import Path


# --- F1: abstract harmonizer is key-transposing ---------------------------------

def test_f1_abstract_harmonizer_transposes_to_key():
    from workflows.harmony_method import AbstractHarmonizer

    bars = [4, 4, 4]
    plan_c = AbstractHarmonizer().plan("C", ["A", "B", "C"], bars, seed=7)
    plan_f = AbstractHarmonizer().plan("F", ["A", "B", "C"], bars, seed=7)
    # same walk (seed), but F is +5 semitones (tonic_offset("F") == 5)
    for cc, cf in zip(plan_c.chords, plan_f.chords):
        pcs_c = {t % 12 for t in cc.chord_tones()}
        pcs_f = {t % 12 for t in cf.chord_tones()}
        assert pcs_f == {(p + 5) % 12 for p in pcs_c}, (pcs_c, pcs_f)


# --- F2: unique names + dynamic section count --------------------------------

def test_f2_uniquify_sections():
    from workflows.musicom_workflow import _uniquify_sections

    assert _uniquify_sections(["Verse", "Verse", "Chorus", "Verse"]) == \
        ["Verse", "Verse2", "Chorus", "Verse3"]
    # already-unique names are untouched (byte-neutral for the common case)
    assert _uniquify_sections(["Intro", "Verse", "Chorus", "Bridge", "Outro"]) == \
        ["Intro", "Verse", "Chorus", "Bridge", "Outro"]


def test_f2_compose_six_sections_and_repeated_forms():
    from workflows.musicom_workflow import compose

    for form in ("through-composed", "strophic",
                 "intro-verse-chorus-verse-chorus-outro"):
        out = Path(tempfile.mkdtemp())
        r = compose(style="pop", key="C", form=form, out_dir=out,
                    seed=1, humanize=False)
        assert Path(r.midi_path).exists(), form
        assert Path(r.midi_path).stat().st_size > 40, form


# --- F3: strong notes stay in-chord after variation --------------------------

def test_f3_variation_preserves_in_chord():
    import mido  # READING ONLY (analysis)
    from workflows.musicom_workflow import compose_nightly, form_to_sections
    from workflows.harmony_method import AbstractHarmonizer
    from workflows.pitch_audit import audit_voice
    from rules.harmony import scale_pcs_for_key

    sns, bars = form_to_sections("intro-verse-chorus-bridge-outro")
    out = Path(tempfile.mkdtemp())
    r = compose_nightly(style="pop", method=None, key="C",
                        layers=("abstract", "concrete", "absolute"),
                        out_dir=out, seed=42, humanize=False, emit_phase1=False,
                        variation="style-per-bar")
    plan = AbstractHarmonizer().plan("C", sns, bars, style="pop", seed=42)
    cpb = {b: [t % 12 for t in plan.chord_at(b).chord_tones()]
           for b in range(sum(bars))}
    spc = scale_pcs_for_key("C")
    mid = mido.MidiFile(r.midi_path)
    tot = 0
    for trk in mid.tracks[1:]:
        if any(m.type == "program_change" and m.channel == 9 for m in trk):
            continue  # drums
        acc = 0
        ev = []
        for m in trk:
            acc += m.time
            if m.type == "note_on" and m.velocity > 0:
                ev.append({"pitch": m.note, "start_tick": acc})
        tot += audit_voice(ev, list(spc), chord_pcs_by_bar=cpb).strong_violations
    assert tot == 0, tot
