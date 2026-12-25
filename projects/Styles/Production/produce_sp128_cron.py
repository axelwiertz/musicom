# -*- coding: utf-8 -*-
"""SP-128 QuadraMorph (XY morph multi-effect) production pass (2026-12-25).

Source : Styles/Hybrid/333-landal-bollo-koos-rework/MIDI/333-landal-bollo-koos-rework-perfect.mid
         Folk x Minidisco hybrid, Bb major, 110 BPM, 4/4, 32 bars / 8 sections,
         480 TPB.  6 tracks: Flute (ch0), Lead1-square synth hook (ch1),
         Pad1-new-age (ch2), Acoustic Guitar steel (ch3), Electric Bass finger
         (ch4), Drums (ch9).  Harmony = 1 chord/bar (I IV V I etc).

Method : SP-128 -> sound.effects.quadra_morph (Sample Logic Quadra-style
         4-corner XY morph).  SP-128 is an EFFECT method: as an ABSOLUTE layer
         it replaces the production layer by morphing the whole mix between 4
         corner effect chains over time.  No source notes changed.

Pipeline: source MIDI -> 3-rule pre-flight audit (clean) -> FluidSynth dry
          render (SP-001 carrier) -> QuadraMorph 4 corners + auto Lissajous
          motion -> master() (target LUFS, -1 dBTP) -> pitch/harmonic/silence/
          RMS + morph-fingerprint verification -> stems -> provenance.json +
          REPORT.md.
"""
import json
import os
import shutil
import subprocess
from pathlib import Path

import numpy as np
import mido

from sound.effects.quadra_morph import QuadraMorph, Corner, PROCESSORS, morph_weights
from sound.render.fluidsynth import discover_soundfont
from sound.render.pipeline import RenderPipeline
from sound.effects.mastering import master, target_for_style, measure_lufs
from sound.utils.io import read_wav, write_wav

from workflows.musicom_workflow import SP_METHODS

ROOT = Path("/opt/data/repos/musicom/projects/Styles")
SRC = ROOT / "Hybrid/333-landal-bollo-koos-rework/MIDI/333-landal-bollo-koos-rework-perfect.mid"
OUT = ROOT / "Production" / "SP128-quadra-morph-333-landal-bollo-koos-rework"
AUD = OUT / "Audio"
STEMS = AUD / "stems"
MIDIDIR = OUT / "MIDI"
ANALYSIS = OUT / "Analysis"
SCRIPTS = OUT / "Scripts"
for d in (AUD, STEMS, MIDIDIR, ANALYSIS, SCRIPTS):
    d.mkdir(parents=True, exist_ok=True)

SR = 44100
TPB = 480
GRID = 120                     # 16th-note grid
SEED = 20261225
STYLE = "hybrid"
TARGET_LUFS = target_for_style(STYLE)
CEILING_DB = -1.0
FLUID = "/opt/data/micromamba/envs/musicom/bin/fluidsynth"
BPM = 110.0

# Bb major scale pcs
SCALE_PCS = {10, 0, 2, 3, 5, 7, 9}

# chord tones per degree (Bb major triads)
DEG = {"I": {10, 2, 5}, "ii": {0, 3, 7}, "iii": {2, 5, 9},
       "IV": {3, 7, 10}, "V": {5, 9, 0}, "vi": {7, 10, 2}}
# 1 chord per bar, 32 bars
PROG = (["I"] * 4 +
        ["I", "IV", "V", "I"] +
        ["IV", "ii", "V", "I"] +
        ["vi", "IV", "I", "V"] +
        ["I", "V", "vi", "IV"] +
        ["ii", "V", "iii", "vi"] +
        ["I", "vi", "IV", "V"] +
        ["V", "V", "I", "I"])
assert len(PROG) == 32
CHORD_TONES_BY_BAR = [DEG[d] for d in PROG]


