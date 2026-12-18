# -*- coding: utf-8 -*-
"""350 — Tango Isorhythmic Talea-Color Mapping composition (method 032).

Two-phase: phase 1 = isorhythmic raw draft — a repeating talea (5-onset
rhythm cycle) walks a repeating color (7-height pitch cycle); gcd(5,7)=1 so
the montage fully permutes over 35 events before both realign.  Pitch is the
raw chromatic height map, onsets lightly jittered (off-grid = the point of
phase 1).  -> phase 2 = realization spine (snap to D natural minor + grid-lock
+ tango style variation) + functional harmoniser (close-triad D-minor pad)
+ habanera chord-tone bass + tango kit.  Dual-version export (perfect +
humanized), mastered to tango loudness (-14 LUFS).

Style: tango | Key: D minor | 105 BPM | 3 x 8-bar = 24 bars (ABA form).
Method 032: Isorhythmic Talea-Color Mapping (Rules-Based, concrete layer).
"""
from __future__ import annotations

import json
import random
import subprocess
import sys
from pathlib import Path

import numpy as np

from structures import MusicEvent, MusicUnit
from workflows.unitmatrix_composer import UnitMatrixComposer
from workflows.humanize import export_dual
from workflows.realize_spine import realize
from workflows.method_contract import RawNote
from workflows.pitch_audit import audit_voice
from workflows.provenance import write_provenance
from workflows.harmony_method import (harmonizer_plan, voice_harmonizer,
                                      compose_order_for)

_INSTR_DIR = "/opt/data/repos/musicom/projects/Instruments"
if _INSTR_DIR not in sys.path:
    sys.path.insert(0, _INSTR_DIR)
from instrument_registry import by_name as _instr_by_name  # noqa: E402

from utilities.env import fluidsynth_bin
from sound.render.fluidsynth import discover_soundfont
from sound.effects.mastering import master, target_for_style
from sound.utils.io import read_wav, write_wav

# ============================================================================
# Configuration
# ============================================================================
STYLE = "tango"
METHOD_ID = "032"
METHOD_NAME = "Isorhythmic Talea-Color Mapping"
LAYER = "concrete"
PARADIGM = "Rules-Based"
SIGNATURE = ("Talea (5-onset rhythm cycle) x Color (7-height pitch cycle), "
             "gcd=1 -> 35-event shifting-dot montage @ 16th; D-minor realization")
KEY = "Dm"
PATTERN = "natural_minor"
KEY_LABEL = "D natural minor"
BPM = 105
FORM = "aba"
# ABA form: two statements (A1, A2) framing a contrasting B section.
SECTION_NAMES = ["A", "B", "A"]
SECTION_LABELS = ["A1", "B", "A2"]
BARS_PER = [8, 8, 8]                    # 3 x 8 = 24 bars
HARMONIZER = "functional"               # close-triad pad (differs from last night's chordarp)
COMPOSE_ORDER = compose_order_for(HARMONIZER)   # "harmony-first"
SEED = 2026121723
HZ_SEED = int(SEED) & 0x7FFFFFFF

BAR = 1920
GRID = 120                              # 16th-note grid lock
SLOT = 120                              # 16 pulses / bar

# D natural minor pitch classes: D E F G A Bb C
SCALE_PCS = [2, 4, 5, 7, 9, 10, 0]
ROOT_PC = 2
ROOT_MIDI = 50                          # D3

# Tango band (bandoneon-led)
VOICES = [
    ("Lead", "tango_accordion"),
    ("Counter", "violin"),
    ("Pad", "piano"),
    ("Bass", "double_bass"),
    ("Drums", "drum_kit"),
]

# per-section melody profile (register arc: statement / lift / return)
SECTION_PROFILE = [
    (64, 84),   # A1  (statement)
    (67, 88),   # B   (contrast, lifted)
    (60, 82),   # A2  (return, resolved)
]

