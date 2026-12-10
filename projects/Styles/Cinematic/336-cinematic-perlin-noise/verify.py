# -*- coding: utf-8 -*-
"""Verify 336 outputs: sizes, zero-drift, off-grid (perfect=0, humanized>0)."""
import os
import json
import mido

BASE = "/opt/data/projects/Styles/Cinematic/336-cinematic-perlin-noise"
MIDI_DIR = os.path.join(BASE, "MIDI")
AUDIO_DIR = os.path.join(BASE, "Audio")
PROJECT = "336-cinematic-perlin-noise"


def grid_audit(midi_path, grid=240):
    mf = mido.MidiFile(midi_path)
    off = 0
    tot = 0
    abs_tick_len = {}
    for i, track in enumerate(mf.tracks):
        t = 0
        for msg in track:
            t += msg.time
            if msg.type == "note_on" and msg.velocity > 0:
                if msg.channel != 9:
                    tot += 1
                    if t % grid != 0:
                        off += 1
        abs_tick_len[i] = t
    return off, tot, abs_tick_len


report = {}
for label in ["phase1", "perfect", "humanized"]:
    midi = os.path.join(MIDI_DIR, f"{PROJECT}-{label}.mid")
    sz = os.path.getsize(midi)
    off, tot, abslens = grid_audit(midi)
    note_lens = [v for k, v in abslens.items() if v > 0]
    drift = len(set(note_lens))
    ogg = os.path.join(AUDIO_DIR, f"{PROJECT}-{label}.ogg")
    ogg_sz = os.path.getsize(ogg) if os.path.exists(ogg) else 0
    report[label] = {
        "midi_bytes": sz,
        "ogg_bytes": ogg_sz,
        "off_grid_8th": off,
        "total_pitched": tot,
        "unique_track_lengths": drift,
    }
    print(f"[{label}] midi={sz}B ogg={ogg_sz}B off-8th={off}/{tot} "
          f"unique_track_lengths={drift}")

assert report["perfect"]["off_grid_8th"] == 0, "perfect must be 0 off-grid"
assert report["humanized"]["off_grid_8th"] > 0, "humanized must be >0 off-grid"
assert report["perfect"]["unique_track_lengths"] <= 1, "zero-drift violated (perfect)"
assert report["humanized"]["unique_track_lengths"] <= 1, "zero-drift violated (humanized)"

for label in report:
    assert report[label]["midi_bytes"] > 40
    assert report[label]["ogg_bytes"] > 40

with open(os.path.join(AUDIO_DIR, "verify_report.json"), "w") as f:
    json.dump(report, f, indent=2)

print("ALL CHECKS PASS.")
