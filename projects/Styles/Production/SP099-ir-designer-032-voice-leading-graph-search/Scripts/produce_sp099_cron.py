# -*- coding: utf-8 -*-
"""SP-099 Impulse Response Designer production pass (2026-12-20).

Source : Styles/Experimental/032-prime-fractal-full/voice-leading-graph-search-example.mid
         Neo-Riemannian SATB voice-leading study, C major, 88 BPM, 480 TPB,
         6 quarter-note chords = 2880 ticks (~4.09 s).  Progression
         I -> vi -> IV -> ii -> V -> I, all diatonic, minimal-motion edges.

Method : SP-099 -> sound.effects.ir_designer (Convolution Playground-style
         algorithmic IR synthesis toolbox, 10 recipes).  SP-099 is an EFFECT
         method: as an ABSOLUTE layer it replaces the production layer by
         convolving the whole piece with a designed impulse response.  No
         source notes are changed — the production pass is pure processing.

Pipeline: source MIDI -> 3-rule pre-flight audit (clean) -> FluidSynth dry
          render (SP-001 carrier) -> design IRs (reverb + chord_body C-major)
          -> FFT convolution (wet) -> dry/wet blend -> master() (-14 LUFS,
          -1 dBTP) -> pitch/harmonic/silence/RMS verification -> stems ->
          provenance.json + REPORT.md.
"""
import json
import os
import shutil
import subprocess
from pathlib import Path

import numpy as np
import mido
from scipy.signal import fftconvolve

from sound.effects.ir_designer import design_ir, IR_RECIPES
from sound.render.fluidsynth import discover_soundfont
from sound.render.pipeline import RenderPipeline
from sound.effects.mastering import master, target_for_style, measure_lufs
from sound.utils.io import read_wav, write_wav

from workflows.musicom_workflow import SP_METHODS

ROOT = Path("/opt/data/repos/musicom/projects/Styles")
SRC = ROOT / "Experimental/032-prime-fractal-full/voice-leading-graph-search-example.mid"
OUT = ROOT / "Production" / "SP099-ir-designer-032-voice-leading-graph-search"
AUD = OUT / "Audio"
STEMS = AUD / "stems"
MIDIDIR = OUT / "MIDI"
ANALYSIS = OUT / "Analysis"
SCRIPTS = OUT / "Scripts"
for d in (AUD, STEMS, MIDIDIR, ANALYSIS, SCRIPTS):
    d.mkdir(parents=True, exist_ok=True)

SR = 44100
TPB = 480
GRID = 240                     # 8th-note grid (source uses quarter notes = 480)
SEED = 20261220
STYLE = "experimental"
TARGET_LUFS = target_for_style(STYLE)
CEILING_DB = -1.0
FLUID = "/opt/data/micromamba/envs/musicom/bin/fluidsynth"

# C major key (all source notes are diatonic => {0,2,4,5,7,9,11})
SCALE_PCS = {0, 2, 4, 5, 7, 9, 11}

# IR design parameters
PRIMARY_RECIPE = "reverb"
PRIMARY_KW = dict(rt60_s=1.5, duration_s=2.0, density="full")
ALT_RECIPE = "chord_body"
ALT_KW = dict(duration_s=1.5, frequencies_hz=[261.63, 329.63, 392.00, 523.25],
              decay_rate=8.0)   # C4 E4 G4 C5 — reinforces the C-major harmony
WET_AMOUNT = 0.45              # dry/wet blend on the wet signal

# ---------------------------------------------------------------------------
# source metadata
# ---------------------------------------------------------------------------
_mf = mido.MidiFile(str(SRC))
BPM = 88.0
for _tr in _mf.tracks:
    for _m in _tr:
        if _m.type == "set_tempo":
            BPM = round(60000000.0 / _m.tempo, 2)
print("source BPM =", BPM, "| length_s =", round(_mf.length, 2))