PROJECT = "350-tango-isorhythmic"
BASE = Path("/opt/data/projects/Styles/Tango") / PROJECT
MIDI_DIR = BASE / "MIDI"
AUDIO_DIR = BASE / "Audio"
ANALYSIS_DIR = BASE / "Analysis"
SRC_DIR = BASE / "src"
for d in (MIDI_DIR, AUDIO_DIR, ANALYSIS_DIR, SRC_DIR):
    d.mkdir(parents=True, exist_ok=True)

rng = random.Random(SEED)

# ============================================================================
# Method 032: Isorhythmic Talea-Color Mapping — raw phase-1 generator
# ============================================================================
# TALEA = the rhythmic cycle: 5 onsets per bar (16th-grid positions), a
# syncopated 3-3-2 tango cell.  COLOR = the pitch cycle: 7 contour heights
# (arched).  len(talea)=5, len(color)=7, gcd=1 -> LCM=35, the montage.
TALEA = [0, 3, 6, 10, 13]                       # 16th units (within one bar)
COLOR = [0.22, 0.44, 0.66, 0.88, 0.66, 0.44, 0.30]   # [0,1] contour heights


def isorhythmic_raw(section_len, register, rng, color_invert=False,
                    talea_shift=0):
    """Emit RawNotes: talea onsets x color heights, globally cycling.

    pitch_index in [0,1] carries the color height; realize() snaps it to the
    scale (and chord on strong beats) in phase 2.  Onsets are lightly jittered
    to preserve the raw/off-grid character of phase 1.
    """
    lo, hi = register
    raw = []
    n_bars = section_len // BAR
    ci = 0
    for bar in range(n_bars):
        bar_base = bar * BAR
        for k in range(len(TALEA)):
            onset = bar_base + (TALEA[(k + talea_shift) % len(TALEA)]) * SLOT
            h = COLOR[ci % len(COLOR)]
            if color_invert:
                h = 1.0 - h
            ci += 1
            if rng.random() < 0.90:     # occasional drop = montage breathing
                jitter = rng.randint(-25, 26)
                raw.append(RawNote(
                    pitch_index=h,
                    onset=float(onset + jitter),
                    velocity=rng.randint(74, 98)))
    return raw


def export_phase1(all_raw, all_reg):
    composer = UnitMatrixComposer(bpm=BPM, ticks_per_beat=480, beats_per_bar=4)
    composer.create_matrix(num_voices=1, num_sections=len(SECTION_LABELS))
    composer.add_voice("RawLead",
                       program=_instr_by_name("tango_accordion").midi_program,
                       channel=0)
    for name in SECTION_LABELS:
        composer.add_section(name, bars=8)
    for s, name in enumerate(SECTION_LABELS):
        section_len = BARS_PER[s] * BAR
        lo, hi = all_reg[s]
        evs = []
        for r in all_raw[s]:
            pitch = int(round(lo + r.pitch_index * (hi - lo)))
            onset = int(round(r.onset))
            onset = max(1, min(onset, section_len - 2))
            evs.append(MusicEvent(pitch, r.velocity, onset,
                                  min(onset + rng.randint(140, 240),
                                      section_len - 1)))
        evs.sort(key=lambda e: (e.start_tick, e.end_tick))
        unit = MusicUnit()
        for e in evs:
            unit.add_event(e)
        unit.add_event(MusicEvent(0, 0, section_len, section_len))
        composer.fill_voice_section("RawLead", name, unit)
    ok, msg = composer.validate()
    assert ok, f"phase1 validate failed: {msg}"
    path = MIDI_DIR / f"{PROJECT}-phase1.mid"
    composer.to_midi(str(path))
    assert path.stat().st_size > 40
    return path


def re_lock_grid(unit, grid=120, section_len=None):
    """Re-lock onsets to the 16th grid (variation may have re-timed notes)."""
    events = [e for e in unit.events if e.pitch > 0]
    out = []
    seen = set()
    for e in events:
        st = int(round(e.start_tick / grid) * grid)
        if section_len:
            st = max(0, min(st, section_len - grid))
        if (st, e.pitch) in seen:
            continue
        seen.add((st, e.pitch))
        end = min(st + grid, section_len) if section_len else st + grid
        out.append(MusicEvent(e.pitch, e.volume, st, end))
    out.append(MusicEvent(0, 0, section_len, section_len))
    return MusicUnit(events=out)


