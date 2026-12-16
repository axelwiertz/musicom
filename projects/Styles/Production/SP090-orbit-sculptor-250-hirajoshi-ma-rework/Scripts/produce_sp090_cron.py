# -*- coding: utf-8 -*-
"""SP-090 Orbital Stereo Sculptor / AutoPanner production pass (absolute layer)
on 250-hirajoshi-ma-rework.

Job   : random-style production (SP) layer-aligned, 2026-12-16, seed 20261216.
Method: SP-090 -> sound.effects.orbit_sculptor (OrbitalStereoSculptor).
        ABSOLUTE layer: the WHOLE dry FluidSynth mix is split into Low/Mid/High
        bands via LR4 crossover; per-band pan/width/gain + tempo-synced LFO
        autopan.  Lows stay centered mono; mids + highs get slow, sparse "ma"
        orbital motion suited to a 70 BPM hogaku (koto/shakuhachi/shamisen/taiko).

Source: Styles/Japanese/250-hirajoshi-ma-rework (D hirajoshi, 70 BPM, 32 bars,
        4 voices) -> grid-locked -perfect.mid (preflight clean: 0/0/0).

Pipeline: 3-rule preflight (clean) -> dry FluidSynth (FX off) -> orbit sculpt
          whole mix -> master() (-18 LUFS classical/dynamic, -1 dBTP)
          -> WAV + Opus OGG -> pitch/silence/RMS/width verification
          -> dry per-track stems -> provenance + REPORT.
"""
import json
import math
import shutil
import subprocess
import time
from pathlib import Path

import numpy as np
import mido

from sound.render.fluidsynth import discover_soundfont
from sound.render.pipeline import RenderPipeline
from sound.effects.orbit_sculptor import OrbitalStereoSculptor, ModulatorConfig
from sound.effects.mastering import master, target_for_style, measure_lufs
from sound.utils.io import read_wav, write_wav

SEED = 20261216
DATE = "2026-12-16"
STYLE = "classical"            # hirajoshi piece declares "classical (sparse, ma, dynamic)"
BPM = 70.0
TPB = 480
BAR_TICKS = 1920
N_BARS = 32
GRID = 120                     # 16th
SR = 44100
TARGET_LUFS = target_for_style(STYLE)     # -18.0
CEILING_DB = -1.0

SRC_PERFECT = Path(
    "/opt/data/repos/musicom/projects/Styles/Japanese/250-hirajoshi-ma-rework/"
    "MIDI/250-hirajoshi-ma-rework-perfect.mid")
SRC_HUMANIZED = Path(
    "/opt/data/repos/musicom/projects/Styles/Japanese/250-hirajoshi-ma-rework/"
    "MIDI/250-hirajoshi-ma-rework-humanized.mid")
SRC_PHASE1 = Path(
    "/opt/data/repos/musicom/projects/Styles/Japanese/250-hirajoshi-ma-rework/"
    "MIDI/250-hirajoshi-ma-rework-phase1.mid")

OUT = Path("/opt/data/repos/musicom/projects/Styles/Production/"
           "SP090-orbit-sculptor-250-hirajoshi-ma-rework")
AUD = OUT / "Audio"
STEMS_DRY = AUD / "stems_dry"
MIDIDIR = OUT / "MIDI"
ANALYSIS = OUT / "Analysis"
SCRIPTS = OUT / "Scripts"
for d in (AUD, STEMS_DRY, MIDIDIR, ANALYSIS, SCRIPTS):
    d.mkdir(parents=True, exist_ok=True)

SF = discover_soundfont()
assert SF and Path(SF).exists(), f"SoundFont missing: {SF}"
FLUID = "/opt/data/micromamba/envs/musicom/bin/fluidsynth"

# ---- key / harmony (D hirajoshi: D Eb G Ab C -> pcs {2,3,7,8,0}) -------------
HIRA_IVLS = [0, 1, 5, 6, 10]     # semitones from root D3 = 50
KEY_ROOT = 50
KEY_PCS = {0, 2, 3, 7, 8}


