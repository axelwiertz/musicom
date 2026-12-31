# -*- coding: utf-8 -*-
"""SP-114 Generic Modulation Matrix production pass (2026-12-31).

Source : Styles/Experimental/061-attractor-chorale/MIDI/061-attractor-chorale.mid
         E dorian homophonic chorale (Method 043, Lorenz SATM), 92 BPM, 4/4,
         8 bars / 15360 ticks, 480 TPB.  4 pitched voices: Soprano/Recorder
         (ch0, prog 74), Alto/Recorder (ch1, prog 74), Tenor/Recorder (ch2,
         prog 74), Bass/Electric Bass (ch3, prog 33).  No drums.  Harmony =
         E dorian i-ii-IV-VI-i-ii-IV-i (diatonic triads, 1 chord/bar).

Method : SP-114 -> sound.modular.mod_matrix (Sequential Take 5 editor-style
         16-slot modulation matrix).  SP-114 is a CONTROL-LAYER method: it
         emits float modulation streams (sources -> destinations), not audio.
         As an ABSOLUTE production layer it drives a real time-varying DSP
         chain over the whole mix: filter cutoff + resonance (SVF), amplitude
         (VCA) and stereo pan, plus the A/B snapshot morph slider swept over
         the piece.  No source notes changed.

Pipeline: source MIDI -> 3-rule pre-flight audit -> FluidSynth dry render
          (SP-001 carrier) -> ModMatrix A/B morph modulation -> block-wise SVF
          + VCA + pan -> master() (target LUFS, -1 dBTP) -> pitch/harmonic/
          silence/RMS verification -> stems -> provenance.json + REPORT.md.
"""
import json
import os
import shutil
import subprocess
from pathlib import Path

import numpy as np
import mido

from sound.modular.mod_matrix import ModMatrix, MOD_SOURCES, MOD_DESTINATIONS
from sound.effects.filter import StateVariableFilter
from sound.render.fluidsynth import discover_soundfont
from sound.render.pipeline import RenderPipeline
from sound.effects.mastering import master, target_for_style, measure_lufs
from sound.utils.io import read_wav, write_wav

from workflows.musicom_workflow import SP_METHODS

ROOT = Path("/opt/data/repos/musicom/projects/Styles")
SRC = ROOT / "Experimental/061-attractor-chorale/MIDI/061-attractor-chorale.mid"
OUT = ROOT / "Production" / "SP114-mod-matrix-061-attractor-chorale"
AUD = OUT / "Audio"
STEMS = AUD / "stems"
MIDIDIR = OUT / "MIDI"
ANALYSIS = OUT / "Analysis"
SCRIPTS = OUT / "Scripts"
for d in (AUD, STEMS, MIDIDIR, ANALYSIS, SCRIPTS):
    d.mkdir(parents=True, exist_ok=True)

SR = 44100
TPB = 480
GRID = 120              # 16th-note grid
SEED = 20261231
STYLE = "experimental"
TARGET_LUFS = target_for_style(STYLE)   # -14.0
CEILING_DB = -1.0
FLUID = "/opt/data/micromamba/envs/musicom/bin/fluidsynth"
BPM = 92.0
BAR_TICKS = 1920
N_BARS = 8

# E dorian scale pcs (E F# G A B C# D)
SCALE_PCS = {4, 6, 7, 9, 11, 1, 2}

# diatonic triads per bar in E dorian: i ii IV VI i ii IV i
# degree -> (root pc, third pc, fifth pc)
DEG_TRIADS = {
    1: {4, 7, 11},     # E G B  (E minor)
    2: {6, 9, 1},      # F# A C# (F# minor)
    4: {9, 1, 4},      # A C# E (A major)
    6: {1, 4, 7},      # C# E G (C# diminished)
}
CHORD_DEGREES = [1, 2, 4, 6, 1, 2, 4, 1]
CHORD_TONES_BY_BAR = [DEG_TRIADS[d] for d in CHORD_DEGREES]


