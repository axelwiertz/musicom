# -*- coding: utf-8 -*-
"""Render + master all 3 MIDIs (phase1/perfect/humanized) for project 370."""
import json
import os
import subprocess
import sys

sys.path.insert(0, "/opt/data/repos/musicom")

from sound.render.fluidsynth import discover_soundfont
from sound.effects.mastering import master, target_for_style
from sound.utils.io import read_wav, write_wav
from utilities.env import fluidsynth_bin

import numpy as np

SF = discover_soundfont()
FS = fluidsynth_bin()
BPM = 66

BASE = "/opt/data/projects/Styles/Classical/370-tintinnabuli-classical"
MIDI_DIR = os.path.join(BASE, "MIDI")
AUDIO_DIR = os.path.join(BASE, "Audio")
PROJECT = "370-tintinnabuli-classical"
STYLE = "classical"

results = {}
for label in ("phase1", "perfect", "humanized"):
    midi = os.path.join(MIDI_DIR, f"{PROJECT}-{label}.mid")
    wav = os.path.join(AUDIO_DIR, f"{PROJECT}-{label}.wav")
    ogg = os.path.join(AUDIO_DIR, f"{PROJECT}-{label}.ogg")

    # render (dry -R no -C no for clean bar-silence; -g 1.2 tail-safe)
    cmd = [FS, "-ni", "-g", "1.2", "-R", "no", "-C", "no", "-F", wav, SF, midi]
    subprocess.run(cmd, capture_output=True, timeout=600)
    assert os.path.getsize(wav) > 1000, f"render failed {label}"

    # master to genre LUFS target
    audio, sr = read_wav(wav)
    target = target_for_style(STYLE)
    mastered, rep = master(audio, target_lufs=target, ceiling_db=-1.0,
                           sample_rate=sr)
    write_wav(wav, mastered, sr, normalize=False)

    # silence ratio + duration (post-master)
    mono = mastered.mean(axis=1) if mastered.ndim > 1 else mastered
    silence_ratio = float((np.abs(mono) < 0.001).sum()) / len(mono)
    duration = len(mono) / sr

    # OGG encode
    subprocess.run(["ffmpeg", "-y", "-i", wav, "-codec:a", "libopus",
                    "-application", "voip", "-b:a", "48k", ogg,
                    "-loglevel", "error"], capture_output=True)
    assert os.path.getsize(ogg) > 40, f"ogg failed {label}"

    results[label] = {
        "lufs": round(rep["integrated_lufs"], 2),
        "dbtp": round(rep["true_peak_db"], 2),
        "target": target,
        "silence_ratio_pct": round(silence_ratio * 100, 1),
        "duration_sec": round(duration, 1),
        "wav_bytes": os.path.getsize(wav),
        "ogg_bytes": os.path.getsize(ogg),
    }
    print(f"{label}: LUFS={results[label]['lufs']} dBTP={results[label]['dbtp']} "
          f"silence={results[label]['silence_ratio_pct']}% "
          f"dur={results[label]['duration_sec']}s", flush=True)

with open(os.path.join(AUDIO_DIR, "render_stats.json"), "w") as f:
    json.dump(results, f, indent=2)
print("RENDER DONE")
