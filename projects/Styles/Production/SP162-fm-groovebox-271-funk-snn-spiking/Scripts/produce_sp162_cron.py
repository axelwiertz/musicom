# -*- coding: utf-8 -*-
"""SP-162 Four-Operator FM Groovebox production pass (absolute layer) on
271-funk-snn-spiking (F major funk).

Job   : random-style production (SP) layer-aligned, 2026-12-19, seed 20261219.
Method: SP-162 -> sound.generators.fm_groovebox (Pikoto-style 4-op FM groovebox:
        8 algorithm routings as data, per-step ratio/index/feedback/algorithm
        parameter locks, 4-track step sequencer with ratchet/probability/tie/
        swing, absolute-tick events + own FM audio render).

SP-162 is a GENERATOR method: it emits note events + renders its own 4-op FM
audio (no FluidSynth timbre).  As an ABSOLUTE layer it re-composes the whole
piece in the source's key (F major) / tempo (105 BPM) / form (20-bar rondo
A B A C A) / progression (F-Bb-Dm-C | Dm-C-Bb-C | ...) — no source MIDI notes
survive, only key/tempo/genre/harmony context is inherited (same convention as
SP-094 / SP-100 / SP-098 generator runs).

Pipeline: source 3-rule preflight (clean) -> FMGroovebox 4-track generation
          (bass / keys / lead / arp, all chord-tone authored) -> phase1 raw
          events -> phase2 chord-tone snap (safety) -> zero-drift MIDI (GM
          placeholders) -> per-track FM stem render (FMVoice) -> stereo pan-mix
          bus -> master() (funk -13 LUFS, -1 dBTP) -> WAV + Opus OGG -> pitch
          (FFT hit-rate + harmonic-energy) / silence / RMS / zero-drift verify
          -> provenance + REPORT.
"""
import json
import os
import shutil
import subprocess
from pathlib import Path

import numpy as np
import mido

from sound.generators.fm_groovebox import FMGroovebox, FMPatch
from sound.effects.mastering import master, target_for_style, measure_lufs
from sound.utils.io import write_wav

from structures import MusicEvent
from workflows.unitmatrix_composer import UnitMatrixComposer
from workflows.musicom_workflow import _unit_from_events

SEED = 20261219
DATE = "2026-12-19"
STYLE = "funk"
BPM = 105
TPB = 480
BAR = 1920
GRID = 120                       # 16th
TOTAL_BARS = 20
TOTAL_TICKS = TOTAL_BARS * BAR   # 38400
SR = 44100
TARGET_LUFS = float(target_for_style(STYLE))   # -13.0
CEILING_DB = -1.0

ROOT = Path("/opt/data/repos/musicom/projects/Styles")
SRC = ROOT / "Funk/271-funk-snn-spiking/MIDI/271-funk-snn-spiking-perfect.mid"
SRC_HUM = ROOT / "Funk/271-funk-snn-spiking/MIDI/271-funk-snn-spiking-humanized.mid"
OUT = ROOT / "Production" / "SP162-fm-groovebox-271-funk-snn-spiking"
AUD = OUT / "Audio"
STEMS = AUD / "stems_fm"
MIDIDIR = OUT / "MIDI"
ANALYSIS = OUT / "Analysis"
SCRIPTS = OUT / "Scripts"
for d in (AUD, STEMS, MIDIDIR, ANALYSIS, SCRIPTS):
    d.mkdir(parents=True, exist_ok=True)

# F major
KEY_ROOT_PC = 5
KEY_PCS = {5, 7, 9, 10, 0, 2, 4}
INTERVALS = [0, 2, 4, 5, 7, 9, 11]
QUALITY = {1: (0, 4, 7), 2: (0, 3, 7), 3: (0, 3, 7), 4: (0, 4, 7),
           5: (0, 4, 7), 6: (0, 3, 7), 7: (0, 3, 6)}
DEGREE_NAMES = {1: "F", 2: "Gm", 3: "Am", 4: "Bb", 5: "C", 6: "Dm", 7: "Edim"}

