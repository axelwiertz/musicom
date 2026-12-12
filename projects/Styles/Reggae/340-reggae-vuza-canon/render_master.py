# -*- coding: utf-8 -*-
"""Render + master 340-reggae-vuza-canon (phase1, perfect, humanized)."""
import os
import subprocess
import json
import sys

BASE = "/opt/data/repos/musicom/projects/Styles/Reggae/340-reggae-vuza-canon"
MIDI_DIR = os.path.join(BASE, "MIDI")
AUDIO_DIR = os.path.join(BASE, "Audio")
os.makedirs(AUDIO_DIR, exist_ok=True)

sys.path.insert(0, "/opt/data/repos/musicom")
from utilities.env import fluidsynth_bin, soundfont_path  # noqa: E402
from sound.effects.mastering import master, target_for_style  # noqa: E402
from sound.utils.io import read_wav, write_wav  # noqa: E402

import numpy as np  # noqa: E402

PROJECT = "340-reggae-vuza-canon"
STYLE = "reggae"
SF = soundfont_path()
FLUID = fluidsynth_bin()
target = target_for_style(STYLE)

print("SF:", SF)
print("FLUID:", FLUID)
print("target LUFS:", target)

report = {}
for label in ["phase1", "perfect", "humanized"]:
    midi = os.path.join(MIDI_DIR, f"{PROJECT}-{label}.mid")
    wav = os.path.join(AUDIO_DIR, f"{PROJECT}-{label}.wav")
    cmd = [FLUID, "-ni", "-g", "1.2", "-R", "no", "-C", "no", "-F", wav, SF, midi]
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        print(f"[{label}] fluidsynth FAILED:\n{r.stderr}")
        continue
    audio, sr = read_wav(wav)
    duration = audio.shape[0] / sr
    mono = audio.mean(axis=1) if audio.ndim == 2 else audio
    silent = float(np.sum(np.abs(mono) < 0.001) / len(mono))
    rms_map = []
    for s in range(0, len(mono), sr):
        seg = mono[s:s + sr]
        rms_map.append(round(float(np.sqrt(np.mean(seg ** 2))), 4))
    mastered, rep = master(audio, target_lufs=target, ceiling_db=-1.0,
                           sample_rate=sr)
    write_wav(wav, mastered, sr, normalize=False)
    ogg = os.path.join(AUDIO_DIR, f"{PROJECT}-{label}.ogg")
    c = ["ffmpeg", "-y", "-i", wav, "-codec:a", "libopus",
         "-application", "voip", "-b:a", "48k", ogg]
    r2 = subprocess.run(c, capture_output=True, text=True)
    if r2.returncode != 0:
        print(f"[{label}] ffmpeg FAILED:\n{r2.stderr}")
        continue
    report[label] = {
        "wav_bytes": os.path.getsize(wav),
        "ogg_bytes": os.path.getsize(ogg),
        "duration_s": round(duration, 2),
        "silence_ratio": round(silent, 4),
        "rms_map": rms_map,
        "target_lufs": target,
        "integrated_lufs": round(rep["integrated_lufs"], 2),
        "true_peak_db": round(rep["true_peak_db"], 2),
        "sample_rate": sr,
    }
    print(f"[{label}] target={target} LUFS | integrated={rep['integrated_lufs']:.2f} "
          f"LUFS | true_peak={rep['true_peak_db']:.2f} dBTP | dur={duration:.2f}s "
          f"| silence={silent:.1%} | ogg={os.path.getsize(ogg)}B")
    sys.stdout.flush()

with open(os.path.join(AUDIO_DIR, "render_report.json"), "w") as f:
    json.dump(report, f, indent=2)

print("DONE rendering + mastering.")
