# -*- coding: utf-8 -*-
"""SP-094 Random Note Generator + Note Chance Sequencer production pass (2026-12-09).

Source : Styles/Experimental/032-lsystem-study — Lindenmayer-grammar study
         (axiom "F", rule F->F+F-F-F+F, 3 iterations -> chromatic +2/-3 walk),
         110 BPM, 4/4, 480 TPB, 8 bars = 15360 ticks ~ 17.45 s.  Drone C3,
         melody start C4 -> key context = C.

Method : SP-094 -> sound.generators.random_note_gen (Maschine 3.7 Random Note
         Generator + Note Event Chance-style).  SP-094 is a GENERATOR method:
         it produces note events, not a timbral effect.  As an ABSOLUTE layer
         it re-composes the whole piece in the source's key (C major) / tempo
         (110 BPM); no source MIDI notes survive — only key/tempo/genre
         context is inherited (same convention as SP-100 / SP-098).

         Two SP-094 tools drive the voices:
           * RandomNoteGenerator  -> "note sequence from nothing" for the Lead.
           * NoteChanceSequencer  -> per-note probability re-roll producing a
                                     "breathing" Chance companion line.
         A third Bass voice holds the chord roots (harmonic grounding).

Pipeline: source MIDI -> 3-rule pre-flight audit (informational, chromatic
          source expected out-of-scale) -> SP-094 generation (3 voices) ->
          phase1 raw export -> Phase-2 rules (chord-tone quantize + voice-
          leading octave fold) -> final MIDI (zero-drift validate()) ->
          FluidSynth GM dry render -> master() (target LUFS, -1 dBTP) ->
          WAV + Opus OGG -> pitch/silence/RMS verification -> stems ->
          provenance.json + REPORT.md.
"""
import json
import os
import random
import shutil
import subprocess
from pathlib import Path

import numpy as np
import mido

from sound.generators.random_note_gen import RandomNoteGenerator, NoteChanceSequencer
from sound.render.fluidsynth import discover_soundfont
from sound.render.pipeline import RenderPipeline
from sound.effects.mastering import master, target_for_style, measure_lufs
from sound.utils.io import read_wav, write_wav

from structures import MusicUnit, MusicEvent
from workflows.unitmatrix_composer import UnitMatrixComposer
from workflows.musicom_workflow import _unit_from_events

ROOT = Path("/opt/data/repos/musicom/projects/Styles")
SRC = ROOT / "Experimental/032-lsystem-study/MIDI/lsystem_study.mid"
OUT = ROOT / "Production" / "SP094-random-note-gen-032-lsystem-study"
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
GRID = 120                     # 16th note
SEED = 20261209
STYLE = "experimental"
TARGET_LUFS = target_for_style(STYLE)   # fallback -14.0
CEILING_DB = -1.0
TOTAL_BARS = 8
TOTAL_TICKS = TOTAL_BARS * BAR          # 15360

# C major key (inherited from source drone C3 + start C4)
SCALE_PCS = {0, 2, 4, 5, 7, 9, 11}
# 8-bar progression: I vi IV V | I vi IV V  (C Am F G | C Am F G)
CHORD_NAMES = ["C", "Am", "F", "G", "C", "Am", "F", "G"]
CHORD_TONES_PCS = [
    {0, 4, 7}, {9, 0, 4}, {5, 9, 0}, {7, 11, 2},
    {0, 4, 7}, {9, 0, 4}, {5, 9, 0}, {7, 11, 2},
]
CHORD_ROOTS = [48, 45, 41, 43, 48, 45, 41, 43]   # C3 A2 F2 G2 ...

FLUID = "/opt/data/micromamba/envs/musicom/bin/fluidsynth"
BPM = 110.0

# ---------------------------------------------------------------------------
# source metadata
# ---------------------------------------------------------------------------
_mf = mido.MidiFile(str(SRC))
for _tr in _mf.tracks:
    for _m in _tr:
        if _m.type == "set_tempo":
            BPM = round(60000000.0 / _m.tempo, 2)
print("source BPM =", BPM, "| length_s =", round(_mf.length, 2))


