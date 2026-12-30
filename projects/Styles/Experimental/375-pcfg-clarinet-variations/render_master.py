# -*- coding: utf-8 -*-
"""Render (FluidSynth SP-001), master (LUFS), verify (sizes/silence/loudness)."""
import json
import os

import numpy as np
import mido

from workflows.musicom_workflow import produce
from sound.effects.mastering import master, target_for_style
from sound.utils.io import read_wav, write_wav

PROJECT_DIR = "/opt/data/projects/Styles/Experimental/375-pcfg-clarinet-variations"
STEM = "375-pcfg-clarinet-variations"
TARGET = target_for_style("experimental")   # unknown -> -14

VARIANTS = ["perfect", "humanized", "phase1"]


def silence_ratio(audio):
    mono = audio.mean(axis=1) if audio.ndim > 1 else audio
    return float(np.sum(np.abs(mono) < 0.001) / len(mono))


def main():
    results = {}
    for v in VARIANTS:
        midi = f"{PROJECT_DIR}/MIDI/{STEM}-{v}.mid"
        # 1. produce -> wav + ogg (raw FluidSynth)
        pr = produce(midi, method="SP-001", out_dir=f"{PROJECT_DIR}/Audio", sr=44100)
        wav = pr.wav_path
        ogg = pr.ogg_path
        # 2. master
        audio, sr = read_wav(wav)
        mastered, rep = master(audio, target_lufs=TARGET, ceiling_db=-1.0,
                               sample_rate=sr)
        write_wav(wav, mastered, sr, normalize=False)
        # 3. re-encode mastered wav -> ogg
        os.system(f"ffmpeg -y -loglevel error -i {wav} -codec:a libopus "
                  f"-application voip -b:a 48k {ogg}")
        results[v] = {
            "wav_bytes": os.path.getsize(wav),
            "ogg_bytes": os.path.getsize(ogg),
            "integrated_lufs": round(rep["integrated_lufs"], 2),
            "true_peak_db": round(rep["true_peak_db"], 2),
            "silence_ratio": round(silence_ratio(mastered), 4),
            "duration_s": round(len(mastered) / sr, 2),
        }
        print(v, results[v], flush=True)

    # zero-drift / off-grid for the report
    for v in ["perfect", "humanized"]:
        m = mido.MidiFile(f"{PROJECT_DIR}/MIDI/{STEM}-{v}.mid")
        lens = []
        for t in m.tracks[1:]:
            tt = 0
            for msg in t:
                tt += msg.time
            lens.append(tt)
        off = 0
        for t in m.tracks[1:]:
            tt = 0
            for msg in t:
                tt += msg.time
                if msg.type == "note_on" and msg.velocity > 0 and msg.channel != 9:
                    if not (tt % 120 == 0 or tt % 240 == 0):
                        off += 1
        results[v]["voice_tracks"] = len(m.tracks) - 1
        results[v]["track_len_eq"] = (len(set(lens)) == 1)
        results[v]["track_len_ticks"] = lens[0]
        results[v]["off_grid"] = off

    with open(f"{PROJECT_DIR}/Analysis/verification.json", "w") as f:
        json.dump({"target_lufs": TARGET, **results}, f, indent=2)
    print("VERIFICATION DONE", flush=True)


if __name__ == "__main__":
    main()
