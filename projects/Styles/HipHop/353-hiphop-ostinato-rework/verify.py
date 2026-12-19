# -*- coding: utf-8 -*-
"""Readback verification for 353-hiphop-ostinato-rework (mido READ-ONLY)."""
import os
import json
import mido
import numpy as np

PROJ = "/opt/data/projects/Styles/HipHop/353-hiphop-ostinato-rework"
MIDI = os.path.join(PROJ, "MIDI")
AUDIO = os.path.join(PROJ, "Audio")
GRID = 120  # 16th
KEY_PCS = {0, 2, 4, 5, 7, 9, 11}

out = {}
for name in ["perfect", "humanized", "phase1"]:
    path = os.path.join(MIDI, f"353-hiphop-ostinato-rework-{name}.mid")
    mid = mido.MidiFile(path)
    chan = {}
    tracks = {}
    for i, tr in enumerate(mid.tracks):
        ch = None
        for m in tr:
            if hasattr(m, "channel"):
                ch = m.channel
                break
        chan[i] = ch
        t = 0
        onsets = []
        max_t = 0
        npitch = 0
        for m in tr:
            t += m.time
            if m.type == "note_on" and m.velocity > 0 and m.note != 0:
                onsets.append((m.note, t))
                npitch += 1
                max_t = max(max_t, t)
        tracks[i] = {"onsets": onsets, "max_tick": max_t, "n_notes": npitch,
                     "channel": ch, "full_len": t}
    per = {}
    tot_off = 0
    for i, t in tracks.items():
        if i == 0:
            continue
        off16 = [tick for (note, tick) in t["onsets"] if tick % GRID != 0]
        tot_off += len(off16)
        per[i] = {"n": t["n_notes"], "off16": len(off16),
                  "max_tick": t["max_tick"], "channel": t["channel"]}
    # zero-drift: voice tracks (all but track 0) must have equal FULL padded
    # length (terminal landmark note_off included), NOT last-audible-note tick.
    vlen = [t["full_len"] for i, t in tracks.items() if i != 0]
    out[name] = {"tracks": per, "voice_full_lengths": vlen,
                 "zero_drift": len(set(vlen)) == 1, "off16_total": tot_off}
    print(name, "| tracks:", per)
    print(name, "| voice full lengths:", vlen, "=> zero-drift:", len(set(vlen)) == 1)

with open(os.path.join(PROJ, "Analysis", "readback.json"), "w") as f:
    json.dump(out, f, indent=2)

perf = out["perfect"]
hum = out["humanized"]
tot_off_perfect = perf["off16_total"]
tot_off_hum = hum["off16_total"]
print("\nperfect total off-grid(16th):", tot_off_perfect)
print("humanized total off-grid(16th):", tot_off_hum)
assert tot_off_perfect == 0, "perfect has off-grid onsets!"
assert tot_off_hum > 0, "humanized shows no off-grid -> humanizer did not run!"

# track count check (excluding tempo track 0)
n_voice = len(perf["tracks"])
assert n_voice >= 4, f"fewer than 4 voice tracks: {n_voice}"
print("voice track count:", n_voice)

# silence check on mastered renders
stats = json.load(open(os.path.join(AUDIO, "master_stats.json")))
for name, s in stats.items():
    print(f"[{name}] silence={s['silence_ratio']:.4f} LUFS={s['integrated_lufs']} "
          f"true_peak={s['true_peak_db']}")
    assert s["silence_ratio"] < 0.30, f"{name} too silent ({s['silence_ratio']})"

print("VERIFY OK")
