# -*- coding: utf-8 -*-
"""Pitch verification for SP-147 render."""
import numpy as np
from sound.utils.io import read_wav

audio, sr = read_wav('/opt/data/repos/musicom/projects/Styles/Production/SP147-boids-african-contour/Audio/SP147-boids-african-contour-raw.wav')
mono = audio[:, 0] if audio.ndim == 2 else audio
print('sr', sr, 'len', len(mono), 'dur', round(len(mono)/sr, 2))

# Per 0.5s window: dominant peak, map to MIDI, check pentatonic pc
PENT_PC = {0, 2, 4, 7, 9}  # C major pentatonic
matches = 0
total = 0
freqs = []
for s in range(0, len(mono) - sr // 2, sr // 2):
    chunk = mono[s:s + sr // 2]
    if len(chunk) < 256:
        continue
    fft = np.abs(np.fft.rfft(chunk * np.hanning(len(chunk))))
    fr = np.fft.rfftfreq(len(chunk), 1 / sr)
    m = (fr >= 50) & (fr <= 2000)
    if not np.any(m):
        continue
    peak = fr[m][np.argmax(fft[m])]
    midi = 69 + 12 * np.log2(peak / 440.0)
    pc = round(midi) % 12
    total += 1
    freqs.append(peak)
    if pc in PENT_PC:
        matches += 1
print('frames=%d pentatonic-match=%d (%.1f%%)' % (total, matches, 100.0 * matches / total))
print('freq range %.1f - %.1f Hz' % (min(freqs), max(freqs)))

# Harmonic energy of first 1s (sum bins within +-4 Hz of each harmonic)
chunk = mono[:sr]
fft = np.abs(np.fft.rfft(chunk * np.hanning(len(chunk))))
fr = np.fft.rfftfreq(len(chunk), 1 / sr)
m = (fr >= 60) & (fr <= 400)
f0 = fr[m][np.argmax(fft[m])]
print('f0 %.1f Hz' % f0)
res = sr / len(chunk)
harm_e = 0.0
for h in range(1, 9):
    fh = f0 * h
    ofs = max(0, int((fh - 4) / res))
    end = min(len(fft), int((fh + 4) / res))
    harm_e += float(np.sum(fft[ofs:end] ** 2))
tot = float(np.sum(fft ** 2))
print('harmonic energy = %.1f%%' % (100.0 * harm_e / tot))