# ---------------------------------------------------------------------------
# 1. Pre-flight 3-rule audit
# ---------------------------------------------------------------------------
def audit(path):
    mf = mido.MidiFile(str(path))
    grid_off = 0
    out_scale = 0
    out_chord = 0
    total_notes = 0
    track_ends = []
    for tr in mf.tracks:
        t = 0
        n_notes = 0
        for m in tr:
            t += m.time
            if m.type == "note_on" and m.velocity > 0 and m.note > 0:
                n_notes += 1
                total_notes += 1
                if (t % GRID) != 0:
                    grid_off += 1
                pc = m.note % 12
                if pc not in SCALE_PCS:
                    out_scale += 1
                bar = min(t // BAR_TICKS, N_BARS - 1)
                if pc not in CHORD_TONES_BY_BAR[bar]:
                    out_chord += 1
        if n_notes:
            track_ends.append(t)
    zero_drift = len(set(track_ends)) == 1
    return {"grid_off": grid_off, "out_scale": out_scale, "out_chord": out_chord,
            "total_notes": total_notes, "zero_drift": zero_drift,
            "track_ends": sorted(set(track_ends))}


src_audit = audit(SRC)
print("== source pre-flight audit ==")
print(json.dumps(src_audit, indent=2))
assert src_audit["grid_off"] == 0, "grid sync FAIL"
assert src_audit["out_scale"] == 0, "out-of-scale FAIL"
assert src_audit["out_chord"] == 0, "out-of-chord FAIL"
assert src_audit["zero_drift"], "zero-drift FAIL"
print("PRE-FLIGHT PASS (grid 0 / out-of-scale 0 / out-of-chord 0 / zero-drift)")

final_midi = MIDIDIR / "061-attractor-chorale.mid"
shutil.copy(SRC, final_midi)

# ---------------------------------------------------------------------------
# 2. FluidSynth dry render (SP-001 carrier)
# ---------------------------------------------------------------------------
SF = discover_soundfont()
assert SF and os.path.exists(SF), "SoundFont missing: %r" % SF
print("SoundFont:", SF)

dry_wav = AUD / "dry_sp001_reference.wav"


def fluidsynth_render(midi_path, out_wav):
    r = subprocess.run([FLUID, "-ni", "-R", "0", "-C", "0", "-g", "1.2",
                        "-F", str(out_wav), SF, str(midi_path)],
                       capture_output=True, text=True, timeout=900)
    if r.returncode != 0 or not out_wav.exists() or out_wav.stat().st_size < 1000:
        raise RuntimeError("FluidSynth render failed: %s" % r.stderr[-500:])
    return out_wav


fluidsynth_render(final_midi, dry_wav)
print("dry WAV:", dry_wav.stat().st_size, "bytes")

dry_audio, _sr = read_wav(str(dry_wav))
if dry_audio.ndim == 1:
    dry_audio = np.column_stack([dry_audio, dry_audio])
dry_audio = np.asarray(dry_audio, dtype=np.float32)
assert _sr == SR, "unexpected sample rate %r" % _sr
N = dry_audio.shape[0]
print("dry shape:", dry_audio.shape, "dur_s", round(N / SR, 3),
      "peak", float(np.max(np.abs(dry_audio))))

# ---------------------------------------------------------------------------
# 3. SP-114 modulation matrix — A/B snapshot morph swept over the piece
# ---------------------------------------------------------------------------
# Snapshot A "breathe"
matA = ModMatrix(seed=SEED)
matA.set_slot(0, "lfo1", "filter_cutoff", amount=0.30)
matA.set_slot(1, "lfo2", "pan", amount=0.45)
matA.set_slot(2, "noise", "filter_res", amount=0.15)
matA.set_slot(3, "gate", "amp_level", amount=0.20)

# Snapshot B "swell" (deeper cutoff sweep, env->res, extra macro->amp routing)
matB = ModMatrix(seed=SEED + 1)
matB.set_slot(0, "lfo1", "filter_cutoff", amount=0.70)
matB.set_slot(1, "lfo2", "pan", amount=0.85)
matB.set_slot(2, "env1", "filter_res", amount=0.35)
matB.set_slot(3, "gate", "amp_level", amount=0.35)
matB.set_slot(4, "macro1", "amp_level", amount=0.30)

sigA = matA.evaluate(n_samples=N, bpm=BPM)
fcA = sigA["filter_cutoff"]; resA = sigA["filter_res"]
ampA = sigA["amp_level"];  panA = sigA["pan"]
del sigA

sigB = matB.evaluate(n_samples=N, bpm=BPM)
fcB = sigB["filter_cutoff"]; resB = sigB["filter_res"]
ampB = sigB["amp_level"];  panB = sigB["pan"]
del sigB

# linear A->B morph over the full piece
morph = np.linspace(0.0, 1.0, N)
fc = fcA * (1 - morph) + fcB * morph
res = resA * (1 - morph) + resB * morph
amp = ampA * (1 - morph) + ampB * morph
pan = panA * (1 - morph) + panB * morph
del fcA, resA, ampA, panA, fcB, resB, ampB, panB

print("mod signal ranges: fc[%.3f..%.3f] res[%.3f..%.3f] amp[%.3f..%.3f] "
      "pan[%.3f..%.3f]"
      % (fc.min(), fc.max(), res.min(), res.max(),
         amp.min(), amp.max(), pan.min(), pan.max()))

# ---------------------------------------------------------------------------
# 4. Apply modulation block-wise (SVF cutoff/resonance + VCA + pan)
# ---------------------------------------------------------------------------
BLOCK = 1024
n_blocks = int(np.ceil(N / BLOCK))

filtL = StateVariableFilter(SR)
filtR = StateVariableFilter(SR)

outL = np.zeros(N, dtype=np.float64)
outR = np.zeros(N, dtype=np.float64)


def map_cutoff(s):
    return float(np.clip(800.0 * (2.0 ** np.clip(s, 0.0, 3.0)), 800.0, 16000.0))


def map_res(s):
    return float(np.clip(0.12 + np.clip(s, 0.0, 1.5) * 0.5, 0.1, 0.8))


for i in range(n_blocks):
    a0 = i * BLOCK
    a1 = min(a0 + BLOCK, N)
    if a0 >= a1:
        break
    c = int(0.5 * (a0 + a1))
    cutoff = map_cutoff(fc[c])
    reson = map_res(res[c])
    g = float(np.clip(0.72 + np.clip(amp[c], 0.0, 2.0) * 0.55, 0.72, 1.45))
    pv = float(np.clip(pan[c] / 2.0, -1.0, 1.0))
    theta = (pv + 1.0) * np.pi / 4.0
    panL = float(np.cos(theta))
    panR = float(np.sin(theta))
    segL = dry_audio[a0:a1, 0]
    segR = dry_audio[a0:a1, 1]
    fl = filtL.process(segL, cutoff=cutoff, resonance=reson, mode="lp")
    fr = filtR.process(segR, cutoff=cutoff, resonance=reson, mode="lp")
    outL[a0:a1] = fl * g * panL
    outR[a0:a1] = fr * g * panR

modulated = np.stack([outL, outR], axis=1).astype(np.float32)
del outL, outR
print("modulated shape:", modulated.shape,
      "peak", float(np.max(np.abs(modulated))))

wet_raw_wav = AUD / "mod_matrix_raw.wav"
write_wav(str(wet_raw_wav), modulated, SR, normalize=False)

# ---------------------------------------------------------------------------
# 5. Master (target LUFS, ceiling -1 dBTP)
# ---------------------------------------------------------------------------
print("mastering (target %.1f LUFS, ceiling %.1f dBTP)..."
      % (TARGET_LUFS, CEILING_DB))
mastered, rep = master(modulated, target_lufs=TARGET_LUFS,
                        ceiling_db=CEILING_DB, sample_rate=SR)
print("master report: LUFS %.2f, true peak %.2f dBTP"
      % (float(rep.get("integrated_lufs", 0)), float(rep.get("true_peak_db", 0))))

final_wav = AUD / "061-attractor-chorale-SP114-master.wav"
final_ogg = AUD / "061-attractor-chorale-SP114.ogg"
write_wav(str(final_wav), mastered.astype(np.float32), SR, normalize=False)
r = subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(final_wav),
                    "-codec:a", "libopus", "-application", "voip", "-b:a", "48k",
                    str(final_ogg)], capture_output=True, text=True, timeout=180)
