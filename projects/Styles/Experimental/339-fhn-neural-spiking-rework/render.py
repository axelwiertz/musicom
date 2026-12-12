# -*- coding: utf-8 -*-
"""Render + master 339-fhn-neural-spiking-rework (perfect + humanized).

FluidSynth -> raw WAV -> master() to genre LUFS -> Opus OGG.
"""
import os
import subprocess
import sys
import numpy as np

from sound.render.fluidsynth import discover_soundfont
from sound.effects.mastering import master, target_for_style
from sound.utils.io import read_wav, write_wav

BASE = "339-fhn-neural-spiking-rework"
GENRE = "Experimental"
ROOT = f"/opt/data/projects/Styles/{GENRE}/{BASE}"
MIDI_DIR = os.path.join(ROOT, "MIDI")
AUDIO_DIR = os.path.join(ROOT, "Audio")
ANALYSIS_DIR = os.path.join(ROOT, "Analysis")
os.makedirs(AUDIO_DIR, exist_ok=True)

SF = discover_soundfont()
FLUID = "/opt/data/micromamba/envs/musicom/bin/fluidsynth"
TARGET = target_for_style(GENRE.lower())


def render_one(tag):
    midi = os.path.join(MIDI_DIR, f"{BASE}-{tag}.mid")
    wav = os.path.join(AUDIO_DIR, f"{BASE}-{tag}.wav")
    ogg = os.path.join(AUDIO_DIR, f"{BASE}-{tag}.ogg")
    # dry render (no reverb/chorus) to avoid tail fill
    subprocess.run([FLUID, "-ni", "-g", "1.2", "-R", "no", "-C", "no",
                    "-F", wav, SF, midi], check=True, capture_output=True)
    assert os.path.getsize(wav) > 40, f"{tag} WAV empty"
    audio, sr = read_wav(wav)
    mastered, rep = master(audio, target_lufs=TARGET, ceiling_db=-1.0, sample_rate=sr)
    write_wav(wav, mastered, sr, normalize=False)
    mono = mastered[:, 0] if mastered.ndim > 1 else mastered
    silent = float(np.sum(np.abs(mono) < 0.001) / len(mono))
    peak = float(np.max(np.abs(mastered)))
    dur = len(mono) / sr
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", wav,
                    "-codec:a", "libopus", "-b:a", "96k", ogg], check=True)
    assert os.path.getsize(ogg) > 40, f"{tag} OGG empty"
    return {
        "tag": tag,
        "duration_s": round(dur, 2),
        "target_lufs": TARGET,
        "integrated_lufs": round(rep["integrated_lufs"], 2),
        "true_peak_db": round(rep["true_peak_db"], 2),
        "peak": round(peak, 3),
        "silence_ratio": round(silent, 3),
        "ogg_bytes": os.path.getsize(ogg),
        "wav_bytes": os.path.getsize(wav),
    }


if __name__ == "__main__":
    import json
    results = []
    for tag in ("perfect", "humanized"):
        r = render_one(tag)
        results.append(r)
        print(json.dumps(r))
    with open(os.path.join(ANALYSIS_DIR, "render_stats.json"), "w") as f:
        json.dump(results, f, indent=2)
    print("RENDER DONE")
