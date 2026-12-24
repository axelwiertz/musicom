#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Render + master + OGG encode all three MIDIs for project 362."""
import os, subprocess, json, sys
import numpy as np

PROJ_DIR = "/opt/data/projects/Styles/Klezmer/362-klezmer-pfvf-formants"
PROJ_NAME = "362-klezmer-pfvf-formants"
STYLE = "klezmer"
TARGET_LUFS = -14.0

FLUID = "/opt/data/micromamba/envs/musicom/bin/fluidsynth"
SF = "/opt/data/micromamba/envs/musicom/share/soundfonts/FluidR3_GM.sf2"

from sound.effects.mastering import master, target_for_style
from sound.utils.io import read_wav, write_wav

os.makedirs(f"{PROJ_DIR}/Audio", exist_ok=True)


def render_midi(midi_path, wav_path):
    cmd = [FLUID, "-ni", "-g", "1.2", "-R", "no", "-C", "no",
           "-F", wav_path, SF, midi_path]
    subprocess.run(cmd, check=True, capture_output=True)
    return wav_path


def master_wav(wav_path):
    audio, sr = read_wav(wav_path)
    target = TARGET_LUFS
    mastered, rep = master(audio, target_lufs=target, ceiling_db=-1.0, sample_rate=sr)
    write_wav(wav_path, mastered, sr, normalize=False)
    return rep


def to_ogg(wav_path, ogg_path):
    cmd = ["ffmpeg", "-y", "-i", wav_path, "-codec:a", "libopus",
           "-application", "voip", "-b:a", "48k", ogg_path, "-loglevel", "error"]
    subprocess.run(cmd, check=True, capture_output=True)
    return ogg_path


results = {}
for tag in ["phase1", "perfect", "humanized"]:
    midi = f"{PROJ_DIR}/MIDI/{PROJ_NAME}-{tag}.mid"
    wav = f"{PROJ_DIR}/Audio/{PROJ_NAME}-{tag}.wav"
    ogg = f"{PROJ_DIR}/Audio/{PROJ_NAME}-{tag}.ogg"
    print(f"--- {tag} ---")
    render_midi(midi, wav)
    rep = master_wav(wav)
    to_ogg(wav, ogg)
    # silence ratio + RMS check
    a, sr = read_wav(wav)
    mono = a.mean(axis=1) if a.ndim > 1 else a
    silent = float(np.sum(np.abs(mono) < 0.001) / len(mono))
    rms = float(np.sqrt(np.mean(mono ** 2)))
    results[tag] = {
        'wav': os.path.getsize(wav),
        'ogg': os.path.getsize(ogg),
        'integrated_lufs': rep.get('integrated_lufs'),
        'true_peak_db': rep.get('true_peak_db'),
        'silence_ratio': silent,
        'rms': rms,
    }
    print(f"  LUFS={rep.get('integrated_lufs')} dBTP={rep.get('true_peak_db')} "
          f"silence={silent:.3f} rms={rms:.4f} wav={os.path.getsize(wav)}B ogg={os.path.getsize(ogg)}B")

with open(f"{PROJ_DIR}/Analysis/render_stats.json", 'w') as f:
    json.dump(results, f, indent=2)
print("\nSaved render_stats.json")
print(json.dumps(results, indent=2))
