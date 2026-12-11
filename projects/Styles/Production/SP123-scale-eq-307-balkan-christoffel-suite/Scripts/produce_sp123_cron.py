# -*- coding: utf-8 -*-
"""SP-123 Scale-Aware Harmonic EQ (absolute-layer effect) on
307-balkan-christoffel-suite (Balkan, D Dorian + bVI, 11/8 @ 160 BPM).

Job   : random-style production (SP) layer-aligned, 2026-12-11, seed 20261211.
Method: SP-123 -> sound.effects.scale_eq (Scaler EQ Pro-style key-locked EQ).

Absolute-layer interpretation: the whole grid-locked composition is rendered dry
(FluidSynth SP-001 reference), then ONE ScaleEQ chain (key-locked harmonic peak
bank + M/S Magic Shelf) is applied across the ENTIRE mix. In-key note
fundamentals (D Dorian: D E F G A B C) are BOOSTED; out-of-key notes (the
borrowed bVI Bb + any chromatic residue) are CUT. A low shelf lifts the Mid,
a high shelf lifts the Sides. This "tunes" the whole mix toward the key, making
the harmonic centre audibly stronger.

Pipeline: 3-rule preflight -> dry FluidSynth render -> SP-123 ScaleEQ -> master
(-14 LUFS balkan, -1 dBTP) -> WAV + Opus OGG -> in-key/out-key band-energy
verification + silence/RMS -> provenance + REPORT.

Performance note: 61-band peaking cascade (midi 36..96) runs a pure-python
per-sample biquad loop -> expect minutes; run in background.
"""
import json
import shutil
import subprocess
import time
from pathlib import Path

import mido
import numpy as np

from sound.render.fluidsynth import discover_soundfont
from sound.effects.scale_eq import ScaleEQ, note_freq
from sound.effects.mastering import master, target_for_style, measure_lufs
from sound.utils.io import read_wav, write_wav

SEED = 20261211
DATE = "2026-12-11"
STYLE = "balkan"
BPM = 160.0
TPB = 480
BAR = 1320            # 11 sixteenths (11/8 kopanitsa)
GRID = 120            # 16th
N_BARS = 32
SR = 44100
TARGET_LUFS = target_for_style(STYLE)   # -14.0 (balkan not in map -> fallback)
CEILING_DB = -1.0

ROOT = Path("/opt/data/repos/musicom/projects/Styles/Balkan/"
            "307-balkan-christoffel-suite")
SRC_PERFECT = ROOT / "MIDI/307-balkan-christoffel-suite-perfect.mid"
SRC_HUMANIZED = ROOT / "MIDI/307-balkan-christoffel-suite-humanized.mid"
SRC_PHASE1 = ROOT / "MIDI/307-balkan-christoffel-suite-phase1.mid"

OUT = Path("/opt/data/repos/musicom/projects/Styles/Production/"
           "SP123-scale-eq-307-balkan-christoffel-suite")
AUD = OUT / "Audio"
MIDIDIR = OUT / "MIDI"
ANALYSIS = OUT / "Analysis"
SCRIPTS = OUT / "Scripts"
for d in (AUD, MIDIDIR, ANALYSIS, SCRIPTS):
    d.mkdir(parents=True, exist_ok=True)

SF = discover_soundfont()
FLUID = shutil.which("fluidsynth") or "/opt/data/micromamba/envs/musicom/bin/fluidsynth"
FFMPEG = shutil.which("ffmpeg") or "/opt/data/micromamba/envs/musicom/bin/ffmpeg"

# --- key / harmony (D Dorian + bVI Bb) ---------------------------------------
KEY_PCS = {0, 2, 4, 5, 7, 9, 10, 11}     # D dorian + Bb (absolute pcs)
CHORD_PCS = {
    "Dm": {2, 5, 9}, "C": {0, 4, 7}, "G": {7, 11, 2},
    "F": {5, 9, 0}, "Am": {9, 0, 4}, "Bb": {10, 2, 5},
}
SECTION_PROG = [
    ["Dm", "Dm", "C", "Dm"], ["Dm", "C", "G", "Dm"], ["C", "G", "Dm", "G"],
    ["F", "C", "Dm", "Am"], ["G", "F", "C", "Dm"], ["C", "Am", "G", "F"],
    ["Dm", "G", "C", "Dm"], ["Bb", "C", "Dm", "Dm"],
]
BAR_CHORDS = [c for prog in SECTION_PROG for c in prog]
assert len(BAR_CHORDS) == N_BARS


