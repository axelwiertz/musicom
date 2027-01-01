# -*- coding: utf-8 -*-
"""SP-116 Seven-Mode Sample Playback Engine — 016-electric-folk (rework + production).

Source : Styles/Folk/016-folk-electric-folk-d-major/MIDI/v1_electric_folk_d_major_130.mid
         D major electric folk, 130 BPM, 4/4, 32 bars. Hand-rolled mido generator
         (project 016) — NOT engine-composed, and it FAILS the three composition
         rules (humanization jitter put ~93% of pitched onsets off-grid; 104
         out-of-scale, 666 out-of-chord; 6 tracks end at 5 different ticks).

Phase 1 (rework, mandatory pre-flight):  quantize pitched onsets to the 16th
         (120-tick) grid, chord-tone snap every pitched note to its bar's diatonic
         triad (D major: I-V-vi-IV main, ii-IV-I-V lift), pad all 6 note tracks to
         a common 32-bar end (61440 ticks) for zero-drift.  Raw source preserved
         as <base>-phase1.mid.

Phase 2 (SP-116, absolute layer):  FluidSynth dry render (SP-001 carrier) -> the
         SevenModeSamplePlayer applies a GRANULAR grain-cloud pass over the whole
         mix (Electron Model-TG "granular" mode — windowed overlap-add, jittered
         offsets, pitch-preserving).  A slice+slide-trig pass is emitted as a
         labelled secondary comparison artifact (the Model-TG "slice" mode with
         per-trig rate/gain slide).

Then master() to folk LUFS target, pitch/silence/RMS verification, stems,
provenance.json + REPORT.md.
"""
import json
import os
import shutil
import subprocess
from pathlib import Path

import numpy as np
import mido

from sound.generators.multimode_sample_player import SevenModeSamplePlayer
from sound.render.fluidsynth import discover_soundfont
from sound.render.pipeline import RenderPipeline
from sound.effects.mastering import master, target_for_style, measure_lufs
from sound.utils.io import read_wav, write_wav
from workflows.musicom_workflow import SP_METHODS

ROOT = Path("/opt/data/repos/musicom/projects/Styles")
SRC = ROOT / "Folk/016-folk-electric-folk-d-major/MIDI/v1_electric_folk_d_major_130.mid"
OUT = ROOT / "Production" / "SP116-multimode-sample-player-016-electric-folk"
AUD = OUT / "Audio"
STEMS = AUD / "stems"
MIDIDIR = OUT / "MIDI"
ANALYSIS = OUT / "Analysis"
SCRIPTS = OUT / "Scripts"
for d in (AUD, STEMS, MIDIDIR, ANALYSIS, SCRIPTS):
    d.mkdir(parents=True, exist_ok=True)

SR = 44100
TPB = 480
BAR = 1920
GRID = 120               # 16th-note grid
N_BARS = 32
TARGET_END = N_BARS * BAR  # 61440
SEED = 20270101
STYLE = "folk"
BPM = 130.0
FLUID = "/opt/data/micromamba/envs/musicom/bin/fluidsynth"

# D major
SCALE_PCS = {2, 4, 6, 7, 9, 11, 1}
# full diatonic triads per degree name
TRIADS = {
    "D": {2, 6, 9},    # I   D-F#-A
    "A": {9, 1, 4},    # V   A-C#-E
    "Bm": {11, 2, 6},  # vi  B-D-F#
    "G": {7, 11, 2},   # IV  G-B-D
    "Em": {4, 7, 11},  # ii  E-G-B
}


def chord_for_bar(bar):
    if 16 <= bar < 24:
        name = ["Em", "G", "D", "A"][(bar - 16) % 4]
    else:
        name = ["D", "A", "Bm", "G"][bar % 4]
    return name, TRIADS[name]


def snap_pitch_to_chord(midi_pitch, chord_pcs):
    pc = midi_pitch % 12
    if pc in chord_pcs:
        return midi_pitch
    octave = midi_pitch // 12
    best = midi_pitch
    best_d = 999
    for t in chord_pcs:
        for oct_delta in (-1, 0, 1):
            cand = (octave + oct_delta) * 12 + t
            d = abs(cand - midi_pitch)
            if d < best_d:
                best_d = d
                best = cand
    return best