# ---------------------------------------------------------------------------
# 1. Pre-flight 3-rule audit (strict: all pitched in-scale AND in-chord)
# ---------------------------------------------------------------------------
def audit(path):
    mf = mido.MidiFile(str(path))
    grid_off = 0
    out_scale = 0
    out_chord = 0
    total_notes = 0
    drum_notes = 0
    track_ends = []
    for tr in mf.tracks:
        chans = {m.channel for m in tr if m.type in ("note_on", "note_off")}
        is_drum = 9 in chans
        t = 0
        n_notes = 0
        for m in tr:
            t += m.time
            if m.type == "note_on" and m.velocity > 0:
                n_notes += 1
                total_notes += 1
                if is_drum:
                    drum_notes += 1
                    continue
                if (t % GRID) != 0:
                    grid_off += 1
                pc = m.note % 12
                if pc not in SCALE_PCS:
                    out_scale += 1
                bar = min(t // 1920, 31)
                if pc not in CHORD_TONES_BY_BAR[bar]:
                    out_chord += 1
        if n_notes:
            track_ends.append(t)
    zero_drift = len(set(track_ends)) == 1
    return {"grid_off": grid_off, "out_scale": out_scale, "out_chord": out_chord,
            "total_notes": total_notes, "drum_notes": drum_notes,
            "zero_drift": zero_drift, "track_ends": sorted(set(track_ends))}


src_audit = audit(SRC)
print("== source pre-flight audit ==")
print(json.dumps(src_audit, indent=2))
assert src_audit["grid_off"] == 0, "grid sync FAIL"
assert src_audit["out_scale"] == 0, "out-of-scale FAIL"
assert src_audit["out_chord"] == 0, "out-of-chord FAIL"
assert src_audit["zero_drift"], "zero-drift FAIL"
print("PRE-FLIGHT PASS (grid 0 / out-of-scale 0 / out-of-chord 0 / zero-drift)")

final_midi = MIDIDIR / "333-landal-bollo-koos-rework-perfect.mid"
shutil.copy(SRC, final_midi)

# ---------------------------------------------------------------------------
# 2. FluidSynth dry render (SP-001 carrier)
# ---------------------------------------------------------------------------
SF = discover_soundfont()
assert SF and os.path.exists(SF), "SoundFont missing: %r" % SF
print("SoundFont:", SF)

dry_wav = AUD / "dry_full_mix_sp001_reference.wav"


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
dry_len = dry_audio.shape[0]
print("dry audio shape:", dry_audio.shape, "dur_s", round(dry_len / SR, 3),
      "peak", float(np.max(np.abs(dry_audio))))

# ---------------------------------------------------------------------------
# 3. SP-128 QuadraMorph — 4 corners + auto Lissajous motion
# ---------------------------------------------------------------------------
qm = QuadraMorph(SR, smoothing_ms=8.0)
qm.set_corner(0, Corner("forest", [("reverb", {"decay": 0.55, "mix": 0.35}),
                                   ("chorus", {"rate": 0.4, "mix": 0.25})]))
qm.set_corner(1, Corner("minidisco", [("delay", {"time_ms": 170.0, "fb": 0.45, "mix": 0.4}),
                                      ("phaser", {"rate": 0.45, "mix": 0.3})]))
qm.set_corner(2, Corner("sunday-crush", [("drive", {"gain": 3.0}),
                                         ("chorus", {"rate": 0.6, "mix": 0.5})]))
qm.set_corner(3, Corner("stutter", [("gate", {"rate": 8.0, "duty": 0.5}),
                                    ("tremolo", {"rate": 6.0, "depth": 0.5})]))

# process each channel through the SAME morph positions (stereo-linked)
morph_cycles = 3.0
motion_mode = "auto"
left, pos = qm.process_motion(dry_audio[:, 0], mode=motion_mode, bpm=BPM,
                              cycles=morph_cycles)
right, _ = qm.process_motion(dry_audio[:, 1], mode=motion_mode, bpm=BPM,
                             cycles=morph_cycles)
morphed = np.stack([left, right], axis=1).astype(np.float32)
print("morphed audio shape:", morphed.shape, "peak", float(np.max(np.abs(morphed))))
# zipper-click check: max per-sample jump vs dry
jump_morph = float(np.max(np.abs(np.diff(morphed, axis=0))))
jump_dry = float(np.max(np.abs(np.diff(dry_audio, axis=0))))
print("max sample jump: morph %.3f vs dry %.3f" % (jump_morph, jump_dry))

wet_raw_wav = AUD / "quadra_morph_raw.wav"
write_wav(str(wet_raw_wav), morphed, SR, normalize=False)

# ---------------------------------------------------------------------------
# 4. Master (target LUFS, ceiling -1 dBTP)
# ---------------------------------------------------------------------------
print("mastering (target %.1f LUFS, ceiling %.1f dBTP)..." %
      (TARGET_LUFS, CEILING_DB))
mastered, rep = master(morphed, target_lufs=TARGET_LUFS, ceiling_db=CEILING_DB,
                       sample_rate=SR)
print("master report: LUFS %.2f, true peak %.2f dBTP"
      % (float(rep.get("integrated_lufs", 0)), float(rep.get("true_peak_db", 0))))

final_wav = AUD / "SP128-quadra-morph-333-landal-bollo-koos-rework.wav"
final_ogg = AUD / "SP128-quadra-morph-333-landal-bollo-koos-rework.ogg"
write_wav(str(final_wav), mastered.astype(np.float32), SR, normalize=False)
r = subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(final_wav),
                    "-codec:a", "libopus", "-application", "voip", "-b:a", "48k",
                    str(final_ogg)], capture_output=True, text=True, timeout=180)
