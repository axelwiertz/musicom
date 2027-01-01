# -*- coding: utf-8 -*-
"""Render (FluidSynth CLID) + master + OGG encode for 379 outputs."""

import os
import subprocess
import json

import numpy as np

from sound.render.fluidsynth import discover_soundfont
from sound.effects.mastering import master, target_for_style
from sound.utils.io import read_wav, write_wav

PROJ = "/opt/data/repos/musicom/projects/Styles/African/379-african-contour-extension"
MIDI_DIR = os.path.join(PROJ, "MIDI")
AUDIO_DIR = os.path.join(PROJ, "Audio")
ANALYSIS_DIR = os.path.join(PROJ, "Analysis")

FLUID = "/opt/data/micromamba/envs/musicom/bin/fluidsynth"
SF = discover_soundfont()
TARGET = target_for_style("African")
SR = 44100

NAMES = [
    ("phase1", "379-african-contour-extension-phase1.mid"),
    ("perfect", "379-african-contour-extension-perfect.mid"),
    ("humanized", "379-african-contour-extension-humanized.mid"),
]

stats = {}
for label, mid_name in NAMES:
    mid = os.path.join(MIDI_DIR, mid_name)
    wav = os.path.join(AUDIO_DIR, mid_name.replace(".mid", ".wav"))
    ogg = os.path.join(AUDIO_DIR, mid_name.replace(".mid", ".ogg"))

    # 1. render raw
    cmd = [FLUID, "-ni", "-g", "1.2", "-R", "no", "-C", "no",
           "-F", wav, SF, mid]
    r = subprocess.run(cmd, capture_output=True, text=True)
    assert os.path.getsize(wav) > 40, f"render empty: {label}\n{r.stderr[-2000:]}"

    # 2. master
    audio, sr = read_wav(wav)
    mono_for_sil = audio.mean(axis=1)
    mastered, rep = master(audio, target_lufs=TARGET, ceiling_db=-1.0,
                           sample_rate=sr)
    write_wav(wav, mastered, sr, normalize=False)

    # 3. silence on mastered
    mono = mastered.mean(axis=1) if mastered.ndim == 2 else mastered
    silent = float(np.sum(np.abs(mono) < 0.001) / len(mono))

    # 4. ogg
    subprocess.run(["ffmpeg", "-y", "-i", wav, "-codec:a", "libopus",
                    "-application", "audio", "-b:a", "96k", ogg],
                   capture_output=True, text=True)
    assert os.path.getsize(ogg) > 40, f"ogg empty: {label}"

    stats[label] = {
        "mid": mid_name,
        "wav_bytes": os.path.getsize(wav),
        "ogg_bytes": os.path.getsize(ogg),
        "duration_seconds": round(len(mono) / sr, 2),
        "silence_ratio": round(silent, 4),
        "target_lufs": TARGET,
        "integrated_lufs": round(float(rep.get("integrated_lufs", 0)), 2),
        "true_peak_db": round(float(rep.get("true_peak_db", 0)), 3),
        "mono_peak": round(float(np.max(np.abs(mono))), 4),
    }
    print(label, json.dumps(stats[label]))

with open(os.path.join(ANALYSIS_DIR, "render_stats.json"), "w") as f:
    json.dump(stats, f, indent=2)
print("SOUNDFONT", SF, "TARGET", TARGET)
print("DONE")