assert r.returncode == 0 and final_ogg.stat().st_size > 10000, \
    "ogg encode failed: %s" % r.stderr[-300:]
print("final WAV:", final_wav.stat().st_size, "final OGG:", final_ogg.stat().st_size)

# ---------------------------------------------------------------------------
# 6. Verification
# ---------------------------------------------------------------------------
meas_lufs = float(measure_lufs(mastered, sample_rate=SR))
peak_val = float(np.max(np.abs(mastered)))
mono = 0.5 * (mastered[:, 0] + mastered[:, 1])
silence_pct = float(np.sum(np.abs(mono) < 0.001) / len(mono)) * 100.0
rms = float(np.sqrt(np.mean(mono ** 2)))
rms_map = [round(float(np.sqrt(np.mean(mono[i:i + SR] ** 2))), 4)
           for i in range(0, len(mono), SR)]
side = 0.5 * (mastered[:, 0] - mastered[:, 1]) + 1e-9
mid = 0.5 * (mastered[:, 0] + mastered[:, 1]) + 1e-9
width_ratio = float(np.sqrt(np.mean(side ** 2)) / np.sqrt(np.mean(mid ** 2)))
print("LUFS=%.2f peak=%.4f silence=%.2f%% rms=%.4f width=%.3f"
      % (meas_lufs, peak_val, silence_pct, rms, width_ratio))