def _in_register(note, lo, hi):
    while note < lo:
        note += 12
    while note > hi:
        note -= 12
    return note


# ============================================================================
# Phase 2: realize spine + functional harmony + tango band
# ============================================================================
def build_phase2(all_raw, all_reg, all_cnt, full_plan):
    programs = []
    for vname, iname in VOICES:
        if iname == "drum_kit":
            programs.append((vname, 0, 9))
        else:
            programs.append((vname, _instr_by_name(iname).midi_program,
                             VOICES.index((vname, iname))))

    composer = UnitMatrixComposer(bpm=BPM, ticks_per_beat=480, beats_per_bar=4)
    composer.create_matrix(num_voices=len(VOICES), num_sections=len(SECTION_LABELS))
    for vname, prog, ch in programs:
        composer.add_voice(vname, program=prog, channel=ch)
    for name in SECTION_LABELS:
        composer.add_section(name, bars=8)

    hv = voice_harmonizer(HARMONIZER)

    REG_COUNTER = (55, 74)
    REG_BASS = (33, 50)

    bar_offset = 0
    for s, name in enumerate(SECTION_LABELS):
        section_bars = BARS_PER[s]
        section_len = section_bars * BAR
        plan_slice = full_plan.slice(bar_offset, section_bars)
        lo, hi = SECTION_PROFILE[s]
        from workflows.cell_engine import CellContext

        def make_ctx(reg, vidx, iname, harmony_plan):
            tones = tuple(harmony_plan.chord_at(0).chord_tones()) if harmony_plan else ()
            return CellContext(
                key=KEY, pattern=PATTERN,
                chord_tones=tones,
                register=reg, density=1.0,
                root_midi=ROOT_MIDI,
                section_bars=section_bars, section_len=section_len,
                bar_ticks=BAR, seed=SEED, style=STYLE,
                harmony_plan=harmony_plan, voice_idx=vidx,
                instrument_name=iname,
            )

        # --- Lead (bandoneon): isorhythmic montage, snap+grid+vary ----------
        lead_ctx = make_ctx((lo, hi), 0, "tango_accordion", plan_slice)
        vseed = (SEED * 1009 + s)
        lead_unit = realize(all_raw[s], lead_ctx, "lead", grid=GRID,
                            scale_pcs=SCALE_PCS, variation="style",
                            method_id=METHOD_ID, variation_seed=vseed)
        lead_unit = re_lock_grid(lead_unit, grid=GRID, section_len=section_len)
        composer.fill_voice_section("Lead", name, lead_unit)

        # --- Counter (violin): inverted-color isorhythmic, in-scale-only -----
        cnt_ctx = make_ctx(REG_COUNTER, 1, "violin", None)
        cseed = (SEED * 1013 + s)
        cnt_unit = realize(all_cnt[s], cnt_ctx, "counter", grid=GRID,
                           scale_pcs=SCALE_PCS, variation="style",
                           method_id=METHOD_ID, variation_seed=cseed)
        cnt_unit = re_lock_grid(cnt_unit, grid=GRID, section_len=section_len)
        composer.fill_voice_section("Counter", name, cnt_unit)

        # --- Pad (piano): functional-voiced close-triad comping --------------
        pad_events = hv.voice(plan_slice, key=KEY, seed=SEED, lead=None)
        pad_unit = MusicUnit()
        for e in pad_events:
            e.start_tick = max(0, min(e.start_tick, section_len - 1))
            e.end_tick = min(e.end_tick, section_len)
            pad_unit.add_event(e)
        pad_unit.add_event(MusicEvent(0, 0, section_len, section_len))
        composer.fill_voice_section("Pad", name, pad_unit)

        # --- Bass (double bass): habanera chord-tone line -------------------
        bass_evs = []
        for b in range(section_bars):
            ch = plan_slice.chord_at(b)
            tones = list(ch.chord_tones())
            root = _in_register(tones[0], REG_BASS[0], REG_BASS[1])
            third = _in_register(tones[1], REG_BASS[0], REG_BASS[1])
            fifth = _in_register(tones[2], REG_BASS[0], REG_BASS[1])
            octave = _in_register(tones[0] + 12, REG_BASS[0], REG_BASS[1])
            base = b * BAR
            # habanera cell [0,3,4,6] in each half-bar (3-3-2 tango pulse)
            pat = [(0, root), (3, fifth), (4, third), (6, octave),
                   (8, root), (11, fifth), (12, third), (14, octave)]
            for pos, note in pat:
                t_on = base + pos * GRID
                dur = 340 if pos == 0 else 200
                bass_evs.append(MusicEvent(note, 96 if pos in (0, 8) else 82,
                                           t_on, min(t_on + dur, section_len)))
        bass_unit = MusicUnit()
        for e in bass_evs:
            e.end_tick = min(e.end_tick, section_len)
            bass_unit.add_event(e)
        bass_unit.add_event(MusicEvent(0, 0, section_len, section_len))
        composer.fill_voice_section("Bass", name, bass_unit)

        # --- Drums (tango kit) ----------------------------------------------
        drum_unit = MusicUnit()
        for e in _drum_section(section_bars):
            drum_unit.add_event(e)
        drum_unit.add_event(MusicEvent(0, 0, section_len, section_len))
        composer.fill_voice_section("Drums", name, drum_unit)

        bar_offset += section_bars

    ok, msg = composer.validate()
    assert ok, f"phase2 validate failed: {msg}"
    return composer


