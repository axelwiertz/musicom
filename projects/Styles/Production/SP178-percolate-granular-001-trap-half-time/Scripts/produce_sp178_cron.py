# -*- coding: utf-8 -*-
"""SP-178 Percolate Granular production pass (2026-12-22).

Source : Styles/Trap/001-trap-half-time/MIDI/trap-half-time.mid  (legacy project)
         C-minor dark trap, 140 BPM, 480 TPB, 5 voices (kick/snare ch9, hats
         ch9, 808 bass ch2, string pad ch3, square lead ch0), 27.4 s.

Rework  : pre-flight 3-rule audit found 16 out-of-chord notes (808 E/B roots
         clashed with Cm(maj7)/Eb pad; lead F was a non-chord tone).  Fixed by
         re-rooting 808 to C/Eb (bar chords) and the lead to a Cm(maj7)
         chord-tone arpeggio.  Re-audited clean: 0 grid / 0 out-of-chord /
         zero-drift.  See Scripts/rework_compose.py.

Method : SP-178 -> sound.effects.percolate_granular (PercolateEngine,
         ebbandflow Lanes Percolate-style).  EFFECT method: absolute-layer
         application = granular re-texture of the whole dry mix (random
         impulse selector/combiner over transient-detected segments), then
         dry/wet blend, then master.

Pipeline: reworked MIDI -> 3-rule audit (clean) -> FluidSynth dry render
          (SP-001 carrier) -> PercolateEngine granular wet layer -> dry/wet
          blend -> master() (-8 LUFS, -1 dBTP) -> pitch/harmonic/silence/RMS
          verification -> stems -> provenance.json + REPORT.md.
"""
import json
import shutil
import subprocess
from pathlib import Path

import numpy as np
import mido

from sound.effects.percolate_granular import PercolateEngine
from sound.render.fluidsynth import discover_soundfont
from sound.render.pipeline import RenderPipeline
from sound.effects.mastering import master, target_for_style, measure_lufs
from sound.utils.io import read_wav, write_wav

from workflows.musicom_workflow import SP_METHODS

ROOT = Path("/opt/data/repos/musicom/projects/Styles")
PROJ = ROOT / "Trap/001-trap-half-time"
SRC = PROJ / "MIDI/trap-half-time.mid"
OUT = ROOT / "Production" / "SP178-percolate-granular-001-trap-half-time"
AUD = OUT / "Audio"
STEMS = AUD / "stems"
MIDIDIR = OUT / "MIDI"
ANALYSIS = OUT / "Analysis"
SCRIPTS = OUT / "Scripts"
for d in (AUD, STEMS, MIDIDIR, ANALYSIS, SCRIPTS):
    d.mkdir(parents=True, exist_ok=True)

SR = 44100
TPB = 480
GRID = 120
SEED = 20261222
STYLE = "trap"
TARGET_LUFS = target_for_style(STYLE)  # -8.0
CEILING_DB = -1.0
FLUID = "/opt/data/micromamba/envs/musicom/bin/fluidsynth"

# bar chords of the 4-bar cycle (Cm(maj7), Eb, G, Cm(maj7))
BAR_CHORD = [{0, 3, 7, 11}, {3, 7, 10}, {7, 11, 2}, {0, 3, 7, 11}]
SCALE_PCS = {0, 2, 3, 7, 10, 11}  # union of pad/lead pc content (C-minor chromatic)

# Percolate engine parameters
PERC = dict(density=20.0, impulse_length_ms=40.0, overlap=0.35,
            position_jitter=0.4, probability=0.85, amplitude_jitter_db=6.0,
            seed=SEED)
WET_AMOUNT = 0.45

MOVED_MIDI = MIDIDIR / "trap-half-time-reworked.mid"

# ---------------------------------------------------------------------------
# 0. source metadata
# ---------------------------------------------------------------------------
_mf = mido.MidiFile(str(SRC))
BPM = 140
for _tr in _mf.tracks:
    for _m in _tr:
        if _m.type == "set_tempo":
            BPM = round(60000000.0 / _m.tempo, 2)