def pitch_verify(audio_tm):
    wl = int(0.5 * SR)
    nw = len(audio_tm) // wl
    hits = valid = 0
    he_list = []
    for w in range(nw):
        seg = audio_tm[w * wl:(w + 1) * wl]
        if seg.ndim > 1:
            seg = 0.5 * (seg[:, 0] + seg[:, 1])
        if np.max(np.abs(seg)) < 0.01:
            continue
        valid += 1
        win = np.hanning(len(seg))
        spec = np.abs(np.fft.rfft(seg * win))
        freqs = np.fft.rfftfreq(len(seg), 1.0 / SR)
        mask = (freqs >= 50.0) & (freqs <= 1000.0)
        sub = spec[mask]
        subf = freqs[mask]
        dom = subf[np.argmax(sub)]
        midi_val = 69.0 + 12.0 * np.log2(max(1.0, dom) / 440.0)
        pc = round(midi_val) % 12
        if pc in SCALE_PCS:
            hits += 1
        tot = np.sum(spec ** 2) + 1e-12
        he = 0.0
        for h in range(1, 9):
            tf = dom * h
            hband = (freqs >= tf - 15.0) & (freqs <= tf + 15.0)
            he += np.sum(spec[hband] ** 2)
        he_list.append(float(he / tot))
    hit_rate = hits / max(1, valid)
    he_mean = float(np.mean(he_list)) if he_list else 0.0
    return hit_rate, he_mean, valid


final_hit, final_he, final_valid = pitch_verify(mastered)
dry_hit, dry_he, dry_valid = pitch_verify(dry_audio)
he_retention = final_he / dry_he if dry_he > 0 else 0.0
pitch_verdict = "PASS" if (final_hit >= 0.60 and final_he >= 0.05) else "FAIL"
print("pitch verify: final hit=%.4f HE=%.4f | dry hit=%.4f HE=%.4f | "
      "HE retention=%.3f -> %s"
      % (final_hit, final_he, dry_hit, dry_he, he_retention, pitch_verdict))

# modulation fingerprint: per-second width + centroid spread over time
seg_n = int(1.0 * SR)
centroids = []
widths = []
for i in range(0, len(mastered), seg_n):
    seg = mastered[i:i + seg_n]
    if len(seg) < SR:
        break
    m = 0.5 * (seg[:, 0] + seg[:, 1])
    win = np.hanning(len(m))
    spec = np.abs(np.fft.rfft(m * win))
    f = np.fft.rfftfreq(len(m), 1.0 / SR)
    cen = float((spec * f).sum() / max(spec.sum(), 1e-9))
    s = 0.5 * (seg[:, 0] - seg[:, 1]) + 1e-9
    mm = m + 1e-9
    w = float(np.sqrt(np.mean(s ** 2)) / np.sqrt(np.mean(mm ** 2)))
    centroids.append(round(cen, 1))
    widths.append(round(w, 3))
centroid_spread = round(max(centroids) - min(centroids), 1)
width_spread = round(max(widths) - min(widths), 3)
print("mod fingerprint: centroid spread %s Hz, width spread %s"
      % (centroid_spread, width_spread))