assert r.returncode == 0 and final_ogg.stat().st_size > 10000, \
    "ogg encode failed: %s" % r.stderr[-300:]
print("final WAV:", final_wav.stat().st_size, "final OGG:", final_ogg.stat().st_size)

# ---------------------------------------------------------------------------
# 5. Verification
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


def pitch_verify(audio_tm, pcs):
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
        if pc in pcs:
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


final_hit, final_he, final_valid = pitch_verify(mastered, SCALE_PCS)
dry_hit, dry_he, dry_valid = pitch_verify(dry_audio, SCALE_PCS)
he_retention = final_he / dry_he if dry_he > 0 else 0.0
pitch_verdict = "PASS" if (final_hit >= 0.60 and final_he >= 0.30) else "FAIL"
print("pitch verify: final hit=%.4f HE=%.4f | dry hit=%.4f HE=%.4f | "
      "HE retention=%.3f -> %s"
      % (final_hit, final_he, dry_hit, dry_he, he_retention, pitch_verdict))

# morph fingerprint: per-segment spectral centroid + width over time
seg_s = 5.0
seg_n = int(seg_s * SR)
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
print("morph fingerprint: centroid range %s -> %s (spread %s Hz), "
      "width range %s -> %s (spread %s)"
      % (centroids[0], centroids[-1], centroid_spread,
         widths[0], widths[-1], width_spread))

dry_mono = 0.5 * (dry_audio[:, 0] + dry_audio[:, 1])
dry_side = 0.5 * (dry_audio[:, 0] - dry_audio[:, 1]) + 1e-9
dry_mid = dry_mono + 1e-9
dry_width = float(np.sqrt(np.mean(dry_side ** 2)) / np.sqrt(np.mean(dry_mid ** 2)))
print("duration: dry %.3f s -> final %.3f s" % (dry_len / SR, mastered.shape[0] / SR))