print("source BPM =", BPM, "| length_s =", round(_mf.length, 2))


# ---------------------------------------------------------------------------
# 1. Pre-flight 3-rule audit (on the reworked MIDI)
# ---------------------------------------------------------------------------
def audit(path):
    mf = mido.MidiFile(str(path))
    grid_off = out_chord = 0
    total_pitched = 0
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
                if is_drum:
                    continue
                total_pitched += 1
                if (t % GRID) != 0:
                    grid_off += 1
                bar = (t // (TPB * 4)) % 4
                if m.note % 12 not in BAR_CHORD[bar]:
                    out_chord += 1
        if n_notes:
            track_ends.append(t)
    return {"grid_off": grid_off, "out_chord": out_chord,
            "total_pitched": total_pitched,
            "zero_drift": len(set(track_ends)) == 1,
            "track_ends": sorted(set(track_ends))}


src_audit = audit(SRC)
rework_audit = audit(MOVED_MIDI)
print("== source audit (pre-rework) ==", src_audit)
print("== reworked audit (post-rework) ==", rework_audit)
assert rework_audit["grid_off"] == 0, "grid FAIL"
assert rework_audit["out_chord"] == 0, "chord FAIL"
assert rework_audit["zero_drift"], "zero-drift FAIL"
print("PRE-FLIGHT PASS (reworked: 0 grid / 0 out-of-chord / zero-drift)")

# ---------------------------------------------------------------------------
# 2. FluidSynth dry render (SP-001 carrier) of the REWORKED midi
# ---------------------------------------------------------------------------
SF = discover_soundfont()
assert SF and Path(SF).exists(), "SoundFont missing: %r" % SF
print("SoundFont:", SF)

dry_wav = AUD / "dry_full_mix_sp001_reference.wav"


def fluidsynth_render(midi_path, out_wav):
    r = subprocess.run([FLUID, "-ni", "-R", "0", "-C", "0", "-g", "1.2",
                        "-F", str(out_wav), SF, str(midi_path)],
                       capture_output=True, text=True, timeout=900)
    if r.returncode != 0 or not out_wav.exists() or out_wav.stat().st_size < 1000:
        raise RuntimeError("FluidSynth render failed: %s" % r.stderr[-500:])
    return out_wav


fluidsynth_render(MOVED_MIDI, dry_wav)
print("dry WAV:", dry_wav.stat().st_size, "bytes")

dry_audio, _sr = read_wav(str(dry_wav))
if dry_audio.ndim == 1:
    dry_audio = np.column_stack([dry_audio, dry_audio])
dry_audio = np.asarray(dry_audio, dtype=np.float64)
assert _sr == SR, "sr mismatch %r" % _sr
dry_len = dry_audio.shape[0]
print("dry shape:", dry_audio.shape, "dur_s", round(dry_len / SR, 3),
      "peak", float(np.max(np.abs(dry_audio))))

# ---------------------------------------------------------------------------
# 3. SP-178 Percolate granular wet layer
# ---------------------------------------------------------------------------
# Percolate operates on mono; process the mono downmix (transient-rich for
# trace), then broadcast to stereo for the blend.
mono = (dry_audio[:, 0] + dry_audio[:, 1]) * 0.5
engine = PercolateEngine(**PERC)
wet_mono = engine.process(mono, sr=SR)
wet = np.stack([wet_mono, wet_mono], axis=1)
wet = np.asarray(wet, dtype=np.float64)
wet_len = wet.shape[0]
print("wet shape:", wet.shape, "dur_s", round(wet_len / SR, 3),
      "peak", float(np.max(np.abs(wet))))

wet_raw_wav = AUD / "wet_percolate_granular_raw.wav"
write_wav(str(wet_raw_wav), wet.astype(np.float32), SR, normalize=False)

# dry/wet blend (Percolate is same-length as dry)
blended = dry_audio * (1.0 - WET_AMOUNT) + wet * WET_AMOUNT
blended = np.asarray(blended, dtype=np.float32)
print("blended dry/wet = %.2f/%.2f" % (1.0 - WET_AMOUNT, WET_AMOUNT))

# ---------------------------------------------------------------------------
# 4. Master
# ---------------------------------------------------------------------------
print("mastering (target %.1f LUFS, ceiling %.1f dBTP)..." %
      (TARGET_LUFS, CEILING_DB))
mastered, rep = master(blended, target_lufs=TARGET_LUFS, ceiling_db=CEILING_DB,
                       sample_rate=SR)
print("master report: LUFS %.2f, true peak %.2f dBTP"
      % (float(rep.get("integrated_lufs", 0)), float(rep.get("true_peak_db", 0))))

final_wav = AUD / "SP178-percolate-granular-001-trap-half-time.wav"
final_ogg = AUD / "SP178-percolate-granular-001-trap-half-time.ogg"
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
mono_m = 0.5 * (mastered[:, 0] + mastered[:, 1])
silence_pct = float(np.sum(np.abs(mono_m) < 0.001) / len(mono_m)) * 100.0
rms = float(np.sqrt(np.mean(mono_m ** 2)))
rms_map = [round(float(np.sqrt(np.mean(mono_m[i:i + SR] ** 2))), 4)
           for i in range(0, len(mono_m), SR)]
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
pitch_verdict = "PASS" if (final_hit >= 0.60 and final_he >= 0.30) else "FAIL"
print("pitch verify: final hit=%.4f HE=%.4f | dry hit=%.4f HE=%.4f | "
      "HE retention=%.3f -> %s"
      % (final_hit, final_he, dry_hit, dry_he, he_retention, pitch_verdict))

# ---------------------------------------------------------------------------
# 6. Stems (dry, per-track)
# ---------------------------------------------------------------------------
try:
    pipeline = RenderPipeline(soundfont_path=SF, fluidsynth_bin=FLUID,
                              sample_rate=SR)
    stems = pipeline.render_stems(str(MOVED_MIDI), str(STEMS), format="wav")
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
    "wet_amount": WET_AMOUNT,
    "stems_ok": stems_ok, "n_stems": len(stems),
}, indent=2))

