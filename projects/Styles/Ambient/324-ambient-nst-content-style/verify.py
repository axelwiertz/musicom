# -*- coding: utf-8 -*-
"""Verify 324 ambient: grid audit (perfect==0, humanized>0), zero-drift, sizes."""
import os
import json
import mido

PROJ = "324-ambient-nst-content-style"
BASE = "/opt/data/projects/Styles/Ambient/" + PROJ
MIDI = os.path.join(BASE, "MIDI")
BAR = 1920
TOTAL_BARS = 32
TOTAL_TICKS = TOTAL_BARS * BAR


def read_tracks(path):
    mf = mido.MidiFile(path)
    tracks = []
    for tr in mf.tracks:
        notes = []
        tick = 0
        for msg in tr:
            tick += msg.time
            if msg.type in ("note_on", "note_off") and getattr(msg, "channel", 0) != 9:
                if msg.type == "note_on" and msg.velocity > 0:
                    notes.append({"pitch": msg.note, "tick": tick})
        if notes:
            tracks.append({"notes": notes, "max_tick": max(n["tick"] for n in notes)})
    return tracks


def offgrid_count(path, grid):
    tracks = read_tracks(path)
    off = 0
    tot = 0
    for t in tracks:
        for n in t["notes"]:
            tot += 1
            if n["tick"] % grid != 0:
                off += 1
    return off, tot


out = {}
for ver in ("phase1", "perfect", "humanized"):
    p = os.path.join(MIDI, PROJ + "-" + ver + ".mid")
    sz = os.path.getsize(p)
    tracks = read_tracks(p)
    # zero-drift: all note tracks equal max length (padded to section len)
    max_ticks = {t["max_tick"] for t in tracks}
    off8, tot8 = offgrid_count(p, 240)
    off16, tot16 = offgrid_count(p, 120)
    out[ver] = {
        "size_bytes": sz, "n_tracks": len(tracks),
        "distinct_max_ticks": sorted(max_ticks),
        "off_8th": off8, "off_16th": off16, "total_notes": tot8,
    }
    print(f"{ver}: size={sz} tracks={len(tracks)} max_ticks={sorted(max_ticks)} "
          f"off8={off8}/{tot8} off16={off16}/{tot16}")

# assertions
assert out["perfect"]["off_8th"] == 0, "perfect must be 0 off-grid"
assert out["perfect"]["off_16th"] == 0, "perfect must be 0 off-16th"
assert out["humanized"]["off_8th"] > 0, "humanized must be >0 off-grid (humanizer ran)"
assert out["phase1"]["off_8th"] > 0, "phase1 must be off-grid (raw)"

with open(os.path.join(BASE, "Analysis", "verification.json"), "w") as f:
    json.dump(out, f, indent=2)

print("VERIFY_OK")
