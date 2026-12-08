# -*- coding: utf-8 -*-
"""Render + master + OGG for both perfect and humanized MIDIs."""
import os, subprocess, numpy as np

PROJ = "/opt/data/projects/Styles/Country/331-marilou-vacation-rework"
FLUID = os.environ.get("MUSICOM_FLUIDSYNTH", "/opt/data/micromamba/envs/musicom/bin/fluidsynth")
SF = os.environ.get("MUSICOM_SOUNDFONT",
                    "/opt/data/micromamba/envs/musicom/share/soundfonts/FluidR3_GM.sf2")

from sound.effects.mastering import master, target_for_style
from sound.utils.io import read_wav, write_wav

target = target_for_style("country")  # -14.0
results = {}

for tag in ["perfect", "humanized"]:
    midi = os.path.join(PROJ, "MIDI", f"331-marilou-vacation-rework-{tag}.mid")
    wav = os.path.join(PROJ, "Audio", f"331-marilou-vacation-rework-{tag}.wav")
    ogg = os.path.join(PROJ, "Audio", f"331-marilou-vacation-rework-{tag}.ogg")
    # 1. fluidsynth render
    subprocess.run([FLUID, "-ni", "-g", "1.2", "-F", wav, SF, midi],
                   check=True, capture_output=True)
    # 2. master
    audio, sr = read_wav(wav)
    mastered, rep = master(audio, target_lufs=target, ceiling_db=-1.0, sample_rate=sr)
    write_wav(wav, mastered, sr, normalize=False)
    # 3. ogg
    subprocess.run(["ffmpeg", "-y", "-i", wav, "-codec:a", "libopus",
                    "-application", "voip", "-b:a", "48k",
                    ogg, "-loglevel", "error"], check=True, capture_output=True)
    mono = mastered[:, 0] if mastered.ndim == 2 else mastered
    silent = float(np.sum(np.abs(mono) < 0.001) / len(mono))
    results[tag] = {
        "lufs": rep["integrated_lufs"], "true_peak_db": rep["true_peak_db"],
        "silence_ratio": round(silent, 4), "wav_bytes": os.path.getsize(wav),
        "ogg_bytes": os.path.getsize(ogg),
    }
    print(tag, "LUFS", rep["integrated_lufs"], "TP", rep["true_peak_db"],
          "silence", round(silent, 4), "ogg_bytes", os.path.getsize(ogg))

import json
with open(os.path.join(PROJ, "Analysis", "render_report.json"), "w") as f:
    json.dump({"target_lufs": target, **results}, f, indent=2)
print("RENDER DONE")