# ---------------------------------------------------------------------------
# 6. Stems (per-track WAV, dry)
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
# 7. Artifacts
# ---------------------------------------------------------------------------
corner_desc = [{"corner": 0, "name": "forest", "chain": [("reverb", {"decay": 0.55, "mix": 0.35}), ("chorus", {"rate": 0.4, "mix": 0.25})]},
               {"corner": 1, "name": "minidisco", "chain": [("delay", {"time_ms": 170.0, "fb": 0.45, "mix": 0.4}), ("phaser", {"rate": 0.45, "mix": 0.3})]},
               {"corner": 2, "name": "sunday-crush", "chain": [("drive", {"gain": 3.0}), ("chorus", {"rate": 0.6, "mix": 0.5})]},
               {"corner": 3, "name": "stutter", "chain": [("gate", {"rate": 8.0, "duty": 0.5}), ("tremolo", {"rate": 6.0, "depth": 0.5})]}]

(ANALYSIS / "render_stats.json").write_text(json.dumps({
    "lufs": meas_lufs, "peak": peak_val, "silence_pct": silence_pct,
    "rms": rms, "rms_per_sec": rms_map, "stereo_width_ratio": width_ratio,
    "dry_width_ratio": dry_width,
    "final_hit_rate": final_hit, "final_mean_harmonic_energy": final_he,
    "dry_hit_rate": dry_hit, "dry_mean_harmonic_energy": dry_he,
    "he_retention": he_retention,
    "valid_windows": final_valid, "pitch_verdict": pitch_verdict,
    "target_lufs": TARGET_LUFS, "bpm": BPM,
    "dry_len_s": round(dry_len / SR, 3),
    "final_len_s": round(mastered.shape[0] / SR, 3),
    "morph_mode": motion_mode, "morph_cycles": morph_cycles,
    "centroid_series_hz": centroids, "centroid_spread_hz": centroid_spread,
    "width_series": widths, "width_spread": width_spread,
    "max_jump_morph": jump_morph, "max_jump_dry": jump_dry,
    "processors_available": list(PROCESSORS),
    "stems_ok": stems_ok, "n_stems": len(stems),
}, indent=2))

provenance = {
    "job": "random-style production (SP) layer-aligned",
    "date": "2026-12-25",
    "seed": SEED,
    "method": "SP-128",
    "method_module": SP_METHODS["SP-128"][0],
    "method_desc": SP_METHODS["SP-128"][1],
    "layer": "ABSOLUTE - effect method: XY-morph the whole dry mix between 4 "
             "corner effect chains via QuadraMorph (auto Lissajous motion). "
             "No source notes changed.",
    "engine_params": {
        "corners": corner_desc,
        "motion_mode": motion_mode, "morph_cycles": morph_cycles,
        "bpm": BPM, "smoothing_ms": 8.0,
        "processors_available": list(PROCESSORS),
    },
    "target_lufs": TARGET_LUFS, "ceiling_db": CEILING_DB,
    "source_midi": str(SRC),
    "source_bpm": BPM,
    "source_key": "Bb major",
    "source_form": "Folk x Minidisco hybrid, 32 bars / 8 sections (Intro, FolkA, "
                   "FolkA2, DiscoB, DiscoB2, Bridge, HybridD, Outro)",
    "output_midi": str(final_midi),
    "output_wav": str(final_wav),
    "output_ogg": str(final_ogg),
    "dry_reference_wav": str(dry_wav),
    "morph_raw_wav": str(wet_raw_wav),
    "lufs": meas_lufs, "peak": peak_val, "silence_pct": silence_pct, "rms": rms,
    "stereo_width_ratio": width_ratio, "dry_width_ratio": dry_width,
    "pitch_verdict": pitch_verdict,
    "final_hit_rate": final_hit, "final_he": final_he,
    "dry_hit_rate": dry_hit, "dry_he": dry_he, "he_retention": he_retention,
    "centroid_spread_hz": centroid_spread, "width_spread": width_spread,
    "max_jump_morph": jump_morph, "max_jump_dry": jump_dry,
    "source_preflight": src_audit,
    "stems_ok": stems_ok, "n_stems": len(stems),
    "progression_per_bar": PROG,
}
(OUT / "provenance.json").write_text(json.dumps(provenance, indent=2))

shutil.copy(__file__, SCRIPTS / "produce_sp128_cron.py")

print("DONE")
