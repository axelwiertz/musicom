"""Verify Baetylus registration and synthesis."""
import sys, numpy as np, os

sys.path.insert(0, '/opt/data/projects/Instruments')
sys.path.insert(0, '/opt/data/repos/musicom/projects/Instruments')

from instrument_registry import by_name, by_program

print('=== REGISTRATION VERIFICATION ===')
try:
    inst = by_name('baetylus')
    print(f'by_name("baetylus") = {inst}')
    print(f'  midi_program: {inst.midi_program}')
    print(f'  gm_name: {inst.gm_name}')
    print(f'  synthesis: {inst.synthesis}')
    print(f'  range: {inst.range_min}-{inst.range_max}')
    print(f'  sweet_spot: {inst.sweet_spot}')
except KeyError as e:
    print(f'by_name("baetylus") NOT FOUND (expected before registration): {e}')

try:
    inst2 = by_program(97)
    print(f'by_program(97) = {inst2}')
    print(f'  name: {inst2.name}')
except KeyError:
    print('by_program(97) NOT FOUND (expected before registration)')

print()
print('=== SYNTHESIS VERIFICATION ===')
from Synth.baetylus.baetylus import render_note, midi_to_freq, PIPE_DEFAULTS

# Render A4 (440 Hz) at sweet spot — oracular default
freq = midi_to_freq(69)  # A4
audio = render_note(freq, 1.5, **PIPE_DEFAULTS)

print(f'Rendered {len(audio)} samples, {len(audio)/44100:.2f}s')
print(f'Peak: {np.abs(audio).max():.6f}')
peak_dbfs = 20 * np.log10(np.abs(audio).max() + 1e-12)
print(f'Peak dBFS: {peak_dbfs:.2f}')
rms = np.sqrt((audio**2).mean())
rms_dbfs = 20 * np.log10(rms + 1e-12)
print(f'RMS: {rms:.6f} ({rms_dbfs:.2f} dBFS)')

# Check for silence
if np.abs(audio).max() < 0.001:
    print("ERROR: Audio is essentially silent!")
    sys.exit(1)
if peak_dbfs < -30:
    print("WARNING: Peak below -30 dBFS — may be too quiet")

# Spectral analysis with DC removal
win = audio[:min(len(audio), 44100)]  # first second
win = win - win.mean()  # DC removal
spec = np.abs(np.fft.rfft(win * np.hanning(len(win))))
freqs = np.fft.rfftfreq(len(win), 1.0/44100)

# Spectral centroid
if spec.sum() > 0:
    centroid = np.sum(freqs * spec) / np.sum(spec)
    print(f'Spectral centroid: {centroid:.1f} Hz')

# FFT peak (DC-removed)
peak_idx = np.argmax(spec)
peak_freq = freqs[peak_idx]
print(f'FFT peak (DC-removed): {peak_freq:.2f} Hz (expected {freq:.2f} Hz)')
pitch_accuracy = peak_freq / freq * 100
print(f'Pitch accuracy: {pitch_accuracy:.1f}%')

# Verify fundamental is dominant
print()
print('=== PARTIAL STRUCTURE (Stopped Pipe — should show odd harmonics) ===')
fund_idx = np.argmin(np.abs(freqs - freq))
fund_amp = spec[fund_idx]
print(f'Fundamental: {freqs[fund_idx]:.1f} Hz, amp={fund_amp:.1f}')

# Check odd harmonics (1,3,5,7) and even harmonics (2,4,6,8)
print('Odd harmonics (should be present):')
for h in [1, 3, 5, 7]:
    target = h * freq
    idx = np.argmin(np.abs(freqs - target))
    amp = spec[idx]
    ratio = amp / fund_amp * 100 if fund_amp > 0 else 0
    if ratio > 0.5:
        print(f'  h{h}: {freqs[idx]:.1f} Hz ({target:.1f} Hz) = {ratio:.1f}% of fundamental')

print('Even harmonics (should be suppressed in stopped pipe):')
for h in [2, 4, 6]:
    target = h * freq
    idx = np.argmin(np.abs(freqs - target))
    amp = spec[idx]
    ratio = amp / fund_amp * 100 if fund_amp > 0 else 0
    if ratio > 0.5:
        print(f'  h{h}: {freqs[idx]:.1f} Hz ({target:.1f} Hz) = {ratio:.1f}% of fundamental')
    else:
        print(f'  h{h}: suppressed (< 0.5%)')

