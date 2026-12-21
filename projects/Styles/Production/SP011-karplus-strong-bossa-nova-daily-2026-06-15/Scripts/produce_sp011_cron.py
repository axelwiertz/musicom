# -*- coding: utf-8 -*-
"""SP-011 Karplus-Strong String Synthesis production pass (2026-12-21).

Source : Styles/Latin/bossa-nova-daily-2026-06-15/composition.mid
         Bossa nova daily study, A minor (Am7 vamp: A-C-E-G), 84 BPM,
         480 TPB, 16th-note subdivision, 5.71 s loop.  Voices:
           track1 ch0  -> 8 notes, single A1 (33) bass pedal
           track2 ch1  -> 36 notes, Am7 comping (A3/C4/E4/G4)
           track3 ch9  -> 25 notes, GM drums (side-stick 37 / cabasa 69)

Method : SP-011 -> sound.synthesis.karplus_strong (plucked-string physical
         model, single delay + 2-point moving-average loop filter).  SP-011 is
         a SYNTHESIS method: as an ABSOLUTE layer it replaces the production
         layer for ALL voices (bass -> dark pluck, comping -> bright pluck,
         drums -> percussive short pluck in the bass band).

Pre-flight (3-rule) found a zero-drift FAIL in the source: the three note
tracks end at 3840 / 3720 / 3660 ticks (no terminal landmark).  Fixed by
normalizing every note track's end-of-track to the 3840-tick ceiling.  Grid
(16th) and harmony (A-minor / Am7 chord tones) already clean.

Pipeline: fix zero-drift -> re-audit (clean) -> Karplus-Strong render ALL
          voices -> master (-13 LUFS latin target, -1 dBTP) -> pitch /
          harmonic / silence / RMS verification -> per-role stems ->
          provenance.json + REPORT.md.
"""
import json
import os
import shutil
import subprocess
from pathlib import Path

import numpy as np
import mido

from sound.synthesis.karplus_strong import render_melody, karplus_strong, VOICE_ROLES
from sound.effects.mastering import master, target_for_style, measure_lufs
from sound.utils.io import read_wav, write_wav

from workflows.musicom_workflow import SP_METHODS

ROOT = Path("/opt/data/repos/musicom/projects/Styles")
SRC = ROOT / "Latin/bossa-nova-daily-2026-06-15/composition.mid"
PROJECT = "bossa-nova-daily-2026-06-15"
METHOD = "SP-011"
OUT = ROOT / "Production" / "SP011-karplus-strong-bossa-nova-daily-2026-06-15"
AUD = OUT / "Audio"
STEMS = AUD / "stems"
MIDIDIR = OUT / "MIDI"
ANALYSIS = OUT / "Analysis"
SCRIPTS = OUT / "Scripts"
for d in (AUD, STEMS, MIDIDIR, ANALYSIS, SCRIPTS):
    d.mkdir(parents=True, exist_ok=True)

SR = 44100
TPB = 480
GRID = 120                     # 16th-note subdivision (bossa syncopation)
SEED = 20261221
STYLE = "latin"
TARGET_LUFS = target_for_style(STYLE)
CEILING_DB = -1.0
FLUID = "/opt/data/micromamba/envs/musicom/bin/fluidsynth"

# A natural minor (A B C D E F G)
SCALE_PCS = {9, 11, 0, 2, 4, 5, 7}
# Am7 chord tones (A C E G) — the whole vamp
CHORD_TONES_PCS = {9, 0, 4, 7}

# ---------------------------------------------------------------------------
# 0. Source metadata + note collection (mido READ only)
# ---------------------------------------------------------------------------
_mf = mido.MidiFile(str(SRC))
BPM = 84.0
for _tr in _mf.tracks:
    for _m in _tr:
        if _m.type == "set_tempo":
            BPM = round(60000000.0 / _m.tempo, 2)
print("source:", SRC)
print("BPM=", BPM, "len_s=", round(_mf.length, 3), "TPB=", _mf.ticks_per_beat)


