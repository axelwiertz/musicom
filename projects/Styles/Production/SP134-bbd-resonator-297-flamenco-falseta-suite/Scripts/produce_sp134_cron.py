# -*- coding: utf-8 -*-
"""SP-134 BBD Resonator Voice production pass (absolute layer) on
297-flamenco-falseta-suite.

Job   : random-style production (SP) layer-aligned, 2026-12-17, seed 20261217.
Method: SP-134 -> sound.synthesis.bbd_resonator (BBDResonatorVoice, Morphor
        ECHON 6-style).  ABSOLUTE layer: every voice re-synthesised through a
        tuned clocked bucket-brigade resonator line (stages*f0 clock,
        per-stage charge-transfer lowpass, ZOH grain, seeded clock jitter,
        pre-emphasis, impulse/click exciter).  No SoundFont timbres survive.

Source: Styles/Flamenco/297-flamenco-falseta-suite (A major, 130 BPM, 32 bars,
        5 voices) -> grid-locked -perfect.mid (preflight 0/0/0, zero-drift).

Pipeline: 3-rule preflight (clean) -> dry FluidSynth reference (FX off)
          -> per-voice BBD resonator synthesis -> pan -> stereo bus
          -> master() (-14 LUFS, -1 dBTP) -> WAV + Opus OGG
          -> pitch (autocorrelation f0 tuning + unpitched-frame rate)
          / silence / RMS verification -> provenance + REPORT.

KEY FIX vs first pass: the module's pre-emphasis normalisation (loops input
divided by 1+2k, k = pre_emphasis) collapses the loop gain, truncating the
ring to ~90 ms regardless of decay.  pre_emphasis=0.0 restores decay control
(0.85..0.97 -> 0.3..1.5 s ring) so sustained notes actually sustain.
"""
import json
import math
import shutil
import subprocess
import time
from collections import deque
from pathlib import Path

import numpy as np
import mido

from sound.synthesis.bbd_resonator import BBDResonatorVoice, estimate_f0, midi_to_freq
from sound.render.fluidsynth import discover_soundfont
from sound.render.pipeline import RenderPipeline
from sound.effects.mastering import master, target_for_style, measure_lufs
from sound.utils.io import read_wav, write_wav

SEED = 20261217
DATE = "2026-12-17"
STYLE = "flamenco"
BPM = 130.0
TPB = 480
BAR_TICKS = 1920
N_BARS = 32
GRID = 120                      # 16th
SR = 44100
TARGET_LUFS = float(target_for_style(STYLE))
CEILING_DB = -1.0
PRE_EMPHASIS = 0.0              # collapsed loop gain fix (see docstring)

KEY_PCS = {1, 2, 4, 6, 8, 9, 11}   # A major
KEY_ROOT = 57                       # A3

DEGREES = ["I", "I", "I", "V",
           "I", "vi", "IV", "V",
           "V", "V", "V", "I",
           "vi", "vi", "IV", "V",
           "IV", "IV", "ii", "V",
           "I", "V", "vi", "IV",
           "V", "I", "IV", "V",
           "I", "I", "V", "I"]

DEG_OFFSETS = {
    "I": 0, "ii": 2, "iii": 4, "IV": 5, "V": 7, "vi": 9, "vii": 11,
}


def build_chord_pcs(deg):
    d = DEG_OFFSETS.get(deg, 0)
    if deg in ("ii", "iii", "vi"):
        ivs = [0, 3, 7]
    elif deg == "vii":
        ivs = [0, 3, 6]
    else:
        ivs = [0, 4, 7]
    return {(KEY_ROOT + d + iv) % 12 for iv in ivs}


SRC = Path("/opt/data/repos/musicom/projects/Styles/Flamenco/"
           "297-flamenco-falseta-suite/MIDI/297-flamenco-falseta-suite-perfect.mid")
