# -*- coding: utf-8 -*-
"""Lite pitch-verification for the SP-120 render (synthesis-method gate)."""
import json
import numpy as np
from sound.utils.io import read_wav

WAV = "/opt/data/repos/musicom/projects/Styles/Production/SP120-waveshaper-249-gamelan-parsimonious-subset/Audio/SP120-waveshaper-249-gamelan-mix.wav"
SR = 44100
PCS = {2, 4, 6, 9, 11}   # D pentatonic (slendro)

a, sr = read_wav(WAV)
mono = np.mean(a, axis=1)

win = int(0.5 * sr)
freqs = np.fft.rfftfreq(win, 1 / sr)
lo = np.searchsorted(freqs, 50)
hi = np.searchsorted(freqs, 1000)

matched = 0
total = 0
peaks = []
for i in range(0, len(mono) - win, win):
    seg = mono[i:i + win] * np.hanning(win)
    Y = np.abs(np.fft.rfft(seg))
    band = Y[lo:hi]
    if band.max() < 1e-4:
        continue
    k = lo + int(np.argmax(band))
    fpeak = freqs[k]
    pc = round(12 * np.log2(fpeak / 440.0) + 9) % 12
    total += 1
    if pc in PCS:
        matched += 1
    peaks.append((round(float(fpeak), 1), int(pc), pc in PCS))

frac = matched / total if total else 0.0
print(f"dominant-peak frames: {total}, match D-pentatonic pc: {matched} "
      f"({frac*100:.1f}%)")
print("sample peaks (freq Hz, pc, in-scale):")
for p in peaks[:24]:
    print("   ", p)

res = {"n_fft_frames": total, "n_matched_pentatonic_pc": matched,
       "match_fraction": round(frac, 4), "sample_peaks": peaks[:24]}
with open("/opt/data/repos/musicom/projects/Styles/Production/SP120-waveshaper-249-gamelan-parsimonious-subset/Analysis/pitch_verification.json", "w") as f:
    json.dump(res, f, indent=2)
print("wrote Analysis/pitch_verification.json")
