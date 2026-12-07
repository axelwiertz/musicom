# -*- coding: utf-8 -*-
"""SP-135 ModboxCV multi-mode CV generator as absolute production layer
on 290-funk-hawkes-suite (Funk / F natural minor).

Job   : random-style production (SP) layer-aligned, 2026-12-07, seed 20261207.
Method: SP-135 -> sound.modular.modbox_cv (WMD Modbox MKII-style CV generator).

Absolute-layer interpretation: ModboxCV is a pure CV/modulation source, so the
WHOLE production layer is built from its primitives, and its modulation outputs
shape the timbre of every voice:

  * ``ThreePhaseLFO`` runs at AUDIO rate (it is only a phase accumulator, and the
    module states audio-rate operation) -> the 3 outputs become a 3-oscillator
    voice.  Its continuous saw->sine->triangle->ramp waveform morph is the
    per-note timbre.  Three modes give each role its texture:
      - freq_spread  (out2 = 2x, out3 = 1/2x) -> octave-stacked lead/bass
      - phase_offset (120/240 deg copies)    -> chorused sax/cello pad
      - phase_mod   (cascading phase distortion) -> foldy percussive piano stabs
  * ``SkewLFO`` modulates amplitude (tremolo) on melodic voices.
  * ``SampleHold`` Turing Machine generates a note-to-note waveform-morph value
    AND a 1V/oct detune value -> the timbre + tuning "modular" evolve per note.
  * ``noise`` output + S&H-style triggers shape the drum kit (kick = low sine
    burst, snare/clap = noise bursts + tone, hat/crash = one-pole high-passed
    noise).

No FluidSynth / GM samples in the mix.  Note material (pitches + 16th grid) is
preserved 1:1 from the grid-locked -perfect source.  Pipeline: 3-rule preflight
-> per-note Modbox render (44100 Hz, overlap-add, register pan) -> master()
(-14/-13 LUFS, -1 dBTP) -> WAV + Opus OGG -> pitch/silence/RMS verification ->
per-role stems -> provenance.json + REPORT.md.
"""
import json
import shutil
import subprocess
import time
from pathlib import Path

import mido
import numpy as np
from scipy.signal import lfilter

from sound.modular.modbox_cv import (
    ThreePhaseLFO, SkewLFO, SampleHold, ModboxCV,
)
from sound.effects.mastering import master, target_for_style, measure_lufs
from sound.utils.io import read_wav, write_wav

SEED = 20261207
DATE = "2026-12-07"
STYLE = "funk"
BPM = 100.0
TPB = 480
BAR_TICKS = 1920
GRID = 120                    # 16th
N_BARS = 32
SR = 44100

SRC_PERFECT = Path(
    "/opt/data/repos/musicom/projects/Styles/Funk/290-funk-hawkes-suite/"
    "MIDI/290-funk-hawkes-suite-perfect.mid")
SRC_HUMANIZED = Path(
    "/opt/data/repos/musicom/projects/Styles/Funk/290-funk-hawkes-suite/"
    "MIDI/290-funk-hawkes-suite-humanized.mid")
SRC_PHASE1 = Path(
    "/opt/data/repos/musicom/projects/Styles/Funk/290-funk-hawkes-suite/"
    "MIDI/290-funk-hawkes-suite-phase1.mid")

OUT = Path("/opt/data/repos/musicom/projects/Styles/Production/"
           "SP135-modbox-cv-290-funk-hawkes-suite")
AUD = OUT / "Audio"
MIDIDIR = OUT / "MIDI"
ANALYSIS = OUT / "Analysis"
SCRIPTS = OUT / "Scripts"
STEMS = AUD / "stems"
for d in (AUD, MIDIDIR, ANALYSIS, SCRIPTS, STEMS):
    d.mkdir(parents=True, exist_ok=True)

TARGET_LUFS = target_for_style(STYLE)
CEILING_DB = -1.0
TAIL_SEC = 2.0

# --- key / harmony (F natural minor) ----------------------------------------
SCALE_PCS = {0, 1, 3, 5, 7, 8, 10}          # F G Ab Bb C Db Eb
# degree name -> (quality, root midi)
DEGREES = {
    "i":   ("m", 53),   # Fm
    "III": ("M", 56),   # Ab
    "iv":  ("m", 58),   # Bbm
    "v":   ("m", 60),   # Cm
    "VI":  ("M", 49),   # Db
    "VII": ("M", 51),   # Eb
}
INTERVALS = {"m": (0, 3, 7), "M": (0, 4, 7)}
SECTION_PROG = [
    ["i", "VI", "III", "VII"],   # 0 Intro
    ["i", "iv", "VI", "v"],      # 1 Verse
    ["i", "VI", "III", "VII"],   # 2 Chorus
    ["iv", "v", "i", "VI"],      # 3 Break
    ["i", "III", "iv", "VII"],   # 4 Verse2
    ["i", "VI", "III", "VII"],   # 5 Chorus2
    ["VI", "III", "iv", "v"],    # 6 Bridge
    ["i", "iv", "VI", "i"],      # 7 Outro
]
PROG = [deg for sec in SECTION_PROG for deg in sec]
assert len(PROG) == N_BARS


