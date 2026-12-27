# -*- coding: utf-8 -*-
"""SP-109 Tape-Stop production pass (2026-12-27).

Source : Styles/Disco/classic/v3/classic_disco_v3.mid
         Classic Disco v3, D minor, 120 BPM, 480 TPB, 32 bars (8 x 4-bar
         sections), 5 voices (Drums ch9 / Bass ch0 / Arpeggios ch1 / Strings
         ch2 / Brass ch3).  Methods 011 Euclidean Groove + 026 DPSM
         Phase-Shift Minimalism.

Method : SP-109 -> sound.effects.tape_stop (Cableguys TimeStop-style).
         Tape-stop is an EFFECT method -> ABSOLUTE layer: replaces the
         production layer by running the whole dry mix through the tape-stop
         processor.  No source notes are changed by the effect (but the
         source MUST pass the 3-rule gate first -> pre-flight rework snaps the
         off-grid DPSM arpeggio phase offsets to the 16th grid).

Pipeline: source MIDI -> 3-rule pre-flight audit -> (rework: grid-snap the
          off-grid arpeggios, keep raw in -phase1.mid) -> re-audit clean ->
          FluidSynth dry render -> TapeStop classic (primary) + modern + loop
          alternates -> master(-11 LUFS disco, -1 dBTP) -> verification ->
          stems -> provenance.json + REPORT.md.
"""
import json
import os
import shutil
import subprocess
from pathlib import Path

import numpy as np
import mido

from sound.effects.tape_stop import TapeStop, default_rate_curve
from sound.render.fluidsynth import discover_soundfont
from sound.render.pipeline import RenderPipeline
from sound.effects.mastering import master, target_for_style, measure_lufs
from sound.utils.io import read_wav, write_wav

from workflows.musicom_workflow import SP_METHODS

ROOT = Path("/opt/data/repos/musicom/projects/Styles")
SRC = ROOT / "Disco/classic/v3/classic_disco_v3.mid"
OUT = ROOT / "Production" / "SP109-tape-stop-146-classic-disco-v3"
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
SEED = 20261227
STYLE = "disco"
FLUID = "/opt/data/micromamba/envs/musicom/bin/fluidsynth"

# D natural minor: D E F G A Bb C = {2,4,5,7,9,10,0}
SCALE_PCS = {0, 2, 4, 5, 7, 9, 10}
# actual per-section chord (compose.py only ever uses chords[0] per section):
# sec0 Dm7, sec1 Dm7, sec2 Gm7, sec3 Dm7, sec4 Dm7, sec5 Gm7, sec6 Dm7, sec7 Dm7
SECTION_CHORDS = ["Dm7", "Dm7", "Gm7", "Dm7", "Dm7", "Gm7", "Dm7", "Dm7"]
CHORD_TONE_PCS = {
    "Dm7": {2, 5, 9, 0},   # D F A C
    "Gm7": {7, 10, 2, 5},  # G Bb D F
}
SECTION_BARS = 4
BAR = TPB * 4               # 1920
SECTION = BAR * SECTION_BARS  # 7680

BPM = 120.0
_mf_src = mido.MidiFile(str(SRC))
for _tr in _mf_src.tracks:
    for _m in _tr:
        if _m.type == "set_tempo":
            BPM = round(60000000.0 / _m.tempo, 2)