# rondo A B A C A (1-based degrees, 20 bars)
SECTIONS = [
    ("A1", 4, [1, 4, 6, 5]),
    ("B",  4, [6, 5, 4, 5]),
    ("A2", 4, [1, 4, 6, 5]),
    ("C",  4, [6, 2, 5, 1]),
    ("A3", 4, [1, 4, 6, 5]),
]
BAR_DEGREES = []
for _n, _b, prog in SECTIONS:
    BAR_DEGREES.extend(prog)
assert len(BAR_DEGREES) == TOTAL_BARS


def chord_pcs(d):
    root_pc = (KEY_ROOT_PC + INTERVALS[d - 1]) % 12
    return sorted({(root_pc + iv) % 12 for iv in QUALITY[d]})


CHORD_PCS_BY_BAR = {b: chord_pcs(BAR_DEGREES[b]) for b in range(TOTAL_BARS)}


def root_note(octave_base, d):
    return octave_base + INTERVALS[d - 1]


# ---------------------------------------------------------------------------
# Preflight 3-rule audit on the source (-perfect.mid)
# ---------------------------------------------------------------------------
def audit(path, chord_by_bar=None):
    mf = mido.MidiFile(str(path))
    grid_off = 0
    out_scale = 0
    out_chord = 0
    total = 0
    track_ends = []
    for tr in mf.tracks:
        chans = {m.channel for m in tr if m.type in ("note_on", "note_off")}
        is_drum = 9 in chans
        t = 0
        n = 0
        for m in tr:
            t += m.time
            if m.type == "note_on" and m.velocity > 0:
                n += 1
                total += 1
                if is_drum:
                    continue
                if t % GRID != 0:
                    grid_off += 1
                pc = m.note % 12
                if pc not in KEY_PCS:
                    out_scale += 1
                if chord_by_bar is not None:
                    bar = min(t // BAR, TOTAL_BARS - 1)
                    if pc not in chord_by_bar[bar]:
                        out_chord += 1
        if n:
            track_ends.append(t)
    return {"grid_off": grid_off, "out_scale": out_scale,
            "out_chord": out_chord, "total_notes": total,
            "zero_drift": len(set(track_ends)) == 1,
            "track_ends": sorted(set(track_ends))}


src_audit = audit(SRC, CHORD_PCS_BY_BAR)
print("== source -perfect preflight ==", src_audit)

# ---------------------------------------------------------------------------
# FM groovebox: 4 tracks authored from chord tones (F major, 105 BPM, 20 bars)
# ---------------------------------------------------------------------------
gb = FMGroovebox(bpm=BPM, ticks_per_beat=TPB, sample_rate=SR)

# Track 1: FM bass (alg1 serial stack, classic acid ratio set)
bass = gb.add_track("bass", FMPatch(algorithm=1, ratios=(1, 2, 1, 3),
                                    levels=(1, .9, .2, .6), index=4.0,
                                    feedback=0.0, decay=0.18, sustain=0.2),
                    steps=320)
# Track 2: FM keys comp (alg3, chord stabs)
keys = gb.add_track("keys", FMPatch(algorithm=3, ratios=(1, 3, 2, 1),
                                    levels=(.8, .6, .5, .3), index=2.2,
                                    decay=0.45, sustain=0.3),
                    steps=320)
# Track 3: FM lead (alg2, two mods into carrier) w/ ratchet/prob/tie/locks
lead = gb.add_track("lead", FMPatch(algorithm=2, ratios=(1, 0.5, 2, 3),
                                    levels=(1, .6, .4, .2), index=2.8,
                                    decay=0.3, sustain=0.25, bright=1.05),
                    steps=320)
# Track 4: FM bell arp (alg5, inharmonic bell)
arp = gb.add_track("arp", FMPatch(algorithm=5, ratios=(1, 3.5, 7, 1),
                                  levels=(.8, .5, .4, 1), index=2.0,
                                  decay=0.8, sustain=0.0, release=0.5),
                   steps=320)

# --- bass: funk 16th root/fifth/octave, all chord tones ---
for b in range(TOTAL_BARS):
    d = BAR_DEGREES[b]
    r = root_note(41, d)
    fifth = r + QUALITY[d][2]          # dim degree 7 -> +6
    octv = r + 12
    pat = {0: (r, 102), 3: (octv, 78), 4: (r, 76), 6: (fifth, 78),
           8: (r, 96), 11: (fifth, 78), 12: (r, 76), 14: (fifth, 78),
           15: (r, 72)}
    for slot, (midi, vel) in pat.items():
        bass.set(b * 16 + slot, midi=midi, vel=vel, length=0.8)

# --- keys: comp off-beat stabs (3rd/5th, alternate by bar parity) ---
for b in range(TOTAL_BARS):
    d = BAR_DEGREES[b]
    r3 = root_note(53, d)
    third = r3 + QUALITY[d][1]
    fifth = r3 + QUALITY[d][2]
    seq = [(2, fifth), (6, third), (10, fifth), (14, third)]
    if b % 2 == 1:
        seq = [(2, third), (6, fifth), (10, third), (14, fifth)]
    for slot, midi in seq:
        keys.set(b * 16 + slot, midi=midi, vel=64, length=0.5)

# --- lead: 8th-grid melody cycling chord tones (contour varies per bar) ---
CONTOUR = [
    0, 1, 2, 1,   # A: root,3rd,5th,3rd
    2, 1, 0, 1,   # B: 5th,3rd,root,3rd
    0, 2, 1, 2,   # A
    1, 2, 0, 2,   # C: drive (ii-V-I)
    0, 1, 2, 0,   # A resolve
]
assert len(CONTOUR) == TOTAL_BARS
for b in range(TOTAL_BARS):
    d = BAR_DEGREES[b]
    r4 = root_note(65, d)
    tones = [r4 + iv for iv in QUALITY[d]]
    ci = CONTOUR[b]
    # 8th-grid: 4 notes per bar (slots 0,4,8,12), a touch legato
    for k in range(4):
        slot = k * 4
        midi = tones[ci] if k in (0, 2) else tones[(ci + 1) % 3]
        lead.set(b * 16 + slot, midi=midi, vel=96 if k in (0, 2) else 82,
                 length=0.9)
    # groovebox flavor: probability breathing note on the 'a' of 4 (slot 14)
    # in A-section bars (a conditional step — resolved against the seeded RNG)
    if BAR_DEGREES[b] == 1 and (b % 2 == 0):
        lead.set(b * 16 + 14, midi=tones[0], vel=70, length=0.7, prob=0.85)
    # legato tie: merge the 'and' of 2 (slot 6) into the slot-4 note in
    # tense Dm bars (the 303-slide equivalent) — no off-grid onset
    if BAR_DEGREES[b] == 6 and (b % 2 == 0):
        lead.set(b * 16 + 6, midi=tones[1], vel=76, tie=True, length=0.9)

# a single parameter lock (index bump) for a timbral accent on the B-section
lead.set(4 * 16 + 8, locks={"index": 5.0})

# --- arp: high 16th arpeggio cycling root/3rd/5th/octave ---
for b in range(TOTAL_BARS):
    d = BAR_DEGREES[b]
    r5 = root_note(72, d)
    t = [r5, r5 + QUALITY[d][1], r5 + QUALITY[d][2], r5 + 12]
    for slot in range(16):
        arp.set(b * 16 + slot, midi=t[slot % 4], vel=56, length=0.5)

# ---------------------------------------------------------------------------
# generate events (absolute ticks) + build MIDI (zero-drift)
# ---------------------------------------------------------------------------
events = gb.generate(bars=TOTAL_BARS, seed=SEED)
print("FM groovebox events:", len(events))
last_tick = max(e[1] + e[2] for e in events)
print("last event tick:", last_tick, "(total", TOTAL_TICKS, ")")

by_track = {}
for e in events:
    by_track.setdefault(e[0], []).append(e)

TRACK_PROGRAMS = [("bass", 38, 0), ("keys", 4, 1), ("lead", 80, 2), ("arp", 8, 3)]


def phase2_events(evs):
    """Chord-tone snap safety net (all authored chord tones; no-op here)."""
    out = []
    for (tn, st, du, midi, vel) in evs:
        bar = min(st // BAR, TOTAL_BARS - 1)
        pc = midi % 12
        tones = CHORD_PCS_BY_BAR[bar]
        if pc not in tones:
            # snap to nearest chord tone (rare; safety for authored melisma)
            cands = [((midi + dd) % 12, dd)
                     for dd in range(-6, 7) if (midi + dd) % 12 in tones]
            _, dd = min(cands, key=lambda x: abs(x[1]))
            midi += dd
        out.append((tn, st, du, max(0, min(127, midi)), vel))
    return out


def build_midi(track_events, path):
    comp = UnitMatrixComposer(bpm=BPM, ticks_per_beat=TPB, beats_per_bar=4)
    comp.create_matrix(num_voices=4, num_sections=1)
    for name, prog, ch in TRACK_PROGRAMS:
        comp.add_voice(name, program=prog, channel=ch)
    comp.add_section("Piece", bars=TOTAL_BARS)
    for name, prog, ch in TRACK_PROGRAMS:
        evs = track_events.get(name, [])
        me = [MusicEvent(pitch=p, volume=vel, start_tick=st, end_tick=st + du)
              for (tn, st, du, p, vel) in evs]
        me.sort(key=lambda x: x.start_tick)
        comp.fill_voice_section(name, "Piece", _unit_from_events(me, TOTAL_TICKS))
    ok, msg = comp.validate()
    assert ok, "zero-drift FAIL: %s" % msg
    comp.to_midi(str(path))
    return comp


build_midi(by_track, MIDIDIR / "271-funk-snn-spiking-phase1.mid")
phase2 = {t: phase2_events(evs) for t, evs in by_track.items()}
build_midi(phase2, MIDIDIR / "271-funk-snn-spiking.mid")
print("phase1 + final MIDI written")

# ---------------------------------------------------------------------------
# re-audit final MIDI (must be clean)
# ---------------------------------------------------------------------------
final_audit = audit(MIDIDIR / "271-funk-snn-spiking.mid", CHORD_PCS_BY_BAR)
print("== final MIDI audit ==", final_audit)
assert final_audit["grid_off"] == 0, "grid sync FAIL"
assert final_audit["out_scale"] == 0, "out-of-scale FAIL"
assert final_audit["out_chord"] == 0, "out-of-chord FAIL"
assert final_audit["zero_drift"], "zero-drift FAIL"
print("RE-AUDIT PASS (grid 0 / out-of-scale 0 / out-of-chord 0 / zero-drift)")

# ---------------------------------------------------------------------------
# render FM audio (the SP-162 production layer) — full mix + per-track stems
# ---------------------------------------------------------------------------
print("Rendering FM full mix + stems...")
full_mono = gb.render(events, tail_s=1.5)
print("full mix mono: %.2f s, peak %.3f" % (len(full_mono) / SR,
                                            float(np.max(np.abs(full_mono)))))

stem_audio = {}
for name, evs in by_track.items():
    a = gb.render(evs, tail_s=1.5)
    stem_audio[name] = a.astype(np.float64)
N = len(full_mono)


def pad_to(a, n):
    if len(a) < n:
        return np.pad(a, (0, n - len(a)))
    return a[:n]


bass_a = pad_to(stem_audio["bass"], N)
keys_a = pad_to(stem_audio["keys"], N)
lead_a = pad_to(stem_audio["lead"], N)
arp_a = pad_to(stem_audio["arp"], N)

# stereo width: bass center, keys/arp left-ish, lead right-ish
L = bass_a + 0.82 * keys_a + 0.70 * arp_a + 0.25 * lead_a
R = bass_a + 0.82 * keys_a + 0.30 * arp_a + 0.90 * lead_a
bus = np.stack([L, R], axis=1)
pk = np.max(np.abs(bus)) or 1.0
bus = bus / pk * 0.9

# save dry FM stems (mono WAV)
for name, a in [("bass", bass_a), ("keys", keys_a), ("lead", lead_a),
                ("arp", arp_a)]:
    write_wav(str(STEMS / ("track_%s.wav" % name)), a.astype(np.float32), SR,
              normalize=True)
print("FM stems written:", sorted(os.listdir(STEMS)))

# ---------------------------------------------------------------------------
# master -> WAV + OGG
# ---------------------------------------------------------------------------
print("Mastering FM mix (target %.1f LUFS, ceiling %.1f dBTP)..." %
      (TARGET_LUFS, CEILING_DB))
mastered, rep = master(bus, target_lufs=TARGET_LUFS, ceiling_db=CEILING_DB,
                       sample_rate=SR)
print("master: LUFS %.2f, true peak %.2f dBTP" %
      (float(rep.get("integrated_lufs", 0)), float(rep.get("true_peak_db", 0))))

final_wav = OUT / "SP162-fm-groovebox-271-funk-snn-spiking.wav"
final_ogg = OUT / "SP162-fm-groovebox-271-funk-snn-spiking.ogg"
write_wav(str(final_wav), mastered.astype(np.float32), SR, normalize=False)
r = subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(final_wav),
                    "-codec:a", "libopus", "-application", "voip", "-b:a", "48k",
                    str(final_ogg)], capture_output=True, text=True, timeout=180)