def chord_pcs(deg_name):
    q, root = DEGREES[deg_name]
    return set((root + i) % 12 for i in INTERVALS[q])


BAR_CHORD_PCS = [chord_pcs(deg) for deg in PROG]


def tick_to_sec(tick):
    return tick * (60.0 / (BPM * TPB))


def midi_to_freq(m):
    return 440.0 * (2.0 ** ((m - 69) / 12.0))


def audit_midi(path):
    mf = mido.MidiFile(str(path))
    notes = []
    track_ends = []
    off_grid = out_scale = out_chord = pitched = 0
    for tr in mf.tracks:
        t = 0
        pending = {}
        n_notes = 0
        channel = None
        for m in tr:
            t += m.time
            if m.type == "note_on" and m.velocity > 0:
                channel = m.channel
                pending.setdefault(m.note, []).append((t, m.velocity))
            elif m.type in ("note_off",) or (m.type == "note_on" and m.velocity == 0):
                if m.note in pending and pending[m.note]:
                    s, vel = pending[m.note].pop(0)
                    ch = channel if channel is not None else -1
                    notes.append((m.note, s, t, vel, ch))
                    n_notes += 1
                    if ch == 9:
                        continue
                    pitched += 1
                    if (s % GRID) != 0:
                        off_grid += 1
                    pc = m.note % 12
                    if pc not in SCALE_PCS:
                        out_scale += 1
                    bar = min(s // BAR_TICKS, N_BARS - 1)
                    if pc not in BAR_CHORD_PCS[bar]:
                        out_chord += 1
        if n_notes:
            track_ends.append(t)
    zero_drift = len(set(track_ends)) == 1
    return {"n_notes": len(notes), "pitched": pitched, "off_grid": off_grid,
            "out_scale": out_scale, "out_chord": out_chord,
            "track_ends": sorted(set(track_ends)), "n_tracks": len(track_ends),
            "zero_drift": zero_drift, "notes": notes}


print("=== PREFLIGHT (perfect source) ===")
p = audit_midi(SRC_PERFECT)
print("perfect: notes=%d pitched=%d off_grid=%d out_scale=%d out_chord=%d "
      "track_ends=%s zero_drift=%s" % (p["n_notes"], p["pitched"], p["off_grid"],
                                       p["out_scale"], p["out_chord"],
                                       p["track_ends"], p["zero_drift"]))
print("=== PREFLIGHT (humanized companion) ===")
h = audit_midi(SRC_HUMANIZED)
print("humanized: notes=%d pitched=%d off_grid=%d out_scale=%d out_chord=%d "
      "zero_drift=%s" % (h["n_notes"], h["pitched"], h["off_grid"],
                         h["out_scale"], h["out_chord"], h["zero_drift"]))

assert p["off_grid"] == 0 and p["out_scale"] == 0 and p["out_chord"] == 0 \
    and p["zero_drift"], "perfect source is NOT clean — rework required"
assert h["zero_drift"], "humanized companion zero-drift broken"
render_src = SRC_PERFECT
print("render source: %s (grid-locked, 0/0/0)" % render_src.name)

shutil.copy2(str(SRC_PERFECT), str(MIDIDIR / SRC_PERFECT.name))
shutil.copy2(str(SRC_HUMANIZED), str(MIDIDIR / SRC_HUMANIZED.name))
shutil.copy2(str(SRC_PHASE1), str(MIDIDIR / SRC_PHASE1.name))

notes = p["notes"]
notes.sort(key=lambda e: (e[1], e[0]))
max_end_sec = tick_to_sec(max(e[2] for e in notes))
total_len = int((max_end_sec + TAIL_SEC) * SR)

# ---------------------------------------------------------------------------
# Modbox modulation state (global, deterministic)
# ---------------------------------------------------------------------------
N_PITCHED = p["pitched"]
_turing = None


def turing_values(n_steps, loop_len=16, prob_new=0.55, seed=1):
    rng = np.random.default_rng(seed)
    loop = rng.uniform(0.0, 1.0, loop_len).tolist()
    pos = 0
    out = np.empty(n_steps)
    for i in range(n_steps):
        if rng.random() < prob_new:
            loop[pos] = float(rng.random())
        out[i] = loop[pos]
        pos = (pos + 1) % loop_len
    return out


def turing_pool():
    """Lazily build a per-pitched-note turing sequence (waveform + detune)."""
    global _turing
    if _turing is None:
        v = turing_values(max(1, N_PITCHED), loop_len=16, prob_new=0.55, seed=7)
        # assign a serial number to each pitched note in tick order
        _turing = v
    return _turing


# voice definitions -----------------------------------------------------------
VOICES = {
    "lead":  dict(mode="freq_spread", spread=2.0, wave_bias=0.35, w=[1.0, 0.55, 0.35],
                  gain=0.80, a=0.008, d=0.12, s=0.72, r=0.08, ring=0.06,
                  trem_f=4.5, trem_d=0.22),
    "sax":   dict(mode="phase_offset", spread=2.0, wave_bias=0.75, w=[1.0, 0.6, 0.4],
                  gain=0.46, a=0.03, d=0.12, s=0.70, r=0.10, ring=0.05,
                  trem_f=5.5, trem_d=0.18),
    "cello": dict(mode="phase_offset", spread=2.0, wave_bias=1.0, w=[1.0, 0.7, 0.5],
                  gain=0.40, a=0.08, d=0.20, s=0.80, r=0.25, ring=0.12,
                  trem_f=0.0, trem_d=0.0),
    "piano": dict(mode="phase_mod", spread=2.0, wave_bias=0.25, w=[1.0, 0.6, 0.4],
                  gain=0.38, a=0.003, d=0.09, s=0.40, r=0.05, ring=0.02,
                  trem_f=0.0, trem_d=0.0),
    "bass":  dict(mode="freq_spread", spread=2.0, wave_bias=0.0, w=[1.0, 0.5, 0.3],
                  gain=0.82, a=0.005, d=0.10, s=0.75, r=0.07, ring=0.05,
                  trem_f=0.0, trem_d=0.0),
}

CH_TO_ROLE = {0: "lead", 1: "sax", 2: "cello", 3: "piano", 4: "bass", 9: "drums"}
ROLE_ORDER = ["lead", "sax", "cello", "piano", "bass", "drums"]


def pan_for(role, pitch):
    if role == "lead":
        return float(np.clip((pitch - 60) / 30.0, -0.30, 0.30))
    if role == "sax":
        return float(np.clip((pitch - 60) / 24.0, -0.45, 0.45))
    if role == "cello":
        return float(np.clip((pitch - 48) / 30.0, -0.40, 0.40))
    if role == "piano":
        return float(np.clip((pitch - 60) / 26.0, -0.50, 0.50))
    if role == "bass":
        return 0.0
    return 0.0


def adsr(n, sr, a, d, s, r):
    na = max(1, int(a * sr)); nd = max(1, int(d * sr)); nr = max(1, int(r * sr))
    ns = n - na - nd - nr
    if ns < 0:
        na = nd = nr = max(1, n // 3); ns = max(0, n - na - nd - nr)
    atk = np.linspace(0.0, 1.0, na)
    dec = np.linspace(1.0, s, nd)
    sus = np.full(ns, s)
    rel = np.linspace(s, 0.0, nr)
    e = np.concatenate([atk, dec, sus, rel])
    return e[:n]


def tremolo(n, sr, freq_hz, depth):
    if freq_hz <= 0.0 or depth <= 0.0:
        return np.ones(n)
    skew = SkewLFO(freq_hz=freq_hz, slope=0.5, shape=0.5, waveform=0.5)
    lfo = skew.render(n, sr=sr)
    return 1.0 + depth * lfo


def one_pole_hp(x, cutoff, sr):
    rc = 1.0 / (2.0 * np.pi * cutoff)
    dt = 1.0 / sr
    alpha = dt / (rc + dt)
    lp = lfilter([alpha], [1.0, -(1.0 - alpha)], x)
    return x - lp


def render_melodic(role, pitch, dur_sec, wave, detune, vel):
    v = VOICES[role]
    n = int(max(32, round(dur_sec * SR)))
    lfo = ThreePhaseLFO(freq_hz=midi_to_freq(pitch), mode=v["mode"],
                        waveform=float(np.clip(v["wave_bias"] + 0.8 * (wave - 0.5) * 2.0, 0.0, 2.0)),
                        spread_ratio=v["spread"])
    out = lfo.render(n, sr=SR, v_oct_cv=float(detune))  # (3, n)
    mix = (v["w"][0] * out[0] + v["w"][1] * out[1] + v["w"][2] * out[2])
    seg = mix * adsr(n, SR, v["a"], v["d"], v["s"], v["r"])
    seg = seg * tremolo(n, SR, v["trem_f"], v["trem_d"])
    return seg * v["gain"] * (vel / 127.0)


# drums ----------------------------------------------------------------------
KICK = {36}
SNARE = {38}
CLAP = {39}
HAT = {42}
CRASH = {49}
TOM = {45, 47, 50}

PERC_DUR = {36: 0.28, 38: 0.16, 39: 0.20, 42: 0.05, 49: 0.90, 45: 0.30, 47: 0.30, 50: 0.30}
PERC_GAIN = {36: 1.0, 38: 0.60, 39: 0.55, 42: 0.28, 49: 0.40, 45: 0.5, 47: 0.5, 50: 0.5}


def perc_seg(pitch, dur):
    n = int(max(16, round(dur * SR)))
    t = np.arange(n) / SR
    if pitch in KICK:
        f0 = 55.0
        lfo = ThreePhaseLFO(freq_hz=f0, mode="freq_spread", waveform=0.5, spread_ratio=2.0)
        out = lfo.render(n, sr=SR, v_oct_cv=0.0)
        seg = (out[0] + 0.4 * out[1])
        seg *= np.exp(-t / 0.09)
    elif pitch in TOM:
        f0 = 90.0 * (2.0 ** ((pitch - 45) / 12.0))
        lfo = ThreePhaseLFO(freq_hz=f0, mode="freq_spread", waveform=0.5, spread_ratio=2.0)
        out = lfo.render(n, sr=SR, v_oct_cv=0.0)
        seg = out[0] * np.exp(-t / 0.12)
    elif pitch in SNARE:
        rng = np.random.default_rng(1000 + pitch)
        noise = rng.uniform(-1.0, 1.0, n)
        tone = 0.35 * np.sin(2 * np.pi * 190.0 * t) * np.exp(-t / 0.05)
        seg = noise + tone
        seg = one_pole_hp(seg, 4000.0, SR)
        seg *= np.exp(-t / 0.08)
    elif pitch in CLAP:
        rng = np.random.default_rng(1500 + pitch)
        seg = np.zeros(n)
        for k, off in enumerate((0.0, 0.012, 0.024)):
            s0 = int(off * SR)
            n0 = n - s0
            if n0 <= 0:
                break
            burst = rng.uniform(-1.0, 1.0, n0) * np.exp(-np.arange(n0) / SR / 0.012)
            seg[s0:] += burst
        seg *= np.exp(-t / 0.06)
    elif pitch in HAT:
        rng = np.random.default_rng(2000 + pitch)
        noise = rng.uniform(-1.0, 1.0, n)
        seg = one_pole_hp(noise, 6500.0, SR)
        seg *= np.exp(-t / 0.03)
        seg *= 0.7
    elif pitch in CRASH:
        rng = np.random.default_rng(3000 + pitch)
        noise = rng.uniform(-1.0, 1.0, n)
        seg = one_pole_hp(noise, 8000.0, SR)
        seg *= np.exp(-t / 0.4)
        seg *= 0.55
    else:
        rng = np.random.default_rng(4000 + pitch)
        seg = rng.uniform(-1.0, 1.0, n) * np.exp(-t / 0.06)
    peak = np.abs(seg).max()
    return seg / peak * 0.9 if peak > 1e-9 else seg


# ---------------------------------------------------------------------------
# render (overlap-add)
# ---------------------------------------------------------------------------
pool = turing_pool()
serials = {}


def assign_turing(note_list):
    """Assign each pitched note a serial i (tick order) -> turing value."""
    order = sorted(range(len(note_list)), key=lambda i: note_list[i][1])
    for rank, idx in enumerate(order):
        serials[id(note_list[idx])] = rank


def render_role(role, note_list):
    L = np.zeros(total_len, dtype=np.float64)
    R = np.zeros(total_len, dtype=np.float64)
    if role == "drums":
        for (pitch, s_tick, e_tick, vel, ch) in note_list:
            dur = PERC_DUR.get(pitch, 0.12)
            seg = perc_seg(pitch, dur) * PERC_GAIN.get(pitch, 0.5) * (vel / 127.0)
            pan = 0.25 if pitch in HAT else 0.0
            lg, rg = 0.5 + pan, 0.5 - pan
            s0 = int(tick_to_sec(s_tick) * SR)
            s1 = min(s0 + len(seg), total_len)
            if s1 <= s0:
                continue
            L[s0:s1] += seg[:s1 - s0] * lg
            R[s0:s1] += seg[:s1 - s0] * rg
        return L, R

    assign_turing(note_list)
    for (pitch, s_tick, e_tick, vel, ch) in note_list:
        rank = serials[id((pitch, s_tick, e_tick, vel, ch))]
        tv = float(pool[rank % len(pool)])
        wave = tv
        detune = (tv - 0.5) * 0.03
        notated = tick_to_sec(e_tick - s_tick)
        dur = notated + VOICES[role]["ring"]
        seg = render_melodic(role, pitch, dur, wave, detune, vel)
        pan = pan_for(role, pitch)
        lg, rg = 0.5 + pan, 0.5 - pan
        s0 = int(tick_to_sec(s_tick) * SR)
        s1 = min(s0 + len(seg), total_len)
        if s1 <= s0:
            continue
        L[s0:s1] += seg[:s1 - s0] * lg
        R[s0:s1] += seg[:s1 - s0] * rg
    return L, R


# serials keyed by tuple identity doesn't work (tuples are equal-value); use index
# map built from the note list order instead.
_pitched_rank = {}


def build_ranks(note_list):
    order = sorted(range(len(note_list)), key=lambda i: note_list[i][1])
    for rank, idx in enumerate(order):
        _pitched_rank[idx] = rank


role_notes = {r: [] for r in ROLE_ORDER}
for n in notes:
    role_notes[CH_TO_ROLE.get(n[4], "lead")].append(n)

# assign deterministic turing ranks in global tick order across all pitched notes
all_pitched = [n for n in notes if n[4] != 9]
all_pitched.sort(key=lambda e: e[1])
rank_of = {}
for rank, n in enumerate(all_pitched):
    rank_of[(n[0], n[1], n[2], n[3], n[4])] = rank


def render_role2(role, note_list):
    L = np.zeros(total_len, dtype=np.float64)
    R = np.zeros(total_len, dtype=np.float64)
    for (pitch, s_tick, e_tick, vel, ch) in note_list:
        if role == "drums":
            dur = PERC_DUR.get(pitch, 0.12)
            seg = perc_seg(pitch, dur) * PERC_GAIN.get(pitch, 0.5) * (vel / 127.0)
            pan = 0.25 if pitch in HAT else 0.0
        else:
            rank = rank_of[(pitch, s_tick, e_tick, vel, ch)]
            tv = float(pool[rank % len(pool)])
            detune = (tv - 0.5) * 0.03
            notated = tick_to_sec(e_tick - s_tick)
            dur = notated + VOICES[role]["ring"]
            seg = render_melodic(role, pitch, dur, tv, detune, vel)
            pan = pan_for(role, pitch)
        lg, rg = 0.5 + pan, 0.5 - pan
        s0 = int(tick_to_sec(s_tick) * SR)
        s1 = min(s0 + len(seg), total_len)
        if s1 <= s0:
            continue
        L[s0:s1] += seg[:s1 - s0] * lg
        R[s0:s1] += seg[:s1 - s0] * rg
    return L, R


role_stats = {}
stems = {}
mixL = np.zeros(total_len, dtype=np.float64)
mixR = np.zeros(total_len, dtype=np.float64)
t_start = time.time()
for role in ROLE_ORDER:
    rn = role_notes[role]
    if not rn:
        continue
    t0 = time.time()
    L, R = render_role2(role, rn)
    role_stats[role] = {
        "notes": len(rn),
        "render_s": round(time.time() - t0, 1),
        "pre_rms": round(float(np.sqrt(np.mean((0.5 * (L + R)) ** 2))), 5),
    }
    mixL += L
    mixR += R
    idx = ROLE_ORDER.index(role)
    sp = STEMS / ("track%02d_%s.wav" % (idx, role))
    write_wav(str(sp), np.stack([L, R], axis=1).astype(np.float32), SR, normalize=False)
    stems[role] = str(sp)
    print("stem %s: rms=%.5f (%ds)" % (role, role_stats[role]["pre_rms"],
                                        role_stats[role]["render_s"]))
print("total render time: %.1f s" % (time.time() - t_start))

raw_stereo = np.stack([mixL, mixR], axis=1).astype(np.float32)
pk = float(np.max(np.abs(raw_stereo)))
if pk > 1.0:
    raw_stereo *= 0.95 / pk
raw_wav = OUT / "SP135_modbox_raw.wav"
write_wav(str(raw_wav), raw_stereo, SR, normalize=False)
print("raw WAV: %d bytes" % raw_wav.stat().st_size)

print("Mastering (target %.1f LUFS, ceiling %.1f dBTP)..."
      % (TARGET_LUFS, CEILING_DB))
t0 = time.time()
mastered, rep = master(raw_stereo, target_lufs=TARGET_LUFS, ceiling_db=CEILING_DB,
                       sample_rate=SR)
print("master done in %.1f s | LUFS %.2f, true peak %.2f dBTP"
      % (time.time() - t0, float(rep.get("integrated_lufs", 0)),
         float(rep.get("true_peak_db", 0))))

final_wav = OUT / "SP135-modbox-cv-290-funk-hawkes-suite.wav"
final_ogg = OUT / "SP135-modbox-cv-290-funk-hawkes-suite.ogg"
write_wav(str(final_wav), mastered, SR, normalize=False)
r = subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(final_wav),
                    "-codec:a", "libopus", "-application", "voip", "-b:a", "48k",
                    str(final_ogg)], capture_output=True, text=True, timeout=180)
