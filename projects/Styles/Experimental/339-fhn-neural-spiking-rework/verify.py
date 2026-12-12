# -*- coding: utf-8 -*-
"""Verify 339-fhn-neural-spiking-rework (read-only mido audit + render).

READING ONLY (analysis) — no MIDI authoring here.
"""
import json
import os
import numpy as np
import mido  # READING ONLY (analysis)

BASE = "339-fhn-neural-spiking-rework"
MIDI_DIR = f"/opt/data/projects/Styles/Experimental/{BASE}/MIDI"
AUDIO_DIR = f"/opt/data/projects/Styles/Experimental/{BASE}/Audio"
ANALYSIS_DIR = f"/opt/data/projects/Styles/Experimental/{BASE}/Analysis"

KEY_PCS = {4, 6, 7, 9, 11, 0, 2}  # E natural minor pcs


def degree_chord_pcs(degree):
    from rules.progression import Scale7ChordDegree
    intervals = [0, 2, 3, 5, 7, 8, 10]
    root = Scale7ChordDegree.get_diatonic_note(52, intervals, degree)
    third = Scale7ChordDegree.get_diatonic_note(52, intervals, degree + 2)
    fifth = Scale7ChordDegree.get_diatonic_note(52, intervals, degree + 4)
    return sorted(set(x % 12 for x in (root, third, fifth)))


# per-bar degree mapping (sections flatten)
SECTIONS = [2, 4, 2, 4, 2, 4, 4, 2]
DEGREES = [0, 0, 0, 3, 4, 0, 3, 6, 6, 3, 0, 5, 2, 5, 4, 6, 3, 0, 6, 3, 0, 5, 0, 0]
BAR = 1920
BAR_PCS = [set(degree_chord_pcs(d)) for d in DEGREES]


def audit(path):
    mid = mido.MidiFile(path)
    lengths = []
    for t in mid.tracks:
        end = 0
        for m in t:
            end += m.time
        lengths.append(end)
    voice_lengths = lengths[1:]
    zero_drift = len(set(voice_lengths)) == 1
    # onset audits
    off_grid = 0
    scale_viol = 0
    chord_viol = 0
    pitched_onsets = 0
    for t in mid.tracks[1:]:
        abs_t = 0
        for m in t:
            abs_t += m.time
            if m.type == "note_on" and m.velocity > 0:
                if m.channel == 9:
                    continue  # drums unpitched
                pitched_onsets += 1
                if not (abs_t % 120 == 0 or abs_t % 240 == 0):
                    off_grid += 1
                pc = m.note % 12
                if pc not in KEY_PCS:
                    scale_viol += 1
                bar = abs_t // BAR
                if bar >= len(BAR_PCS):
                    bar = len(BAR_PCS) - 1
                if pc not in BAR_PCS[bar]:
                    chord_viol += 1
    return {
        "path": path,
        "bytes": os.path.getsize(path),
        "n_tracks": len(mid.tracks),
        "voice_lengths": voice_lengths,
        "zero_drift": zero_drift,
        "pitched_onsets": pitched_onsets,
        "off_grid": off_grid,
        "scale_violations": scale_viol,
        "chord_violations": chord_viol,
    }


if __name__ == "__main__":
    report = {}
    for tag in ["phase1", "perfect", "humanized"]:
        p = os.path.join(MIDI_DIR, f"{BASE}-{tag}.mid")
        r = audit(p)
        r["size_ok"] = r["bytes"] > 40
        report[tag] = r
        print(f"=== {tag} ===")
        print(json.dumps({k: v for k, v in r.items() if k != 'path'}, indent=2))

    with open(os.path.join(ANALYSIS_DIR, "verify.json"), "w") as f:
        json.dump(report, f, indent=2)

    # sanity assertions for the report
    assert report["perfect"]["off_grid"] == 0, "perfect must be 0 off-grid"
    assert report["perfect"]["scale_violations"] == 0
    assert report["perfect"]["chord_violations"] == 0
    assert report["perfect"]["zero_drift"]
    assert report["humanized"]["zero_drift"]
    assert report["humanized"]["off_grid"] > 0, "humanized must show jitter"
    print("\nALL AUDIT ASSERTIONS PASSED")