provenance = {
    "job": "random-style production (SP) layer-aligned",
    "date": "2026-12-22",
    "seed": SEED,
    "method": "SP-178",
    "method_module": SP_METHODS["SP-178"][0],
    "method_desc": SP_METHODS["SP-178"][1],
    "layer": "ABSOLUTE - effect method: granular re-texture of the whole dry "
             "mix (PercolateEngine random impulse selector/combiner over "
             "transient-detected segments). No source notes changed beyond "
             "the pre-flight harmonic rework.",
    "engine_params": PERC,
    "wet_amount": WET_AMOUNT,
    "target_lufs": TARGET_LUFS, "ceiling_db": CEILING_DB,
    "source_midi": str(SRC),
    "reworked_midi": str(MOVED_MIDI),
    "source_bpm": BPM,
    "source_key": "C minor (dark trap; Cm(maj7) - Eb - G - Cm(maj7))",
    "source_form": "4-section half-time trap, 5 voices, 27.4 s",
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
    "reworked_preflight": rework_audit,
    "stems_ok": stems_ok, "n_stems": len(stems),
}
(OUT / "provenance.json").write_text(json.dumps(provenance, indent=2))

shutil.copy(__file__, SCRIPTS / "produce_sp178_cron.py")

print("DONE")
print(json.dumps({
    "method": "SP-178", "style": STYLE, "source": "Trap/001-trap-half-time",
    "pitch_verdict": pitch_verdict, "silence_pct": round(silence_pct, 2),
    "lufs": round(meas_lufs, 2), "hit_rate": round(final_hit, 4),
    "harmonic_energy": round(final_he, 4),
}, indent=2))