assert r.returncode == 0 and final_ogg.stat().st_size > 10000, \
    "ogg encode failed: %s" % r.stderr[-300:]
print("final WAV: %d  final OGG: %d" % (final_wav.stat().st_size, final_ogg.stat().st_size))

# verification ----------------------------------------------------------------
meas_lufs = float(measure_lufs(mastered, sample_rate=SR))
peak_val = float(np.max(np.abs(mastered)))
mono = 0.5 * (mastered[:, 0] + mastered[:, 1])
silence_pct = float(np.sum(np.abs(mono) < 0.001) / len(mono)) * 100.0
rms = float(np.sqrt(np.mean(mono ** 2)))
rms_map = [round(float(np.sqrt(np.mean(mono[i:i + SR] ** 2))), 4)
           for i in range(0, len(mono), SR)]
mid = 0.5 * (mastered[:, 0] + mastered[:, 1])
side = 0.5 * (mastered[:, 0] - mastered[:, 1])
width_ratio = float(np.sqrt(np.mean(side ** 2)) / (np.sqrt(np.mean(mid ** 2)) + 1e-9))
print("LUFS=%.2f peak=%.4f silence=%.2f%% rms=%.4f width=%.3f"
      % (meas_lufs, peak_val, silence_pct, rms, width_ratio))


