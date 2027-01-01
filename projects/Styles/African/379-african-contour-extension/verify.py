# -*- coding: utf-8 -*-
"""Read-only audit of 379 outputs: zero-drift, off-grid, tiered harmony."""

import os
import json
import sys

import mido

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import compose as C  # reuse PLAN / bar_palette / SCALE_PCS / constants

from structures import MusicEvent  # noqa: E402
from workflows.pitch_audit import audit_voice  # noqa: E402

PROJ = "/opt/data/repos/musicom/projects/Styles/African/379-african-contour-extension"
MIDI_DIR = os.path.join(PROJ, "MIDI")
ANALYSIS_DIR = os.path.join(PROJ, "Analysis")


def parse(mid_path):
    mid = mido.MidiFile(mid_path)
    tracks = mid.tracks
    # track 0 = conductor/tempo; others = voices
    voice_data = []
    for ti, tr in enumerate(tracks):
        abs_t = 0
        notes = []     # (pitch, start_tick, end_tick, velocity)
        max_end = 0
        ch = None
        for msg in tr:
            abs_t += msg.time
            if msg.type == "program_change":
                ch = msg.channel
            if msg.type == "note_on" and msg.velocity > 0:
                notes.append([msg.note, abs_t, None, msg.velocity])
                if ch is None:
                    ch = msg.channel
            elif msg.type == "note_off" or (msg.type == "note_on" and msg.velocity == 0):
                # match to open note
                for n in notes:
                    if n[1] is not None and n[2] is None and n[0] == msg.note:
                        n[2] = abs_t
                        max_end = max(max_end, abs_t)
                        break
        # track length = max end tick (or last abs)
        length = max(max_end, abs_t) if notes else abs_t
        voice_data.append({"track": ti, "channel": ch, "notes": notes,
                           "length": length, "n_notes": len([n for n in notes if n[2] is not None])})
    return voice_data


def audit_file(mid_path, phase_label):
    vd = parse(mid_path)
    # zero-drift: non-conductor tracks equal length
    lengths = [v["length"] for v in vd[1:]]
    zero_drift = len(set(lengths)) == 1
    # off-grid (pitched, exclude ch 9)
    off16 = 0
    offgrid = 0
    pitched_onsets = 0
    for v in vd[1:]:
        if v["channel"] == 9:
            continue
        for n in v["notes"]:
            if n[2] is None:
                continue
            on = n[1]
            pitched_onsets += 1
            if on % 120 != 0:
                off16 += 1
            if on % 120 != 0 and on % 240 != 0:
                offgrid += 1

    # tiered harmony (perfect + humanized only)
    tier = {}
    if phase_label != "phase1":
        chord_by_bar = {b: list(C.bar_palette(b)[1]) for b in range(C.N_BARS)}
        for v in vd[1:]:
            if v["channel"] == 9:
                continue
            events = [MusicEvent(pitch=n[0], volume=n[3],
                                 start_tick=n[1], end_tick=n[2] or n[1] + 1)
                      for n in v["notes"] if n[2] is not None]
            r = audit_voice(events, C.SCALE_PCS, chord_pcs_by_bar=chord_by_bar,
                            strong_grid=C.STRONG, bar_ticks=C.BAR_TICKS, grid=240)
            tier[v["track"]] = {
                "audible": r.audible, "strong_ok": r.strong_ok,
                "weak_in_scale": r.weak_in_scale,
                "untagged_out_of_scale": r.untagged_out_of_scale,
                "tagged_non_resolving": r.tagged_non_resolving,
                "strong_violations": r.strong_violations,
                "collisions": r.collisions, "passes": r.passes,
            }

    return {
        "file": os.path.basename(mid_path),
        "size": os.path.getsize(mid_path),
        "n_tracks": len(vd),
        "voice_lengths": lengths,
        "zero_drift": zero_drift,
        "pitched_onsets": pitched_onsets,
        "off_grid_16": off16,
        "off_grid_8": offgrid,
        "tiered": tier,
    }


def main():
    results = {}
    for label, name in [
        ("phase1", "379-african-contour-extension-phase1.mid"),
        ("perfect", "379-african-contour-extension-perfect.mid"),
        ("humanized", "379-african-contour-extension-humanized.mid"),
    ]:
        p = os.path.join(MIDI_DIR, name)
        results[label] = audit_file(p, label)

    out = os.path.join(ANALYSIS_DIR, "audit.json")
    with open(out, "w") as f:
        json.dump(results, f, indent=2)

    for label, r in results.items():
        if label == "phase1":
            print(f"[{label}] tracks={r['n_tracks']} zero_drift={r['zero_drift']} "
                  f"off16={r['off_grid_16']}")
        else:
            t = r["tiered"]
            agg = {k: sum(x[k] for x in t.values())
                   for k in ("untagged_out_of_scale", "tagged_non_resolving", "strong_violations")}
            print(f"[{label}] tracks={r['n_tracks']} zero_drift={r['zero_drift']} "
                  f"off16={r['off_grid_16']} off8={r['off_grid_8']} "
                  f"tiered={agg}")
    print("wrote", out)


if __name__ == "__main__":
    main()
