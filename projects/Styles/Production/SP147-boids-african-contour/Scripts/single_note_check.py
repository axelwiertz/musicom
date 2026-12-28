# -*- coding: utf-8 -*-
"""Isolated single-note tonal check for the boids synthesis engine."""
import numpy as np
from sound.synthesis.boids_wavetable import BoidFlock, WavetableGrid

sr = 44100
grid = WavetableGrid(n=5, n_harmonics=48, seed=20261228)

# Single note C4 (261.63 Hz), the kalimba-style voice
flock = BoidFlock(freq=261.63, n_boids=16, grid=grid, attractor="lissajous",
                  n_predators=0, detune_cents=12.0, fm_depth=0.25,
                  level=0.65, bpm=112, seed=42, tempo_sync=True)
audio = flock.render(duration=2.0, sr=sr)
mono = audio[:, 0]

# Steady-state window (skip attack), 0.5s
chunk = mono[int(0.5 * sr):int(1.0 * sr)]
fft = np.abs(np.fft.rfft(chunk * np.hanning(len(chunk))))
fr = np.fft.rfftfreq(len(chunk), 1 / sr)
m = (fr >= 200) & (fr <= 300)
f0 = fr[m][np.argmax(fft[m])]
print('f0 %.1f Hz (expect ~261.6 C4)' % f0)

res = sr / len(chunk)
harm_e = 0.0
for h in range(1, 9):
    fh = f0 * h
    ofs = max(0, int((fh - 6) / res))
    end = min(len(fft), int((fh + 6) / res))
    harm_e += float(np.sum(fft[ofs:end] ** 2))
tot = float(np.sum(fft ** 2))
print('harmonic energy (8 harmonics, +-6Hz) = %.1f%%' % (100.0 * harm_e / tot))

# Also check: is there a clear dominant peak (tonal) vs broadband (noise)?
peak = np.max(fft)
mean = np.mean(fft)
print('peak-to-mean ratio = %.1f (high = tonal, ~1 = noise)' % (peak / mean))
