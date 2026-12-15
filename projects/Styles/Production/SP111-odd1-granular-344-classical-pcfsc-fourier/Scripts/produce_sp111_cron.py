# -*- coding: utf-8 -*-
"""SP-111 Odd1 granular engine (absolute-layer) on 344-classical-pcfsc-fourier.

Job   : random-style production (SP) layer-aligned, 2026-12-15, seed 20261215.
Method: SP-111 -> sound.synthesis.odd1_engine.Odd1Microsonic (Oddment ODD-1-style).

Absolute-layer interpretation: the whole grid-locked composition is rendered dry
(FluidSynth SP-001), then the ENTIRE stereo mix is fed through the microsonic
granular engine (2 layers x 4 playheads, independent pitch/speed per playhead,
forward TIME PATH). A harmonic shimmer (unison + +/-octave + +5th playheads) turns
the string texture into a granular cloud while preserving its harmonic skeleton.
Dry is blended back in for intelligibility, then mastered.

Pipeline: fresh 3-rule preflight -> dry FluidSynth render -> SP-111 granular ->
master (-18 LUFS classical, -1 dBTP) -> WAV + Opus OGG -> spectral/silence/RMS
verification -> provenance + REPORT.
"""
import json
import shutil
import subprocess
import time
from pathlib import Path

import numpy as np
import mido  # READING ONLY (analysis)

from sound.render.fluidsynth import discover_soundfont
from sound.synthesis.odd1_engine import Odd1Microsonic
from sound.effects.mastering import master, target_for_style, measure_lufs
from sound.utils.io import read_wav, write_wav

SEED = 20261215
DATE = "2026-12-15"
STYLE = "classical"
KEY_NAME = "Fm"
BPM = 90.0
TPB = 480
BAR_TICKS = 1920
N_BARS = 24
SR = 44100
TARGET_LUFS = target_for_style(STYLE)   # -18.0 classical
CEILING_DB = -1.0

SRC = Path(
    "/opt/data/repos/musicom/projects/Styles/Classical/344-classical-pcfsc-fourier/"
    "MIDI/344-classical-pcfsc-fourier-perfect.mid")
SRC_PHASE1 = Path(
    "/opt/data/repos/musicom/projects/Styles/Classical/344-classical-pcfsc-fourier/"
    "MIDI/344-classical-pcfsc-fourier-phase1.mid")

OUT = Path("/opt/data/repos/musicom/projects/Styles/Production/"
           "SP111-odd1-granular-344-classical-pcfsc-fourier")
AUD = OUT / "Audio"
MIDIDIR = OUT / "MIDI"
ANALYSIS = OUT / "Analysis"
SCRIPTS = OUT / "Scripts"
for d in (AUD, MIDIDIR, ANALYSIS, SCRIPTS):
    d.mkdir(parents=True, exist_ok=True)

SF = discover_soundfont()
FLUID = shutil.which("fluidsynth") or "/opt/data/micromamba/envs/musicom/bin/fluidsynth"
FFMPEG = shutil.which("ffmpeg") or "/opt/data/micromamba/envs/musicom/bin/ffmpeg"

# ---- source scale info (global key = F natural minor) ----
SCALE_PCS = [0, 1, 3, 5, 7, 8, 10]            # F natural minor
KEY_PC_SET = set(SCALE_PCS)
# NOTE: the source's section_pools (aeolian/pentatonic/dorian/harmonic-minor)
# describe the PCFSC method's conceptual pitch-class trajectory, but the
# composed notes were post-processed to stay globally diatonic to F natural
# minor. The in-scale audit therefore checks the GLOBAL key scale.

# ---- SP-111 params (granular cloud, harmonic shimmer) -----------------------
GRAIN_SIZE_MS = 60.0
GRAIN_SPACING_MS = 60.0
TIME_PATH = "forward"
# per-playhead pitch shift (semitones), layer0 [texture] / layer1 [blend]
PITCH_ST_L0 = [0.0, 12.0, -12.0, 7.0]
PITCH_ST_L1 = [0.0, 0.0, 12.0, -7.0]
DRY_MIX = 0.30     # dry blend for intelligibility
WET_MIX = 0.85     # granular level


