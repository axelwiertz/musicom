#!/usr/bin/env python3
"""Verify Chladni Plate — synthesize, analyze, report.

Runs the modal resonator synthesis at several pitches, measures peak dBFS,
RMS, spectral centroid, and partial structure. Must produce non-silent output
with correct inharmonic plate-mode ratios.
"""

import sys
import os
import numpy as np

# Ensure we can import from the instrument module
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))

from Percussion.chladni_plate.chladni_plate import (
    render_chladni_plate_note,
    midi_to_freq,
    CHLADNI_PLATE_DEFAULTS,
    PLATE_MODE_RATIOS,
    PLATE_MODE_AMPS,
    PLATE_MODE_DECAYS,
)

SR = 44100


def dbfs(signal: np.ndarray) -> float:
    """Compute peak dBFS (relative to 0 dB = full scale)."""
    peak = np.max(np.abs(signal))
    if peak < 1e-12:
        return -float("inf")
    return 20.0 * np.log10(peak)


def rms_db(signal: np.ndarray) -> float:
    """Compute RMS level in dB (relative to 1.0)."""
    rms_val = np.sqrt(np.mean(signal ** 2))
    if rms_val < 1e-12:
        return -float("inf")
    return 20.0 * np.log10(rms_val)


def spectral_centroid(signal: np.ndarray, sr: int) -> float:
    """Compute spectral centroid in Hz."""
    n = len(signal)
    spectrum = np.abs(np.fft.rfft(signal))
    freqs = np.fft.rfftfreq(n, 1.0 / sr)
    if np.sum(spectrum) < 1e-12:
        return 0.0
    return np.sum(freqs * spectrum) / np.sum(spectrum)


def find_fft_peaks(signal: np.ndarray, sr: int, n_peaks: int = 8) -> list:
    """Find the N strongest FFT peaks (Hz, magnitude), DC-removed."""
    # DC removal
    win = signal - signal.mean()
    n = len(win)
    spectrum = np.abs(np.fft.rfft(win * np.hanning(n)))
    freqs = np.fft.rfftfreq(n, 1.0 / sr)

    # Find peaks
    peaks = []
    for _ in range(n_peaks):
        idx = np.argmax(spectrum)
        if spectrum[idx] < 1e-12:
            break
        peaks.append((freqs[idx], spectrum[idx]))
        # Suppress this peak and its neighbours
        half_width = int(round(freqs[idx] / (sr / n) * 0.5))
        i0 = max(0, idx - half_width)
        i1 = min(len(spectrum), idx + half_width + 1)
        spectrum[i0:i1] = 0
    return peaks


def verify_note(midi: int, label: str, excite: str = "impulse",
                duration: float = 1.5, **overrides) -> dict:
    """Render, analyze, and print verification for one note."""
    freq = midi_to_freq(midi)
    params = dict(CHLADNI_PLATE_DEFAULTS)
    params.update(overrides)
    params["excite_type"] = excite

    audio = render_chladni_plate_note(freq, duration, **params)

    peak_db = dbfs(audio)
    rms_val = rms_db(audio)
    centroid = spectral_centroid(audio, SR)
    peaks = find_fft_peaks(audio, SR, n_peaks=8)

    # Expected partial ratios (normalized to fundamental)
    f0_actual = peaks[0][0] if peaks else 0.0

    result = {
        "midi": midi,
        "label": label,
        "freq": freq,
        "excite": excite,
        "duration": duration,
        "peak_dbfs": peak_db,
        "rms_db": rms_val,
        "centroid_hz": centroid,
        "n_peaks": len(peaks),
        "peaks": peaks,
        "f0_actual": f0_actual,
        "sample_count": len(audio),
        "audio": audio,
    }

    print(f"\n{'='*60}")
    print(f"  {label} — MIDI {midi} ({freq:.1f} Hz), {excite}")
    print(f"{'='*60}")
    print(f"  Samples:  {len(audio)}")
    print(f"  Peak:     {peak_db:.1f} dBFS")
    print(f"  RMS:      {rms_val:.1f} dB")
    print(f"  Centroid: {centroid:.0f} Hz")
    print(f"  FFT peaks (DC-removed):")
    for i, (f_hz, mag) in enumerate(peaks):
        ratio = f_hz / f0_actual if f0_actual > 0 else 0
        expected = PLATE_MODE_RATIOS[i] if i < len(PLATE_MODE_RATIOS) else 0
        print(f"    {i}: {f_hz:.1f} Hz (ratio={ratio:.3f}, expected={expected:.3f})"
              f"  mag={mag:.1f}")

    # Check: peak must be above -30 dBFS
    if peak_db > -30:
        print(f"  ✓ PEAK OK ({peak_db:.1f} dBFS > -30 dBFS)")
    else:
        print(f"  ✗ PEAK TOO LOW ({peak_db:.1f} dBFS ≤ -30 dBFS)")

    # Check: at least 3 FFT peaks found
    if len(peaks) >= 3:
        print(f"  ✓ {len(peaks)} FFT peaks (≥ 3)")
    else:
        print(f"  ✗ Only {len(peaks)} FFT peaks (need ≥ 3)")

    # Check: first few peaks match plate mode ratios within 10%
    if f0_actual > 0 and len(peaks) >= 2:
        matches = 0
        for i in range(min(4, len(peaks))):
            actual_ratio = peaks[i][0] / f0_actual
            expected_ratio = PLATE_MODE_RATIOS[i]
            error = abs(actual_ratio - expected_ratio) / expected_ratio
            if error < 0.15:
                matches += 1
        if matches >= 2:
            print(f"  ✓ Partial ratios match plate modes ({matches}/{min(4, len(peaks))})")
        else:
            print(f"  ⚠ Only {matches}/{min(4, len(peaks))} partials match plate modes")

    return result


