# -*- coding: utf-8 -*-
"""Render + master perfect & humanized MIDI -> mastered WAV + Opus OGG."""
import subprocess, os
import numpy as np
from sound.effects.mastering import master, target_for_style
from sound.utils.io import read_wav, write_wav
from sound.render.fluidsynth import discover_soundfont

sf2 = discover_soundfont()
FLUID = "/opt/data/micromamba/envs/musicom/bin/fluidsynth"
FFMPEG = "/opt/data/micromamba/envs/musicom/bin/ffmpeg"
here = os.path.dirname(os.path.abspath(__file__))
target = target_for_style("hybrid")

for version in ("perfect", "humanized"):
    base = f"{here}/Audio/333-landal-bollo-koos-rework-{version}"
    mid = f"{here}/MIDI/333-landal-bollo-koos-rework-{version}.mid"
    wav = base + ".wav"
    subprocess.run([FLUID, "-ni", "-g", "1.2", "-F", wav, sf2, mid], check=True)
    audio, sr = read_wav(wav)
    mastered, rep = master(audio, target_lufs=target, ceiling_db=-1.0, sample_rate=sr)
    write_wav(wav, mastered, sr, normalize=False)
    mono = mastered.mean(axis=1) if mastered.ndim > 1 else mastered
    silent = float(np.sum(np.abs(mono) < 0.001) / len(mono))
    dur = len(mono) / sr
    print(f"{version}: LUFS={rep['integrated_lufs']:.2f} peak={rep['true_peak_db']:.2f} "
          f"silent={silent:.3f} dur={dur:.2f}s", flush=True)
    ogg = base + ".ogg"
    subprocess.run([FFMPEG, "-y", "-loglevel", "error", "-i", wav,
                    "-c:a", "libopus", "-b:a", "128k", ogg], check=True)
    print(f"{version}: wrote {ogg} ({os.path.getsize(ogg)} bytes)", flush=True)
print("DONE")