def sp(d):
    return KEY_ROOT + (d // 5) * 12 + HIRA_IVLS[d % 5]


def chord_pcs(deg):
    return {sp(deg) % 12, sp(deg + 2) % 12, sp(deg + 4) % 12}


# per-bar chord degree path (32 bars, from composition_summary.json global_deg)
_summary = json.loads((Path(
    "/opt/data/repos/musicom/projects/Styles/Japanese/250-hirajoshi-ma-rework/"
    "Analysis/composition_summary.json")).read_text())
GLOBAL_DEG = _summary["global_deg"]
assert len(GLOBAL_DEG) == N_BARS


def audit_midi(path, grid=True, harmony=True):
    mf = mido.MidiFile(str(path))
    tracks = mf.tracks[1:]
    lens = []
    off_grid = out_scale = out_chord = pitched = 0
    for tr in tracks:
        ln = 0
        abs_t = 0
        for m in tr:
            ln += m.time
            abs_t += m.time
            if m.type == "note_on" and m.velocity > 0 and m.channel != 9:
                pitched += 1
                if grid and abs_t % GRID != 0:
                    off_grid += 1
                if harmony:
                    if m.note % 12 not in KEY_PCS:
                        out_scale += 1
                    bar = min(abs_t // BAR_TICKS, N_BARS - 1)
                    if m.note % 12 not in chord_pcs(GLOBAL_DEG[bar]):
                        out_chord += 1
        lens.append(ln)
    zero_drift = len(set(lens)) == 1
    return {"n_tracks": len(tracks), "pitched": pitched, "off_grid": off_grid,
            "out_scale": out_scale, "out_chord": out_chord,
            "zero_drift": zero_drift, "track_lens": sorted(set(lens))}


print("=== PREFLIGHT (perfect source) ===")
p = audit_midi(SRC_PERFECT)
print("perfect:", p)
assert p["off_grid"] == 0 and p["out_scale"] == 0 and p["out_chord"] == 0 \
    and p["zero_drift"], "perfect source NOT clean"
print("=== PREFLIGHT (humanized companion) ===")
h = audit_midi(SRC_HUMANIZED)
print("humanized:", h)

SRC = SRC_PERFECT
shutil.copy2(str(SRC), str(MIDIDIR / SRC.name))
shutil.copy2(str(SRC_HUMANIZED), str(MIDIDIR / SRC_HUMANIZED.name))
shutil.copy2(str(SRC_PHASE1), str(MIDIDIR / SRC_PHASE1.name))

# ---- 1. dry full mix (SP-001 reference, FX off) ------------------------------
dry_full = OUT / "dry_full_mix_sp001_reference.wav"
print("Rendering dry full mix (FluidSynth, FX off)...")
cmd_dry = [FLUID, "-ni", "-g", "1.2", "-R", "no", "-C", "no",
           "-F", str(dry_full), SF, str(SRC)]
res = subprocess.run(cmd_dry, capture_output=True, text=True, timeout=600)
if res.returncode != 0 or not dry_full.exists() or dry_full.stat().st_size < 1000:
    raise RuntimeError(f"FluidSynth dry render failed: {res.stderr[-500:]}")
print(f"Dry full mix: {dry_full.stat().st_size} bytes")

# ---- 2. dry stems (DAW import artifacts) -------------------------------------
print("Rendering dry stems with RenderPipeline...")
pipeline = RenderPipeline(soundfont_path=SF, fluidsynth_bin=FLUID, sample_rate=SR)
stems_raw = pipeline.render_stems(str(SRC), str(STEMS_DRY), format="wav")
print(f"Rendered {len(stems_raw)} stems: {list(stems_raw.keys())}")

# ---- 3. SP-090 orbital stereo sculpt (absolute layer on whole mix) -----------
dry_audio, sr = read_wav(str(dry_full))      # (N, 2) time-major
assert sr == SR
dry_cm = dry_audio.T.astype(np.float32)      # (2, N)
N = dry_cm.shape[1]
print(f"Dry mix: {dry_audio.shape}, dur={N/sr:.2f}s")

sculptor = OrbitalStereoSculptor(low_mid_cross=250.0, mid_high_cross=3500.0,
                                 fs=SR, bpm=BPM, seed=SEED)
# Low band: centered mono (taiko + shamisen low anchor stays solid)
sculptor.low_config.pan = 0.0
sculptor.low_config.width = 0.0
sculptor.low_config.gain_db = 0.0
# Mid band: slow "ma" tempo-synced sine autopan (whole note = 4 beats @70bpm)
sculptor.mid_config.pan = 0.0
sculptor.mid_config.width = 1.2
sculptor.mid_config.gain_db = 0.0
sculptor.mid_config.pan_mod = ModulatorConfig(
    shape="sine", tempo_sync=True, division="1/1", depth=0.40, saturated=True)
# High band: half-note subtle autopan + extra width (shakuhachi shimmer drift)
sculptor.high_config.pan = 0.0
sculptor.high_config.width = 1.55
sculptor.high_config.gain_db = 0.0
sculptor.high_config.pan_mod = ModulatorConfig(
    shape="sine", tempo_sync=True, division="1/2", depth=0.35, saturated=False)

print("Applying OrbitalStereoSculptor (whole mix)...")
t0 = time.time()
wet_cm = sculptor.process(dry_cm)            # (2, N)
wet_cm = wet_cm[:, :N]
print(f"Wet: shape {wet_cm.shape}, peak={float(np.max(np.abs(wet_cm))):.3f}, "
      f"({time.time()-t0:.1f}s)")

# ---- 4. master ----------------------------------------------------------------
wet_tm = wet_cm.T.astype(np.float32)         # (N, 2)
print(f"Mastering (target {TARGET_LUFS} LUFS, ceiling {CEILING_DB} dBTP)...")
t0 = time.time()
mastered_tm, rep = master(wet_tm, target_lufs=TARGET_LUFS, ceiling_db=CEILING_DB,
                          sample_rate=SR)
print("master done %.1f s | LUFS %.2f, true peak %.2f dBTP"
      % (time.time() - t0, float(rep.get("integrated_lufs", 0)),
         float(rep.get("true_peak_db", 0))))

final_wav = OUT / "SP090-orbit-sculptor-250-hirajoshi-ma-rework.wav"
final_ogg = OUT / "SP090-orbit-sculptor-250-hirajoshi-ma-rework.ogg"
write_wav(str(final_wav), mastered_tm, SR, normalize=False)
r = subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(final_wav),
                    "-codec:a", "libopus", "-application", "voip", "-b:a", "48k",
                    str(final_ogg)], capture_output=True, text=True, timeout=180)