def quantize_tick(x):
    return int(x / GRID + 0.5) * GRID


# ---------------------------------------------------------------------------
# pre-flight audit (before)
# ---------------------------------------------------------------------------
def audit(path):
    mf = mido.MidiFile(str(path))
    grid_off = 0
    out_scale = 0
    out_chord = 0
    total = 0
    track_ends = []
    for tr in mf.tracks:
        ch = None
        for m in tr:
            if m.type == "program_change":
                ch = m.channel
                break
        if ch is None:
            for m in tr:
                if hasattr(m, "channel") and m.type in ("note_on", "note_off"):
                    ch = m.channel
                    break
        t = 0
        on_ticks = []
        for m in tr:
            t += m.time
            if m.type == "note_on" and m.velocity > 0:
                on_ticks.append(t)
        if on_ticks:
            # zero-drift: track length = last absolute event tick (incl. padding)
            track_ends.append(int(t))
        # pitch audit on pitched tracks only
        if ch == 9:
            continue
        t = 0
        for m in tr:
            t += m.time
            if m.type == "note_on" and m.velocity > 0:
                total += 1
                if (t % GRID) != 0:
                    grid_off += 1
                pc = m.note % 12
                if pc not in SCALE_PCS:
                    out_scale += 1
                bar = min(t // BAR, N_BARS - 1)
                _, ct = chord_for_bar(bar)
                if pc not in ct:
                    out_chord += 1
    zero_drift = len(set(track_ends)) == 1
    return {"grid_off": grid_off, "out_scale": out_scale, "out_chord": out_chord,
            "total_notes": total, "zero_drift": zero_drift,
            "track_ends": sorted(set(track_ends))}


before = audit(SRC)
print("== pre-flight BEFORE ==")
print(json.dumps(before, indent=2))

# ---------------------------------------------------------------------------
# rework
# ---------------------------------------------------------------------------
src_mf = mido.MidiFile(str(SRC))
assert src_mf.ticks_per_beat == TPB

out_mf = mido.MidiFile(type=1, ticks_per_beat=TPB)

# track 0 = tempo/meta (copy verbatim)
meta = src_mf.tracks[0]
out_mf.tracks.append(meta)


def build_track(events):
    """events: list of (onset, offset, pitch, velocity, channel)."""
    msgs = []
    for onset, offset, pitch, vel, ch in events:
        onset = min(onset, TARGET_END - 1)
        offset = min(offset, TARGET_END)
        if offset <= onset:
            continue
        msgs.append((onset, 1, mido.Message("note_on", note=pitch,
                                            velocity=vel, channel=ch)))
        msgs.append((offset, 0, mido.Message("note_off", note=pitch,
                                             velocity=0, channel=ch)))
    msgs.sort(key=lambda x: (x[0], x[1]))  # note_off (0) before note_on (1)
    tr = mido.MidiTrack()
    last = 0
    for t, _, msg in msgs:
        msg.time = t - last
        tr.append(msg)
        last = t
    # terminal landmark: silent note so track ends exactly at TARGET_END
    if last < TARGET_END:
        tr.append(mido.Message("note_on", note=0, velocity=0, channel=0,
                               time=TARGET_END - last))
        tr.append(mido.Message("note_off", note=0, velocity=0, channel=0,
                               time=0))
    return tr


for tr in src_mf.tracks[1:]:
    # channel + program
    ch = 9  # default drums channel heuristic
    prog = None
    for m in tr:
        if m.type == "program_change":
            ch = m.channel
            prog = m.program
            break

    # collect notes
    t = 0
    pend = {}
    notes = []  # (onset, offset, pitch, vel)
    for m in tr:
        t += m.time
        if m.type == "note_on" and m.velocity > 0:
            pend[(m.note, m.channel)] = (t, m.velocity)
        elif m.type == "note_off" and (m.note, m.channel) in pend:
            onset, vel = pend.pop((m.note, m.channel))
            notes.append((onset, t, m.note, vel))
        elif m.type == "note_on" and m.velocity == 0 and (m.note, m.channel) in pend:
            onset, vel = pend.pop((m.note, m.channel))
            notes.append((onset, t, m.note, vel))

    if ch == 9:
        # drums: keep as-is, only clip to TARGET_END
        events = [(int(a), int(b), int(p), int(v), 9) for a, b, p, v in notes
                  if a < TARGET_END]
    else:
        events = []
        for onset, offset, pitch, vel in notes:
            if onset >= TARGET_END:
                continue
            q = quantize_tick(onset)
            dur = offset - onset
            bar = min(q // BAR, N_BARS - 1)
            _, ct = chord_for_bar(bar)
            new_pitch = snap_pitch_to_chord(pitch, ct)
            new_offset = q + dur
            events.append((q, new_offset, new_pitch, int(vel), ch))

    out_tr = build_track(events)
    # re-insert program_change at front
    if prog is not None:
        pc = mido.Message("program_change", program=prog, channel=ch, time=0)
        out_tr.insert(0, pc)
    out_mf.tracks.append(out_tr)

reworked_mid = MIDIDIR / "016-electric-folk-reworked.mid"
out_mf.save(str(reworked_mid))

# preserve raw source as phase1
phase1_mid = MIDIDIR / "016-electric-folk-phase1.mid"
shutil.copy(SRC, phase1_mid)

after = audit(reworked_mid)
print("== pre-flight AFTER ==")
print(json.dumps(after, indent=2))
assert after["grid_off"] == 0, "grid sync STILL FAIL"
assert after["out_scale"] == 0, "out-of-scale STILL FAIL"
assert after["out_chord"] == 0, "out-of-chord STILL FAIL"
assert after["zero_drift"], "zero-drift STILL FAIL"
print("REWORK CLEAN: grid 0 / out-of-scale 0 / out-of-chord 0 / zero-drift")

# ---------------------------------------------------------------------------
# FluidSynth dry render (SP-001 carrier)
# ---------------------------------------------------------------------------
SF = discover_soundfont()
assert SF and os.path.exists(SF), "SoundFont missing"
print("SoundFont:", SF)


def fluidsynth_render(midi_path, out_wav):
    r = subprocess.run([FLUID, "-ni", "-R", "0", "-C", "0", "-g", "1.2",
                        "-F", str(out_wav), SF, str(midi_path)],
                       capture_output=True, text=True, timeout=900)
    if r.returncode != 0 or not out_wav.exists() or out_wav.stat().st_size < 1000:
        raise RuntimeError("FluidSynth render failed: %s" % r.stderr[-500:])
    return out_wav


dry_wav = AUD / "dry_sp001_reference.wav"
fluidsynth_render(reworked_mid, dry_wav)
print("dry WAV:", dry_wav.stat().st_size, "bytes")

dry, _sr = read_wav(str(dry_wav))
if dry.ndim == 1:
    dry = np.column_stack([dry, dry])
dry = np.asarray(dry, dtype=np.float64)
assert _sr == SR
N = dry.shape[0]
print("dry shape", dry.shape, "dur_s", round(N / SR, 3), "peak", float(dry.max()))

# ---------------------------------------------------------------------------
# SP-116 — granular absolute layer
# ---------------------------------------------------------------------------
sp = SevenModeSamplePlayer(sample_rate=SR, seed=SEED)

GL = {"grain_ms": 65.0, "spacing_ms": 30.0, "jitter": 0.35,
      "pitch": 1.0, "start_frac": 0.0, "end_frac": 1.0, "dur_sec": None}

granL = sp.play(dry[:, 0], mode="granular", **GL)
granR = sp.play(dry[:, 1], mode="granular", **GL)
granular = np.stack([granL, granR], axis=1).astype(np.float32)
del granL, granR, sp
print("granular shape", granular.shape, "peak", float(np.max(np.abs(granular))))

gran_raw = AUD / "granular_raw.wav"
write_wav(str(gran_raw), granular, SR, normalize=False)

# ---------------------------------------------------------------------------
# master granular (main output)
# ---------------------------------------------------------------------------
TARGET_LUFS = target_for_style(STYLE)
CEILING_DB = -1.0
print("mastering granular (target %.1f LUFS)... " % TARGET_LUFS)
mastered, rep = master(granular, target_lufs=TARGET_LUFS,
                       ceiling_db=CEILING_DB, sample_rate=SR)
print("master report LUFS %.2f TP %.2f"
      % (float(rep.get("integrated_lufs", 0)), float(rep.get("true_peak_db", 0))))

final_wav = AUD / "016-electric-folk-SP116-granular-master.wav"
final_ogg = AUD / "016-electric-folk-SP116-granular.ogg"
write_wav(str(final_wav), mastered.astype(np.float32), SR, normalize=False)
r = subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(final_wav),
                    "-codec:a", "libopus", "-application", "voip", "-b:a", "48k",
                    str(final_ogg)], capture_output=True, text=True, timeout=180)