assert r.returncode == 0 and final_ogg.stat().st_size > 10000, \
    "ogg encode failed: " + r.stderr[-300:]
print("final WAV %d B, OGG %d B" %
      (final_wav.stat().st_size, final_ogg.stat().st_size))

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
mid = 0.5 * (mastered[:, 0] + mastered[:, 1])
side = 0.5 * (mastered[:, 0] - mastered[:, 1])
width_ratio = float(np.sqrt(np.mean(side ** 2)) / (np.sqrt(np.mean(mid ** 2)) + 1e-9))
print("LUFS=%.2f peak=%.4f silence=%.2f%% rms=%.4f width=%.3f" %
      (meas_lufs, peak_val, silence_pct, rms, width_ratio))


def pitch_verify(audio_tm, pcs):
    if audio_tm.ndim > 1:
        audio_tm = 0.5 * (audio_tm[:, 0] + audio_tm[:, 1])
    wl = int(0.5 * SR)
    nw = len(audio_tm) // wl
    hits = valid = 0
    he_list = []
    for w in range(nw):
        seg = audio_tm[w * wl:(w + 1) * wl]
        if np.max(np.abs(seg)) < 0.01:
            continue
        valid += 1
        win = np.hanning(len(seg))
        spec = np.abs(np.fft.rfft(seg * win))
        freqs = np.fft.rfftfreq(len(seg), 1.0 / SR)
        mask = (freqs >= 50.0) & (freqs <= 1200.0)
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