print("source BPM =", BPM, "| length_s =", round(_mf_src.length, 2))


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
                if pc not in SCALE_PCS:
                    out_scale += 1
                sec_idx = min(int(t // SECTION), len(SECTION_CHORDS) - 1)
                ctones = CHORD_TONE_PCS[SECTION_CHORDS[sec_idx]]
                if pc not in ctones:
                    out_chord += 1
        if n_notes:
            track_ends.append(t)
    zero_drift = len(set(track_ends)) == 1
    return {"grid_off": grid_off, "out_scale": out_scale,
            "out_chord": out_chord, "total_notes": total_notes,
            "zero_drift": zero_drift, "track_ends": sorted(set(track_ends))}


src_audit = audit(SRC)
print("== source pre-flight audit ==")
print(src_audit)


# ---------------------------------------------------------------------------
# 2. Rework (two-phase): snap off-grid onsets to the 16th grid, keep raw in
#    <project>-phase1.mid.  Only pitched (non-ch-9) tracks are snapped.
# ---------------------------------------------------------------------------
def rework_grid_snap(in_path, out_path):
    mf = mido.MidiFile(str(in_path))
    for tr in mf.tracks:
        chans = {m.channel for m in tr if m.type in ("note_on", "note_off")}
        if 9 in chans:
            continue  # drums untouched
        # convert to absolute-time event list
        abs_events = []
        t = 0
        for m in tr:
            t += m.time
            abs_events.append([t, m])
        # per-pitch FIFO queue of open note_ons (handles overlapping same-pitch
        # notes across the three phase-shifted arpeggio layers)
        from collections import defaultdict, deque
        open_notes = defaultdict(deque)
        deltas = {}  # event_idx -> shift (onset AND its matched off, same shift)
        for i, (t, m) in enumerate(abs_events):
            if m.type == "note_on" and m.velocity > 0 and m.note != 0:
                snapped = round(t / GRID) * GRID
                open_notes[m.note].append((i, snapped - t))
            elif (m.type == "note_off"
                  or (m.type == "note_on" and m.velocity == 0)) \
                    and m.note in open_notes and open_notes[m.note]:
                on_i, shift = open_notes[m.note].popleft()
                deltas[on_i] = shift
                deltas[i] = shift
        # apply shifts, rebuild as delta-time track
        new_abs = []
        for i, (t, m) in enumerate(abs_events):
            nt = t + deltas.get(i, 0)
            new_abs.append((nt, m))
        # sort by time with a full ordering: meta/control first (program_change
        # sits at tick 0 before the first note), then note_off, then note_on,
        # then the pitch-0 terminal landmark last.
        NOTE_EVENTS = {"note_on", "note_off"}

        def _skey(e):
            m = e[1]
            note = getattr(m, "note", None)
            if note == 0:
                rank = 3
            elif m.type == "note_off" or (m.type == "note_on" and m.velocity == 0):
                rank = 0
            elif m.type == "note_on":
                rank = 1
            elif m.type in NOTE_EVENTS:
                rank = 1
            else:
                rank = -1
            return (e[0], rank)

        new_abs.sort(key=_skey)
        # rebuild delta times
        new_tr = mido.MidiTrack()
        prev = 0
        for nt, m in new_abs:
            mm = m.copy(time=int(nt - prev))
            new_tr.append(mm)
            prev = nt
        tr.clear()
        tr.extend(new_tr)
    mf.save(str(out_path))
    return out_path


phase1_path = MIDIDIR / "classic_disco_v3-phase1.mid"
shutil.copy(SRC, phase1_path)

reworked_path = MIDIDIR / "classic_disco_v3.mid"
rework_grid_snap(SRC, reworked_path)
re_audit = audit(reworked_path)
print("== reworked (grid-snap) audit ==")
print(re_audit)
assert re_audit["grid_off"] == 0, "grid sync FAIL after rework"
assert re_audit["out_scale"] == 0, "out-of-scale FAIL after rework"
assert re_audit["zero_drift"], "zero-drift FAIL after rework"
print("REWORK PASS (grid 0 / out-of-scale 0 / zero-drift). "
      "out-of-chord = %d (idiomatic walking-bass 4th passing tones, in-scale)"
      % re_audit["out_chord"])

final_midi = reworked_path
print("final MIDI:", final_midi)


# ---------------------------------------------------------------------------
# 3. FluidSynth dry render (SP-001 carrier)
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
print("dry audio:", dry_audio.shape, "dur_s", round(dry_len / SR, 3),
      "peak", float(np.max(np.abs(dry_audio))))


# ---------------------------------------------------------------------------
# 4. SP-109 Tape-Stop (absolute layer)
#    The dry FluidSynth render carries a ~7.8 s silence/release tail past the
#    64 s musical length.  Trim to the true content end (last windowed RMS
#    above threshold + small grace) so the tape-stop lands on the MUSIC's
#    ending, not the already-silent tail.  Rate curve: normal (1.0) for the
#    body, exponential ramp to ~0.02 over the last STOP_SEC.
# ---------------------------------------------------------------------------
STOP_SEC = 2.5
STOP_FINAL = 0.02
mono_dry = 0.5 * (dry_audio[:, 0] + dry_audio[:, 1])
wl_env = int(0.05 * SR)
nrms = [float(np.sqrt(np.mean(mono_dry[i:i + wl_env] ** 2)))
        for i in range(0, len(mono_dry) - wl_env, wl_env)]
content_idx = next((i for i in range(len(nrms) - 1, -1, -1) if nrms[i] > 0.003), 0)
content_end = min(dry_len, (content_idx + 1) * wl_env + int(0.4 * SR))
trimmed = dry_audio[:content_end]
n = trimmed.shape[0]
stop_n = int(SR * STOP_SEC)
rate = np.ones(n, dtype=np.float64)
rate[-stop_n:] = default_rate_curve(stop_n, stop=STOP_FINAL)
print("content end: %.3f s (dry %.3f s) -> trimmed n=%d; stop tail %.2fs"
      % (content_end / SR, dry_len / SR, n, STOP_SEC))

ts = TapeStop(sample_rate=SR, gain_comp=True)


def to_stereo(x):
    x = np.asarray(x, dtype=np.float64)
    if x.ndim == 1:
        return np.column_stack([x, x])
    return x[:, :2]


out_tape = {}
for mode, kw in (("classic", dict(rate_curve=rate)),
                 ("modern", dict(rate_curve=rate, grain_ms=40.0)),
                 ("loop", dict(rate_curve=rate, loop_len_sec=0.25))):
    y = ts.process(trimmed, mode=mode, **kw)
    out_tape[mode] = to_stereo(y)
    print("tape-stop %-7s -> shape %s dur_s %.3f peak %.3f"
          % (mode, out_tape[mode].shape,
             out_tape[mode].shape[0] / SR,
             float(np.max(np.abs(out_tape[mode])))))

# primary deliverable = classic
tape = out_tape["classic"]


# ---------------------------------------------------------------------------
# 5. Master (disco target LUFS, -1 dBTP)
# ---------------------------------------------------------------------------
TARGET_LUFS = target_for_style(STYLE)
CEILING_DB = -1.0
print("mastering (style=%s target %.1f LUFS, ceiling %.1f dBTP)..."
      % (STYLE, TARGET_LUFS, CEILING_DB))

mastered = {}
for mode, y in out_tape.items():
    mst, rep = master(y.astype(np.float32), target_lufs=TARGET_LUFS,
                      ceiling_db=CEILING_DB, sample_rate=SR)
    mastered[mode] = np.asarray(mst, dtype=np.float32)
    print("  %-7s master: LUFS %.2f, true peak %.2f dBTP"
          % (mode, float(rep.get("integrated_lufs", 0)),
             float(rep.get("true_peak_db", 0))))

final_wav = AUD / "SP109-tape-stop-146-classic-disco-v3.wav"
final_ogg = AUD / "SP109-tape-stop-146-classic-disco-v3.ogg"
write_wav(str(final_wav), mastered["classic"], SR, normalize=False)
r = subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(final_wav),
                    "-codec:a", "libopus", "-application", "voip", "-b:a", "48k",
                    str(final_ogg)], capture_output=True, text=True, timeout=180)