assert r.returncode == 0 and final_ogg.stat().st_size > 10000, \
    "ogg encode failed: %s" % r.stderr[-300:]
print(f"final WAV {final_wav.stat().st_size} B, OGG {final_ogg.stat().st_size} B")

# ---- 5. verification ----------------------------------------------------------
mastered_cm = mastered_tm.T                     # (2, N)
measured_lufs = float(measure_lufs(mastered_tm, sample_rate=SR))
peak_val = float(np.max(np.abs(mastered_tm)))
mono_mix = 0.5 * (mastered_cm[0] + mastered_cm[1])
silence_pct = float(np.sum(np.abs(mono_mix) < 0.001) / len(mono_mix)) * 100.0
rms = float(np.sqrt(np.mean(mono_mix ** 2)))
rms_map = [round(float(np.sqrt(np.mean(mono_mix[i:i + SR] ** 2))), 4)
           for i in range(0, len(mono_mix), SR)]
Lm = mastered_cm[0]
Rm = mastered_cm[1]
den = math.sqrt(np.sum(Lm * Lm) * np.sum(Rm * Rm)) + 1e-12
mono_corr = float(np.sum(Lm * Rm) / den)
# stereo width ratio (side vs mid) — dry vs wet
def width_ratio(a2n):
    m = 0.5 * (a2n[0] + a2n[1])
    s = 0.5 * (a2n[0] - a2n[1])
    return float(np.sqrt(np.mean(s ** 2)) / (np.sqrt(np.mean(m ** 2)) + 1e-9))