def _drum_section(section_bars):
    """Tango kit: kick 1&3, cross-stick backbeat 2&4, 8th hi-hat (swung)."""
    evs = []
    for bar in range(section_bars):
        t0 = bar * BAR
        evs.append(MusicEvent(36, 90, t0, t0 + 90))              # kick 1
        evs.append(MusicEvent(36, 78, t0 + 960, t0 + 1050))       # kick 3
        evs.append(MusicEvent(37, 74, t0 + 480, t0 + 540))        # cross-stick 2
        evs.append(MusicEvent(37, 78, t0 + 1440, t0 + 1500))      # cross-stick 4
        for beat in (0, 480, 960, 1440):                          # 8th hats
            evs.append(MusicEvent(42, 46, t0 + beat, t0 + beat + 60))
            evs.append(MusicEvent(42, 34, t0 + beat + 240, t0 + beat + 300))
    return evs


# ============================================================================
# Audits (read-only mido)
# ============================================================================
def grid_audit(midi_path):
    import mido
    mid = mido.MidiFile(str(midi_path))
    off_16, total = 0, 0
    for track in mid.tracks:
        t = 0
        for m in track:
            t += m.time
            if m.type == "note_on" and m.velocity > 0:
                total += 1
                if t % 120 != 0:
                    off_16 += 1
    return {"off_16": off_16, "total": total}


def zero_drift_audit(midi_path):
    import mido
    mid = mido.MidiFile(str(midi_path))
    lengths = []
    for track in mid.tracks[1:]:
        t = 0
        mx = 0
        for m in track:
            t += m.time
            if m.type == "note_off" or (m.type == "note_on" and m.velocity == 0):
                mx = max(mx, t)
        lengths.append(mx)
    return {"track_max_ticks": lengths, "distinct_lengths": len(set(lengths))}


