# -*- coding: utf-8 -*-
"""Verify 340-reggae-vuza-canon: grid audit + zero-drift readback."""
import os
import json
import mido

PROJECT = "340-reggae-vuza-canon"
BASE = "/opt/data/projects/Styles/Reggae/" + PROJECT
MIDI_DIR = os.path.join(BASE, "MIDI")

GRIDS = [("16th", 120), ("8th", 240)]

results = {}
for tag in ("phase1", "perfect", "humanized"):
    p = os.path.join(MIDI_DIR, f"{PROJECT}-{tag}.mid")
    assert os.path.getsize(p) > 40, f"{tag} empty"
    mf = mido.MidiFile(p)
    tpb = mf.ticks_per_beat
    track_lens = []
    per_track = {}
    for ti, tr in enumerate(mf.tracks):
        # identify channel 9 (drums) by program? drums are ch9; just report pitced vs ch9
        t = 0
        notes = []
        is_drum = False
        for msg in tr:
            t += msg.time
            if msg.type == "note_on" and msg.velocity > 0:
                if msg.channel == 9:
                    is_drum = True
                else:
                    notes.append((msg.note, t))
        track_lens.append(t)
        if notes:
            per_track[f"track{ti}"] = {"n": len(notes), "drum": is_drum}
    maxlen = max(track_lens)
    drift = len({l for l in track_lens if l > 10})
    # off-grid over all pitched onsets
    pitched_onsets = []
    for tr in mf.tracks:
        t = 0
        for msg in tr:
            t += msg.time
            if msg.type == "note_on" and msg.velocity > 0 and msg.channel != 9:
                pitched_onsets.append(t)
    r = {"tpb": tpb, "tracks": len(mf.tracks), "measurable_track_lens": maxlen,
         "distinct_lens": drift, "zero_drift": drift <= 1,
         "n_pitched_onsets": len(pitched_onsets),
         "per_track": per_track}
    for gname, g in GRIDS:
        off = sum(1 for o in pitched_onsets if o % g != 0)
        r[f"off_{gname}"] = off
    results[tag] = r
    print(f"[{tag}] tracks={len(mf.tracks)} drift_nlens={drift} "
          f"pitched={len(pitched_onsets)} "
          f"off16={r['off_16th']} off8={r['off_8th']}")

# asserts
assert results["perfect"]["off_16th"] == 0, "perfect must be 0 off-16th"
assert results["humanized"]["off_16th"] > 0, "humanized must show jitter"
assert results["phase1"]["off_16th"] > 0, "phase1 raw must be off-grid"

ok = (results["perfect"]["zero_drift"] and
      results["humanized"]["zero_drift"] and
      results["phase1"]["zero_drift"])
print("ZERO-DRIFT ALL:", ok)
assert ok

with open(os.path.join(BASE, "Analysis", "verify.json"), "w") as f:
    json.dump(results, f, indent=2)
print("VERIFY OK")