assert r.returncode == 0 and final_ogg.stat().st_size > 10000, r.stderr[-300:]
print("final WAV", final_wav.stat().st_size, "OGG", final_ogg.stat().st_size)

# ---------------------------------------------------------------------------
# SP-116 — slice + slide-trig (secondary labelled artifact)
# ---------------------------------------------------------------------------
sp2 = SevenModeSamplePlayer(sample_rate=SR, seed=SEED + 1)
# 8 equal slices over the ~59s mix; replay in order with a rate/gain slide-trig
n_slc = 8
rates = [1.0, 0.97, 1.06, 0.94, 1.03, 0.99, 1.08, 0.95]
gains = [1.0, 1.0, 0.95, 1.05, 1.0, 0.98, 1.02, 1.0]
slcL = sp2.play(dry[:, 0], mode="slice", method="equal", n_slices=n_slc,
                rates=rates, gains=gains, gap_sec=0.0)
slcR = sp2.play(dry[:, 1], mode="slice", method="equal", n_slices=n_slc,
                rates=rates, gains=gains, gap_sec=0.0)
# equalise length to granular master
m_len = mastered.shape[0]
if len(slcL) < m_len:
    slcL = np.pad(slcL, (0, m_len - len(slcL)))
    slcR = np.pad(slcR, (0, m_len - len(slcR)))
