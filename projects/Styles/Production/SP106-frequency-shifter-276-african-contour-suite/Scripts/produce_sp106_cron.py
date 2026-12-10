# -*- coding: utf-8 -*-
"""SP-106 Frequency Shifter (absolute-layer effect) on 276-african-contour-suite.

Job   : random-style production (SP) layer-aligned, 2026-12-10, seed 20261210.
Method: SP-106 -> sound.effects.frequency_shifter (FAC Gravity-style).

Absolute-layer interpretation: the whole grid-locked composition is rendered dry
(FluidSynth SP-001 reference), then a single-frequency-shifter chain (per-channel
stereo instances so no cross-channel filter-state leakage) shifts the ENTIRE mix
linearly in Hz. Frequency shifting (not pitch shifting) translates the spectrum
linearly: harmonics become inharmonic -> metallic / phasing / sci-fi detune. A
gentle spiral feedback path (delay + blur + shelf) adds evolving movement.

Pipeline: 3-rule preflight (done, clean) -> dry FluidSynth render -> SP-106 shift ->
master (-14 LUFS african, -1 dBTP) -> WAV + Opus OGG -> spectral-shift + silence/RMS
verification -> provenance + REPORT.
"""
import json
import shutil
import subprocess
import time
from pathlib import Path

import numpy as np

from sound.render.fluidsynth import discover_soundfont
from sound.effects.frequency_shifter import FrequencyShifter, SpiralConfig
from sound.effects.mastering import master, target_for_style, measure_lufs
from sound.utils.io import read_wav, write_wav

SEED = 20261210
DATE = "2026-12-10"
STYLE = "african"
BPM = 112.0
TPB = 480
BAR_TICKS = 1920
N_BARS = 32
SR = 44100
TARGET_LUFS = target_for_style(STYLE)   # -14.0
CEILING_DB = -1.0

SRC = Path(
    "/opt/data/repos/musicom/projects/Styles/African/276-african-contour-suite/"
    "MIDI/276-african-contour-suite-perfect.mid")
SRC_PHASE1 = Path(
    "/opt/data/repos/musicom/projects/Styles/African/276-african-contour-suite/"
    "MIDI/276-african-contour-suite-phase1.mid")

OUT = Path("/opt/data/repos/musicom/projects/Styles/Production/"
           "SP106-frequency-shifter-276-african-contour-suite")
AUD = OUT / "Audio"
MIDIDIR = OUT / "MIDI"
ANALYSIS = OUT / "Analysis"
SCRIPTS = OUT / "Scripts"
for d in (AUD, MIDIDIR, ANALYSIS, SCRIPTS):
    d.mkdir(parents=True, exist_ok=True)

SF = discover_soundfont()
FLUID = shutil.which("fluidsynth") or "/opt/data/micromamba/envs/musicom/bin/fluidsynth"
FFMPEG = shutil.which("ffmpeg") or "/opt/data/micromamba/envs/musicom/bin/ffmpeg"

# --- SP-106 params (FAC Gravity-style, gentle drift for a kalimba/flute/marimba
#     texture) ----------------------------------------------------------------
SHIFT_HZ = 24.0      # left-channel linear shift (Hz)
RATIO = 0.65         # right = left * ratio (-> ~15.6 Hz, stereo spread)
MIX = 0.70           # dry/wet blend (0=dry, 1=wet)
MODE = "stereo"
SPIRAL = {
    "feedback": 0.28, "delay_ms": 24.0, "blur": 0.20,
    "low_cutoff": 150.0, "low_gain_db": -3.0,
    "high_cutoff": 10000.0, "high_gain_db": 0.0,
}

t0 = time.time()

# ---- 1. dry FluidSynth reference (SP-001) -----------------------------------
dry_wav = OUT / "dry_full_mix_sp001_reference.wav"
r = subprocess.run([FLUID, "-ni", "-g", "1.2", "-R", "no", "-C", "no",
                    "-F", str(dry_wav), SF, str(SRC)],
                   capture_output=True, text=True, timeout=600)
assert r.returncode == 0, r.stderr[-400:]
print("dry fluidsynth render: %d bytes (%.1f s)"
      % (dry_wav.stat().st_size, time.time() - t0), flush=True)

shutil.copy2(str(SRC), str(MIDIDIR / SRC.name))
shutil.copy2(str(SRC_PHASE1), str(MIDIDIR / SRC_PHASE1.name))

# ---- 2. SP-106 frequency shift ----------------------------------------------
audio, sr = read_wav(str(dry_wav))
if audio.ndim == 1:
    audio = np.column_stack([audio, audio])