def harmony_audit(midi_path, chord_pcs_by_bar):
    import mido
    mid = mido.MidiFile(str(midi_path))
    results = {}
    names = ["Lead", "Counter", "Pad", "Bass", "Drums"]
    for i, track in enumerate(mid.tracks[1:]):
        ch = None
        for m in track:
            if getattr(m, "channel", None) is not None and m.type == "note_on":
                ch = m.channel
                break
        notes = []
        t = 0
        for m in track:
            t += m.time
            if getattr(m, "channel", None) == 9 or m.type == "program_change":
                continue
            if m.type == "note_on" and m.velocity > 0:
                notes.append({"pitch": m.note, "start_tick": t, "end_tick": t + 240})
        pitched = [n for n in notes if n["pitch"] > 0]
        vname = names[i] if i < len(names) else f"track{i+1}"
        if not pitched:
            results[vname] = {"audible": 0, "passes": True}
            continue
        # ch 0-1 = melodic (lead/counter): in-scale-only; else harmony: in-chord
        if ch in (0, 1):
            r = audit_voice(pitched, SCALE_PCS, chord_pcs_by_bar=None,
                            strong_grid=(0, 960), bar_ticks=BAR, grid=240)
            mode = "in-scale-only"
        else:
            r = audit_voice(pitched, SCALE_PCS, chord_pcs_by_bar=chord_pcs_by_bar,
                            strong_grid=(0, 960), bar_ticks=BAR, grid=240)
            mode = "in-chord"
        results[vname] = {
            "audible": r.audible, "passes": r.passes, "channel": ch,
            "mode": mode, "untagged_out_of_scale": r.untagged_out_of_scale,
            "tagged_non_resolving": r.tagged_non_resolving,
            "strong_violations": r.strong_violations,
        }
    return results


# ============================================================================
# Render + master
# ============================================================================
def render_and_master(midi_path, out_name):
    sf = discover_soundfont()
    wav = AUDIO_DIR / f"{out_name}.wav"
    ogg = AUDIO_DIR / f"{out_name}.ogg"
    r = subprocess.run(
        [fluidsynth_bin(), "-ni", "-g", "1.2", "-F", str(wav), sf, str(midi_path)],
        capture_output=True, text=True)
    if r.returncode != 0 or not wav.exists() or wav.stat().st_size < 1000:
        raise RuntimeError(f"fluidsynth failed: {r.stderr[-400:]}")
    audio, sr = read_wav(str(wav))
    target = target_for_style(STYLE)
    mastered, rep = master(audio, target_lufs=target, ceiling_db=-1.0,
                           sample_rate=sr)
    write_wav(str(wav), mastered, sr, normalize=False)
    r2 = subprocess.run(
        ["ffmpeg", "-y", "-loglevel", "error", "-i", str(wav),
         "-codec:a", "libopus", "-application", "voip", "-b:a", "48k", str(ogg)],
        capture_output=True, text=True)
    if r2.returncode != 0:
        raise RuntimeError(f"ffmpeg failed: {r2.stderr[-300:]}")
    mono = np.mean(audio, axis=1) if audio.ndim > 1 else audio
    silent = float(np.sum(np.abs(mono) < 0.001) / len(mono))
    return {
        "wav_bytes": wav.stat().st_size,
        "ogg_bytes": ogg.stat().st_size,
        "lufs": rep["integrated_lufs"],
        "dbtp": rep["true_peak_db"],
        "silence_ratio": silent,
        "target_lufs": target,
        "duration": float(len(mono) / sr),
    }