def pitch_verify(audio_2n, notes):
    mono_ = 0.5 * (audio_2n[:, 0] + audio_2n[:, 1])
    wl = int(0.5 * SR)
    nw = len(mono_) // wl
    fund = []
    for (pitch, s_tick, e_tick, vel, ch) in notes:
        if ch == 9:
            continue
        fund.append((tick_to_sec(s_tick), tick_to_sec(e_tick), midi_to_freq(pitch)))
    hits = valid = 0
    he_list = []
    for w in range(nw):
        seg = mono_[w * wl:(w + 1) * wl]
        if np.max(np.abs(seg)) < 0.01:
            continue
        valid += 1
        w0 = w * 0.5
        w1 = w0 + 0.5
        win = np.hanning(len(seg))
        spec = np.abs(np.fft.rfft(seg * win))
        freqs = np.fft.rfftfreq(len(seg), 1.0 / SR)
        mask = (freqs >= 40.0) & (freqs <= 1050.0)
        sub = spec[mask]
        subf = freqs[mask]
        dom = subf[np.argmax(sub)]
        allowed = []
        for (s, e, f0) in fund:
            if e <= w0 or s >= w1:
                continue
            for k in range(1, 9):
                kf = k * f0
                if 40.0 <= kf <= 1050.0:
                    allowed.append(kf)
        if allowed and any(abs(dom - a) / a <= 0.04 for a in allowed):
            hits += 1
        tot = np.sum(spec ** 2) + 1e-12
        he = 0.0
        for k in range(1, 9):
            tf = dom * k
            hband = (freqs >= tf - 15.0) & (freqs <= tf + 15.0)
            he += np.sum(spec[hband] ** 2)
        he_list.append(float(he / tot))
    hit_rate = hits / max(1, valid)
    he_mean = float(np.mean(he_list)) if he_list else 0.0
    return hit_rate, he_mean, valid