def collect_notes(mf):
    notes = []
    track_ends = []
    for ti, tr in enumerate(mf.tracks):
        chans = {m.channel for m in tr if m.type in ("note_on", "note_off")}
        ch = next(iter(chans)) if chans else None
        t = 0
        pending = {}
        last_end = 0
        for m in tr:
            t += m.time
            if m.type == "note_on" and m.velocity > 0:
                pending[m.note] = t
            elif m.type in ("note_off",) or (m.type == "note_on" and m.velocity == 0):
                if m.note in pending:
                    s = pending.pop(m.note)
                    notes.append((ti, ch, m.note, s, t))
                    last_end = max(last_end, t)
        track_ends.append(t)   # end-of-track tick
    notes.sort(key=lambda e: e[3])
    return notes, track_ends


# ---------------------------------------------------------------------------
# 1. Pre-flight audit (BEFORE fix)
# ---------------------------------------------------------------------------
def audit(mf, grid=GRID, scale=SCALE_PCS, chord=CHORD_TONES_PCS):
    notes, track_ends = collect_notes(mf)
    note_tracks = [t for t in track_ends if t > 0]
    grid_off = out_scale = out_chord = total_pitched = 0
    for ti, ch, p, s, e in notes:
        if ch == 9:
            continue                      # drums are rhythm, not harmony
        total_pitched += 1
        if s % grid != 0:
            grid_off += 1
        if p % 12 not in scale:
            out_scale += 1
        if p % 12 not in chord:
            out_chord += 1
    return {
        "grid_off": grid_off, "out_scale": out_scale, "out_chord": out_chord,
        "total_pitched": total_pitched, "total_notes": len(notes),
        "note_track_ends": note_tracks,
        "zero_drift": len(set(note_tracks)) == 1,
    }


pre = audit(_mf)
print("== pre-flight (BEFORE fix) ==")
print(json.dumps(pre, indent=2))

# ---------------------------------------------------------------------------
# 2. Fix zero-drift: normalize note-track end-of-track to the ceiling tick
# ---------------------------------------------------------------------------
note_tracks = [1, 2, 3]
ceiling = max(_mf.tracks[i].__len__() and sum(m.time for m in _mf.tracks[i])
              for i in note_tracks)
fixed = mido.MidiFile(ticks_per_beat=TPB)
for ti, tr in enumerate(_mf.tracks):
    nt = mido.MidiTrack()
    total = 0
    for m in tr:
        nt.append(m)
        total += m.time
    if ti in note_tracks and total < ceiling and nt:
        # pad the trailing end_of_track delta to the ceiling
        last = nt[-1]
        if last.type == "end_of_track":
            nt[-1] = last.copy(time=last.time + (ceiling - total))
    fixed.tracks.append(nt)

fixed_path = MIDIDIR / "composition.mid"
fixed.save(str(fixed_path))
print("fixed zero-drift ->", fixed_path, "ceiling_ticks=", ceiling)

_mf2 = mido.MidiFile(str(fixed_path))
post = audit(_mf2)
print("== pre-flight (AFTER fix) ==")
print(json.dumps(post, indent=2))
assert post["zero_drift"], "zero-drift still FAIL after fix"
assert post["grid_off"] == 0, "grid sync FAIL"
assert post["out_scale"] == 0, "out-of-scale FAIL"
assert post["out_chord"] == 0, "out-of-chord FAIL"
print("PRE-FLIGHT PASS (grid 0 / out-of-scale 0 / out-of-chord 0 / zero-drift)")