# Energy in 4-8 kHz buzz band
buzz_mask = (freqs >= 4000) & (freqs <= 8000)
buzz_energy = np.sum(spec[buzz_mask]**2)
total_energy = np.sum(spec**2)
buzz_pct = buzz_energy / total_energy * 100 if total_energy > 0 else 0
print(f'4-8 kHz buzz: {buzz_pct:.1f}%')

print()
print('=== OVERBLOW VERIFICATION ===')
# Render the same note at high pressure to confirm spectral shift
audio_over = render_note(freq, 1.5, pressure=0.85, stopped=True, length_scale=1.0)
win_over = audio_over[:min(len(audio_over), 44100)]
win_over = win_over - win_over.mean()
spec_over = np.abs(np.fft.rfft(win_over * np.hanning(len(win_over))))

fund_amp_over = spec_over[fund_idx]
# Check 3rd harmonic amp
h3_idx = np.argmin(np.abs(freqs - 3*freq))
h3_amp_over = spec_over[h3_idx]
h3_ratio = h3_amp_over / fund_amp_over * 100 if fund_amp_over > 0 else 0

# Compare with normal
h3_amp_norm = spec[h3_idx]
h3_ratio_norm = h3_amp_norm / fund_amp * 100 if fund_amp > 0 else 0

print(f'Normal pressure (0.55): 3rd harmonic = {h3_ratio_norm:.1f}% of fundamental')
print(f'Overblow pressure (0.85): 3rd harmonic = {h3_ratio:.1f}% of fundamental')
if h3_ratio > h3_ratio_norm:
    print('OVERBLOW CONFIRMED: energy migrates to 3rd harmonic ✓')
else:
    print('Note: overblow shift may be subtle at this frequency')

print()
print('=== BREATHY RENDER ===')
audio_breathy = render_note(freq, 1.5, pressure=0.30, stopped=True, length_scale=1.0,
                            air_mod_rate=1.8, air_mod_depth=0.15)
peak_b = 20 * np.log10(np.abs(audio_breathy).max() + 1e-12)
rms_b = np.sqrt((audio_breathy**2).mean())
rms_b_dbfs = 20 * np.log10(rms_b + 1e-12)
print(f'Breathy render: peak={peak_b:.1f} dBFS, RMS={rms_b_dbfs:.1f} dBFS')
# Spectral centroid should be lower for breathy
win_b = audio_breathy[:min(len(audio_breathy), 44100)]
win_b = win_b - win_b.mean()
spec_b = np.abs(np.fft.rfft(win_b * np.hanning(len(win_b))))
if spec_b.sum() > 0:
    centroid_b = np.sum(freqs * spec_b) / np.sum(spec_b)
    print(f'  Spectral centroid: {centroid_b:.1f} Hz (oracular: {centroid:.1f} Hz)')

print()
print('=== RENDER MOTIF ===')
# Render a short C major arpeggio
notes = [60, 64, 67, 72, 79, 84]  # C4 E4 G4 C5 G5 C6
durations = [0.5, 0.5, 0.5, 0.75, 0.75, 1.0]
motif = np.zeros(int(sum(durations) * 44100) + 44100)
t = 0
for n, d in zip(notes, durations):
    f = midi_to_freq(n)
    seg = render_note(f, d, **PIPE_DEFAULTS)
    i0 = int(t * 44100)
    i1 = min(i0 + len(seg), len(motif))
    motif[i0:i1] += seg[:i1 - i0]
    t += d + 0.05  # small gap

peak_motif = np.max(np.abs(motif))
if peak_motif > 0:
    motif = motif / peak_motif * 0.95

# Write motif WAV
try:
    from sound.utils.io import write_wav
    wav_dir = os.path.dirname(os.path.abspath(__file__))
    wav_path = os.path.join(wav_dir, 'baetylus_motif.wav')
    write_wav(wav_path, motif.astype(np.float32), 44100)
    print(f'Motif WAV: {wav_path} ({os.path.getsize(wav_path)} bytes)')
    print(f'Motif peak: {20 * np.log10(np.abs(motif).max() + 1e-12):.1f} dBFS')
except ImportError:
    print('Could not import write_wav — motif not written to disk')

print()
print('=== VERIFICATION COMPLETE ===')
print(f'Peak dBFS: {peak_dbfs:.2f}')
print(f'RMS dBFS: {rms_dbfs:.2f}')
print(f'Spectral centroid: {centroid:.1f} Hz')
print(f'FFT peak: {peak_freq:.2f} Hz (pitch accuracy {pitch_accuracy:.1f}%)')
print(f'Buzz 4-8kHz: {buzz_pct:.1f}%')
print(f'Overblow 3rd harmonic boost: {h3_ratio_norm:.1f}% → {h3_ratio:.1f}%')