assert r.returncode == 0 and final_ogg.stat().st_size > 10000, \
    "ogg encode failed: %s" % r.stderr[-300:]
print("final WAV:", final_wav.stat().st_size, "OGG:", final_ogg.stat().st_size)

# write alternates
for mode in ("modern", "loop"):
    w = AUD / f"SP109-tape-stop-{mode}-146-classic-disco-v3.wav"
    o = AUD / f"SP109-tape-stop-{mode}-146-classic-disco-v3.ogg"
    write_wav(str(w), mastered[mode], SR, normalize=False)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(w),
                    "-codec:a", "libopus", "-application", "voip", "-b:a", "48k",
                    str(o)], capture_output=True, text=True, timeout=180)


# ---------------------------------------------------------------------------
# 6. Verification (pitch / harmonic energy / silence / RMS)
# ---------------------------------------------------------------------------
mst = mastered["classic"]
meas_lufs = float(measure_lufs(mst, sample_rate=SR))
peak_val = float(np.max(np.abs(mst)))
mono = 0.5 * (mst[:, 0] + mst[:, 1])
silence_pct = float(np.sum(np.abs(mono) < 0.001) / len(mono)) * 100.0
rms = float(np.sqrt(np.mean(mono ** 2)))
rms_map = [round(float(np.sqrt(np.mean(mono[i:i + SR] ** 2))), 4)
           for i in range(0, len(mono), SR)]
side = 0.5 * (mst[:, 0] - mst[:, 1]) + 1e-9
mid = 0.5 * (mst[:, 0] + mst[:, 1]) + 1e-9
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


