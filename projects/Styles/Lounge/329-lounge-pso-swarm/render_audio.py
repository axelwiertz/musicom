# -*- coding: utf-8 -*-
"""Render + master 329-lounge-pso-swarm (phase1, perfect, humanized)."""
import os
import subprocess
import json

BASE = "/opt/data/projects/Styles/Lounge/329-lounge-pso-swarm"
MIDI_DIR = os.path.join(BASE, "MIDI")
AUDIO_DIR = os.path.join(BASE, "Audio")
SF = "/opt/data/micromamba/envs/musicom/share/soundfonts/FluidR3_GM.sf2"
FLUID = "/opt/data/micromamba/envs/musicom/bin/fluidsynth"

import sys
sys.path.insert(0, "/opt/data/repos/musicom")
from sound.effects.mastering import master, target_for_style
from sound.utils.io import read_wav, write_wav

import numpy as np

PROJECT = "329-lounge-pso-swarm"
STYLE = "lounge"
target = target_for_style(STYLE)

report = {}
for label in ["phase1", "perfect", "humanized"]:
    midi = os.path.join(MIDI_DIR, f"{PROJECT}-{label}.mid")
    wav = os.path.join(AUDIO_DIR, f"{PROJECT}-{label}.wav")
    # 1. Render via FluidSynth
    cmd = [FLUID, "-ni", "-g", "1.2", "-F", wav, SF, midi]
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        print(f"[{label}] fluidsynth FAILED:\n{r.stderr}")
        continue
    # 2. Master to target LUFS
    audio, sr = read_wav(wav)
    duration = audio.shape[0] / sr
    mono = audio.mean(axis=1) if audio.ndim == 2 else audio
    silent = float(np.sum(np.abs(mono) < 0.001) / len(mono))
    # per-second RMS map (mid-track gap check)
    sec_len = sr
    rms_map = []
    for s in range(0, len(mono), sec_len):
        seg = mono[s:s + sec_len]
        rms_map.append(round(float(np.sqrt(np.mean(seg ** 2))), 4))
    mastered, rep = master(audio, target_lufs=target, ceiling_db=-1.0, sample_rate=sr)
    write_wav(wav, mastered, sr, normalize=False)
    # 3. Convert to OGG (Opus)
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
          f"LUFS | true_peak={rep['true_peak_db']:.2f} dBTP | "
          f"dur={duration:.2f}s | silence={silent:.1%} | ogg={os.path.getsize(ogg)}B")

with open(os.path.join(AUDIO_DIR, "render_report.json"), "w") as f:
    json.dump(report, f, indent=2)

print("DONE rendering + mastering.")