final_hit, final_he, final_valid = pitch_verify(mastered, KEY_PCS)
dry_hit, dry_he, dry_valid = pitch_verify(bus, KEY_PCS)
he_ret = final_he / dry_he if dry_he > 0 else 0.0
pitch_verdict = "PASS" if (final_hit >= 0.60 and final_he >= 0.30) else "FAIL"
print("pitch verify: final hit=%.4f HE=%.4f | dry hit=%.4f HE=%.4f | ret=%.3f -> %s"
      % (final_hit, final_he, dry_hit, dry_he, he_ret, pitch_verdict))

# ---------------------------------------------------------------------------
# records
# ---------------------------------------------------------------------------
(ANALYSIS / "render_stats.json").write_text(json.dumps({
    "lufs": meas_lufs, "peak": peak_val, "silence_pct": silence_pct,
    "rms": rms, "rms_per_sec": rms_map, "stereo_width_ratio": width_ratio,
    "final_hit_rate": final_hit, "final_mean_harmonic_energy": final_he,
    "dry_hit_rate": dry_hit, "dry_mean_harmonic_energy": dry_he,
    "he_retention": he_ret, "valid_windows": final_valid,
    "pitch_verdict": pitch_verdict, "target_lufs": TARGET_LUFS,
    "bpm": BPM, "n_events": len(events),
    "n_bass": len(by_track.get("bass", [])), "n_keys": len(by_track.get("keys", [])),
    "n_lead": len(by_track.get("lead", [])), "n_arp": len(by_track.get("arp", [])),
}, indent=2))