# ============================================================================
# Main
# ============================================================================
def main():
    n_bars = sum(BARS_PER)

    print("=== Phase 1: raw isorhythmic draft ===")
    all_raw, all_reg = [], []
    all_cnt = []
    lrng = random.Random(SEED + 1)
    crng = random.Random(SEED + 2)
    for s in range(len(SECTION_LABELS)):
        lo, hi = SECTION_PROFILE[s]
        section_len = BARS_PER[s] * BAR
        raw = isorhythmic_raw(section_len, (lo, hi), lrng)
        cnt = isorhythmic_raw(section_len, (55, 74), crng,
                              color_invert=True, talea_shift=2)
        all_raw.append(raw)
        all_reg.append((lo, hi))
        all_cnt.append(cnt)
        print(f"  {SECTION_LABELS[s]}: lead {len(raw)} raw, counter {len(cnt)} raw")
    phase1_midi = export_phase1(all_raw, all_reg)
    print(f"  phase1.mid -> {phase1_midi.name}")

    full_plan = harmonizer_plan(HARMONIZER, KEY, SECTION_NAMES, BARS_PER,
                                style=STYLE, seed=SEED)

    print("\n=== Phase 2: realize + functional harmony + tango band ===")
    composer = build_phase2(all_raw, all_reg, all_cnt, full_plan)

    hz_instruments = {}
    for vname, iname in VOICES:
        try:
            hz_instruments[vname] = _instr_by_name(iname).humanize_dna
        except Exception:
            hz_instruments[vname] = None
    perfect_path = MIDI_DIR / f"{PROJECT}-perfect.mid"
    humanized_path = MIDI_DIR / f"{PROJECT}-humanized.mid"
    hz = export_dual(composer, str(perfect_path), str(humanized_path),
                     style=STYLE, seed=HZ_SEED, bpm=BPM,
                     instruments=hz_instruments)
    print(f"  perfect.mid   -> {perfect_path.name}")
    print(f"  humanized.mid -> {humanized_path.name}")

    chord_pcs_by_bar = {}
    for b, ch in enumerate(full_plan.chords):
        chord_pcs_by_bar[b] = tuple(set(t % 12 for t in ch.chord_tones()))

    # --- audits -------------------------------------------------------------
    print("\n=== Audits ===")
    grid_perfect = grid_audit(perfect_path)
    grid_humanized = grid_audit(humanized_path)
    drift = zero_drift_audit(perfect_path)
    print(f"  perfect grid:     off16={grid_perfect['off_16']}/{grid_perfect['total']}")
    print(f"  humanized grid:   off16={grid_humanized['off_16']}/{grid_humanized['total']}")
    print(f"  zero-drift:       distinct={drift['distinct_lengths']}")
    harm = harmony_audit(perfect_path, chord_pcs_by_bar)
    for t, r in harm.items():
        if r.get("audible", 0) == 0:
            continue
        st = "PASS" if r["passes"] else "FAIL"
        print(f"  harmony {t}: {st} untagged={r['untagged_out_of_scale']} "
              f"nonres={r['tagged_non_resolving']} strong={r['strong_violations']}")

    # --- render + master ----------------------------------------------------
    print("\n=== Render + master ===")
    renders = {}
    for midi, out in [(phase1_midi, f"{PROJECT}-phase1"),
                      (perfect_path, f"{PROJECT}-perfect"),
                      (humanized_path, f"{PROJECT}-humanized")]:
        rep = render_and_master(midi, out)
        renders[out] = rep
        print(f"  {out}: LUFS={rep['lufs']:.2f} dBTP={rep['dbtp']:.2f} "
              f"silence={rep['silence_ratio']*100:.1f}% dur={rep['duration']:.1f}s")

    # --- provenance ---------------------------------------------------------
    prov_meta = {
        "style": STYLE, "method_id": METHOD_ID, "method": METHOD_NAME,
        "layer": LAYER, "paradigm": PARADIGM, "key": KEY, "bpm": BPM,
        "form": FORM, "harmonizer": HARMONIZER, "compose_order": COMPOSE_ORDER,
        "seed": SEED, "hz_seed": HZ_SEED, "signature": SIGNATURE,
        "talea": TALEA, "color": COLOR,
    }
    for midi in (phase1_midi, perfect_path, humanized_path):
        write_provenance(
            artifact_path=str(midi), classification="ai-generated",
            generator=f"musicom {METHOD_NAME} (method {METHOD_ID})",
            sources=[f"methods_db:{METHOD_ID}", f"style_registry:{STYLE}"],
            parameters=prov_meta)

    # --- summary + params ---------------------------------------------------
    summary = {
        "project": PROJECT, "style": STYLE, "method_id": METHOD_ID,
        "method": METHOD_NAME, "layer": LAYER, "paradigm": PARADIGM,
        "signature": SIGNATURE, "key": KEY, "bpm": BPM, "form": FORM,
        "harmonizer": HARMONIZER, "compose_order": COMPOSE_ORDER,
        "seed": SEED, "hz_seed": HZ_SEED, "bars": n_bars,
        "sections": list(zip(SECTION_LABELS, BARS_PER)),
        "scale_pcs": SCALE_PCS, "talea": TALEA, "color": COLOR,
        "chord_progression_pcs": [sorted(set(t % 12 for t in c.chord_tones()))
                                  for c in full_plan.chords],
        "voices": [v[0] for v in VOICES],
        "grid_perfect": grid_perfect, "grid_humanized": grid_humanized,
        "zero_drift": drift, "harmony_audit": harm,
        "humanize": hz, "renders": renders,
    }
    (ANALYSIS_DIR / "summary.json").write_text(
        json.dumps(summary, indent=2, default=str))
    (BASE / "params.json").write_text(json.dumps({
        "project": PROJECT, "proj_num": 350, "style": STYLE,
        "method_id": METHOD_ID, "layer": LAYER, "form": FORM, "key": KEY,
        "bpm": BPM, "harmonizer": HARMONIZER, "compose_order": COMPOSE_ORDER,
        "seed": SEED, "sections": SECTION_LABELS, "voices": VOICES,
        "talea": TALEA, "color": COLOR, "signature": SIGNATURE,
    }, indent=2))

    # --- grid visualization -------------------------------------------------
    viz = ["# Grid visualization — 350 Tango Isorhythmic",
           "D natural minor, 105 BPM, 3 x 8-bar sections (ABA).",
           "Talea (5-onset rhythm cycle) x Color (7-height pitch cycle).",
           "gcd(5,7)=1 -> full permutation over 35 events.", ""]
    for s, name in enumerate(SECTION_LABELS):
        row = "".join("█" if k in TALEA else "░" for k in range(16))
        viz.append(f"{name:4s} talea 16th:[{row}]  color={COLOR}")
    (ANALYSIS_DIR / "grid_visualization.txt").write_text("\n".join(viz))

    _write_report(n_bars, full_plan, grid_perfect, grid_humanized, drift,
                  harm, hz, renders)
    _write_readme(n_bars, full_plan)

    print("\n=== DONE ===")
    return summary