def audit_midi(path):
    mid = mido.MidiFile(str(path))
    lengths = [sum(m.time for m in tr if not m.is_meta) for tr in mid.tracks[1:]]
    drift_ok = len(set(lengths)) == 1
    off_grid = scale_viol = chord_viol = pitched = drum = 0
    for tr in mid.tracks[1:]:
        t = 0
        for m in tr:
            if not m.is_meta:
                t += m.time
            if m.type != "note_on" or m.velocity == 0:
                continue
            if m.channel == 9:
                drum += 1
                continue
            pitched += 1
            if t % GRID != 0:
                off_grid += 1
            pc = m.note % 12
            bar = min(t // BAR, N_BARS - 1)
            if pc not in KEY_PCS:
                scale_viol += 1
            if pc not in CHORD_PCS[BAR_CHORDS[bar]]:
                chord_viol += 1
    return {"zero_drift": drift_ok, "track_len": lengths[0] if drift_ok else lengths,
            "pitched": pitched, "drum": drum, "off_grid": off_grid,
            "out_scale": scale_viol, "out_chord": chord_viol}


t0 = time.time()

# ---- 1. PREFLIGHT (3-rule gate) on the grid-locked source -------------------
p = audit_midi(SRC_PERFECT)
print("PREFLIGHT perfect: pitched=%d drum=%d off_grid=%d out_scale=%d "
      "out_chord=%d zero_drift=%s track_len=%s"
      % (p["pitched"], p["drum"], p["off_grid"], p["out_scale"], p["out_chord"],
         p["zero_drift"], p["track_len"]), flush=True)
assert p["off_grid"] == 0 and p["out_scale"] == 0 and p["out_chord"] == 0 \
    and p["zero_drift"], "perfect source is NOT clean -> rework required"


# ---- 2. dry FluidSynth reference (SP-001) -----------------------------------
dry_wav = OUT / "dry_full_mix_sp001_reference.wav"
r = subprocess.run([FLUID, "-ni", "-g", "1.2", "-R", "no", "-C", "no",
                    "-F", str(dry_wav), SF, str(SRC_PERFECT)],
                   capture_output=True, text=True, timeout=600)
assert r.returncode == 0 and dry_wav.stat().st_size > 10000, r.stderr[-400:]
print("dry fluidsynth render: %d bytes (%.1f s)"
      % (dry_wav.stat().st_size, time.time() - t0), flush=True)

shutil.copy2(str(SRC_PERFECT), str(MIDIDIR / SRC_PERFECT.name))
shutil.copy2(str(SRC_HUMANIZED), str(MIDIDIR / SRC_HUMANIZED.name))
shutil.copy2(str(SRC_PHASE1), str(MIDIDIR / SRC_PHASE1.name))

# ---- 3. SP-123 ScaleEQ (D Dorian key-locked + bVI handled as cut) -----------
audio, sr = read_wav(str(dry_wav))
if audio.ndim == 1:
    audio = np.column_stack([audio, audio])
audio = np.asarray(audio, dtype=np.float64)
assert sr == SR, sr
print("dry shape", audio.shape, "peak", float(np.max(np.abs(audio))), flush=True)

ROOT_MIDI = 62        # D4 (root pc 2 -> D Dorian)
SCALE = "dorian"      # D E F G A B C = key (Bb bVI borrowed -> out-of-key cut)
BOOST_DB = 4.0
CUT_DB = -4.0
Q = 30.0
MIDI_LO = 36
MIDI_HI = 96
LOW_SHELF_MID_DB = 2.0     # lift Mid bottom
HIGH_SHELF_SIDE_DB = 1.5   # lift Sides top

eq = ScaleEQ(sample_rate=SR)
t_eq = time.time()
wet = eq.process(audio, root=ROOT_MIDI, scale=SCALE,
                 boost_db=BOOST_DB, cut_db=CUT_DB, q=Q,
                 midi_lo=MIDI_LO, midi_hi=MIDI_HI,
                 low_shelf_mid_db=LOW_SHELF_MID_DB,
                 high_shelf_side_db=HIGH_SHELF_SIDE_DB)
wet = np.asarray(wet, dtype=np.float32)
print("ScaleEQ done in %.1f s; wet peak %.4f"
      % (time.time() - t_eq, float(np.max(np.abs(wet)))), flush=True)

# ---- 4. master ---------------------------------------------------------------
print("mastering (target %.1f LUFS, ceiling %.1f dBTP)..."
      % (TARGET_LUFS, CEILING_DB), flush=True)
mastered, rep = master(wet, target_lufs=TARGET_LUFS, ceiling_db=CEILING_DB,
                       sample_rate=SR)
print("master done | LUFS %.2f, true peak %.2f dBTP"
      % (float(rep.get("integrated_lufs", 0)), float(rep.get("true_peak_db", 0))),
      flush=True)

final_wav = OUT / "SP123-scale-eq-307-balkan-christoffel-suite.wav"
final_ogg = OUT / "SP123-scale-eq-307-balkan-christoffel-suite.ogg"
write_wav(str(final_wav), mastered.astype(np.float32), SR, normalize=False)
r = subprocess.run([FFMPEG, "-y", "-loglevel", "error", "-i", str(final_wav),
                    "-codec:a", "libopus", "-application", "voip", "-b:a", "48k",
                    str(final_ogg)], capture_output=True, text=True, timeout=180)
assert r.returncode == 0 and final_ogg.stat().st_size > 10000, \
    "ogg encode failed: %s" % r.stderr[-300:]
print("final WAV %d B, OGG %d B"
      % (final_wav.stat().st_size, final_ogg.stat().st_size), flush=True)

# ---- 5. verification ---------------------------------------------------------
meas_lufs = float(measure_lufs(mastered, sample_rate=SR))
peak_val = float(np.max(np.abs(mastered)))
mono = 0.5 * (mastered[:, 0].astype(np.float64) + mastered[:, 1].astype(np.float64))
silence_pct = float(np.sum(np.abs(mono) < 0.001) / len(mono)) * 100.0
rms = float(np.sqrt(np.mean(mono ** 2)))
rms_map = [round(float(np.sqrt(np.mean(mono[i:i + SR] ** 2))), 4)
           for i in range(0, len(mono), SR)]
side = 0.5 * (mastered[:, 0].astype(np.float64) - mastered[:, 1].astype(np.float64))
mid = mono
width_ratio = float(np.sqrt(np.mean(side ** 2)) / (np.sqrt(np.mean(mid ** 2)) + 1e-9))


def band_energy(sig, midi, sr=SR):
    """Narrow-band (Q=15) probe RMS around a note fundamental (dorian key-lock
    fingerprint: in-key boosted, out-key cut)."""
    f = note_freq(midi)
    w0 = 2.0 * np.pi * f / sr
    alpha = np.sin(w0) / (2.0 * 15.0)
    cw = np.cos(w0)
    b0, b1, b2 = alpha, 0.0, -alpha
    a0, a1, a2 = 1.0 + alpha, -2.0 * cw, 1.0 - alpha
    s1 = s2 = 0.0
    out = np.empty_like(sig)
    for i in range(len(sig)):
        xi = sig[i]
        yi = (b0 * xi + s1) / a0
        s1 = b1 * xi - a1 * yi + s2
        s2 = b2 * xi - a2 * yi
        out[i] = yi
    return float(np.sqrt(np.mean(out ** 2)))


# in-key (D dorian): D3 D4 A4 D5 ; out-of-key (chromatic): Eb4 F#4 Ab4 Bb4
IN_KEY = [50, 62, 69, 74]        # D3 D4 A4 D5
OUT_KEY = [51, 66, 68, 70]       # Eb4 F#4 Ab4 Bb4
dry_mono = 0.5 * (audio[:, 0] + audio[:, 1])
wet_mono = 0.5 * (mastered[:, 0].astype(np.float64) + mastered[:, 1].astype(np.float64))
band_report = {}
for midi in IN_KEY:
    d = band_energy(dry_mono, midi)
    w = band_energy(wet_mono, midi)
    band_report["in_%d" % midi] = {"dry": round(d, 5), "wet": round(w, 5),
                                   "ratio": round(w / (d + 1e-9), 3)}
for midi in OUT_KEY:
    d = band_energy(dry_mono, midi)
    w = band_energy(wet_mono, midi)
    band_report["out_%d" % midi] = {"dry": round(d, 5), "wet": round(w, 5),
                                    "ratio": round(w / (d + 1e-9), 3)}
in_ratios = [band_report["in_%d" % m]["ratio"] for m in IN_KEY]
out_ratios = [band_report["out_%d" % m]["ratio"] for m in OUT_KEY]
mean_in = float(np.mean(in_ratios))
mean_out = float(np.mean(out_ratios))
print("in-key band ratios  : %s (mean %.3f)" % (in_ratios, mean_in), flush=True)
print("out-key band ratios : %s (mean %.3f)" % (out_ratios, mean_out), flush=True)
# key-lock fingerprint: in-key boosted on average AND in-key net > out-key net
verdict = "PASS" if (mean_in > 1.0 and mean_in > mean_out) else "FAIL"
print("key-lock verdict: %s (in-key mean %.3f vs out-key mean %.3f)"
      % (verdict, mean_in, mean_out), flush=True)
silence_verdict = "PASS" if silence_pct > 0.0 else "FAIL"
print("LUFS=%.2f peak=%.4f silence=%.2f%% rms=%.4f width=%.3f"
      % (meas_lufs, peak_val, silence_pct, rms, width_ratio), flush=True)

(ANALYSIS / "render_stats.json").write_text(json.dumps({
    "lufs": meas_lufs, "peak": peak_val, "silence_pct": silence_pct,
    "rms": rms, "rms_per_sec": rms_map, "stereo_width_ratio": width_ratio,
    "band_report": band_report, "mean_in_key_ratio": mean_in,
    "mean_out_key_ratio": mean_out, "key_lock_verdict": verdict,
    "silence_verdict": silence_verdict,
    "target_lufs": TARGET_LUFS, "ceiling_db": CEILING_DB,
    "wall_seconds": round(time.time() - t0, 1),
}, indent=2))

provenance = {
    "job": "random-style production (SP) layer-aligned",
    "date": DATE, "seed": SEED,
    "method": "SP-123", "method_module": "sound.effects.scale_eq",
    "method_desc": "Scale-Aware Harmonic EQ — key/scale-locked peaking bank (boost in-key, cut out-of-key), M/S Magic Shelf (Scaler EQ Pro-style)",
    "layer": "ABSOLUTE - one ScaleEQ chain on the whole dry mix (key-locked harmonic peak bank + M/S Magic Shelf)",
    "params": {"root_midi": ROOT_MIDI, "scale": SCALE, "boost_db": BOOST_DB,
               "cut_db": CUT_DB, "q": Q, "midi_lo": MIDI_LO, "midi_hi": MIDI_HI,
               "low_shelf_mid_db": LOW_SHELF_MID_DB,
               "high_shelf_side_db": HIGH_SHELF_SIDE_DB, "sample_rate": SR},
    "target_lufs": TARGET_LUFS, "ceiling_db": CEILING_DB,
    "source_midi": str(SRC_PERFECT), "humanized_midi": str(SRC_HUMANIZED),
    "phase1_midi": str(SRC_PHASE1),
    "source_key": "D Dorian + bVI (Bb)", "source_pitch_classes": sorted(KEY_PCS),
    "source_bpm": BPM, "ppqn": TPB, "bars": N_BARS, "meter": "11/8 (2+2+3+2+2)",
    "source_form": "Balkan Christoffel suite (Method 069 CWCC): 8 sections x 4 bars; Clarinet/Fiddle/Tambura/Bass/Drums",
    "output_wav": str(final_wav), "output_ogg": str(final_ogg),
    "dry_reference_wav": str(dry_wav),
    "lufs": meas_lufs, "peak": peak_val, "silence_pct": silence_pct, "rms": rms,
    "stereo_width_ratio": width_ratio,
    "key_lock_verdict": verdict, "mean_in_key_ratio": mean_in,
    "mean_out_key_ratio": mean_out, "band_report": band_report,
    "preflight": {"pitched": p["pitched"], "drum": p["drum"],
                  "off_grid": p["off_grid"], "out_scale": p["out_scale"],
                  "out_chord": p["out_chord"], "zero_drift": p["zero_drift"],
                  "track_len": p["track_len"]},
}
(OUT / "provenance.json").write_text(json.dumps(provenance, indent=2))

print("DONE in %.1f s" % (time.time() - t0), flush=True)