# ---------------------------------------------------------------------------
# 3. Parse notes -> Karplus-Strong role mapping
# ---------------------------------------------------------------------------
def tick_to_sec(mf, tick):
    abs_tempos = []
    at = 0
    for m in mf.tracks[0]:
        at += m.time
        if m.type == "set_tempo":
            abs_tempos.append((at, m.tempo))
    if not abs_tempos:
        abs_tempos = [(0, 500000)]
    sec = 0.0
    prev = 0
    cur = abs_tempos[0][1]
    for at_i, tmp in abs_tempos:
        if tick <= at_i:
            break
        sec += (at_i - prev) * cur / mf.ticks_per_beat / 1_000_000
        prev = at_i
        cur = tmp
    sec += (tick - prev) * cur / mf.ticks_per_beat / 1_000_000
    return sec


def notes_to_dicts(mf):
    out = []
    for ti, tr in enumerate(mf.tracks):
        chans = {m.channel for m in tr if m.type in ("note_on", "note_off")}
        ch = next(iter(chans)) if chans else None
        t = 0
        pending = {}
        for m in tr:
            t += m.time
            if m.type == "note_on" and m.velocity > 0:
                pending[m.note] = (t, m.velocity)
            elif m.type in ("note_off",) or (m.type == "note_on" and m.velocity == 0):
                if m.note in pending:
                    s, vel = pending.pop(m.note)
                    role = "bass" if (ch == 9 or m.note < 48) else "lead"
                    out.append({
                        "pitch": m.note, "velocity": vel,
                        "start": tick_to_sec(mf, s),
                        "end": tick_to_sec(mf, t),
                        "role": role, "channel": ch, "track": ti,
                    })
    out.sort(key=lambda e: e["start"])
    return out


nlist = notes_to_dicts(_mf2)
print("total notes to synthesize:", len(nlist))
from collections import Counter
print("role counts:", dict(Counter(n["role"] for n in nlist)))

# ---------------------------------------------------------------------------
# 4. Karplus-Strong render (absolute layer — ALL voices)
# ---------------------------------------------------------------------------
audio, info = render_melody(nlist, sr=SR)
audio = np.asarray(audio, dtype=np.float32)
if audio.ndim == 1:
    audio = np.column_stack([audio, audio])
print("KS render shape:", audio.shape, "dur_s", round(audio.shape[0] / SR, 3),
      "peak", float(np.max(np.abs(audio))))

# ---------------------------------------------------------------------------
# 5. Master (latin -13 LUFS, -1 dBTP)
# ---------------------------------------------------------------------------
print("mastering (target %.1f LUFS, ceiling %.1f dBTP)..." % (TARGET_LUFS, CEILING_DB))
mastered, rep = master(audio, target_lufs=TARGET_LUFS, ceiling_db=CEILING_DB,
                       sample_rate=SR)
mastered = np.asarray(mastered, dtype=np.float32)
print("master report: LUFS %.2f, true peak %.2f dBTP"
      % (float(rep.get("integrated_lufs", 0)), float(rep.get("true_peak_db", 0))))

final_wav = AUD / "SP011-karplus-strong-bossa-nova-daily-2026-06-15.wav"
final_ogg = AUD / "SP011-karplus-strong-bossa-nova-daily-2026-06-15.ogg"
write_wav(str(final_wav), mastered, SR, normalize=False)
r = subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(final_wav),
                    "-codec:a", "libopus", "-application", "voip", "-b:a", "48k",
                    str(final_ogg)], capture_output=True, text=True, timeout=180)
assert r.returncode == 0 and final_ogg.stat().st_size > 5000, \
    "ogg encode failed: %s" % r.stderr[-300:]
print("final WAV:", final_wav.stat().st_size,
      "final OGG:", final_ogg.stat().st_size)

# ---------------------------------------------------------------------------
# 6. Verification (pitch / harmonic energy / silence / RMS)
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


def pitch_verify(audio_tm, scale_pcs):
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
        mask = (freqs >= 40.0) & (freqs <= 1200.0)
        sub = spec[mask]
        subf = freqs[mask]
        dom = subf[np.argmax(sub)]
        midi_val = 69.0 + 12.0 * np.log2(max(1.0, dom) / 440.0)
        pc = round(midi_val) % 12
        if pc in scale_pcs:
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
pitch_verdict = "PASS" if (final_hit >= 0.60 and final_he >= 0.30) else "FAIL"
print("pitch verify: hit=%.4f HE=%.4f windows=%d -> %s"
      % (final_hit, final_he, final_valid, pitch_verdict))