SRC_HUM = Path("/opt/data/repos/musicom/projects/Styles/Flamenco/"
               "297-flamenco-falseta-suite/MIDI/297-flamenco-falseta-suite-humanized.mid")
SRC_P1 = Path("/opt/data/repos/musicom/projects/Styles/Flamenco/"
              "297-flamenco-falseta-suite/MIDI/297-flamenco-falseta-suite-phase1.mid")

OUT = Path("/opt/data/repos/musicom/projects/Styles/Production/"
           "SP134-bbd-resonator-297-flamenco-falseta-suite")
AUD = OUT / "Audio"
STEMS_DRY = AUD / "stems_dry"
MIDIDIR = OUT / "MIDI"
ANALYSIS = OUT / "Analysis"
SCRIPTS = OUT / "Scripts"
for d in (AUD, STEMS_DRY, MIDIDIR, ANALYSIS, SCRIPTS):
    d.mkdir(parents=True, exist_ok=True)

SF = discover_soundfont()
FLUID = "/opt/data/micromamba/envs/musicom/bin/fluidsynth"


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
                    if m.note % 12 not in build_chord_pcs(DEGREES[bar]):
                        out_chord += 1
        lens.append(ln)
    return {"n_tracks": len(tracks), "pitched": pitched, "off_grid": off_grid,
            "out_scale": out_scale, "out_chord": out_chord,
            "zero_drift": len(set(lens)) == 1, "track_lens": sorted(set(lens))}


def extract_notes(path):
    """Per-track notes with FIFO same-pitch pairing (handles overlapping runs).

    Returns list of {track, channel, program, notes:[{pitch,velocity,start,end}]}.
    """
    mf = mido.MidiFile(str(path))
    spt = 60.0 / BPM / TPB
    per_track = []
    for i, tr in enumerate(mf.tracks):
        prog = channel = None
        pending = {}               # pitch -> deque of (start_tick, velocity)
        notes = []
        abs_t = 0.0
        for m in tr:
            abs_t += m.time
            if m.type == "program_change":
                prog, channel = m.program, m.channel
            elif m.type == "note_on" and m.velocity > 0:
                pending.setdefault(m.note, deque()).append((abs_t, m.velocity))
            elif m.type == "note_off" or (m.type == "note_on" and m.velocity == 0):
                q = pending.get(m.note)
                if q:
                    st, vel = q.popleft()
                    notes.append({
                        "pitch": m.note, "velocity": vel,
                        "start": st * spt, "end": abs_t * spt,
                    })
        if notes:
            per_track.append({"track": i, "channel": channel if channel is not None else -1,
                              "program": prog, "notes": notes})
    return per_track


# (program, name, decay, tone, excite, gain, pan)
VOICE_PROFILES = [
    (73, "Flute",  0.90, 0.72, "impulse", 1.00, -0.25),
    (25, "Guitar", 0.85, 0.55, "impulse", 0.85, +0.25),
    (43, "Bass",   0.90, 0.40, "impulse", 0.95,  0.00),
    (40, "Violin", 0.97, 0.75, "impulse", 0.90, +0.35),
    (-1, "Drums",  0.20, 0.60, "click",   0.70,  0.00),   # channel 9
]


