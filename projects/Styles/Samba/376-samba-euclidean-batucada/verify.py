# -*- coding: utf-8 -*-
"""Verify-only: grid audit + zero-drift + silence/loudness on EXISTING renders."""
import json
import numpy as np
import mido

from sound.effects.mastering import target_for_style, measure_lufs
from sound.utils.io import read_wav

PROJECT_DIR = "/opt/data/projects/Styles/Samba/376-samba-euclidean-batucada"
STEM = "376-samba-euclidean-batucada"
TARGET = target_for_style("samba")


def silence_ratio(audio):
    mono = audio.mean(axis=1) if audio.ndim > 1 else audio
    return float(np.sum(np.abs(mono) < 0.001) / len(mono))


def true_peak_db(audio):
    return float(20 * np.log10(max(1e-9, np.max(np.abs(audio)))))


results = {}
for v in ["perfect", "humanized", "phase1"]:
    wav = f"{PROJECT_DIR}/Audio/{STEM}-{v}.wav"
    ogg = f"{PROJECT_DIR}/Audio/{STEM}-{v}.ogg"
    audio, sr = read_wav(wav)
    ilufs = float(measure_lufs(audio, sr))
    results[v] = {
        "wav_bytes": __import__("os").path.getsize(wav),
        "ogg_bytes": __import__("os").path.getsize(ogg),
        "integrated_lufs": round(ilufs, 2),
        "true_peak_db": round(true_peak_db(audio), 2),
        "silence_ratio": round(silence_ratio(audio), 4),
        "duration_s": round(len(audio) / sr, 2),
    }
    print(v, results[v], flush=True)

for v in ["perfect", "humanized"]:
    m = mido.MidiFile(f"{PROJECT_DIR}/MIDI/{STEM}-{v}.mid")
    lens = []
    for t in m.tracks[1:]:
        tt = 0
        for msg in t:
            tt += msg.time
        lens.append(tt)
    off16 = 0
    off8 = 0
    total = 0
    per_voice_off = {}
    for ti, t in enumerate(m.tracks[1:]):
        tt = 0
        voff16 = 0
        for msg in t:
            tt += msg.time
            if msg.type == "note_on" and msg.velocity > 0 and msg.channel != 9:
                total += 1
                if tt % 120 != 0:
                    off16 += 1
                    voff16 += 1
                if tt % 240 != 0:
                    off8 += 1
        per_voice_off[f"track{ti}"] = voff16
    results[v + "_grid"] = {
        "voice_tracks": len(m.tracks) - 1,
        "track_len_eq": (len(set(lens)) == 1),
        "track_len_ticks": lens[0] if lens else 0,
        "off_grid_16": off16,
        "off_grid_8": off8,
        "total_notes": total,
        "per_voice_off_16": per_voice_off,
    }
    print(v + "_grid", results[v + "_grid"], flush=True)

with open(f"{PROJECT_DIR}/Analysis/verification.json", "w") as f:
    json.dump({"target_lufs": TARGET, **results}, f, indent=2)
print("VERIFY DONE")
