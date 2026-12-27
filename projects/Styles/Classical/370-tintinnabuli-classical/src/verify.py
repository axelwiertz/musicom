# -*- coding: utf-8 -*-
"""Verify project 370 -- read back MIDIs, report grid + zero-drift."""
import json
import os
import sys

sys.path.insert(0, "/opt/data/repos/musicom")
import mido  # READ-ONLY analysis

BASE = "/opt/data/projects/Styles/Classical/370-tintinnabuli-classical"
MIDI_DIR = os.path.join(BASE, "MIDI")
PROJECT = "370-tintinnabuli-classical"

def audit_midi(path):
    mid = mido.MidiFile(path)
    # per-track absolute onsets (non-drum), track lengths
    track_lengths = {}
    track_onsets = {}
    for ti, track in enumerate(mid.tracks):
        abs_tick = 0
        max_tick = 0
        onsets = []
        is_drum = False
        for msg in track:
            abs_tick += msg.time
            if msg.type == "program_change" and msg.channel == 9:
                is_drum = True
            if msg.type == "note_on" and msg.velocity > 0:
                max_tick = max(max_tick, abs_tick)
                if msg.channel != 9:
                    onsets.append(abs_tick)
            elif msg.type == "note_off":
                max_tick = max(max_tick, abs_tick)
        if max_tick > 0:
            track_lengths[ti] = max_tick
        if onsets:
            track_onsets[ti] = onsets
    all_onsets = [o for ons in track_onsets.values() for o in ons]
    off16 = [o for o in all_onsets if o % 120 != 0]
    off8 = [o for o in all_onsets if o % 240 != 0]
    return {
        "n_onsets": len(all_onsets),
        "off16": len(off16),
        "off8": len(off8),
        "distinct_track_lengths": len(set(track_lengths.values())),
    }

res = {}
for label in ("perfect", "humanized", "phase1"):
    p = os.path.join(MIDI_DIR, f"{PROJECT}-{label}.mid")
    res[label] = audit_midi(p)
    print(f"{label}: sizes={os.path.getsize(p)}B "
          f"off16={res[label]['off16']}/{res[label]['n_onsets']} "
          f"off8={res[label]['off8']}/{res[label]['n_onsets']} "
          f"track_lengths={res[label]['distinct_track_lengths']}")

with open(os.path.join(BASE, "Analysis", "verify.json"), "w") as f:
    json.dump(res, f, indent=2)
print("VERIFY DONE")