# ---------------------------------------------------------------------------
# 1. Pre-flight 3-rule audit (informational for a generator method)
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
                if chord_tones_by_bar is not None:
                    bar = min(t // BAR, len(chord_tones_by_bar) - 1)
                    if pc not in chord_tones_by_bar[bar]:
                        out_chord += 1
        if n_notes:
            track_ends.append(t)
    zero_drift = len(set(track_ends)) == 1
    return {"grid_off": grid_off, "out_scale": out_scale,
            "out_chord": out_chord, "total_notes": total_notes,
            "zero_drift": zero_drift, "track_ends": sorted(set(track_ends))}


src_audit = audit(SRC, SCALE_PCS)
print("== source pre-flight audit (informational) ==")
print(src_audit)


# ---------------------------------------------------------------------------
# 2. SP-094 generation
# ---------------------------------------------------------------------------
# Voice 0 -> Lead: RandomNoteGenerator "note sequence from nothing", C major,
#           eighth-note grid, sequential smooth walk.
lead_rng = RandomNoteGenerator(
    density=0.5, pitch_range=(60, 84), scale="major", root=60,
    velocity_range=(70, 110), max_octave_jump=2, seed=SEED)
lead_ev = lead_rng.generate(num_steps=64, time_per_step=240, sequential=True)
print("lead events:", len(lead_ev))

# Voice 1 -> Chance: denser companion (16th grid) passed through the
#            NoteChanceSequencer for a per-note "breathing" realisation.
chance_rng = RandomNoteGenerator(
    density=0.6, pitch_range=(48, 72), scale="major", root=60,
    velocity_range=(50, 90), max_octave_jump=2, seed=SEED + 7)
chance_full = chance_rng.generate(num_steps=128, time_per_step=120, sequential=True)
ncs = NoteChanceSequencer(events=chance_full, default_chance=0.5)
ncs._rng = random.Random(SEED + 999)   # reproducibility injection (module RNG is OS-seeded)
chance_ev = ncs.reroll()
print("chance events: %d / %d active" % (len(chance_ev), len(chance_full)))

# Voice 2 -> Bass: sustained chord roots (one whole note per bar, 8 notes).
bass_ev = [{"pitch": CHORD_ROOTS[b], "start": b * BAR, "duration": BAR,
            "velocity": 82} for b in range(TOTAL_BARS)]


def ev_to_music(events):
    return [MusicEvent(pitch=int(e["pitch"]), volume=int(e["velocity"]),
                       start_tick=int(e["start"]),
                       end_tick=int(e["start"] + e["duration"]))
            for e in events]


voice_raw = {
    0: ev_to_music(lead_ev),
    1: ev_to_music(chance_ev),
    2: ev_to_music(bass_ev),
}

INSTRUMENTS = [
    ("Lead", 80, 0),      # Square Lead (matches source L-Melody)
    ("Chance", 8, 1),     # Celesta (bell-like breathing line)
    ("Bass", 38, 2),      # Synth Bass 1 (harmonic grounding)
]


def build_midi(voice_events, out_path):
    comp = UnitMatrixComposer(bpm=round(BPM), ticks_per_beat=TPB, beats_per_bar=4)
    comp.create_matrix(num_voices=3, num_sections=1)
    for name, prog, ch in INSTRUMENTS:
        comp.add_voice(name, program=prog, channel=ch)
    comp.add_section("Piece", bars=TOTAL_BARS)
    for vi in range(3):
        evs = sorted(voice_events[vi], key=lambda x: x.start_tick)
        comp.fill_voice_section(
            INSTRUMENTS[vi][0], "Piece",
            _unit_from_events(evs, TOTAL_TICKS))
    ok, msg = comp.validate()
    assert ok, "zero-drift FAIL: %s" % msg
    comp.to_midi(str(out_path))
    return comp


# ---- phase1: raw SP-094 output (pre chord-tone quantize) -----------------
build_midi(voice_raw, MIDIDIR / "032-lsystem-study-phase1.mid")
print("phase1 MIDI written")


# ---- phase2: chord-tone quantize + voice-leading octave fold -------------
def snap_pc(pc, tones):
    candidates = sorted(range(-6, 7), key=lambda d: abs(d))
    for d in candidates:
        if (pc + d) % 12 in tones:
            return d
    return 0


def fold_octaves(pitches):
    out = []
    prev = None
    for p in pitches:
        if prev is not None:
            while p - prev > 12:
                p -= 12
            while prev - p > 12:
                p += 12
        out.append(p)
        prev = p
    return out


def phase2(events):
    evs = sorted(events, key=lambda x: x.start_tick)
    # 1. chord-tone quantize per bar
    for e in evs:
        bar = min(e.start_tick // BAR, TOTAL_BARS - 1)
        e.pitch += snap_pc(e.pitch % 12, CHORD_TONES_PCS[bar])
    # 2. voice-leading octave fold (sequential)
    folded = fold_octaves([e.pitch for e in evs])
    for e, p in zip(evs, folded):
        e.pitch = max(0, min(127, p))
    return evs


voice_final = {vi: phase2(ev) for vi, ev in voice_raw.items()}
build_midi(voice_final, MIDIDIR / "032-lsystem-study.mid")
print("final MIDI written")

# ---------------------------------------------------------------------------
# 3. Re-audit final + phase1 MIDI (3-rule gate — MUST be clean)
# ---------------------------------------------------------------------------
CHORD_TONES = CHORD_TONES_PCS
final_audit = audit(MIDIDIR / "032-lsystem-study.mid", SCALE_PCS, CHORD_TONES)
phase1_audit = audit(MIDIDIR / "032-lsystem-study-phase1.mid", SCALE_PCS, CHORD_TONES)
print("== final re-audit ==")
print(final_audit)
assert final_audit["grid_off"] == 0, "grid sync FAIL"
assert final_audit["out_scale"] == 0, "out-of-scale FAIL"
assert final_audit["out_chord"] == 0, "out-of-chord FAIL"
assert final_audit["zero_drift"], "zero-drift FAIL"
print("RE-AUDIT PASS (grid 0 / out-of-scale 0 / out-of-chord 0 / zero-drift)")

# ---------------------------------------------------------------------------
# 4. FluidSynth dry render (SP-001 carrier)
# ---------------------------------------------------------------------------
SF = discover_soundfont()
assert SF and os.path.exists(SF), "SoundFont missing: %r" % SF
print("SoundFont:", SF)

final_midi = MIDIDIR / "032-lsystem-study.mid"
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
print("dry audio shape:", dry_audio.shape, "peak", float(np.max(np.abs(dry_audio))))

# ---------------------------------------------------------------------------
# 5. Master (target LUFS, ceiling -1 dBTP)
# ---------------------------------------------------------------------------
print("mastering (target %.1f LUFS, ceiling %.1f dBTP)..." % (TARGET_LUFS, CEILING_DB))
mastered, rep = master(dry_audio, target_lufs=TARGET_LUFS, ceiling_db=CEILING_DB,
                       sample_rate=SR)
print("master report: LUFS %.2f, true peak %.2f dBTP"
      % (float(rep.get("integrated_lufs", 0)), float(rep.get("true_peak_db", 0))))

final_wav = AUD / "SP094-random-note-gen-032-lsystem-study.wav"
final_ogg = AUD / "SP094-random-note-gen-032-lsystem-study.ogg"
write_wav(str(final_wav), mastered.astype(np.float32), SR, normalize=False)
r = subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(final_wav),
                    "-codec:a", "libopus", "-application", "voip", "-b:a", "48k",
                    str(final_ogg)], capture_output=True, text=True, timeout=180)