dry_width = width_ratio(dry_cm)
wet_width = width_ratio(mastered_cm)
# mono correlation dry vs wet
def mono_corr_of(a2n):
    l = a2n[0]; rr = a2n[1]
    d = math.sqrt(np.sum(l * l) * np.sum(rr * rr)) + 1e-12
    return float(np.sum(l * rr) / d)

dry_corr = mono_corr_of(dry_cm)
wet_corr = mono_corr_of(mastered_cm)
print("LUFS=%.2f peak=%.4f silence=%.2f%% rms=%.4f" %
      (measured_lufs, peak_val, silence_pct, rms))
print("width dry=%.3f -> wet=%.3f | mono_corr dry=%.3f -> wet=%.3f" %
      (dry_width, wet_width, dry_corr, wet_corr))


def pitch_verify(a2n, pcs):
    """Dominant-FFT-peak pitch-class hit-rate + harmonic energy (rail-agnostic:
    orbit sculpting is linear pan/width, so mono downmix retains pitch)."""
    mono_ = 0.5 * (a2n[0] + a2n[1])
    wl = int(0.5 * SR)
    nw = len(mono_) // wl
    hits = valid = 0
    he_list = []
    for w in range(nw):
        seg = mono_[w * wl:(w + 1) * wl]
        if np.max(np.abs(seg)) < 0.01:
            continue
        valid += 1
        spec = np.abs(np.fft.rfft(seg * np.hanning(len(seg))))
        freqs = np.fft.rfftfreq(len(seg), 1.0 / SR)
        mk = (freqs >= 50.0) & (freqs <= 1000.0)
        dom = freqs[mk][np.argmax(spec[mk])]
        midi_val = 69.0 + 12.0 * math.log2(max(1.0, dom) / 440.0)
        rnd = round(midi_val)
        tot = np.sum(spec ** 2) + 1e-12
        he = 0.0
        for kk in range(1, 9):
            tf = dom * kk
            band = (freqs >= tf - 15.0) & (freqs <= tf + 15.0)
            he += np.sum(spec[band] ** 2)
        he_list.append(float(he / tot))
        if abs(midi_val - rnd) < 0.45 and (rnd % 12 in pcs):
            hits += 1
    hit_rate = hits / max(1, valid)
    he_mean = float(np.mean(he_list)) if he_list else 0.0
    return hit_rate, he_mean, valid


hit_rate, mean_he, valid = pitch_verify(mastered_cm, KEY_PCS)
dry_hit, dry_he, dry_valid = pitch_verify(dry_cm, KEY_PCS)
he_retention = (mean_he / dry_he) if dry_he > 0 else 0.0
pitch_verdict = "PASS" if (hit_rate >= 0.60 and he_retention >= 0.40) else "FAIL"
# SP-090 fingerprint: stereo image must WIDEN (mono corr drops, width rises)
width_verdict = "PASS" if (wet_corr < dry_corr - 0.05 or wet_width > dry_width * 1.05) else "FAIL"
print("Pitch verify: valid=%d hit=%.4f mean_HE=%.4f (dry hit=%.4f HE=%.4f) ret=%.3f -> %s"
      % (valid, hit_rate, mean_he, dry_hit, dry_he, he_retention, pitch_verdict))
print("Width/self-fingerprint -> %s" % width_verdict)