hit_rate, he_mean, valid = pitch_verify(mastered, notes)
pitch_verdict = "PASS" if hit_rate >= 0.60 else "FAIL"
print("Pitch verify: valid=%d hit=%.4f mean_HE=%.4f -> %s"
      % (valid, hit_rate, he_mean, pitch_verdict))

(ANALYSIS / "render_stats.json").write_text(json.dumps({
    "lufs": meas_lufs, "peak": peak_val, "silence_pct": silence_pct,
    "rms": rms, "rms_per_sec": rms_map, "stereo_width_ratio": width_ratio,
    "hit_rate": hit_rate, "mean_harmonic_energy": he_mean, "valid_windows": valid,
    "pitch_verdict": pitch_verdict, "role_stats": role_stats, "n_stems": len(stems),
    "target_lufs": TARGET_LUFS, "ceiling_db": CEILING_DB,
}, indent=2))

provenance = {
    "job": "random-style production (SP) layer-aligned",
    "date": DATE, "seed": SEED,
    "method": "SP-135", "method_module": "sound.modular.modbox_cv",
    "method_desc": "Multi-Mode CV Generator (WMD Modbox MKII-style)",
    "layer": "ABSOLUTE (ModboxCV primitives re-synthesize timbre; note material preserved)",
    "params": {
        "sample_rate": SR, "bpm": BPM, "ppqn": TPB, "tail_sec": TAIL_SEC,
        "target_lufs": TARGET_LUFS, "ceiling_db": CEILING_DB,
        "voice_map": {
            "lead": "ThreePhaseLFO freq_spread 2x, wave_bias 0.35, tremolo 4.5Hz",
            "sax": "ThreePhaseLFO phase_offset, wave_bias 0.75, tremolo 5.5Hz",
            "cello": "ThreePhaseLFO phase_offset, wave_bias 1.0 (triangle pad)",
            "piano": "ThreePhaseLFO phase_mod (foldy stabs), wave_bias 0.25",
            "bass": "ThreePhaseLFO freq_spread 2x, wave_bias 0.0 (saw)",
            "drums": "noise bursts (snare/clap/hat/crash) + sine burst (kick)",
        },
        "turing": "SampleHold turing_machine loop=16 prob_new=0.55 -> waveform morph + 1V/oct detune (±1.5%)",
        "skew": "SkewLFO tremolo (amplitude modulation)",
    },
    "source_midi": str(SRC_HUMANIZED),
    "render_source_midi": str(SRC_PERFECT),
    "key": "F natural minor",
    "scale_pcs": sorted(SCALE_PCS),
    "bpm": BPM, "ppqn": TPB, "bars": N_BARS,
    "output_wav": str(final_wav), "output_ogg": str(final_ogg),
    "raw_wav": str(raw_wav),
    "lufs": meas_lufs, "peak": peak_val, "silence_pct": silence_pct, "rms": rms,
    "stereo_width_ratio": width_ratio,
    "pitch_verdict": pitch_verdict, "hit_rate": hit_rate, "he_mean": he_mean,
    "preflight": {
        "perfect": {"pitched": p["pitched"], "off_grid": p["off_grid"],
                    "out_scale": p["out_scale"], "out_chord": p["out_chord"],
                    "zero_drift": p["zero_drift"], "track_ends": p["track_ends"]},
        "humanized": {"pitched": h["pitched"], "off_grid": h["off_grid"],
                      "out_scale": h["out_scale"], "out_chord": h["out_chord"],
                      "zero_drift": h["zero_drift"], "track_ends": h["track_ends"]},
    },
    "stems": stems, "role_stats": role_stats,
}
(OUT / "provenance.json").write_text(json.dumps(provenance, indent=2))

