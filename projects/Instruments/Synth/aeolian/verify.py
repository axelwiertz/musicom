"""Verify Aeolian registration and synthesis."""
import sys, numpy as np
sys.path.insert(0, '/opt/data/projects/Instruments')

from instrument_registry import by_name, by_program, AEOLIAN

print('=== REGISTRATION VERIFICATION ===')
inst = by_name('aeolian')
print(f'by_name("aeolian") = {inst}')
print(f'  midi_program: {inst.midi_program}')
print(f'  gm_name: {inst.gm_name}')
print(f'  synthesis: {inst.synthesis}')
print(f'  range: {inst.range_min}-{inst.range_max}')
print(f'  sweet_spot: {inst.sweet_spot}')

inst2 = by_program(101)
print(f'by_program(101) = {inst2}')
print(f'  name: {inst2.name}')

print(f'AEOLIAN constant: {AEOLIAN}')
print(f'AEOLIAN.midi_program = {AEOLIAN.midi_program}')
print(f'AEOLIAN.in_sweet_spot(72) = {AEOLIAN.in_sweet_spot(72)}')
print(f'AEOLIAN.in_sweet_spot(30) = {AEOLIAN.in_sweet_spot(30)}')

print()
print('=== SYNTHESIS VERIFICATION ===')
from Synth.aeolian.aeolian import render_note, midi_to_freq, AEOLIAN_DEFAULTS

# Render A4 (440 Hz) at sweet spot
freq = midi_to_freq(69)  # A4
audio = render_note(freq, 1.5, **AEOLIAN_DEFAULTS)

print(f'Rendered {len(audio)} samples, {len(audio)/44100:.2f}s')
print(f'Peak: {np.abs(audio).max():.6f}')
peak_dbfs = 20 * np.log10(np.abs(audio).max() + 1e-12)
print(f'Peak dBFS: {peak_dbfs:.2f}')
rms = np.sqrt((audio**2).mean())
rms_dbfs = 20 * np.log10(rms + 1e-12)
print(f'RMS: {rms:.6f} ({rms_dbfs:.2f} dBFS)')

# Spectral analysis with DC removal
win = audio[:min(len(audio), 44100)]  # first second
win = win - win.mean()  # DC removal
spec = np.abs(np.fft.rfft(win * np.hanning(len(win))))
freqs = np.fft.rfftfreq(len(win), 1.0/44100)

# Spectral centroid
if spec.sum() > 0:
    centroid = np.sum(freqs * spec) / np.sum(spec)
    print(f'Spectral centroid: {centroid:.1f} Hz')

# FFT peak
peak_idx = np.argmax(spec)
peak_freq = freqs[peak_idx]
print(f'FFT peak (DC-removed): {peak_freq:.2f} Hz (expected {freq:.2f} Hz)')
print(f'Pitch accuracy: {peak_freq / freq * 100:.1f}%')

# Partial ratios
print()
print('=== PARTIAL STRUCTURE ===')
fund_idx = np.argmin(np.abs(freqs - freq))
fund_amp = spec[fund_idx]
for h in range(1, 9):
    target = h * freq
    idx = np.argmin(np.abs(freqs - target))
    amp = spec[idx]
    ratio = amp / fund_amp * 100 if fund_amp > 0 else 0
    if ratio > 1.0:
        print(f'  h{h}: {freqs[idx]:.1f} Hz ({target:.1f} Hz) = {ratio:.1f}% of fundamental')

# Energy in 4-8 kHz buzz band
buzz_mask = (freqs >= 4000) & (freqs <= 8000)
buzz_energy = np.sum(spec[buzz_mask]**2)
total_energy = np.sum(spec**2)
buzz_pct = buzz_energy / total_energy * 100 if total_energy > 0 else 0
print(f'4-8 kHz buzz: {buzz_pct:.1f}%')

print()
print('=== RENDER MOTIF ===')
# Render a short C major arpeggio
notes = [60, 64, 67, 72, 79, 84]  # C4 E4 G4 C5 G5 C6
durations = [0.5, 0.5, 0.5, 0.75, 0.75, 1.0]
motif = np.zeros(int(sum(durations) * 44100) + 44100)
t = 0
for n, d in zip(notes, durations):
    f = midi_to_freq(n)
    seg = render_note(f, d, **AEOLIAN_DEFAULTS)
    i0 = int(t * 44100)
    i1 = min(i0 + len(seg), len(motif))
    motif[i0:i1] += seg[:i1 - i0]
    t += d + 0.05  # small gap

peak_motif = np.max(np.abs(motif))
if peak_motif > 0:
    motif = motif / peak_motif * 0.95
from sound.utils.io import write_wav
import os
wav_path = os.path.join(os.path.dirname(__file__), 'aeolian_motif.wav')
write_wav(wav_path, motif.astype(np.float32), 44100)
print(f'Motif WAV: {wav_path} ({os.path.getsize(wav_path)} bytes)')
print(f'Motif peak: {20 * np.log10(np.abs(motif).max() + 1e-12):.1f} dBFS')

print()
print('=== VERIFICATION COMPLETE ===')
print(f'Peak dBFS: {peak_dbfs:.2f}')
print(f'RMS dBFS: {rms_dbfs:.2f}')
print(f'Spectral centroid: {centroid:.1f} Hz')
print(f'FFT peak: {peak_freq:.2f} Hz')
print(f'Buzz 4-8kHz: {buzz_pct:.1f}%')