# ---- 6. analysis + provenance -------------------------------------------------
(ANALYSIS / "render_stats.json").write_text(json.dumps({
    "lufs": measured_lufs, "peak": peak_val, "silence_pct": silence_pct,
    "rms": rms, "rms_per_sec": rms_map,
    "mono_corr_dry": dry_corr, "mono_corr_wet": wet_corr,
    "width_ratio_dry": dry_width, "width_ratio_wet": wet_width,
    "valid_windows": valid, "hit_rate": hit_rate,
    "mean_harmonic_energy": mean_he, "dry_mean_harmonic_energy": dry_he,
    "he_retention": he_retention, "dry_hit_rate": dry_hit,
    "pitch_verdict": pitch_verdict, "width_verdict": width_verdict,
    "preflight_perfect": p, "preflight_humanized": h,
    "n_stems": len(stems_raw),
    "target_lufs": TARGET_LUFS, "ceiling_db": CEILING_DB,
}, indent=2))

provenance = {
    "job": "random-style production (SP) layer-aligned",
    "date": DATE, "seed": SEED,
    "method": "SP-090", "method_module": "sound.effects.orbit_sculptor",
    "method_desc": "3-Band Orbital Stereo Sculptor / AutoPanner (SoundGhost Orbit-style)",
    "layer": "ABSOLUTE - whole dry mix split Low/Mid/High (LR4), per-band pan/width/gain + tempo-synced LFO autopan",
    "params": {
        "sample_rate": SR, "bpm": BPM,
        "low_mid_cross": 250.0, "mid_high_cross": 3500.0,
        "low": {"pan": 0.0, "width": 0.0, "gain_db": 0.0},
        "mid": {"pan": 0.0, "width": 1.2, "gain_db": 0.0,
                "pan_mod": {"shape": "sine", "division": "1/1", "depth": 0.40,
                            "saturated": True}},
        "high": {"pan": 0.0, "width": 1.55, "gain_db": 0.0,
                 "pan_mod": {"shape": "sine", "division": "1/2", "depth": 0.35,
                             "saturated": False}},
        "target_lufs": TARGET_LUFS, "ceiling_db": CEILING_DB,
    },
    "source_midi": str(SRC), "humanized_midi": str(SRC_HUMANIZED),
    "phase1_midi": str(SRC_PHASE1),
    "source_key": "D hirajoshi", "source_pitch_classes": sorted(KEY_PCS),
    "source_bpm": BPM, "ppqn": TPB, "bars": N_BARS,
    "source_voices": ["Koto (107)", "Shakuhachi (77)", "Shamisen (106)", "Taiko (ch9)"],
    "source_form": "8 sections x 4 bars: Jo|Ha|Ha2|Kyu|Bridge|Kyu2|Develop|Jo2 (sparse ma)",
    "output_wav": str(final_wav), "output_ogg": str(final_ogg),
    "dry_reference_wav": str(dry_full), "stems_dry": sorted(stems_raw.values()),
    "lufs": measured_lufs, "peak": peak_val, "silence_pct": silence_pct,
    "rms": rms, "mono_corr_dry": dry_corr, "mono_corr_wet": wet_corr,
    "width_ratio_dry": dry_width, "width_ratio_wet": wet_width,
    "pitch_verdict": pitch_verdict, "hit_rate": hit_rate, "he_mean": mean_he,
    "dry_he_mean": dry_he, "he_retention": he_retention, "dry_hit_rate": dry_hit,
    "width_verdict": width_verdict,
    "preflight": p,
}
(OUT / "provenance.json").write_text(json.dumps(provenance, indent=2))

try:
    shutil.copy2(__file__, str(SCRIPTS / "produce_sp090_cron.py"))
except shutil.SameFileError:
    pass

print("DONE. verdicts: pitch=%s width=%s silence=%.2f%%" %
      (pitch_verdict, width_verdict, silence_pct))