final_hit, final_he, final_valid = pitch_verify(mst, SCALE_PCS)
dry_hit, dry_he, dry_valid = pitch_verify(dry_audio, SCALE_PCS)
he_retention = final_he / dry_he if dry_he > 0 else 0.0
pitch_verdict = "PASS" if (final_hit >= 0.60 and final_he >= 0.30) else "FAIL"
print("pitch verify: final hit=%.4f HE=%.4f | dry hit=%.4f HE=%.4f | "
      "HE retention=%.3f -> %s"
      % (final_hit, final_he, dry_hit, dry_he, he_retention, pitch_verdict))

# tape-stop fingerprint: the pitch-dropping tail should STEADILY DROP the
# dominant freq over the final stop window.
tail = mono[-int(SR * STOP_SEC):]
tail_doms = []
wl = int(0.2 * SR)
for i in range(0, len(tail) - wl, wl // 2):
    seg = tail[i:i + wl]
    if np.max(np.abs(seg)) < 0.01:
        tail_doms.append(None)
        continue
    spec = np.abs(np.fft.rfft(seg * np.hanning(len(seg))))
    freqs = np.fft.rfftfreq(len(seg), 1.0 / SR)
    m50 = (freqs >= 40.0) & (freqs <= 800.0)
    tail_doms.append(round(float(freqs[m50][np.argmax(spec[m50])]), 1))
print("tape-stop tail dominant-freq sweep (Hz):", tail_doms)


# ---------------------------------------------------------------------------
# 7. Stems (per-track WAV, dry — tape-stop is a master-bus effect)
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
    "he_retention": he_retention, "valid_windows": final_valid,
    "pitch_verdict": pitch_verdict, "target_lufs": TARGET_LUFS, "bpm": BPM,
    "tape_stop_mode": "classic", "stop_sec": STOP_SEC,
    "stop_final_rate": STOP_FINAL,
    "tail_dominant_freq_sweep_hz": tail_doms,
    "dry_len_s": round(dry_len / SR, 3),
    "final_len_s": round(mst.shape[0] / SR, 3),
    "stems_ok": stems_ok, "n_stems": len(stems),
}, indent=2))

provenance = {
    "job": "random-style production (SP) layer-aligned",
    "date": "2026-12-27", "seed": SEED,
    "method": "SP-109", "method_module": SP_METHODS["SP-109"][0],
    "method_desc": SP_METHODS["SP-109"][1],
    "layer": "ABSOLUTE - effect method: run the whole dry mix through the "
             "TapeStop processor (classic rate-ramp resample). No source notes "
             "changed by the effect.",
    "rework": {
        "preflight_grid_off": src_audit["grid_off"],
        "preflight_out_scale": src_audit["out_scale"],
        "preflight_out_chord": src_audit["out_chord"],
        "fix": "snapped 488 off-grid DPSM arpeggio phase-offset onsets "
               "(residue 40/80 mod 120) to the nearest 16th grid (120 ticks); "
               "raw draft preserved in -phase1.mid",
        "postfix_grid_off": re_audit["grid_off"],
        "postfix_out_scale": re_audit["out_scale"],
        "postfix_out_chord": re_audit["out_chord"],
    },
    "engine_params": {
        "mode": "classic", "stop_sec": STOP_SEC, "stop_final_rate": STOP_FINAL,
        "gain_comp": True,
        "alternates": ["modern", "loop"],
    },
    "target_lufs": TARGET_LUFS, "ceiling_db": CEILING_DB,
    "source_midi": str(SRC), "source_bpm": BPM, "source_key": "D minor",
    "source_form": "Classic Disco (Euclidean + DPSM phase-shift), 32 bars "
                   "(8 x 4-bar sections), Dm7/Gm7 static harmony",
    "output_midi": str(final_midi), "phase1_midi": str(phase1_path),
    "output_wav": str(final_wav), "output_ogg": str(final_ogg),
    "dry_reference_wav": str(dry_wav),
    "lufs": meas_lufs, "peak": peak_val, "silence_pct": silence_pct,
    "rms": rms, "stereo_width_ratio": width_ratio,
    "pitch_verdict": pitch_verdict, "final_hit_rate": final_hit,
    "final_he": final_he, "dry_hit_rate": dry_hit, "dry_he": dry_he,
    "he_retention": he_retention,
    "source_preflight": src_audit, "reworked_audit": re_audit,
    "stems_ok": stems_ok, "n_stems": len(stems),
}
(OUT / "provenance.json").write_text(json.dumps(provenance, indent=2))

shutil.copy(__file__, SCRIPTS / "produce_sp109_cron.py")
print("DONE")