# ---------------------------------------------------------------------------
# 7. Stems (per-track WAV, dry)
# ---------------------------------------------------------------------------
try:
    pipeline = RenderPipeline(soundfont_path=SF, fluidsynth_bin=FLUID,
                              sample_rate=SR)
    stems = pipeline.render_stems(str(final_midi), str(STEMS), format="wav")
    print("stems:", list(stems))
    stems_ok = True
except Exception as exc:
    print("stems FAILED:", exc)
    stems = {}
    stems_ok = False

# ---------------------------------------------------------------------------
# 8. Artifacts
# ---------------------------------------------------------------------------
(ANALYSIS / "render_stats.json").write_text(json.dumps({
    "lufs": meas_lufs, "peak": peak_val, "silence_pct": silence_pct,
    "rms": rms, "rms_per_sec": rms_map, "stereo_width_ratio": width_ratio,
    "final_hit_rate": final_hit, "final_mean_harmonic_energy": final_he,
    "dry_hit_rate": dry_hit, "dry_mean_harmonic_energy": dry_he,
    "he_retention": he_retention,
    "valid_windows": final_valid, "pitch_verdict": pitch_verdict,
    "target_lufs": TARGET_LUFS, "bpm": BPM,
    "dry_len_s": round(N / SR, 3),
    "final_len_s": round(mastered.shape[0] / SR, 3),
    "centroid_series_hz": centroids, "centroid_spread_hz": centroid_spread,
    "width_series": widths, "width_spread": width_spread,
    "mod_fc_range": [float(fc.min()), float(fc.max())],
    "mod_res_range": [float(res.min()), float(res.max())],
    "mod_amp_range": [float(amp.min()), float(amp.max())],
    "mod_pan_range": [float(pan.min()), float(pan.max())],
    "stems_ok": stems_ok, "n_stems": len(stems),
}, indent=2))

provenance = {
    "job": "random-style production (SP) layer-aligned",
    "date": "2026-12-31",
    "seed": SEED,
    "method": "SP-114",
    "method_module": SP_METHODS["SP-114"][0],
    "method_desc": SP_METHODS["SP-114"][1],
    "layer": "ABSOLUTE - control-layer method: a 16-slot modulation matrix "
             "drives a real time-varying DSP chain (block-wise SVF lowpass "
             "cutoff + resonance, VCA amplitude, stereo pan) over the dry "
             "mix, with the A/B snapshot morph slider swept 0->1 over the "
             "piece. No source notes changed.",
    "engine_params": {
        "sources": MOD_SOURCES, "destinations": MOD_DESTINATIONS,
        "snapshot_A": [dict(s) for s in matA.slots if s],
        "snapshot_B": [dict(s) for s in matB.slots if s],
        "morph": "linear A->B over full duration",
        "block_samples": BLOCK,
        "cutoff_map": "800 * 2^(fc*?) Hz clipped [800,16000]",
        "amp_map": "0.72 + amp*0.55 clipped [0.72,1.45]",
        "pan": "constant-power from pan/2 in [-1,1]",
    },
    "target_lufs": TARGET_LUFS, "ceiling_db": CEILING_DB,
    "source_midi": str(SRC),
    "source_style": "experimental (E dorian chorale)",
    "source_key": "E dorian",
    "source_bpm": BPM,
    "source_form": "8-bar homophonic chorale (i-ii-IV-VI-i-ii-IV-i)",
    "output_midi": str(final_midi),
    "output_wav": str(final_wav),
    "output_ogg": str(final_ogg),
    "dry_reference_wav": str(dry_wav),
    "mod_raw_wav": str(wet_raw_wav),
    "lufs": meas_lufs, "peak": peak_val, "silence_pct": silence_pct, "rms": rms,
    "stereo_width_ratio": width_ratio,
    "pitch_verdict": pitch_verdict,
    "final_hit_rate": final_hit, "final_he": final_he,
    "dry_hit_rate": dry_hit, "dry_he": dry_he, "he_retention": he_retention,
    "centroid_spread_hz": centroid_spread, "width_spread": width_spread,
    "source_preflight": src_audit,
    "stems_ok": stems_ok, "n_stems": len(stems),
    "chord_degrees_per_bar": CHORD_DEGREES,
}
(OUT / "provenance.json").write_text(json.dumps(provenance, indent=2))

shutil.copy(__file__, SCRIPTS / "produce_sp114_cron.py")

print("DONE")