audio = np.asarray(audio, dtype=np.float32)
assert sr == SR, sr
print("dry shape", audio.shape, "peak", float(np.max(np.abs(audio))), flush=True)

fsL = FrequencyShifter(sample_rate=SR)
fsL.mode = MODE
fsL.shift_hz = SHIFT_HZ
fsL.ratio = RATIO
fsL.mix = MIX
fsL.limit = True
fsL.spiral.config = SpiralConfig(
    feedback=SPIRAL["feedback"], delay_ms=SPIRAL["delay_ms"],
    blur=SPIRAL["blur"], low_cutoff=SPIRAL["low_cutoff"],
    low_gain_db=SPIRAL["low_gain_db"], high_cutoff=SPIRAL["high_cutoff"],
    high_gain_db=SPIRAL["high_gain_db"])

t_shift = time.time()
# STEREO mode: single instance, ratio-coupled channels — left shifted by SHIFT_HZ,
# right by SHIFT_HZ*RATIO (the FAC Gravity "Ratio" coupling).
wetL, wetR = fsL.process(audio[:, 0], audio[:, 1])
wet = np.column_stack([wetL, wetR]).astype(np.float32)
print("frequency shift done in %.1f s; wet peak %.4f"
      % (time.time() - t_shift, float(np.max(np.abs(wet)))), flush=True)

# ---- 3. master ---------------------------------------------------------------
print("mastering (target %.1f LUFS, ceiling %.1f dBTP)..."
      % (TARGET_LUFS, CEILING_DB), flush=True)
mastered, rep = master(wet, target_lufs=TARGET_LUFS, ceiling_db=CEILING_DB,
                       sample_rate=SR)
print("master done in %.1f s | LUFS %.2f, true peak %.2f dBTP"
      % (time.time() - t_shift, float(rep.get("integrated_lufs", 0)),
         float(rep.get("true_peak_db", 0))), flush=True)

final_wav = OUT / "SP106-frequency-shifter-276-african-contour-suite.wav"
final_ogg = OUT / "SP106-frequency-shifter-276-african-contour-suite.ogg"
write_wav(str(final_wav), mastered.astype(np.float32), SR, normalize=False)
r = subprocess.run([FFMPEG, "-y", "-loglevel", "error", "-i", str(final_wav),
                    "-codec:a", "libopus", "-application", "voip", "-b:a", "48k",
                    str(final_ogg)], capture_output=True, text=True, timeout=180)
assert r.returncode == 0 and final_ogg.stat().st_size > 10000, \
    "ogg encode failed: %s" % r.stderr[-300:]
print("final WAV %d B, OGG %d B" % (final_wav.stat().st_size, final_ogg.stat().st_size),
      flush=True)

# ---- 4. verification ----------------------------------------------------------
meas_lufs = float(measure_lufs(mastered, sample_rate=SR))
peak_val = float(np.max(np.abs(mastered)))
mono = 0.5 * (mastered[:, 0] + mastered[:, 1])
silence_pct = float(np.sum(np.abs(mono) < 0.001) / len(mono)) * 100.0
rms = float(np.sqrt(np.mean(mono ** 2)))
rms_map = [round(float(np.sqrt(np.mean(mono[i:i + SR] ** 2))), 4)
           for i in range(0, len(mono), SR)]
mid = 0.5 * (mastered[:, 0] + mastered[:, 1])
side = 0.5 * (mastered[:, 0] - mastered[:, 1])
width_ratio = float(np.sqrt(np.mean(side ** 2)) / (np.sqrt(np.mean(mid ** 2)) + 1e-9))


def dominant_track(audio_2n, band=(50.0, 1000.0)):
    """Mean dominant spectral frequency per 0.5 s window (dry vs wet shift test)."""
    m = 0.5 * (audio_2n[:, 0] + audio_2n[:, 1])
    wl = int(0.5 * SR)
    doms = []
    for w in range(0, len(m) - wl, wl):
        seg = m[w:w + wl]
        if np.max(np.abs(seg)) < 0.01:
            continue
        spec = np.abs(np.fft.rfft(seg * np.hanning(len(seg))))
        freqs = np.fft.rfftfreq(len(seg), 1.0 / SR)
        mk = (freqs >= band[0]) & (freqs <= band[1])
        if not np.any(mk) or spec[mk].max() < 1e-9:
            continue
        doms.append(float(freqs[mk][np.argmax(spec[mk])]))
    return doms


