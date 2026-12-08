# -*- coding: utf-8 -*-
"""Read-only verification audit of 331-marilou-vacation-rework MIDIs."""
import mido  # READING ONLY (analysis)
import json, os

PROJ = "/opt/data/projects/Styles/Country/331-marilou-vacation-rework"
KEY_PCS = {7, 9, 11, 0, 2, 4, 6}
DEGREE_PCS = {
    "I":  {7, 11, 2}, "ii": {9, 0, 4}, "IV": {0, 4, 7},
    "V":  {2, 6, 9},  "vi": {4, 7, 11},
}
BAR = 1920
# bar -> degree (flattened 24-bar plan)
SECTIONS = [
    ("Intro", 2, ["I", "IV"]), ("VerseA", 4, ["I", "V", "vi", "IV"]),
    ("VerseB", 4, ["I", "V", "vi", "IV"]), ("Chorus", 4, ["I", "vi", "IV", "V"]),
    ("Bridge", 4, ["vi", "IV", "ii", "V"]), ("Chorus2", 4, ["I", "vi", "IV", "V"]),
    ("Outro", 2, ["V", "I"]),
]
BAR_DEG = []
for _, nb, degs in SECTIONS:
    BAR_DEG.extend(degs)


def analyze(path):
    m = mido.MidiFile(path)
    voice_tracks = m.tracks[1:]
    lengths = []
    for t in voice_tracks:
        tick = 0
        for msg in t:
            tick += msg.time
        lengths.append(tick)
    # onsets
    offgrid = 0
    scale_viol = 0
    chord_viol = 0
    n_pitched = 0
    for t in voice_tracks:
        ch = None
        for msg in t:
            if msg.type == "program_change":
                ch = msg.channel
        tick = 0
        for msg in t:
            tick += msg.time
            if msg.type == "note_on" and msg.velocity > 0:
                if ch == 9:
                    tick += 0
                    continue  # skip drums
                n_pitched += 1
                if tick % 120 != 0:
                    offgrid += 1
                pc = msg.note % 12
                if pc not in KEY_PCS:
                    scale_viol += 1
                bar = tick // BAR
                if 0 <= bar < len(BAR_DEG):
                    if pc not in DEGREE_PCS[BAR_DEG[bar]]:
                        chord_viol += 1
    return {
        "path": os.path.basename(path),
        "size": os.path.getsize(path),
        "n_voice_tracks": len(voice_tracks),
        "track_lengths": lengths,
        "zero_drift": len(set(lengths)) == 1,
        "n_pitched": n_pitched,
        "offgrid": offgrid,
        "scale_viol": scale_viol,
        "chord_viol": chord_viol,
    }


if __name__ == "__main__":
    for name in ["331-marilou-vacation-rework-perfect.mid",
                 "331-marilou-vacation-rework-humanized.mid",
                 "331-marilou-vacation-rework-phase1.mid"]:
        r = analyze(os.path.join(PROJ, "MIDI", name))
        print(json.dumps(r))
