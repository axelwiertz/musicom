# -*- coding: utf-8 -*-
"""Render + master both phase-2 MIDIs (perfect + humanized) to WAV + OGG."""
import os
import subprocess
import numpy as np

from sound.render.fluidsynth import discover_soundfont
from sound.effects.mastering import master, target_for_style
from sound.utils.io import read_wav, write_wav

OUT = os.path.dirname(os.path.abspath(__file__))
AUD = os.path.join(OUT, "Audio")
MID = os.path.join(OUT, "MIDI")
SF = discover_soundfont()
FLUID = "/opt/data/micromamba/envs/musicom/bin/fluidsynth"
STYLE = "folk"
TARGET = target_for_style(STYLE)

BASE = "335-balfolk-cinematic-rework"


def render(midi_path, tag):
    wav = os.path.join(AUD, f"{BASE}-{tag}.wav")
    cmd = [FLUID, "-ni", "-g", "1.2", "-R", "no", "-C", "no",
           "-F", wav, SF, midi_path]
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        raise RuntimeError(f"fluidsynth failed {tag}: {r.stderr[-500:]}")
    return wav


def master_render(midi_path, tag):
    wav = render(midi_path, tag)
    audio, sr = read_wav(wav)
    mastered, rep = master(audio, target_lufs=TARGET, ceiling_db=-1.0,
                           sample_rate=sr)
    write_wav(wav, mastered, sr, normalize=False)
    mono = mastered.mean(axis=1) if mastered.ndim > 1 else mastered
    silent = float(np.sum(np.abs(mono) < 0.001) / len(mono))
    return wav, rep, silent, sr


def to_ogg(wav, tag):
    ogg = os.path.join(AUD, f"{BASE}-{tag}.ogg")
    subprocess.run(["ffmpeg", "-y", "-i", wav, "-codec:a", "libopus",
                    "-application", "voip", "-b:a", "48k", ogg],
                   capture_output=True, text=True)
    return ogg


if __name__ == "__main__":
    os.makedirs(AUD, exist_ok=True)
    results = {}
    for tag in ("perfect", "humanized"):
        midi = os.path.join(MID, f"{BASE}-{tag}.mid")
        wav, rep, silent, sr = master_render(midi, tag)
        ogg = to_ogg(wav, tag)
        results[tag] = dict(wav=wav, ogg=ogg, lufs=rep["integrated_lufs"],
                            true_peak=rep["true_peak_db"],
                            silence=silent, sr=sr)
        print(f"{tag}: LUFS={rep['integrated_lufs']:.2f} "
              f"TP={rep['true_peak_db']:.3f} silence={silent:.3f}")
        print(f"  wav={wav}")
        print(f"  ogg={ogg}")
        for p in (wav, ogg):
            assert os.path.getsize(p) > 40, f"{p} empty"
    # provenance for audio
    from workflows.provenance import write_provenance, AI_ASSISTED
    for tag, r in results.items():
        write_provenance(r["ogg"], AI_ASSISTED,
                         "balfolk-cinematic-rework (render + master)",
                         parameters={"tag": tag, "style": STYLE,
                                     "target_lufs": TARGET,
                                     "integrated_lufs": r["lufs"],
                                     "true_peak_db": r["true_peak"],
                                     "silence_ratio": r["silence"],
                                     "soundfont": os.path.basename(SF)})
    print("DONE")
