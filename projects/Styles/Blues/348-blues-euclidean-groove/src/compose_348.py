# -*- coding: utf-8 -*-
"""348 — Blues Euclidean-Groove-Locking composition (method 012).

Two-phase: phase 1 = Euclidean (Bjorklund) onset grid + cyclic pitch contour
raw draft (single voice, unquantized) -> phase 2 = realization spine (snap +
grid + vary) + chordarp harmoniser (chord+arp texture) + full Chicago-blues
band texture. Dual-version export (perfect + humanized), mastered to blues
loudness (-14 LUFS).

Style: blues | Key: A major | 120 BPM | 3 x 12-bar chorus = 36 bars.
Method 012: Euclidean Groove Locking (Rules-Based, concrete layer).
"""
from __future__ import annotations

import json
import os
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
from workflows.harmony_plan import HarmonyPlan
from workflows.harmony_method import voice_harmonizer, compose_order_for

_INSTR_DIR = "/opt/data/repos/musicom/projects/Instruments"
if _INSTR_DIR not in sys.path:
    sys.path.insert(0, _INSTR_DIR)
from instrument_registry import by_name as _instr_by_name

from utilities.env import fluidsynth_bin
from sound.render.fluidsynth import discover_soundfont
from sound.effects.mastering import master, target_for_style
from sound.utils.io import read_wav, write_wav

# ============================================================================
# Configuration
# ============================================================================
STYLE = "blues"
METHOD_ID = "012"
METHOD_NAME = "Euclidean Groove Locking"
LAYER = "concrete"
PARADIGM = "Rules-Based"
SIGNATURE = "Euclidean (Bjorklund) onset grid + chord-cycle pitch (shuffle/backbeat groove)"
KEY = "A"
PATTERN = "major"
KEY_LABEL = "A major"
BPM = 120
FORM = "blues-12"
# 3 choruses of the canonical 12-bar blues, labelled uniquely for zero-drift
SECTION_NAMES = ["Chorus", "Chorus", "Chorus"]
SECTION_LABELS = ["Chorus1", "Chorus2", "Chorus3"]
BARS_PER = [12, 12, 12]                 # 3 x 12-bar = 36 bars
HARMONIZER = "chordarp"
COMPOSE_ORDER = compose_order_for(HARMONIZER)   # chordarp -> "harmony-first"
SEED = 2026121623
HZ_SEED = int(SEED) & 0x7FFFFFFF

BAR = 1920
GRID = 120                               # 16th-note grid lock
SLOT = 120                               # 16 pulses / bar (Euclidean n=16)

# A major pitch classes: A B C# D E F# G#
SCALE_PCS = [9, 11, 1, 2, 4, 6, 8]
ROOT_PC = 9
ROOT_MIDI = 57                           # A3

# Chicago blues band (from instrument_palette("blues"))
VOICES = [
    ("Lead", "harmonica"),
    ("Pad",  "piano"),
    ("Bass", "double_bass"),
    ("Arp",  "clean_electric"),
    ("Drums", "drum_kit"),
]

# per-chorus lead profile (euclidean density k, register) — statement/lift/peak
SECTION_PROFILE = [
    (6,  (64, 79)),   # Chorus 1  (statement, head)
    (9,  (67, 84)),   # Chorus 2  (lift, denser groove)
    (11, (69, 88)),   # Chorus 3  (peak, solo)
]

PROJECT = "348-blues-euclidean-groove"
BASE = Path("/opt/data/projects/Styles/Blues") / PROJECT
MIDI_DIR = BASE / "MIDI"
AUDIO_DIR = BASE / "Audio"
ANALYSIS_DIR = BASE / "Analysis"
SRC_DIR = BASE / "src"
for d in (MIDI_DIR, AUDIO_DIR, ANALYSIS_DIR, SRC_DIR):
    d.mkdir(parents=True, exist_ok=True)

rng = random.Random(SEED)