else:
    slcL = slcL[:m_len]
    slcR = slcR[:m_len]
sliced = np.stack([slcL, slcR], axis=1).astype(np.float32)
del slcL, slcR, sp2

slice_raw = AUD / "slice_slidetrig_raw.wav"
write_wav(str(slice_raw), sliced, SR, normalize=False)
slice_mastered, _ = master(sliced, target_lufs=TARGET_LUFS,
                           ceiling_db=CEILING_DB, sample_rate=SR)
slice_wav = AUD / "016-electric-folk-SP116-slice-slidetrig.wav"
slice_ogg = AUD / "016-electric-folk-SP116-slice-slidetrig.ogg"
write_wav(str(slice_wav), slice_mastered.astype(np.float32), SR, normalize=False)
r = subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(slice_wav),
                    "-codec:a", "libopus", "-application", "voip", "-b:a", "48k",
                    str(slice_ogg)], capture_output=True, text=True, timeout=180)
assert r.returncode == 0 and slice_ogg.stat().st_size > 10000, r.stderr[-300:]
print("slice WAV", slice_wav.stat().st_size, "OGG", slice_ogg.stat().st_size)

# ---------------------------------------------------------------------------
# verification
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
width = float(np.sqrt(np.mean(side ** 2)) / np.sqrt(np.mean(mid ** 2)))
print("granular: LUFS=%.2f peak=%.4f silence=%.2f%% rms=%.4f width=%.3f"
      % (meas_lufs, peak_val, silence_pct, rms, width))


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
        pc = round(69.0 + 12.0 * np.log2(max(1.0, dom) / 440.0)) % 12
        if pc in SCALE_PCS:
            hits += 1
        tot = np.sum(spec ** 2) + 1e-12
        he = 0.0
        for h in range(1, 9):
            tf = dom * h
            hband = (freqs >= tf - 15.0) & (freqs <= tf + 15.0)
            he += np.sum(spec[hband] ** 2)
        he_list.append(float(he / tot))
    hit = hits / max(1, valid)
    he_mean = float(np.mean(he_list)) if he_list else 0.0
    return hit, he_mean, valid