def main():
    print("=== PREFLIGHT ===")
    p = audit_midi(SRC)
    print("perfect:", p)
    assert p["off_grid"] == 0 and p["out_scale"] == 0 and p["out_chord"] == 0 \
        and p["zero_drift"], "perfect source NOT clean"
    h = audit_midi(SRC_HUM, grid=False)
    print("humanized (scale/chord only):", h)

    shutil.copy2(str(SRC), str(MIDIDIR / SRC.name))
    shutil.copy2(str(SRC_HUM), str(MIDIDIR / SRC_HUM.name))
    shutil.copy2(str(SRC_P1), str(MIDIDIR / SRC_P1.name))

    # ---- dry reference mix + stems --------------------------------------
    dry_full = OUT / "dry_full_mix_sp001_reference.wav"
    cmd_dry = [FLUID, "-ni", "-g", "1.2", "-R", "no", "-C", "no",
               "-F", str(dry_full), SF, str(SRC)]
    r = subprocess.run(cmd_dry, capture_output=True, text=True, timeout=600)
    assert r.returncode == 0 and dry_full.exists() and dry_full.stat().st_size > 1000, \
        "dry render failed: " + r.stderr[-500:]
    print("dry ref:", dry_full.stat().st_size, "bytes")
    pipeline = RenderPipeline(soundfont_path=SF, fluidsynth_bin=FLUID, sample_rate=SR)
    stems_raw = pipeline.render_stems(str(SRC), str(STEMS_DRY), format="wav")
    print("dry stems:", len(stems_raw), list(stems_raw.keys()))

    # ---- extract notes ----------------------------------------------------
    tracks = extract_notes(SRC)
    total_dur = 0.0
    n_notes = 0
    for t in tracks:
        for n in t["notes"]:
            total_dur = max(total_dur, n["end"])
            n_notes += 1
    print("total duration:", round(total_dur, 3), "s |", len(tracks),
          "note tracks |", n_notes, "resolved notes")

    # ---- render per voice via BBD resonator ------------------------------
    mix_l = np.zeros(int(round(total_dur * SR)), dtype=np.float32)
    mix_r = np.zeros_like(mix_l)
    voice_summary = []
    per_voice_stats = {}
    all_pitches = set()

    for prog, name, decay, tone, excite, gain, pan in VOICE_PROFILES:
        if prog == -1:
            trk = next((t for t in tracks if t["channel"] == 9), None)
        else:
            trk = next((t for t in tracks if t["program"] == prog), None)
        if trk is None or not trk["notes"]:
            print(f"  [skip] {name}: no notes")
            continue
        v = BBDResonatorVoice(sample_rate=SR, seed=SEED * 101 + trk["track"],
                              pre_emphasis=PRE_EMPHASIS)
        stem = np.zeros(int(round(total_dur * SR)), dtype=np.float32)
        t0 = time.time()
        for n in trk["notes"]:
            all_pitches.add(n["pitch"])
            s = int(round(n["start"] * SR))
            e = max(int(round(n["end"] * SR)), s + 1)
            note = v.render_note(n["pitch"], (e - s) / SR, decay=decay,
                                 tone=tone, excite=excite, vel=n["velocity"])
            note = note.astype(np.float32) * gain
            end = min(e, len(stem))
            stem[s:end] += note[:end - s]
        dt = time.time() - t0
        pl = math.sqrt(0.5 * (1.0 - pan))
        pr = math.sqrt(0.5 * (1.0 + pan))
        mix_l += stem * pl
        mix_r += stem * pr
        per_voice_stats[name] = {
            "n_notes": len(trk["notes"]),
            "peak": float(np.max(np.abs(stem))),
            "rms": float(np.sqrt(np.mean(stem ** 2))),
            "render_s": round(dt, 2),
        }
        voice_summary.append((name, len(trk["notes"]), round(dt, 2)))
        print(f"  {name}: {len(trk['notes'])} notes, {dt:.1f}s render, "
              f"peak {per_voice_stats[name]['peak']:.4f}, "
              f"rms {per_voice_stats[name]['rms']:.4f}")

    # ---- stereo bus ------------------------------------------------------
    bus = np.stack([mix_l, mix_r], axis=1).astype(np.float32)   # (N,2)
    peak = float(np.max(np.abs(bus)))
    if peak > 0:
        bus = bus * (0.89 / peak)
    print("bus peak after 0.89 norm:", float(np.max(np.abs(bus))))

    # ---- master -----------------------------------------------------------
    print(f"mastering (target {TARGET_LUFS} LUFS, ceiling {CEILING_DB} dBTP)...")
    t0 = time.time()
    mastered, rep = master(bus, target_lufs=TARGET_LUFS, ceiling_db=CEILING_DB,
                           sample_rate=SR)
    print("master done %.1f s | LUFS %.2f, true peak %.2f dBTP"
          % (time.time() - t0, float(rep.get("integrated_lufs", 0)),
             float(rep.get("true_peak_db", 0))))

    final_wav = OUT / "SP134-bbd-resonator-297-flamenco-falseta-suite.wav"
    final_ogg = OUT / "SP134-bbd-resonator-297-flamenco-falseta-suite.ogg"
    write_wav(str(final_wav), mastered, SR, normalize=False)
    r = subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(final_wav),
                        "-codec:a", "libopus", "-application", "voip", "-b:a", "48k",
                        str(final_ogg)], capture_output=True, text=True, timeout=180)
    assert r.returncode == 0 and final_ogg.stat().st_size > 10000, \
        "ogg encode failed: " + r.stderr[-300:]
    print("final WAV", final_wav.stat().st_size, "B, OGG", final_ogg.stat().st_size, "B")

    # ---- verification -----------------------------------------------------
    mastered_cm = mastered.T.astype(np.float32)      # (2,N)
    measured_lufs = float(measure_lufs(mastered, sample_rate=SR))
    peak_val = float(np.max(np.abs(mastered)))
    mono_mix = 0.5 * (mastered_cm[0] + mastered_cm[1])
    silence_pct = float(np.sum(np.abs(mono_mix) < 0.001) / len(mono_mix)) * 100.0
    rms = float(np.sqrt(np.mean(mono_mix ** 2)))
    rms_map = [round(float(np.sqrt(np.mean(mono_mix[i:i + SR] ** 2))), 4)
               for i in range(0, len(mono_mix), SR)]

    # (a) tuning check: isolated render of every distinct pitch
    tune_errs = []
    tv = BBDResonatorVoice(sample_rate=SR, seed=4321, pre_emphasis=PRE_EMPHASIS)
    for pch in sorted(all_pitches):
        x = tv.render_note(pch, 0.6, decay=0.9, tone=0.6, excite="impulse", vel=100)
        seg = x[int(0.05 * SR):]
        f0 = estimate_f0(seg, SR)
        if f0 > 0:
            tune_errs.append(1200.0 * math.log2(f0 / midi_to_freq(pch)))
    median_err = float(np.median(tune_errs)) if tune_errs else float("nan")
    max_err = float(np.max(np.abs(tune_errs))) if tune_errs else float("nan")
    n_tuned = len(tune_errs)

    # (b) autocorrelation unpitched-frame rate on the full mix (noise test)
    wl = int(0.5 * SR)
    nw = len(mono_mix) // wl
    frames = active = 0
    for w in range(nw):
        seg = mono_mix[w * wl:(w + 1) * wl]
        if np.max(np.abs(seg)) < 0.01:
            continue
        active += 1
        f0 = estimate_f0(seg, SR)
        if 40.0 <= f0 <= 2000.0:
            frames += 1
    pitched_rate = frames / max(1, active)
    unpitched_pct = (1.0 - pitched_rate) * 100.0

    # (c) FFT dominant-peak hit-rate + harmonic energy (observations)
    def fft_stats(mono_):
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
            if abs(midi_val - rnd) < 0.45 and (rnd % 12 in KEY_PCS):
                hits += 1
        return (hits / max(1, valid), (float(np.mean(he_list)) if he_list else 0.0),
                valid)

    hit_rate, mean_he, valid = fft_stats(mono_mix)

    # verdict: resonator is near-pure -> primary gate is tuning + unpitched rate
    pitch_verdict = "PASS" if (n_tuned >= 8 and abs(median_err) < 30.0
                               and unpitched_pct < 30.0) else "FAIL"

    print("LUFS=%.2f peak=%.4f silence=%.2f%% rms=%.4f" %
          (measured_lufs, peak_val, silence_pct, rms))
    print("tuning: %d pitches, median %.1f cents, max %.1f cents" %
          (n_tuned, median_err, max_err))
    print("autocorr: active %d, pitched-rate %.3f, unpitched %.1f%%" %
          (active, pitched_rate, unpitched_pct))
    print("FFT hit=%.4f HE=%.4f (valid %d) -> %s" %
          (hit_rate, mean_he, valid, pitch_verdict))

    # ---- records ----------------------------------------------------------
    (ANALYSIS / "render_stats.json").write_text(json.dumps({
        "lufs": measured_lufs, "peak": peak_val, "silence_pct": silence_pct,
        "rms": rms, "rms_per_sec": rms_map,
        "tuning_n": n_tuned, "tuning_median_cents": median_err,
        "tuning_max_cents": max_err, "autocorr_pitched_rate": pitched_rate,
        "unpitched_pct": unpitched_pct,
        "fft_hit_rate": hit_rate, "mean_harmonic_energy": mean_he,
        "valid_windows": valid, "pitch_verdict": pitch_verdict,
        "preflight_perfect": p, "preflight_humanized": h,
        "n_stems": len(stems_raw), "target_lufs": TARGET_LUFS,
        "ceiling_db": CEILING_DB, "pre_emphasis": PRE_EMPHASIS,
        "per_voice": per_voice_stats, "voice_summary": voice_summary,
    }, indent=2))

    provenance = {
        "job": "random-style production (SP) layer-aligned",
        "date": DATE, "seed": SEED,
        "method": "SP-134", "method_module": "sound.synthesis.bbd_resonator",
        "method_desc": "BBD Resonator Voice (Morphor ECHON 6-style)",
        "layer": "ABSOLUTE - every voice re-synthesised through a tuned clocked BBD resonator line",
        "params": {
            "sample_rate": SR, "bpm": BPM, "stages": 1024, "clock_target": 96000,
            "stage_alpha": 0.16, "clock_jitter": 0.008, "pre_emphasis": PRE_EMPHASIS,
            "note_on_pre_emphasis_fix": "pre_emphasis=0.0 (module normalises loop "
                                        "input by 1+2k, collapsing ring to ~90ms)",
            "voices": [
                {"program": pr, "name": nm, "decay": dy, "tone": tn, "excite": ex,
                 "gain": gn, "pan": pn}
                for (pr, nm, dy, tn, ex, gn, pn) in VOICE_PROFILES
            ],
            "target_lufs": TARGET_LUFS, "ceiling_db": CEILING_DB,
        },
        "source_midi": str(SRC), "humanized_midi": str(SRC_HUM),
        "phase1_midi": str(SRC_P1),
        "source_key": "A major", "source_pitch_classes": sorted(KEY_PCS),
        "source_bpm": BPM, "ppqn": TPB, "bars": N_BARS,
        "source_voices": ["Flute (73)", "Guitar (25)", "Bass (43)",
                          "Violin (40)", "Drums (ch9)"],
        "source_form": "Intro|Falseta I|Letra I|Falseta II|Letra II|Falseta III|Cierre (32 bars)",
        "output_wav": str(final_wav), "output_ogg": str(final_ogg),
        "dry_reference_wav": str(dry_full), "stems_dry": sorted(stems_raw.values()),
        "lufs": measured_lufs, "peak": peak_val, "silence_pct": silence_pct,
        "rms": rms, "pitch_verdict": pitch_verdict,
        "tuning_median_cents": median_err, "tuning_max_cents": max_err,
        "unpitched_pct": unpitched_pct, "fft_hit_rate": hit_rate,
        "he_mean": mean_he, "per_voice": per_voice_stats, "preflight": p,
    }
    (OUT / "provenance.json").write_text(json.dumps(provenance, indent=2))

    print("DONE. verdict: pitch=%s silence=%.2f%% | %s" %
          (pitch_verdict, silence_pct, final_ogg))
    return pitch_verdict, silence_pct, hit_rate, mean_he, median_err


if __name__ == "__main__":
    main()