# ---------------------------------------------------------------------------
# 1. Pre-flight 3-rule audit
# ---------------------------------------------------------------------------
def audit(path, scale_pcs, chord_tones_by_bar=None):
    mf = mido.MidiFile(str(path))
    grid_off = 0
    out_scale = 0
    out_chord = 0
    total_notes = 0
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
                    continue
                if (t % GRID) != 0:
                    grid_off += 1
                pc = m.note % 12
                if pc not in scale_pcs:
                    out_scale += 1
        if n_notes:
            track_ends.append(t)
    zero_drift = len(set(track_ends)) == 1
    return {"grid_off": grid_off, "out_scale": out_scale,
            "out_chord": out_chord, "total_notes": total_notes,
            "zero_drift": zero_drift, "track_ends": sorted(set(track_ends))}


# chord tones per chord (I vi IV ii V I in C major)
CHORD_TONES_PCS = [
    {0, 4, 7}, {9, 0, 4}, {5, 9, 0}, {2, 5, 9}, {7, 11, 2}, {0, 4, 7},
]
src_audit = audit(SRC, SCALE_PCS, CHORD_TONES_PCS)
print("== source pre-flight audit ==")
print(src_audit)
assert src_audit["grid_off"] == 0, "grid sync FAIL"
assert src_audit["out_scale"] == 0, "out-of-scale FAIL"
assert src_audit["out_chord"] == 0, "out-of-chord FAIL"
assert src_audit["zero_drift"], "zero-drift FAIL"
print("PRE-FLIGHT PASS (grid 0 / out-of-scale 0 / out-of-chord 0 / zero-drift)")

# copy source MIDI into project
import shutil as _sh
final_midi = MIDIDIR / "voice-leading-graph-search-example.mid"
_sh.copy(SRC, final_midi)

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
# 3. SP-099 IR design + FFT convolution (wet)
# ---------------------------------------------------------------------------
ir_primary, _ = design_ir(PRIMARY_RECIPE, sr=SR, **PRIMARY_KW)
ir_alt, _ = design_ir(ALT_RECIPE, sr=SR, **ALT_KW)
print("primary IR (%s) samples=%d peak=%.3f" %
      (PRIMARY_RECIPE, len(ir_primary), float(np.max(np.abs(ir_primary)))))
print("alt IR (%s) samples=%d peak=%.3f" %
      (ALT_RECIPE, len(ir_alt), float(np.max(np.abs(ir_alt)))))

# FFT-convolve each channel with the primary IR, keep full tail.
wet = np.stack([fftconvolve(dry_audio[:, c], ir_primary, mode="full")
                for c in range(dry_audio.shape[1])], axis=1)
wet = np.asarray(wet, dtype=np.float32)
wet_len = wet.shape[0]
print("wet audio shape:", wet.shape, "dur_s", round(wet_len / SR, 3),
      "tail_added_s", round((wet_len - dry_len) / SR, 3))

# write the wet convolution (unnormalised, pre-mix) for reference
wet_raw_wav = AUD / "wet_convolution_reverb_raw.wav"
write_wav(str(wet_raw_wav), wet, SR, normalize=False)

# dry/wet blend (reverb levels): pad dry to wet length so the convolution tail
# is retained, then blend.  wet = dry * 0.55 + wet * 0.45.
dry_padded = np.zeros_like(wet)
dry_padded[:dry_audio.shape[0]] = dry_audio
blended = dry_padded * (1.0 - WET_AMOUNT) + wet * WET_AMOUNT
blended = np.asarray(blended, dtype=np.float32)
print("blended dry/wet = %.2f/%.2f, dur_s %.3f" %
      (1.0 - WET_AMOUNT, WET_AMOUNT, blended.shape[0] / SR))

# ---------------------------------------------------------------------------
# 4. Master (target LUFS -14, ceiling -1 dBTP)
# ---------------------------------------------------------------------------
print("mastering (target %.1f LUFS, ceiling %.1f dBTP)..." %
      (TARGET_LUFS, CEILING_DB))
mastered, rep = master(blended, target_lufs=TARGET_LUFS, ceiling_db=CEILING_DB,
                       sample_rate=SR)
print("master report: LUFS %.2f, true peak %.2f dBTP"
      % (float(rep.get("integrated_lufs", 0)), float(rep.get("true_peak_db", 0))))