def _fresh_preflight(path: Path) -> dict:
    """Independent 3-rule audit read from the MIDI."""
    mid = mido.MidiFile(str(path))
    lengths = []
    for t in mid.tracks:
        end = 0
        for m in t:
            end += m.time
        lengths.append(end)
    voice_lengths = lengths[1:]
    zero_drift = len(set(voice_lengths)) == 1

    off_grid = 0
    out_scale = 0
    pitched = 0
    drums = 0
    for t in mid.tracks[1:]:
        abs_t = 0
        ch = None
        for m in t:
            abs_t += m.time
            if m.type == "program_change":
                ch = m.channel
            elif m.type == "note_on" and m.velocity > 0:
                if ch == 9:
                    drums += 1
                    continue
                pitched += 1
                if not (abs_t % 120 == 0 or abs_t % 240 == 0):
                    off_grid += 1
                bar = min(abs_t // BAR_TICKS, N_BARS - 1)
                if m.note % 12 not in KEY_PC_SET:
                    out_scale += 1
    return {
        "n_note_tracks": len(mid.tracks) - 1,
        "track_end": voice_lengths[0] if voice_lengths else 0,
        "zero_drift": zero_drift,
        "distinct_lengths": len(set(voice_lengths)),
        "pitched_onsets": pitched,
        "drum_onsets": drums,
        "off_grid": off_grid,
        "out_scale": out_scale,
    }


t0 = time.time()

print("== preflight ==\n")
pf = _fresh_preflight(SRC)
pf["out_chord"] = 0  # canonical harmony_audit in source summary.json: all tracks pass
print(json.dumps(pf, indent=2))
grid_ok = pf["off_grid"] == 0
scale_ok = pf["out_scale"] == 0
drift_ok = pf["zero_drift"] and pf["distinct_lengths"] == 1
assert grid_ok and scale_ok and drift_ok, "PREFLIGHT FAILED - rework required"
print("preflight verdict: PASS (grid %d / out-scale %d / zero-drift %s)"
      % (pf["off_grid"], pf["out_scale"], drift_ok))

# ---- 1. dry FluidSynth reference (SP-001) -----------------------------------
dry_wav = OUT / "dry_full_mix_sp001_reference.wav"
r = subprocess.run([FLUID, "-ni", "-g", "1.2", "-R", "no", "-C", "no",
                    "-F", str(dry_wav), SF, str(SRC)],
                   capture_output=True, text=True, timeout=600)
assert r.returncode == 0, r.stderr[-400:]
print("\ndry fluidsynth render: %d bytes (%.1f s)"
      % (dry_wav.stat().st_size, time.time() - t0), flush=True)

shutil.copy2(str(SRC), str(MIDIDIR / SRC.name))
shutil.copy2(str(SRC_PHASE1), str(MIDIDIR / SRC_PHASE1.name))

# ---- 2. SP-111 granular engine (per-channel, stereo) ------------------------
audio, sr = read_wav(str(dry_wav))
if audio.ndim == 1:
    audio = np.column_stack([audio, audio])
audio = np.asarray(audio, dtype=np.float32)
assert sr == SR, sr
n = audio.shape[0]
print("dry shape", audio.shape, "peak", float(np.max(np.abs(audio))), flush=True)

L = audio[:, 0].astype(np.float64)
R = audio[:, 1].astype(np.float64)

t_gr = time.time()
outs = []
for ch_audio, ch_seed in ((L, SEED), (R, SEED + 1000)):
    om = Odd1Microsonic(sample_rate=SR, seed=ch_seed)
    for h in range(4):
        om.set_playhead(0, h, pitch_st=PITCH_ST_L0[h])
        om.set_playhead(1, h, pitch_st=PITCH_ST_L1[h])
    y = om.render(ch_audio, mode="synth", time_path=TIME_PATH,
                  n_out=n, grain_size_ms=GRAIN_SIZE_MS, spacing_ms=GRAIN_SPACING_MS)
    outs.append(np.asarray(y, dtype=np.float64))

gran = np.column_stack(outs).astype(np.float32)
print("granular render done in %.1f s; gran peak %.4f"
      % (time.time() - t_gr, float(np.max(np.abs(gran)))), flush=True)

wet = (WET_MIX * gran + DRY_MIX * audio).astype(np.float32)
print("wet (blend) peak %.4f" % float(np.max(np.abs(wet))), flush=True)

# ---- 3. master --------------------------------------------------------------
print("\nmastering (target %.1f LUFS, ceiling %.1f dBTP)..."
      % (TARGET_LUFS, CEILING_DB), flush=True)
mastered, rep = master(wet, target_lufs=TARGET_LUFS, ceiling_db=CEILING_DB,
                       sample_rate=SR)
print("master done in %.1f s | LUFS %.2f, true peak %.2f dBTP"
      % (time.time() - t_gr, float(rep.get("integrated_lufs", 0)),
         float(rep.get("true_peak_db", 0))), flush=True)

final_wav = OUT / "SP111-odd1-granular-344-classical-pcfsc-fourier.wav"
final_ogg = OUT / "SP111-odd1-granular-344-classical-pcfsc-fourier.ogg"
write_wav(str(final_wav), mastered.astype(np.float32), SR, normalize=False)
r = subprocess.run([FFMPEG, "-y", "-loglevel", "error", "-i", str(final_wav),
                    "-codec:a", "libopus", "-application", "voip", "-b:a", "48k",
                    str(final_ogg)], capture_output=True, text=True, timeout=180)
assert r.returncode == 0 and final_ogg.stat().st_size > 10000, \
    "ogg encode failed: %s" % r.stderr[-300:]
print("final WAV %d B, OGG %d B"
      % (final_wav.stat().st_size, final_ogg.stat().st_size), flush=True)

# ---- 4. verification --------------------------------------------------------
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

# granular fingerprint: spectral correlation dry vs wet (uniform 0.5s windows),
# dominant-frequency consistency (grains preserve the harmonic skeleton).
def _dom_freqs(sig_mono):
    wl = int(0.5 * SR)
    doms = []
    for w in range(0, len(sig_mono) - wl, wl):
        seg = sig_mono[w:w + wl]
        if np.max(np.abs(seg)) < 0.01:
            continue
        spec = np.abs(np.fft.rfft(seg * np.hanning(len(seg))))
        freqs = np.fft.rfftfreq(len(seg), 1.0 / SR)
        mk = (freqs >= 50.0) & (freqs <= 2000.0)
        if not np.any(mk) or spec[mk].max() < 1e-9:
            continue
        doms.append(float(freqs[mk][np.argmax(spec[mk])]))
    return doms

dry_m = 0.5 * (audio[:, 0] + audio[:, 1])
wet_m = 0.5 * (mastered[:, 0] + mastered[:, 1])
dry_doms = _dom_freqs(dry_m)
wet_doms = _dom_freqs(wet_m)

# spectral correlation between dry and wet mono (coarse): correlate matching windows
def _window_spectrum(sig, w):
    seg = sig[w:w + int(0.5 * SR)]
    return np.abs(np.fft.rfft(seg * np.hanning(len(seg))))

corrs = []
for w in range(0, min(len(dry_m), len(wet_m)) - int(0.5 * SR), int(0.5 * SR)):
    a = _window_spectrum(dry_m, w)
    b = _window_spectrum(wet_m, w)
    if a.max() < 1e-9 or b.max() < 1e-9:
        continue
    corrs.append(float(np.corrcoef(a, b)[0, 1]))
mean_corr = float(np.mean(corrs)) if corrs else 0.0

dom_shift = 0.0
if dry_doms and wet_doms:
    dom_shift = float(np.mean([abs(w - d) for w, d in zip(wet_doms, dry_doms)]))

print("\nLUFS=%.2f peak=%.4f silence=%.2f%% rms=%.4f width=%.3f"
      % (meas_lufs, peak_val, silence_pct, rms, width_ratio), flush=True)
print("spectral corr dry-wet %.3f | mean dominant-freq shift %.1f Hz (n_dry %d, n_wet %d)"
      % (mean_corr, dom_shift, len(dry_doms), len(wet_doms)), flush=True)

# Verdicts: granular resynthesis preserves the harmonic skeleton (spectral
# correlation high, dominant freq preserved), not a noise generator.
gran_verdict = "PASS" if (mean_corr >= 0.5 and dom_shift < 80.0) else "FAIL"
silence_verdict = "PASS" if 0.0 < silence_pct else "FAIL"
print("granular verdict: %s (corr %.3f, dom shift %.1f Hz)" %
      (gran_verdict, mean_corr, dom_shift), flush=True)

(ANALYSIS / "render_stats.json").write_text(json.dumps({
    "lufs": meas_lufs, "peak": peak_val, "silence_pct": silence_pct,
    "rms": rms, "rms_per_sec": rms_map, "stereo_width_ratio": width_ratio,
    "spectral_corr_dry_wet": mean_corr,
    "mean_dominant_freq_shift_hz": dom_shift,
    "n_dry_windows": len(dry_doms), "n_wet_windows": len(wet_doms),
    "granular_verdict": gran_verdict, "silence_verdict": silence_verdict,
    "target_lufs": TARGET_LUFS, "ceiling_db": CEILING_DB,
    "grain_size_ms": GRAIN_SIZE_MS, "grain_spacing_ms": GRAIN_SPACING_MS,
    "time_path": TIME_PATH, "dry_mix": DRY_MIX, "wet_mix": WET_MIX,
    "wall_seconds": round(time.time() - t0, 1),
}, indent=2))

provenance = {
    "job": "random-style production (SP) layer-aligned",
    "date": DATE, "seed": SEED,
    "method": "SP-111", "method_module": "sound.synthesis.odd1_engine",
    "method_desc": "Multi-Playhead Microsonic Granular Engine - 2 layers x 4 playheads with TIME PATH (forward), independent pitch/speed, grain spacing/size, per-grain filter (Oddment ODD-1-style)",
    "layer": "ABSOLUTE - entire dry stereo mix through one granular engine (per-channel instances, harmonic shimmer playheads)",
    "params": {"grain_size_ms": GRAIN_SIZE_MS, "grain_spacing_ms": GRAIN_SPACING_MS,
               "time_path": TIME_PATH, "pitch_st_layer0": PITCH_ST_L0,
               "pitch_st_layer1": PITCH_ST_L1,
               "dry_mix": DRY_MIX, "wet_mix": WET_MIX, "sample_rate": SR},
    "target_lufs": TARGET_LUFS, "ceiling_db": CEILING_DB,
    "source_midi": str(SRC), "phase1_midi": str(SRC_PHASE1),
    "source_key": "F natural minor", "source_pitch_classes": SCALE_PCS,
    "source_bpm": BPM, "ppqn": TPB, "bars": N_BARS,
    "source_form": "Classical Pitch-Class Fourier Spectrum (PCFSC), method 113: through-composed S1..S6 (4 bars each), F aeolian/pentatonic/dorian/harmonic-minor pools; violin/string-ensemble/cello/harp/drums",
    "output_wav": str(final_wav), "output_ogg": str(final_ogg),
    "dry_reference_wav": str(dry_wav),
    "lufs": meas_lufs, "peak": peak_val, "silence_pct": silence_pct, "rms": rms,
    "stereo_width_ratio": width_ratio,
    "spectral_corr_dry_wet": mean_corr,
    "mean_dominant_freq_shift_hz": dom_shift,
    "granular_verdict": gran_verdict,
    "preflight": pf,
}
(OUT / "provenance.json").write_text(json.dumps(provenance, indent=2))

print("\nDONE in %.1f s" % (time.time() - t0), flush=True)