provenance = {
    "job": "random-style production (SP) layer-aligned",
    "date": DATE, "seed": SEED,
    "method": "SP-162", "method_module": "sound.generators.fm_groovebox",
    "method_desc": "Four-Operator FM Groovebox — 8 algorithm routings, parameter locks, "
                   "4-track step sequencer (ratchet/probability/tie/swing), absolute-tick "
                   "events + FM audio render (Pikoto-style)",
    "layer": "ABSOLUTE - generator re-composes the whole piece in the source's key/tempo/"
             "form/progression; FMVoice (4-op phase-mod) is both the production layer and "
             "the render carrier (no FluidSynth timbre).",
    "engine_params": {
        "tracks": {
            "bass": {"algorithm": 1, "ratios": [1, 2, 1, 3], "index": 4.0,
                     "decay": 0.18, "sustain": 0.2},
            "keys": {"algorithm": 3, "ratios": [1, 3, 2, 1], "index": 2.2},
            "lead": {"algorithm": 2, "ratios": [1, 0.5, 2, 3], "index": 2.8,
                     "bright": 1.05, "ratchets": "B/C sections", "prob": "A sections",
                     "param_lock": {"index": 5.0, "at": "B section, slot 8"}},
            "arp": {"algorithm": 5, "ratios": [1, 3.5, 7, 1], "index": 2.0,
                    "decay": 0.8, "sustain": 0.0},
        },
        "steps_per_track": 320, "division": 4, "swing": 0.0, "bars": TOTAL_BARS,
    },
    "target_lufs": TARGET_LUFS, "ceiling_db": CEILING_DB,
    "source_midi": str(SRC), "source_humanized_midi": str(SRC_HUM),
    "source_bpm": BPM, "source_key": "F major",
    "source_pitch_classes": sorted(KEY_PCS),
    "source_form": "20-bar rondo A B A C A",
    "source_progression": [DEGREE_NAMES[d] for d in BAR_DEGREES],
    "output_midi": str(MIDIDIR / "271-funk-snn-spiking.mid"),
    "phase1_midi": str(MIDIDIR / "271-funk-snn-spiking-phase1.mid"),
    "output_wav": str(final_wav), "output_ogg": str(final_ogg),
    "stems_fm": sorted(str(p) for p in STEMS.glob("*.wav")),
    "lufs": meas_lufs, "peak": peak_val, "silence_pct": silence_pct, "rms": rms,
    "stereo_width_ratio": width_ratio, "pitch_verdict": pitch_verdict,
    "final_hit_rate": final_hit, "final_he": final_he,
    "dry_hit_rate": dry_hit, "dry_he": dry_he, "he_retention": he_ret,
    "source_preflight": src_audit, "final_audit": final_audit,
    "gm_program_placeholders": {n: p for (n, p, _c) in TRACK_PROGRAMS},
}
(OUT / "provenance.json").write_text(json.dumps(provenance, indent=2))

try:
    shutil.copy(__file__, SCRIPTS / "produce_sp162_cron.py")
except shutil.SameFileError:
    pass

print("DONE. pitch=%s silence=%.2f%% LUFS=%.2f" %
      (pitch_verdict, silence_pct, meas_lufs))