g_hit, g_he, g_valid = pitch_verify(mastered)
d_hit, d_he, d_valid = pitch_verify(np.asarray(dry, dtype=np.float32))
he_ret = g_he / d_he if d_he > 0 else 0.0
verdict = "PASS" if (g_hit >= 0.60 and g_he >= 0.05) else "FAIL"
print("pitch: granular hit=%.4f HE=%.4f | dry hit=%.4f HE=%.4f | HE ret=%.3f -> %s"
      % (g_hit, g_he, d_hit, d_he, he_ret, verdict))

# ---------------------------------------------------------------------------
# stems (dry per-track)
# ---------------------------------------------------------------------------
try:
    pipeline = RenderPipeline(soundfont_path=SF, fluidsynth_bin=FLUID,
                              sample_rate=SR)
    stems = pipeline.render_stems(str(reworked_mid), str(STEMS), format="wav")
    stems_ok = True
except Exception as exc:
    print("stems FAILED:", exc)
    stems = {}
    stems_ok = False
print("stems:", list(stems) if stems else "(none)", "ok", stems_ok)

# ---------------------------------------------------------------------------
# artifacts
# ---------------------------------------------------------------------------
(ANALYSIS / "render_stats.json").write_text(json.dumps({
    "lufs": meas_lufs, "peak": peak_val, "silence_pct": silence_pct,
    "rms": rms, "rms_per_sec": rms_map, "stereo_width_ratio": width,
    "granular_hit_rate": g_hit, "granular_he": g_he,
    "dry_hit_rate": d_hit, "dry_he": d_he, "he_retention": he_ret,
    "valid_windows": g_valid, "pitch_verdict": verdict,
    "target_lufs": TARGET_LUFS, "bpm": BPM,
    "granular_params": GL,
    "slice_n": n_slc, "slice_rates": rates, "slice_gains": gains,
    "stems_ok": stems_ok, "n_stems": len(stems),
}, indent=2))

provenance = {
    "job": "random-style production (SP) layer-aligned",
    "date": "2027-01-01", "seed": SEED,
    "method": "SP-116", "method_module": SP_METHODS["SP-116"][0],
    "method_desc": SP_METHODS["SP-116"][1],
    "layer": "ABSOLUTE - SevenModeSamplePlayer granular mode applied to the "
             "whole dry mix (pitch-preserving windowed overlap-add grain cloud); "
             "slice+slide-trig mode emitted as labelled secondary comparison.",
    "granular_params": GL,
    "slice_params": {"n_slices": n_slc, "rates": rates, "gains": gains},
    "target_lufs": TARGET_LUFS, "ceiling_db": CEILING_DB,
    "source_midi": str(SRC),
    "source_style": "folk (electric folk, D major)",
    "source_key": "D major", "source_bpm": BPM,
    "source_form": "32-bar, I-V-vi-IV main / ii-IV-I-V lift",
    "rework": {"before": before, "after": after},
    "output_midi": str(reworked_mid),
    "phase1_midi": str(phase1_mid),
    "output_wav": str(final_wav), "output_ogg": str(final_ogg),
    "slice_wav": str(slice_wav), "slice_ogg": str(slice_ogg),
    "dry_reference_wav": str(dry_wav),
    "granular_raw_wav": str(gran_raw),
    "lufs": meas_lufs, "peak": peak_val, "silence_pct": silence_pct, "rms": rms,
    "stereo_width_ratio": width,
    "pitch_verdict": verdict, "granular_hit_rate": g_hit, "granular_he": g_he,
    "dry_hit_rate": d_hit, "dry_he": d_he, "he_retention": he_ret,
    "stems_ok": stems_ok, "n_stems": len(stems),
}
(OUT / "provenance.json").write_text(json.dumps(provenance, indent=2))

shutil.copy(os.path.abspath(__file__), SCRIPTS / "produce_sp116_cron.py")
print("DONE")