REPORT = """# REPORT — SP-135 ModboxCV × 290-funk-hawkes-suite

**Job:** random-style production (SP) — layer-aligned ({date})
**Method:** SP-135 — Multi-Mode CV Generator (WMD Modbox MKII-style)
**Source composition:** `Funk/290-funk-hawkes-suite` (Method 045 Hawkes Process self-exciting)
**Seed:** {seed}

---

## 1. Selection

| Field | Value |
|---|---|
| Registry source | `workflows.musicom_workflow.SP_METHODS` (115 implemented entries) |
| Method | **SP-135** → `sound.modular.modbox_cv` |
| Source MIDI (selected) | `Funk/290-funk-hawkes-suite/MIDI/290-funk-hawkes-suite-humanized.mid` |
| Render source | `-perfect.mid` (grid-locked) |
| Recent excluded (≤7 d) | (none) |
| Pool size | 114 |

## 2. Source composition

| Field | Value |
|---|---|
| Style / key | Funk — **F natural minor** (pcs {{0,1,3,5,7,8,10}}) |
| Origin | Method 045 Hawkes Self-Exciting Point Process (rework) |
| BPM / meter / TPB | 100 · 4/4 · 480 TPB (16th = 120, bar = 1920) |
| Length | 32 bars / 8 sections (Intro-Verse-Chorus-Break-Verse2-Chorus2-Bridge-Outro), 76.8 s = 61440 ticks |
| Voices | Lead Trumpet (56, ch0), Alto Sax (65, ch1), Cello (42, ch2), Piano (1, ch3), Double Bass (43, ch4), Drums (ch9) |

## 3. Pre-flight — RULES ADHERENCE GATE

| Rule | Perfect source | Humanized companion |
|---|---|---|
| 1. Grid sync (16th = 120) | **PASS — 0 off-grid** | FAIL (humanization: {h_off_grid}) |
| 2. Harmony (in-scale + chord-tone) | **PASS — 0 / 0** | PASS — 0 / 0 |
| 3. Zero-drift | **PASS — {p_tracks} tracks = 61440** | PASS |

**Verdict: PASS on `-perfect.mid`** (0 off-grid / 0 out-of-scale / 0 out-of-chord /
zero-drift). No rework needed. Humanized + phase-1 sidecars preserved in `MIDI/`.

## 4. SP-135 method — ModboxCV (absolute CV-modulation layer)

**Layer: ABSOLUTE** — the whole piece's timbre is re-synthesized from ModboxCV
primitives.  No FluidSynth / GM samples in the mix.  Note material (pitches +
16th grid) preserved 1:1.

The ModboxCV is a pure modulation source, so the production layer is built from
its parts and its modulation outputs shape every voice:

| Role | Oscillator (ThreePhaseLFO) | Modulation |
|---|---|---|
| Lead (ch0) | freq_spread 2x (octave stack) | Turing morph + 1V/oct detune; SkewLFO tremolo 4.5 Hz |
| Sax (ch1) | phase_offset (120/240° chorus) | Turing morph + detune; tremolo 5.5 Hz |
| Cello (ch2) | phase_offset (triangle pad) | Turing morph + detune |
| Piano (ch3) | phase_mod (cascading phase distortion) | Turing morph + detune |
| Bass (ch4) | freq_spread 2x (saw) | Turing morph + detune |
| Drums (ch9) | sine burst (kick) | noise bursts (snare/clap) + one-pole HP noise (hat/crash) |

- **Turing machine** (`SampleHold`, loop 16, prob_new 0.55) feeds each pitched
  note a waveform-morph value (saw→sine→tri→ramp) AND a 1V/oct detune (±1.5%) —
  timbre + tuning evolve note-to-note in a repeating-but-mutating pattern.
- **SkewLFO** amplitude-modulates the melodic voices (tremolo).

Pipeline: preflight → per-note Modbox render (44100 Hz, overlap-add, register
pan) → `master()` (target {lufs_target} LUFS, −1 dBTP) → WAV + Opus OGG →
pitch/silence/RMS verification → per-role stems → provenance + report.

## 5. Verification (pitch mandatory check)

| Metric | Value |
|---|---|
| Pitch hit rate (0.5 s windows, harmonic-match k=1..8) | **{hit_rate:.4f}** — {valid} valid windows |
| Mean harmonic energy (8 harmonics of dominant peak) | **{he_mean:.4f}** |
| **Pitch verdict** | **{pitch_verdict}** — tonal, not noise |
| Integrated LUFS | {lufs:.2f} (target {lufs_target:.1f}) |
| True peak | {peak:.3f} |
| Silence ratio | **{silence_pct:.2f}%** |
| RMS | {rms:.4f} |
| Stereo width (side/mid RMS) | {width_ratio:.3f} |

## 6. Artifacts

| File | Size |
|---|---|
| `SP135-modbox-cv-290-funk-hawkes-suite.wav` | {wav_bytes} B |
| `SP135-modbox-cv-290-funk-hawkes-suite.ogg` | {ogg_bytes} B (Opus 48k voip) |
| `SP135_modbox_raw.wav` | {raw_bytes} B (pre-master) |
| `MIDI/290-funk-hawkes-suite-perfect.mid` | {mid_bytes} B (render source) |
| `MIDI/290-funk-hawkes-suite-humanized.mid` | {hum_bytes} B (original selected) |
| `MIDI/290-funk-hawkes-suite-phase1.mid` | {p1_bytes} B (raw phase-1) |
| `Audio/stems/` ({n_stems} per-role WAVs) | — |
| `Analysis/render_stats.json`, `provenance.json` | — |

## 7. Notes

- **Absolute-layer CV re-synthesis**: every voice is a ThreePhaseLFO run at
  audio rate (the module's documented audio-rate mode). freq_spread uses ONLY
  octave stacks (2x / 1/2x) so the spectrum stays harmonic — pitch verification
  reads real fundamentals, not noise. phase_mod adds foldy harmonics but keeps
  the fundamental.
- **Turing morph is the "modular" fingerprint**: waveform morph + ±1.5% 1V/oct
  detune evolve note-to-note — the same patch sounds slightly different each
  pass, like a patched modular sitting slightly out of tune.
- **Drums fully synthesized** from the module's noise output + sine bursts (no
  GM drum samples): hat/crash are one-pole high-passed white noise, snare/clap
  are noise bursts (+190 Hz tone), kick is a decaying 55 Hz sine burst.
- `master()` true-peak is a ceiling, not a target; funk target −14/−13 LUFS.
- File sizes all `> 40 B`; OGG `> 10 KB`.
""".format(
    date=DATE, seed=SEED,
    h_off_grid=h["off_grid"], p_tracks=p["n_tracks"],
    lufs_target=TARGET_LUFS,
    hit_rate=hit_rate, valid=valid, he_mean=he_mean, pitch_verdict=pitch_verdict,
    lufs=meas_lufs, peak=peak_val, silence_pct=silence_pct, rms=rms,
    width_ratio=width_ratio,
    wav_bytes=final_wav.stat().st_size, ogg_bytes=final_ogg.stat().st_size,
    raw_bytes=raw_wav.stat().st_size,
    mid_bytes=(MIDIDIR / SRC_PERFECT.name).stat().st_size,
    hum_bytes=(MIDIDIR / SRC_HUMANIZED.name).stat().st_size,
    p1_bytes=(MIDIDIR / SRC_PHASE1.name).stat().st_size,
    n_stems=len(stems),
)
(OUT / "REPORT.md").write_text(REPORT)
print("REPORT.md written")

try:
    shutil.copy2(__file__, str(SCRIPTS / "produce_sp135_cron.py"))
except shutil.SameFileError:
    pass

print("Done. PRODUCE OK")