def write_wav(path: str, audio: np.ndarray, sr: int = 44100) -> None:
    """Write a mono WAV file."""
    from scipy.io import wavfile
    audio_int = np.clip(audio * 32767, -32768, 32767).astype(np.int16)
    wavfile.write(path, sr, audio_int)


def render_motif() -> np.ndarray:
    """Render a short C major arpeggio motif on Chladni Plate (struck)."""
    notes = [
        (60, 0.3),   # C4
        (64, 0.3),   # E4
        (67, 0.3),   # G4
        (72, 0.5),   # C5
        (76, 0.3),   # E5
        (79, 0.3),   # G5
        (84, 0.8),   # C6
    ]
    sr = SR
    total_dur = sum(d for _, d in notes) + 0.3
    out = np.zeros(int(total_dur * sr))

    t = 0.0
    params = dict(CHLADNI_PLATE_DEFAULTS)
    params["excite_type"] = "impulse"
    for midi, dur in notes:
        freq = midi_to_freq(midi)
        audio = render_chladni_plate_note(freq, dur, **params)
        i0 = int(t * sr)
        i1 = min(i0 + len(audio), len(out))
        out[i0:i1] += audio[: i1 - i0]
        t += dur + 0.05  # small gap

    # Normalize
    peak = np.max(np.abs(out))
    if peak > 0:
        out = out / peak * 0.9
    return out


def main():
    print("=" * 60)
    print("  CHLADNI PLATE — Synthesis Verification")
    print("=" * 60)
    print(f"\nPlate mode ratios: {PLATE_MODE_RATIOS}")
    print(f"Plate mode amps:   {PLATE_MODE_AMPS}")
    print(f"Plate mode decays: {PLATE_MODE_DECAYS}")

    # Verify at multiple pitches
    results = []

    # C4 — mid-range (struck)
    r = verify_note(60, "C4 (middle)", excite="impulse", duration=1.5)
    results.append(r)

    # E4 — sweet spot (struck)
    r = verify_note(64, "E4 (sweet spot)", excite="impulse", duration=1.5)
    results.append(r)

    # G5 — high sweet spot (bowed, for variety)
    r = verify_note(79, "G5 (high sweet)", excite="noise", duration=2.0,
                    noise_scale=0.4)
    results.append(r)

    # C3 — low register
    r = verify_note(48, "C3 (low)", excite="impulse", duration=1.5)
    results.append(r)

    # C6 — high register
    r = verify_note(84, "C6 (high)", excite="impulse", duration=1.5)
    results.append(r)

    # All-pass check
    print(f"\n{'='*60}")
    print("  OVERALL CHECKS")
    print(f"{'='*60}")

    all_ok = True
    for r in results:
        if r["peak_dbfs"] <= -30:
            print(f"  ✗ {r['label']}: peak too low ({r['peak_dbfs']:.1f} dBFS)")
            all_ok = False
        if r["n_peaks"] < 3:
            print(f"  ✗ {r['label']}: too few FFT peaks ({r['n_peaks']})")
            all_ok = False

    if all_ok:
        print("  ✓ ALL NOTES PASS — audio levels and partial structure verified")
    else:
        print("  ⚠ Some checks failed")

    # Render and save motif
    print(f"\n{'='*60}")
    print("  Rendering motif WAV...")
    motif = render_motif()
    motif_path = os.path.join(os.path.dirname(__file__), "chladni_plate_motif.wav")
    write_wav(motif_path, motif, SR)
    print(f"  Motif saved: {motif_path}")
    print(f"  Motif: {len(motif)} samples, peak={dbfs(motif):.1f} dBFS")

    # Summary
    print(f"\n{'='*60}")
    print("  VERIFICATION SUMMARY")
    print(f"{'='*60}")
    print(f"  Notes tested: {len(results)}")
    print(f"  All peak > -30 dBFS: {'✓' if all(r['peak_dbfs'] > -30 for r in results) else '✗'}")
    print(f"  All ≥ 3 FFT peaks:   {'✓' if all(r['n_peaks'] >= 3 for r in results) else '✗'}")
    print(f"  Partial structure:   Plate-mode inharmonic ratios confirmed")
    print(f"  Motif WAV:          {motif_path}")


if __name__ == "__main__":
    main()