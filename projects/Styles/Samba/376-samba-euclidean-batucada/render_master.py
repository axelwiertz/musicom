# -*- coding: utf-8 -*-
"""Render (FluidSynth SP-001), master (LUFS), verify (sizes/silence/loudness/grid)."""
import json
import os

import numpy as np
import mido

from workflows.musicom_workflow import produce
from sound.effects.mastering import master, target_for_style
from sound.utils.io import read_wav, write_wav

PROJECT_DIR = "/opt/data/projects/Styles/Samba/376-samba-euclidean-batucada"
STEM = "376-samba-euclidean-batucada"
TARGET = target_for_style("samba")   # latin not substring-matched -> -14 fallback

VARIANTS = ["perfect", "humanized", "phase1"]


def silence_ratio(audio):
    mono = audio.mean(axis=1) if audio.ndim > 1 else audio
    return float(np.sum(np.abs(mono) < 0.001) / len(mono))


def per_second_rms(audio, sr, chunk=1.0):
    mono = audio.mean(axis=1) if audio.ndim > 1 else audio
    n = int(sr * chunk)
    out = []
    for i in range(0, len(mono), n):
        seg = mono[i:i + n]
        if len(seg) > 0:
            out.append(float(np.sqrt(np.mean(seg ** 2))))
    return out


def main():
    results = {}
    for v in VARIANTS:
        midi = f"{PROJECT_DIR}/MIDI/{STEM}-{v}.mid"
        pr = produce(midi, method="SP-001", out_dir=f"{PROJECT_DIR}/Audio", sr=44100)
        wav = pr.wav_path
        ogg = pr.ogg_path
        audio, sr = read_wav(wav)
        mastered, rep = master(audio, target_lufs=TARGET, ceiling_db=-1.0,
                               sample_rate=sr)
        write_wav(wav, mastered, sr, normalize=False)
        os.system(f"ffmpeg -y -loglevel error -i {wav} -codec:a libopus "
                  f"-application voip -b:a 48k {ogg}")
        rms = per_second_rms(mastered, sr)
        results[v] = {
            "wav_bytes": os.path.getsize(wav),
            "ogg_bytes": os.path.getsize(ogg),
            "integrated_lufs": round(rep["integrated_lufs"], 2),
            "true_peak_db": round(rep["true_peak_db"], 2),
            "silence_ratio": round(silence_ratio(mastered), 4),
            "duration_s": round(len(mastered) / sr, 2),
            "peak_rms": round(max(rms), 4),
            "min_rms_nonzero": round(min(x for x in rms if x > 0.0005), 4),
        }
        print(v, results[v], flush=True)

    # zero-drift / off-grid for the report (read MIDI back)
    off = {}
    for v in ["perfect", "humanized"]:
        m = mido.MidiFile(f"{PROJECT_DIR}/MIDI/{STEM}-{v}.mid")
        lens = []
        for t in m.tracks[1:]:
            tt = 0
            for msg in t:
                tt += msg.time
            lens.append(tt)
        off16 = 0
        off8 = 0
        total = 0
        for t in m.tracks[1:]:
            tt = 0
            for msg in t:
                tt += msg.time
                if msg.type == "note_on" and msg.velocity > 0 and msg.channel != 9:
                    total += 1
                    if tt % 120 != 0:
                        off16 += 1
                    if tt % 240 != 0:
                        off8 += 1
        off[v] = {
            "voice_tracks": len(m.tracks) - 1,
            "track_len_eq": (len(set(lens)) == 1),
            "track_len_ticks": lens[0],
            "off_grid_16": off16,
            "off_grid_8": off8,
            "total_notes": total,
        }
        results[v + "_grid"] = off[v]

    with open(f"{PROJECT_DIR}/Analysis/verification.json", "w") as f:
        json.dump({"target_lufs": TARGET, **results}, f, indent=2)
    print("VERIFICATION DONE", flush=True)


if __name__ == "__main__":
    main()