# ---------------------------------------------------------------------------
# 7. Per-role stems
# ---------------------------------------------------------------------------
stem_info = {}
for role in ("lead", "bass"):
    sub = [n for n in nlist if n["role"] == role]
    if not sub:
        continue
    a, _ = render_melody(sub, sr=SR, roles={role: VOICE_ROLES[role]})
    a = np.asarray(a, dtype=np.float32)
    if a.ndim == 1:
        a = np.column_stack([a, a])
    sp = STEMS / f"SP011-{role}.wav"
    write_wav(str(sp), a, SR, normalize=False)
    stem_info[role] = {"stem": str(sp), "notes": len(sub),
                       "bytes": sp.stat().st_size}
print("stems:", {k: v["notes"] for k, v in stem_info.items()})

# ---------------------------------------------------------------------------
# 8. Artifacts (stats + provenance) — REPORT.md written separately
# ---------------------------------------------------------------------------
(ANALYSIS / "render_stats.json").write_text(json.dumps({
    "lufs": meas_lufs, "peak": peak_val, "silence_pct": silence_pct,
    "rms": rms, "rms_per_sec": rms_map, "stereo_width_ratio": width_ratio,
    "pitch_hit_rate": final_hit, "mean_harmonic_energy": final_he,
    "valid_windows": final_valid, "pitch_verdict": pitch_verdict,
    "target_lufs": TARGET_LUFS, "bpm": BPM,
    "output_seconds": round(mastered.shape[0] / SR, 3),
    "roles": info.get("roles"), "note_count": info.get("note_count"),
}, indent=2))

provenance = {
    "job": "random-style production (SP) layer-aligned",
    "date": "2026-12-21",
    "seed": SEED,
    "method": METHOD,
    "method_module": SP_METHODS[METHOD][0],
    "method_desc": SP_METHODS[METHOD][1],
    "layer": "ABSOLUTE - synthesis method: Karplus-Strong plucked-string physical "
             "model replaces the production layer for ALL voices (bass/comping/"
             "drums). No source notes changed.",
    "engine_params": {
        "sample_rate": SR,
        "excitation": "2-sample uniform noise burst scaled by velocity",
        "delay_line": "N = round(sr/f0) full cycle period (no octave drop)",
        "loop_filter": "2-point moving average y[n]=0.5*(y[n-N]+y[n-N-1])",
        "loop_gain": "role-derived (lead 0.9985 / bass 0.9990) x spectral tilt",
        "role_map": "ch9 or pitch<48 -> bass; else lead",
    },
    "target_lufs": TARGET_LUFS, "ceiling_db": CEILING_DB,
    "source_midi": str(SRC),
    "fixed_midi": str(fixed_path),
    "source_bpm": BPM,
    "source_key": "A minor (Am7 vamp: A-C-E-G)",
    "source_form": "bossa nova daily loop, 5.71 s, 16th subdivision",
    "output_wav": str(final_wav),
    "output_ogg": str(final_ogg),
    "lufs": meas_lufs, "peak": peak_val, "silence_pct": silence_pct, "rms": rms,
    "stereo_width_ratio": width_ratio,
    "pitch_verdict": pitch_verdict,
    "pitch_hit_rate": final_hit, "mean_harmonic_energy": final_he,
    "preflight_before": pre, "preflight_after": post,
    "zero_drift_fix": "normalized 3 note-track end-of-tracks 3840/3720/3660 -> 3840",
    "stems": stem_info,
}
(OUT / "provenance.json").write_text(json.dumps(provenance, indent=2))

shutil.copy(__file__, SCRIPTS / "produce_sp011_cron.py")
print("DONE")