assert r.returncode == 0 and final_ogg.stat().st_size > 10000, \
    "ogg encode failed: %s" % r.stderr[-300:]
print("final WAV:", final_wav.stat().st_size, "final OGG:", final_ogg.stat().st_size)

# ---------------------------------------------------------------------------
# 6. Verification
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

# ---------------------------------------------------------------------------
# 7. Stems (per-track WAV)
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
    "he_retention": he_retention,
    "valid_windows": final_valid, "pitch_verdict": pitch_verdict,
    "target_lufs": TARGET_LUFS, "bpm": BPM,
    "lead_events": len(lead_ev), "chance_events": len(chance_ev),
    "chance_base_events": len(chance_full), "bass_events": len(bass_ev),
    "stems_ok": stems_ok, "n_stems": len(stems),
}, indent=2))

provenance = {
    "job": "random-style production (SP) layer-aligned",
    "date": "2026-12-09",
    "seed": SEED,
    "method": "SP-094",
    "method_module": "sound.generators.random_note_gen",
    "method_desc": "Random Note Generator + Note Chance Sequencer (Maschine 3.7 "
                   "Random Note Gen / Note Event Chance-style)",
    "layer": "ABSOLUTE - generator re-composes the whole piece in the source's "
             "key/tempo; RandomNoteGenerator (Lead) + NoteChanceSequencer "
             "(Chance) + chord-root Bass drive 3 voices",
    "engine_params": {
        "lead": {"density": 0.5, "pitch_range": [60, 84], "scale": "major",
                 "root": 60, "velocity_range": [70, 110],
                 "max_octave_jump": 2, "num_steps": 64, "time_per_step": 240,
                 "sequential": True},
        "chance": {"density": 0.6, "pitch_range": [48, 72], "scale": "major",
                   "root": 60, "velocity_range": [50, 90],
                   "num_steps": 128, "time_per_step": 120,
                   "default_chance": 0.5, "active": len(chance_ev),
                   "base": len(chance_full)},
        "bass": {"program": 38, "chord_roots": CHORD_ROOTS},
    },
    "target_lufs": TARGET_LUFS, "ceiling_db": CEILING_DB,
    "source_midi": str(SRC),
    "source_bpm": BPM,
    "source_key": "C major (inherited from drone C3 + start C4)",
    "source_pitch_classes": "chromatic (L-system +2/-3 walk spans all 12 pcs)",
    "source_form": "8 bars, L-system (Lindenmayer grammar, method 032)",
    "output_midi": str(final_midi),
    "phase1_midi": str(MIDIDIR / "032-lsystem-study-phase1.mid"),
    "output_wav": str(final_wav),
    "output_ogg": str(final_ogg),
    "dry_reference_wav": str(dry_wav),
    "lufs": meas_lufs, "peak": peak_val, "silence_pct": silence_pct, "rms": rms,
    "stereo_width_ratio": width_ratio,
    "pitch_verdict": pitch_verdict,
    "final_hit_rate": final_hit, "final_he": final_he,
    "dry_hit_rate": dry_hit, "dry_he": dry_he, "he_retention": he_retention,
    "source_preflight": src_audit,
    "phase1_audit": phase1_audit,
    "final_audit": final_audit,
    "stems_ok": stems_ok, "n_stems": len(stems),
    "instruments": INSTRUMENTS,
    "chord_progression": CHORD_NAMES,
}
(OUT / "provenance.json").write_text(json.dumps(provenance, indent=2))

shutil.copy(__file__, SCRIPTS / "produce_sp094_cron.py")

print("DONE")