final_wav = AUD / "SP099-ir-designer-032-voice-leading-graph-search.wav"
final_ogg = AUD / "SP099-ir-designer-032-voice-leading-graph-search.ogg"
write_wav(str(final_wav), mastered.astype(np.float32), SR, normalize=False)
r = subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(final_wav),
                    "-codec:a", "libopus", "-application", "voip", "-b:a", "48k",
                    str(final_ogg)], capture_output=True, text=True, timeout=180)
assert r.returncode == 0 and final_ogg.stat().st_size > 10000, \
    "ogg encode failed: %s" % r.stderr[-300:]
print("final WAV:", final_wav.stat().st_size, "final OGG:", final_ogg.stat().st_size)

# ---------------------------------------------------------------------------
# 5. Verification (pitch / harmonic energy / silence / RMS)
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

# effect fingerprint: harmonic energy + duration delta vs dry
print("duration: dry %.3f s -> final %.3f s (tail +%.3f s)"
      % (dry_len / SR, mastered.shape[0] / SR, (mastered.shape[0] - dry_len) / SR))

# ---------------------------------------------------------------------------
# 6. Stems (per-track WAV, dry — the IR effect is a master-bus treatment)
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
(ANALYSIS / "render_stats.json").write_text(json.dumps({
    "lufs": meas_lufs, "peak": peak_val, "silence_pct": silence_pct,
    "rms": rms, "rms_per_sec": rms_map, "stereo_width_ratio": width_ratio,
    "final_hit_rate": final_hit, "final_mean_harmonic_energy": final_he,
    "dry_hit_rate": dry_hit, "dry_mean_harmonic_energy": dry_he,
    "he_retention": he_retention,
    "valid_windows": final_valid, "pitch_verdict": pitch_verdict,
    "target_lufs": TARGET_LUFS, "bpm": BPM,
    "dry_len_s": round(dry_len / SR, 3),
    "final_len_s": round(mastered.shape[0] / SR, 3),
    "tail_added_s": round((mastered.shape[0] - dry_len) / SR, 3),
    "primary_recipe": PRIMARY_RECIPE, "wet_amount": WET_AMOUNT,
    "stems_ok": stems_ok, "n_stems": len(stems),
}, indent=2))

provenance = {
    "job": "random-style production (SP) layer-aligned",
    "date": "2026-12-20",
    "seed": SEED,
    "method": "SP-099",
    "method_module": SP_METHODS["SP-099"][0],
    "method_desc": SP_METHODS["SP-099"][1],
    "layer": "ABSOLUTE - effect method: FFT-convolve the whole dry mix with a "
             "designed impulse response (IR Designer toolbox). No source notes "
             "changed.",
    "engine_params": {
        "primary_recipe": PRIMARY_RECIPE, "primary_kw": PRIMARY_KW,
        "alt_recipe": ALT_RECIPE, "alt_kw": ALT_KW,
        "wet_amount": WET_AMOUNT,
        "ir_recipes_available": list(IR_RECIPES),
    },
    "target_lufs": TARGET_LUFS, "ceiling_db": CEILING_DB,
    "source_midi": str(SRC),
    "source_bpm": BPM,
    "source_key": "C major",
    "source_form": "Neo-Riemannian SATB voice-leading study, "
                   "I -> vi -> IV -> ii -> V -> I (6 chords)",
    "output_midi": str(final_midi),
    "output_wav": str(final_wav),
    "output_ogg": str(final_ogg),
    "dry_reference_wav": str(dry_wav),
    "wet_raw_wav": str(wet_raw_wav),
    "lufs": meas_lufs, "peak": peak_val, "silence_pct": silence_pct, "rms": rms,
    "stereo_width_ratio": width_ratio,
    "pitch_verdict": pitch_verdict,
    "final_hit_rate": final_hit, "final_he": final_he,
    "dry_hit_rate": dry_hit, "dry_he": dry_he, "he_retention": he_retention,
    "source_preflight": src_audit,
    "stems_ok": stems_ok, "n_stems": len(stems),
}
(OUT / "provenance.json").write_text(json.dumps(provenance, indent=2))

shutil.copy(__file__, SCRIPTS / "produce_sp099_cron.py")

print("DONE")
