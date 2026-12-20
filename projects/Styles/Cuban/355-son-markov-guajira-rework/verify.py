# -*- coding: utf-8 -*-
"""Readback verification for 355-son-markov-guajira-rework (mido READ-ONLY)."""
import os
import json
import mido
import numpy as np

PROJ = "/opt/data/projects/Styles/Cuban/355-son-markov-guajira-rework"
MIDI = os.path.join(PROJ, "MIDI")
AUDIO = os.path.join(PROJ, "Audio")
GRID = 120  # 16th
KEY_PCS = {9, 11, 0, 2, 4, 5, 7}

out = {}
for name in ["perfect", "humanized", "phase1"]:
    path = os.path.join(MIDI, f"355-son-markov-guajira-rework-{name}.mid")
    mid = mido.MidiFile(path)
    tracks = {}
    for i, tr in enumerate(mid.tracks):
        ch = None
        for m in tr:
            if hasattr(m, "channel"):
                ch = m.channel
                break
        t = 0
        onsets = []
        max_t = 0
        for m in tr:
            t += m.time
            if m.type == "note_on" and m.velocity > 0 and m.note != 0:
                onsets.append((m.note, t))
                max_t = max(max_t, t)
        tracks[i] = {"onsets": onsets, "max_tick": max_t,
                     "full_len": t, "channel": ch}
    per = {}
    tot_off = 0
    for i, t in tracks.items():
        if i == 0:
            continue
        off16 = [tick for (note, tick) in t["onsets"] if tick % GRID != 0]
        tot_off += len(off16)
        per[i] = {"n_notes": len(t["onsets"]), "off16": len(off16),
                  "max_tick": t["max_tick"], "channel": t["channel"]}
    vlen = [t["full_len"] for i, t in tracks.items() if i != 0]
    out[name] = {"tracks": per, "voice_full_lengths": vlen,
                 "zero_drift": len(set(vlen)) == 1, "off16_total": tot_off}
    print(name, "| tracks:", per)
    print(name, "| voice full lengths:", vlen, "=> zero-drift:", len(set(vlen)) == 1)

with open(os.path.join(PROJ, "Analysis", "readback.json"), "w") as f:
    json.dump(out, f, indent=2)

perf = out["perfect"]
hum = out["humanized"]
print("\nperfect total off-grid(16th):", perf["off16_total"])
print("humanized total off-grid(16th):", hum["off16_total"])
assert perf["off16_total"] == 0, "perfect has off-grid onsets!"
assert hum["off16_total"] > 0, "humanized shows no off-grid -> humanizer did not run!"

n_voice = len(perf["tracks"])
assert n_voice >= 4, f"fewer than 4 voice tracks: {n_voice}"
print("voice track count:", n_voice)
print("perfect zero-drift:", perf["zero_drift"])
print("humanized zero-drift:", hum["zero_drift"])
assert perf["zero_drift"] and hum["zero_drift"], "zero-drift FAIL"

stats = json.load(open(os.path.join(AUDIO, "master_stats.json")))
for name, s in stats.items():
    print(f"[{name}] silence={s['silence_ratio']:.4f} LUFS={s['integrated_lufs']} "
          f"true_peak={s['true_peak_db']} dur={s['duration_seconds']:.2f}s")
    assert s["silence_ratio"] < 0.30, f"{name} too silent ({s['silence_ratio']})"

print("VERIFY OK")