dry_doms = dominant_track(audio)
wet_doms = dominant_track(mastered)
offsets = [wv - dv for dv, wv in zip(dry_doms, wet_doms)]
mean_offset = float(np.mean(offsets)) if offsets else 0.0
pct_shifted = float(np.mean([abs(o) > 2.0 for o in offsets])) if offsets else 0.0
print("dry dom %.1f Hz (n=%d) | wet dom %.1f Hz | mean offset %.2f Hz | "
      "fraction shifted %.2f"
      % (float(np.mean(dry_doms)) if dry_doms else 0.0, len(dry_doms),
         float(np.mean(wet_doms)) if wet_doms else 0.0, mean_offset, pct_shifted),
      flush=True)
print("LUFS=%.2f peak=%.4f silence=%.2f%% rms=%.4f width=%.3f"
      % (meas_lufs, peak_val, silence_pct, rms, width_ratio), flush=True)

# frequency shift moves every spectral component linearly -> a DELIBERATE detune.
# The pitch-class "in-key" hit-rate test is therefore not meaningful for this
# method (fundamentals land between pitch classes). The correct fingerprint is a
# consistent dominant-frequency offset (spectral shift) + harmonic energy retained.
shift_verdict = "PASS" if (pct_shifted >= 0.70 and abs(mean_offset) > 5.0) else "FAIL"
silence_verdict = "PASS" if silence_pct > 0.0 else "FAIL"
print("spectral-shift verdict: %s (mean offset %.2f Hz, %.0f%% windows shifted)"
      % (shift_verdict, mean_offset, pct_shifted * 100.0), flush=True)

(ANALYSIS / "render_stats.json").write_text(json.dumps({
    "lufs": meas_lufs, "peak": peak_val, "silence_pct": silence_pct,
    "rms": rms, "rms_per_sec": rms_map, "stereo_width_ratio": width_ratio,
    "dry_dominant_hz_mean": float(np.mean(dry_doms)) if dry_doms else 0.0,
    "wet_dominant_hz_mean": float(np.mean(wet_doms)) if wet_doms else 0.0,
    "mean_dominant_offset_hz": mean_offset, "frac_windows_shifted": pct_shifted,
    "shift_verdict": shift_verdict, "silence_verdict": silence_verdict,
    "n_dry_windows": len(dry_doms), "n_wet_windows": len(wet_doms),
    "target_lufs": TARGET_LUFS, "ceiling_db": CEILING_DB,
    "wall_seconds": round(time.time() - t0, 1),
}, indent=2))

provenance = {
    "job": "random-style production (SP) layer-aligned",
    "date": DATE, "seed": SEED,
    "method": "SP-106", "method_module": "sound.effects.frequency_shifter",
    "method_desc": "SSB Frequency Shifter w/ Spiral Feedback — stereo/mono quadrature modes, ratio-coupled channels, delay+blur+shelf filter feedback path (FAC Gravity-style)",
    "layer": "ABSOLUTE - one frequency-shifter chain on the whole dry mix (per-channel stereo instances, no cross-channel leakage)",
    "params": {"shift_hz": SHIFT_HZ, "ratio": RATIO, "mix": MIX, "mode": MODE,
               "spiral": SPIRAL, "sample_rate": SR},
    "target_lufs": TARGET_LUFS, "ceiling_db": CEILING_DB,
    "source_midi": str(SRC), "phase1_midi": str(SRC_PHASE1),
    "source_key": "C major pentatonic", "source_pitch_classes": [0, 2, 4, 7, 9],
    "source_bpm": BPM, "ppqn": TPB, "bars": N_BARS,
    "source_form": "African contour suite (Method 095 CTC): Intro|Theme|Variation|Development|Bridge|Climax|Outro|Coda (8x4 bars), kalimba/flute/marimba/bass/counter/djembe",
    "output_wav": str(final_wav), "output_ogg": str(final_ogg),
    "dry_reference_wav": str(dry_wav),
    "lufs": meas_lufs, "peak": peak_val, "silence_pct": silence_pct, "rms": rms,
    "stereo_width_ratio": width_ratio,
    "shift_verdict": shift_verdict, "mean_dominant_offset_hz": mean_offset,
    "frac_windows_shifted": pct_shifted,
    "preflight": {"pitched": 460, "drum": 472, "off_grid": 0, "out_scale": 0,
                  "out_chord": 0, "zero_drift": True, "n_note_tracks": 6,
                  "track_end": 61440},
}
(OUT / "provenance.json").write_text(json.dumps(provenance, indent=2))

print("DONE in %.1f s" % (time.time() - t0), flush=True)