def _write_report(n_bars, full_plan, grid_perfect, grid_humanized, drift, harm,
                  hz, renders):
    lines = [
        f"# REPORT — {PROJECT}",
        "",
        f"- **Project:** {PROJECT} (350)",
        f"- **Style:** {STYLE}",
        f"- **Method:** {METHOD_ID} — {METHOD_NAME} (Layer: **{LAYER}**, Paradigm: {PARADIGM})",
        f"- **Generative signature:** {SIGNATURE}",
        f"- **Form:** {FORM} — {len(SECTION_LABELS)} x {BARS_PER[0]} bars = {n_bars} bars",
        f"- **Harmoniser:** `{HARMONIZER}`, compose_order={COMPOSE_ORDER} (source: template — close-triad pad)",
        f"- **Key:** {KEY_LABEL} ({SCALE_PCS}) | **BPM:** {BPM}",
        f"- **Seed:** {SEED} | **Hz seed:** {HZ_SEED}",
        "",
        "## Why this piece differs from last night",
        "- 349 was an ABSTRACT contour rework (095) with `chordarp` harmony;",
        "  tonight is a fresh CONCRETE method (032 Isorhythmic) with `functional`",
        "  close-triad harmony — different method paradigm AND different harmony texture.",
        "",
        "## Method 032 — Isorhythmic Talea-Color Mapping",
        f"- **Talea** (rhythm cycle): {TALEA} onsets (16th) — a 3-3-2 syncopated tango cell.",
        f"- **Color** (pitch cycle): {COLOR} — an arched 7-height contour.",
        "- **gcd(5,7)=1** -> the montage fully permutes (35 events) before realigning:",
        "  each talea onset walks a fresh color height, so no bar repeats its",
        "  onset-vs-pitch pairing — the medieval isorhythmic 'shifting dot'.",
        "",
        "## Voices (instrument registry)",
    ]
    for vname, iname in VOICES:
        inst = _instr_by_name(iname)
        lines.append(f"- **{vname}** — {inst.name} (program {inst.midi_program})"
                     f"{' [ch 9 drums]' if iname == 'drum_kit' else ''}")
    lines += ["", "## Chord progression (functional harmoniser) — per-bar pitch classes"]
    for b, ch in enumerate(full_plan.chords):
        pcs = sorted(set(t % 12 for t in ch.chord_tones()))
        lines.append(f"- bar {b:2d}: {pcs}  (tones {sorted(ch.chord_tones())})")
    lines += ["", "## Verification"]
    lines += [
        f"- **Grid (perfect):** off-16th = {grid_perfect['off_16']}/{grid_perfect['total']} (must be 0)",
        f"- **Grid (humanized):** off-16th = {grid_humanized['off_16']}/{grid_humanized['total']} (must be > 0)",
        f"- **Zero-drift:** distinct track lengths = {drift['distinct_lengths']} (must be 1)",
        "- **Harmony audit (perfect):**",
    ]
    for t, r in harm.items():
        if r.get("audible", 0) == 0:
            continue
        st = "PASS" if r["passes"] else "FAIL"
        lines.append(f"  - {t} [{r['mode']}]: {st} untagged={r['untagged_out_of_scale']} "
                     f"nonres={r['tagged_non_resolving']} strong={r['strong_violations']}")
    hz_lines = []
    if isinstance(hz, dict):
        for k in ("seed", "style", "profiles", "stats", "per_voice"):
            if k in hz:
                hz_lines.append(f"  - {k}: {hz[k]}")
    lines += ["- **Humanization:**"]
    lines += hz_lines or [f"  - seed={HZ_SEED}"]
    lines += ["", "## Renders (mastered)"]
    for out, rep in renders.items():
        lines.append(f"- {out}: LUFS={rep['lufs']:.2f} dBTP={rep['dbtp']:.2f} "
                     f"silence={rep['silence_ratio']*100:.1f}% dur={rep['duration']:.1f}s "
                     f"(target {rep['target_lufs']} LUFS)")
    lines += ["", "## Files",
              "- MIDI/: `-phase1.mid`, `-perfect.mid`, `-humanized.mid` (+ provenance)",
              "- Audio/: `-phase1.ogg`, `-perfect.ogg`, `-humanized.ogg` (+ WAV)",
              "- Analysis/: `summary.json`, `grid_visualization.txt`",
              "- `README.md`, `params.json`, `REPORT.md`"]
    (BASE / "REPORT.md").write_text("\n".join(lines) + "\n")


def _write_readme(n_bars, full_plan):
    lines = [
        f"# {PROJECT}",
        "",
        f"Autonomous nightly composition (Tango / method 032 Isorhythmic Talea-Color Mapping).",
        "",
        f"- **Style:** tango | **Key:** D natural minor | **BPM:** 105",
        f"- **Form:** ABA (3 x 8 bars = {n_bars} bars)",
        f"- **Method:** 032 (concrete, Rules-Based) — talea x color isorhythmic montage",
        f"- **Harmoniser:** functional (close-triad D-minor pad)",
        f"- **Seed:** {SEED}",
        "",
        "## Listen",
        "- `Audio/{PROJECT}-perfect.ogg` — grid-locked concrete layer",
        "- `Audio/{PROJECT}-humanized.ogg` — style + instrument humanization",
        "- `Audio/{PROJECT}-phase1.ogg` — raw isorhythmic draft",
        "",
        "## Edit",
        "- `MIDI/{PROJECT}-perfect.mid` / `-humanized.mid`",
        "",
        "Full details in `REPORT.md`.",
    ]
    (BASE / "README.md").write_text("\n".join(lines) + "\n")


if __name__ == "__main__":
    main()