# ============================================================================
# Method 012: Euclidean Groove Locking — raw phase-1 generator
# ============================================================================
def euclidean_onsets(k, n, slot_ticks):
    """Bjorklund-style even distribution: k onsets across n pulse slots.

    Returns sorted onset positions (in ticks) within one bar. The `k` accents
    are spread as evenly as possible (the Euclidean rhythm's signature — e.g.
    E(7,16) = the Bossa/Samba cell). Grid-clean by construction.
    """
    pos = sorted({(i * n) // k for i in range(k)})
    return [p * slot_ticks for p in pos]


def shuf_onbeat_off():
    """Long/short shuffle accents: dotted-8th (360) + 16th (120) cells.

    Grid-locked at the 16th (120-tick) resolution, giving a swing 16th feel.
    """
    girls = []
    for b in (0, 480, 960, 1440):
        girls.append(b)            # long (downbeat)
        girls.append(b + 360)      # short (swung "&")
    return girls


def groove_raw(section_len, register, chord_cycle, rng, density, n_slots=16):
    """Euclidean groove walk: onsets on the Euclidean grid, pitch cycles chord
    tones. pitch_index in [0,1] carries the contour; realize() snaps it to the
    active scale+chord in phase 2."""
    lo, hi = register
    raw = []
    bar = 0
    n_bars = section_len // BAR
    # a cycling pitch contour (normalized heights) for melodic shape
    contour = [0.40, 0.62, 0.80, 0.55, 0.48, 0.72, 0.88, 0.60]
    ci = 0
    while bar < n_bars:
        bar_base = bar * BAR
        onsets = euclidean_onsets(density, n_slots, SLOT)
        for off in onsets:
            if rng.random() < 0.92:   # occasional drop = groove breathing
                pidx = contour[ci % len(contour)]
                ci += 1
                raw.append(RawNote(
                    pitch_index=pidx,
                    onset=float(bar_base + off),
                    velocity=rng.randint(74, 100)))
        bar += 1
    return raw


def raw_to_events(raw, register, section_len):
    lo, hi = register
    evs = []
    for r in raw:
        pitch = int(round(lo + r.pitch_index * (hi - lo)))
        onset = int(round(r.onset))
        evs.append(MusicEvent(pitch, r.velocity, onset,
                              min(onset + GRID, section_len)))
    return evs


def export_phase1(all_raw, all_reg):
    composer = UnitMatrixComposer(bpm=BPM, ticks_per_beat=480, beats_per_bar=4)
    composer.create_matrix(num_voices=1, num_sections=len(SECTION_NAMES))
    composer.add_voice("RawLead",
                       program=_instr_by_name("harmonica").midi_program,
                       channel=0)
    for s, name in enumerate(SECTION_LABELS):
        composer.add_section(name, bars=BARS_PER[s])
    for s, name in enumerate(SECTION_LABELS):
        section_len = BARS_PER[s] * BAR
        evs = raw_to_events(all_raw[s], all_reg[s], section_len)
        unit = MusicUnit()
        for e in evs:
            e.start_tick = max(0, min(e.start_tick, section_len - 1))
            e.end_tick = min(e.end_tick, section_len)
            unit.add_event(e)
        unit.add_event(MusicEvent(0, 0, section_len, section_len))
        composer.fill_voice_section("RawLead", name, unit)
    ok, msg = composer.validate()
    assert ok, f"phase1 validate failed: {msg}"
    path = MIDI_DIR / f"{PROJECT}-phase1.mid"
    composer.to_midi(str(path))
    return path


def re_lock_grid(unit, grid=120, section_len=None):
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
# Phase 2: rules post-processing + blues-band texture
# ============================================================================
def build_phase2(all_raw, all_reg, full_plan, arp_raw, arp_reg):
    programs = []
    for vname, iname in VOICES:
        if iname == "drum_kit":
            programs.append((vname, 0, 9))
        else:
            programs.append((vname, _instr_by_name(iname).midi_program,
                             VOICES.index((vname, iname))))

    composer = UnitMatrixComposer(bpm=BPM, ticks_per_beat=480, beats_per_bar=4)
    composer.create_matrix(num_voices=len(VOICES), num_sections=len(SECTION_NAMES))
    for vname, prog, ch in programs:
        composer.add_voice(vname, program=prog, channel=ch)
    for s, name in enumerate(SECTION_LABELS):
        composer.add_section(name, bars=BARS_PER[s])

    hv = voice_harmonizer(HARMONIZER)

    REG_LEAD = (64, 88)
    REG_BASS = (33, 48)
    REG_ARP = (55, 72)

    bar_offset = 0
    for s, name in enumerate(SECTION_LABELS):
        section_bars = BARS_PER[s]
        section_len = section_bars * BAR
        plan_slice = full_plan.slice(bar_offset, section_bars)
        from workflows.cell_engine import CellContext

        def make_ctx(reg, vidx, iname):
            return CellContext(
                key=KEY, pattern=PATTERN,
                chord_tones=tuple(plan_slice.chord_at(0).chord_tones()),
                register=reg, density=1.0,
                root_midi=plan_slice.chord_at(0).root_midi,
                section_bars=section_bars, section_len=section_len,
                bar_ticks=BAR, seed=SEED, style=STYLE,
                harmony_plan=plan_slice, voice_idx=vidx,
                instrument_name=iname,
            )

        # --- Lead (harmonica): realize Euclidean groove (snap+grid+vary) ----
        lead_ctx = make_ctx(REG_LEAD, 0, "harmonica")
        vseed = (SEED * 1009 + s)
        lead_unit = realize(all_raw[s], lead_ctx, "lead", grid=GRID,
                            scale_pcs=SCALE_PCS, variation="style",
                            method_id=METHOD_ID, variation_seed=vseed)
        lead_unit = re_lock_grid(lead_unit, grid=GRID, section_len=section_len)
        composer.fill_voice_section("Lead", name, lead_unit)

        # --- Arp (clean electric): a denser Euclidean comp -------------------
        a_ctx = make_ctx(REG_ARP, 3, "clean_electric")
        aseed = (SEED * 1013 + s)
        arp_unit = realize(arp_raw[s], a_ctx, "counter", grid=GRID,
                           scale_pcs=SCALE_PCS, variation="style",
                           method_id=METHOD_ID, variation_seed=aseed)
        arp_unit = re_lock_grid(arp_unit, grid=GRID, section_len=section_len)
        composer.fill_voice_section("Arp", name, arp_unit)

        # --- Pad (piano): chordarp-voiced comping ---------------------------
        pad_events = hv.voice(plan_slice, key=KEY, seed=SEED, lead=None)
        pad_unit = MusicUnit()
        for e in pad_events:
            e.start_tick = max(0, min(e.start_tick, section_len - 1))
            e.end_tick = min(e.end_tick, section_len)
            pad_unit.add_event(e)
        pad_unit.add_event(MusicEvent(0, 0, section_len, section_len))
        composer.fill_voice_section("Pad", name, pad_unit)

        # --- Bass (double bass): walking chord-tone line on the 8th grid ----
        bass_evs = []
        for b in range(section_bars):
            ch = plan_slice.chord_at(b)
            tones = list(ch.chord_tones())          # e.g. (57,61,64) A C# E
            root = _in_register(tones[0], REG_BASS[0], REG_BASS[1])
            third = _in_register(tones[1], REG_BASS[0], REG_BASS[1])
            fifth = _in_register(tones[2], REG_BASS[0], REG_BASS[1])
            sixth = _in_register(tones[0] + 9, REG_BASS[0], REG_BASS[1])
            base = b * BAR
            walk = [root, third, fifth, fifth]
            if b % 2 == 1:
                walk[3] = sixth                       # approach 6th on odd bars
            for beat, note in zip((0, 480, 960, 1440), walk):
                bass_evs.append(MusicEvent(note, 96, base + beat,
                                           base + beat + 400))
        bass_unit = MusicUnit()
        for e in bass_evs:
            e.end_tick = min(e.end_tick, section_len)
            bass_unit.add_event(e)
        bass_unit.add_event(MusicEvent(0, 0, section_len, section_len))
        composer.fill_voice_section("Bass", name, bass_unit)

        # --- Drums: shuffle backbeat ---------------------------------------
        drum_unit = MusicUnit()
        for e in _drum_section(s, section_bars):
            drum_unit.add_event(e)
        drum_unit.add_event(MusicEvent(0, 0, section_len, section_len))
        composer.fill_voice_section("Drums", name, drum_unit)

        bar_offset += section_bars

    return composer, full_plan


def _drum_section(s, section_bars):
    """Shuffle blues kit: kick 1&3 (syncopated pickup on chorus 3), snare
    backbeat 2&4, swung hi-hat (dotted-8th + 16th on the 120 grid)."""
    dens = {0: "med", 1: "med", 2: "dense"}[s]
    evs = []
    for bar in range(section_bars):
        t0 = bar * BAR
        evs.append(MusicEvent(36, 95, t0, t0 + 100))              # kick 1
        evs.append(MusicEvent(36, 88, t0 + 960, t0 + 960 + 100))  # kick 3
        if dens == "dense":
            evs.append(MusicEvent(36, 78, t0 + 1440, t0 + 1500))  # pickup kick
        # snare backbeat 2 & 4
        evs.append(MusicEvent(38, 92, t0 + 480, t0 + 540))
        evs.append(MusicEvent(38, 92, t0 + 1440, t0 + 1500))
        # swung hi-hat: dotted-8th (0/480/960/1440) + swung 16th (+360)
        for beat in (0, 480, 960, 1440):
            evs.append(MusicEvent(42, 62, t0 + beat, t0 + beat + 70))
            evs.append(MusicEvent(42, 42, t0 + beat + 360, t0 + beat + 430))
    return evs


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
# Audits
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
        if not pitched:
            results[f"track{i+1}"] = {"audible": 0, "passes": True}
            continue
        if ch in (0, 1):
            r = audit_voice(pitched, SCALE_PCS, chord_pcs_by_bar=None,
                            strong_grid=(0, 960), bar_ticks=BAR, grid=240)
        else:
            r = audit_voice(pitched, SCALE_PCS, chord_pcs_by_bar=chord_pcs_by_bar,
                            strong_grid=(0, 960), bar_ticks=BAR, grid=240)
        results[f"track{i+1}"] = {
            "audible": r.audible, "passes": r.passes, "channel": ch,
            "mode": "in-scale-only" if ch in (0, 1) else "in-chord",
            "untagged_out_of_scale": r.untagged_out_of_scale,
            "tagged_non_resolving": r.tagged_non_resolving,
            "strong_violations": r.strong_violations,
        }
    return results


def main():
    n_bars = sum(BARS_PER)

    print("=== Phase 1: raw Euclidean groove draft ===")
    all_raw, all_reg = [], []
    arp_raw, arp_reg = [], []
    arng = random.Random(SEED + 777)
    for s, name in enumerate(SECTION_NAMES):
        dens, reg = SECTION_PROFILE[s]
        section_len = BARS_PER[s] * BAR
        raw = groove_raw(section_len, reg, None, rng, dens)
        all_raw.append(raw)
        all_reg.append(reg)
        a_raw = groove_raw(section_len, (55, 72), None, arng, dens + 2)
        arp_raw.append(a_raw)
        arp_reg.append((55, 72))
        print(f"  {name}: lead {len(raw)} raw, arp {len(a_raw)} raw, dens={dens}")
    phase1_midi = export_phase1(all_raw, all_reg)
    print(f"  phase1.mid -> {phase1_midi.name}")

    # --- full harmony plan (chordarp chord + arpeggio) ----------------------
    from workflows.harmony_method import harmonizer_plan
    full_plan = harmonizer_plan(HARMONIZER, KEY, SECTION_NAMES, BARS_PER,
                                style=STYLE, seed=SEED)

    print("\n=== Phase 2: rules post-processing ===")
    composer, full_plan = build_phase2(all_raw, all_reg, full_plan,
                                       arp_raw, arp_reg)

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
    print(f"  perfect grid:   off16={grid_perfect['off_16']}/{grid_perfect['total']}")
    print(f"  humanized grid: off16={grid_humanized['off_16']}/{grid_humanized['total']}")
    drift = zero_drift_audit(perfect_path)
    print(f"  zero-drift: distinct track lengths = {drift['distinct_lengths']}")
    harm = harmony_audit(perfect_path, chord_pcs_by_bar)
    for t, r in harm.items():
        if r.get("audible", 0) == 0:
            continue
        status = "PASS" if r["passes"] else "FAIL"
        print(f"  harmony {t}: {status} untagged={r['untagged_out_of_scale']} "
              f"nonres={r['tagged_non_resolving']} strong={r['strong_violations']}")

    # --- render + master all three ------------------------------------------
    print("\n=== Render + master ===")
    renders = {}
    for midi, out in [(phase1_midi, f"{PROJECT}-phase1"),
                      (perfect_path, f"{PROJECT}-perfect"),
                      (humanized_path, f"{PROJECT}-humanized")]:
        rep = render_and_master(midi, out)
        renders[out] = rep
        print(f"  {out}: LUFS={rep['lufs']:.2f} dBTP={rep['dbtp']:.2f} "
              f"silence={rep['silence_ratio']*100:.1f}% dur={rep['duration']:.1f}s")

    # --- provenance sidecars -------------------------------------------------
    provenance_meta = {
        "style": STYLE, "method_id": METHOD_ID, "method": METHOD_NAME,
        "layer": LAYER, "paradigm": PARADIGM, "key": KEY_LABEL, "bpm": BPM,
        "form": FORM, "harmonizer": HARMONIZER,
        "compose_order": COMPOSE_ORDER, "seed": SEED, "hz_seed": HZ_SEED,
        "signature": SIGNATURE,
    }
    for midi in (phase1_midi, perfect_path, humanized_path):
        write_provenance(
            artifact_path=str(midi),
            classification="ai-generated",
            generator=f"musicom Euclidean Groove Locking (method {METHOD_ID})",
            sources=[f"methods_db:{METHOD_ID}", f"style_registry:{STYLE}"],
            parameters=provenance_meta,
        )

    # --- summary + params ----------------------------------------------------
    summary = {
        "project": PROJECT, "style": STYLE, "method_id": METHOD_ID,
        "method": METHOD_NAME, "layer": LAYER, "paradigm": PARADIGM,
        "signature": SIGNATURE, "key": KEY_LABEL, "bpm": BPM,
        "form": FORM, "harmonizer": HARMONIZER, "compose_order": COMPOSE_ORDER,
        "seed": SEED, "hz_seed": HZ_SEED,
        "bars": n_bars, "sections": list(zip(SECTION_NAMES, BARS_PER)),
        "scale_pcs": SCALE_PCS, "root_pc": ROOT_PC,
        "chord_progression_pcs": [sorted(set(t % 12 for t in c.chord_tones()))
                                  for c in full_plan.chords],
        "voices": [v[0] for v in VOICES],
        "grid_perfect": grid_perfect, "grid_humanized": grid_humanized,
        "zero_drift": drift, "harmony_audit": harm, "humanize": hz,
        "renders": renders,
    }
    (ANALYSIS_DIR / "summary.json").write_text(
        json.dumps(summary, indent=2, default=str))
    (BASE / "params.json").write_text(json.dumps({
        "project": PROJECT, "proj_num": 348, "style": STYLE,
        "method_id": METHOD_ID, "layer": LAYER, "form": FORM, "key": KEY_LABEL,
        "bpm": BPM, "harmonizer": HARMONIZER, "compose_order": COMPOSE_ORDER,
        "seed": SEED, "sections": list(zip(SECTION_NAMES, BARS_PER)),
        "voices": VOICES, "signature": SIGNATURE,
    }, indent=2))

    # grid visualization (ASCII rhythm dna)
    viz = ["# Grid visualization — 348 blues Euclidean Groove Locking",
           "A major, 120 BPM, 3 x 12-bar blues (I-IV-V), Euclidean onset grids.",
           "Euclidean(k,16) lead density per chorus; shuffle backbeat.",
           ""]
    for s, name in enumerate(SECTION_NAMES):
        dens, reg = SECTION_PROFILE[s]
        on = dens
        row = "".join("█" if i < on else "░" for i in range(16))
        viz.append(f"{name:8s} E({dens:2d},16) reg={reg[0]}-{reg[1]}  16th: {row}")
    (ANALYSIS_DIR / "grid_visualization.txt").write_text("\n".join(viz))

    _write_report(n_bars, full_plan, grid_perfect, grid_humanized, drift,
                  harm, hz, renders)

    print("\n=== DONE ===")
    return summary


def _write_report(n_bars, full_plan, grid_perfect, grid_humanized, drift, harm,
                  hz, renders):
    lines = [
        f"# REPORT — {PROJECT}",
        "",
        f"- **Project:** {PROJECT} (348)",
        f"- **Style:** {STYLE}",
        f"- **Method:** {METHOD_ID} — {METHOD_NAME} (Layer: **{LAYER}**, Paradigm: {PARADIGM})",
        f"- **Generative signature:** {SIGNATURE}",
        f"- **Form:** {FORM} — {len(SECTION_NAMES)} x {BARS_PER[0]} bars = {n_bars} bars",
        f"- **Harmoniser:** `{HARMONIZER}` (source: template / chord+arpeggio), compose_order={COMPOSE_ORDER}",
        f"- **Key:** {KEY_LABEL} | **BPM:** {BPM}",
        f"- **Seed:** {SEED} | **Hz seed:** {HZ_SEED}",
        "",
        "## Selection",
        "- Method 012 (Euclidean Groove Locking) is a *concrete, rules-based*",
        "  method: Bjorklund even-spread onset grids drive a chord-cycle pitch",
        "  counter. Rhythm-only tonal gravity — the groove IS the identity.",
        "  Not used in the last 7 days.",
        "- Form `blues-12` (the canonical 12-bar I-IV-V) — 3 choruses (head /",
        "  lift / peak), NOT verse-chorus.",
        "- Harmoniser `chordarp` (chord + arpeggio texture) — distinct from",
        "  recent nights' functional/abstract pads.",
        "",
        "## Voices (instrument registry)",
    ]
    for vname, iname in VOICES:
        inst = _instr_by_name(iname)
        lines.append(f"- **{vname}** — {inst.name} (program {inst.midi_program})"
                     f"{' [ch 9 drums]' if iname == 'drum_kit' else ''}")
    lines += [
        "",
        "## Chord progression (per-bar pitch-class sets)",
    ]
    for b, ch in enumerate(full_plan.chords):
        pcs = sorted(set(t % 12 for t in ch.chord_tones()))
        lines.append(f"- bar {b:2d}: {pcs}  (tones {sorted(ch.chord_tones())})")
    lines += [
        "",
        "## Verification",
        f"- **Grid (perfect):** off-16th = {grid_perfect['off_16']}/{grid_perfect['total']}",
        f"- **Grid (humanized):** off-16th = {grid_humanized['off_16']}/{grid_humanized['total']} (must be > 0)",
        f"- **Zero-drift:** distinct track lengths = {drift['distinct_lengths']} (must be 1)",
        f"- **Harmony audit (perfect):**",
    ]
    for t, r in harm.items():
        if r.get("audible", 0) == 0:
            continue
        stat = "PASS" if r["passes"] else "FAIL"
        lines.append(f"  - {t} [{r['mode']}]: {stat} "
                     f"untagged={r['untagged_out_of_scale']} "
                     f"nonres={r['tagged_non_resolving']} "
                     f"strong={r['strong_violations']}")
    lines += [
        f"- **Humanization:** seed={HZ_SEED}",
        "",
        "## Renders (mastered)",
    ]
    for out, rep in renders.items():
        lines.append(f"- {out}: LUFS={rep['lufs']:.2f} dBTP={rep['dbtp']:.2f} "
                     f"silence={rep['silence_ratio']*100:.1f}% dur={rep['duration']:.1f}s")
    lines += [
        "",
        "## Variation",
        "- Lead + arp routed through the realization spine with",
        "  `variation=\"style\"` (blues + method 012 -> pc-preserving",
        "  octave_displace/transpose, rules-based paradigm). Pitch-changing",
        "  transforms are explicit-only and were NOT auto-applied.",
        "",
        "## Files",
        "- MIDI/: `-phase1.mid`, `-perfect.mid`, `-humanized.mid` (+ provenance)",
        "- Audio/: `-phase1.ogg`, `-perfect.ogg`, `-humanized.ogg` (+ WAV)",
        "- Analysis/: `summary.json`, `grid_visualization.txt`",
    ]
    (BASE / "REPORT.md").write_text("\n".join(lines) + "\n")


if __name__ == "__main__":
    main()
